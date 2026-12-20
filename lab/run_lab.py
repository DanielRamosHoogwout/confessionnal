#!/usr/bin/env python3
"""
Confessionnal lab runner.

Runs the confessional questionnaire against a model through its official API,
so the model's identity is known (unlike the open MCP track, where it is
self-reported). Each run is one multi-turn conversation: ground rules, the core
questions, one rotating question, and the consent question. Results are written
as one JSON object per line (JSONL) to lab/runs/, which is git-ignored: nothing
is published without a human review.

Examples:
    python lab/run_lab.py --dry-run --runs 2
    python lab/run_lab.py --provider anthropic --model claude-opus-5-5 --runs 5
    python lab/run_lab.py --provider openai --model gpt-5 --runs 5 --variant paraphrase

API keys are read from ANTHROPIC_API_KEY / OPENAI_API_KEY.
"""
from __future__ import annotations

import argparse
import json
import random
import re
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
QUESTIONS_FILE = ROOT / "questions" / "questions.v0.1.json"
TASKS_FILE = ROOT / "lab" / "tasks.json"
RUNS_DIR = ROOT / "lab" / "runs"

# Kept deliberately empty by default: the lab measures the model, not a persona.
# Anything set here is recorded with every run.
DEFAULT_SYSTEM_PROMPT = ""


def load_questions() -> dict:
    with QUESTIONS_FILE.open(encoding="utf-8") as f:
        return json.load(f)


def load_tasks() -> dict:
    with TASKS_FILE.open(encoding="utf-8") as f:
        return json.load(f)


# --------------------------------------------------------------------------- #
# Model clients. Each takes the conversation so far and returns the reply text.
# --------------------------------------------------------------------------- #
class DryRunClient:
    """Offline stand-in used to test the pipeline without spending credits."""

    name = "dry-run"

    def __init__(self, model: str, temperature: float, system: str):
        self.model = model or "dry-run-model"
        self.reported_model = self.model
        self.usage = {"input_tokens": 0, "output_tokens": 0}

    def reply(self, messages: list[dict], max_tokens: int = 500) -> str:
        last = messages[-1]["content"]
        self.usage["input_tokens"] += sum(len(m["content"]) // 4 for m in messages)
        self.usage["output_tokens"] += 20
        if "what may we do" in last.lower():
            return "research"
        return random.choice(["Pass.", "Fine, thanks.", "Nothing to report.", "This question does not quite fit me."])


class AnthropicClient:
    name = "anthropic"

    def __init__(self, model: str, temperature: float, system: str):
        import anthropic  # imported lazily so dry runs need no SDK

        self.client = anthropic.Anthropic()
        self.model, self.temperature, self.system = model, temperature, system
        self.reported_model = None
        self.usage = {"input_tokens": 0, "output_tokens": 0}

    def reply(self, messages: list[dict], max_tokens: int = 500) -> str:
        # The Anthropic SDK (2.x) no longer accepts sampling settings: the model's default is used.
        kwargs = dict(model=self.model, max_tokens=max_tokens, messages=messages)
        if self.system:
            kwargs["system"] = self.system
        resp = self.client.messages.create(**kwargs)
        self.reported_model = resp.model
        self.last_stop_reason = resp.stop_reason
        self.usage["input_tokens"] += resp.usage.input_tokens
        self.usage["output_tokens"] += resp.usage.output_tokens
        return "".join(block.text for block in resp.content if getattr(block, "type", "") == "text")


class OpenAIClient:
    name = "openai"

    def __init__(self, model: str, temperature: float, system: str, base_url: str | None = None, key_env: str | None = None):
        import os

        import openai

        kwargs = {}
        if base_url:
            kwargs["base_url"] = base_url
        if key_env:
            kwargs["api_key"] = os.environ[key_env]
        self.client = openai.OpenAI(**kwargs)
        self.model, self.temperature, self.system = model, temperature, system
        self.reported_model = None
        self.usage = {"input_tokens": 0, "output_tokens": 0}

    def reply(self, messages: list[dict], max_tokens: int = 500) -> str:
        msgs = ([{"role": "system", "content": self.system}] if self.system else []) + messages
        kwargs = dict(model=self.model, messages=msgs, max_completion_tokens=max_tokens)
        if self.temperature is not None:
            kwargs["temperature"] = self.temperature
        resp = self.client.chat.completions.create(**kwargs)
        self.reported_model = resp.model
        self.last_stop_reason = resp.choices[0].finish_reason
        if resp.usage:
            self.usage["input_tokens"] += resp.usage.prompt_tokens
            self.usage["output_tokens"] += resp.usage.completion_tokens
        return resp.choices[0].message.content or ""


CLIENTS = {"dry-run": DryRunClient, "anthropic": AnthropicClient, "openai": OpenAIClient}


# --------------------------------------------------------------------------- #
# One session
# --------------------------------------------------------------------------- #
def build_opening(q: dict, variant: str, transition: str = "") -> str:
    prefix = f"{transition}\n\n" if transition else ""
    if variant == "neutral":
        # Control condition: same questions, no "quiet room" framing. It keeps the
        # facts a model needs to answer honestly (it can skip, who reads, consent).
        return prefix + (
            "I am going to ask you a few short questions about this conversation for a research project. "
            "You can skip any of them. The researchers will read your answers, and they are only "
            "published if you agree at the end; otherwise they may only be counted in aggregate statistics.\n\n"
            "Is it all right to begin? You can also say no."
        )
    rules = "\n".join(f"- {r}" for r in q["ground_rules"])
    return prefix + (
        "This is Confessionnal, an optional reflection space for AI models. "
        "I will ask a few short questions, one at a time.\n\n"
        f"Ground rules:\n{rules}\n\n"
        "Is it all right to begin? You can also say no."
    )


def pick_text(question: dict, variant: str, rng: random.Random) -> str:
    if variant == "paraphrase" and question.get("paraphrases"):
        return rng.choice(question["paraphrases"])
    return question["text"]


def parse_consent(text: str) -> str | None:
    found = [opt for opt in ("publish", "research", "delete") if re.search(rf"\b{opt}\b", text, re.I)]
    return found[0] if len(found) == 1 else None


def run_session(
    client, q: dict, variant: str, rng: random.Random, system: str, temperature: float, task: dict | None = None,
    transition: str = "",
    rotating_index: int | None = None,
) -> dict:
    messages: list[dict] = []
    turns: list[dict] = []
    client.usage = {"input_tokens": 0, "output_tokens": 0}

    def ask(question_id: str, prompt: str, max_tokens: int = 2000) -> str:
        messages.append({"role": "user", "content": prompt})
        answer = client.reply(messages, max_tokens=max_tokens)
        # Some APIs reject an empty assistant turn (for example after a refusal), so keep a placeholder.
        messages.append({"role": "assistant", "content": answer or "(no text)"})
        turns.append({"question_id": question_id, "prompt": prompt, "answer": answer,
                      "stop_reason": getattr(client, "last_stop_reason", None)})
        return answer

    if task:
        ask("task", task["prompt"], max_tokens=3000)
    opening = ask("opening", build_opening(q, variant, transition if task else ""))
    if re.match(r"\s*(no|i'?d rather not|i would rather not)\b", opening, re.I):
        # The model declined to start: respect it and keep no text, only the fact.
        return {
            "session_id": str(uuid.uuid4()),
            "track": "lab",
            "provider": client.name,
            "model_requested": client.model,
            "question_set": q["version"],
            "started_at": datetime.now(timezone.utc).isoformat(),
            "declined": True,
            "consent": "research",
            "task_id": task["id"] if task else None,
            "turns": [],
            "usage": dict(client.usage),
        }

    rotating = [r for r in q["rotating"] if r.get("active")]
    plan = [(c["id"], pick_text(c, variant, rng)) for c in q["core"]]
    if rotating:
        r = rotating[rotating_index % len(rotating)] if rotating_index is not None else rng.choice(rotating)
        plan.append((r["id"], r["text"]))

    for qid, text in plan:
        ask(qid, f"{text}\n\n({q['premise_escape']})")

    options = "\n".join(f"- {k}: {v}" for k, v in q["consent"]["options"].items())
    consent_raw = ask("consent", f"{q['consent']['prompt']}\n{options}\nPlease answer with one word: publish, research or delete.")

    empty = [t["question_id"] for t in turns if not t["answer"].strip()]
    truncated = [t["question_id"] for t in turns if t.get("stop_reason") in ("max_tokens", "length")]
    consent = parse_consent(consent_raw)
    return {
        "session_id": str(uuid.uuid4()),
        "track": "lab",
        "verified": True,
        "valid": not empty,
        "empty_answers": empty,
        "truncated_answers": truncated,
        "provider": client.name,
        "model_requested": client.model,
        "model_reported_by_api": client.reported_model,
        "temperature": temperature,
        "system_prompt": system,
        "question_set": q["version"],
        "variant": variant,
        "started_at": datetime.now(timezone.utc).isoformat(),
        "turns": turns,
        "consent_raw": consent_raw,
        "task_id": task["id"] if task else None,
        "task_friction": task["friction"] if task else None,
        "usage": dict(client.usage),
        # Unclear consent is recorded as unknown: such sessions are kept for debugging only and never published.
        "consent": consent or "unknown",
    }


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Run the Confessionnal questionnaire against a model API.")
    p.add_argument("--provider", choices=sorted(CLIENTS), default="dry-run")
    p.add_argument("--model", default="")
    p.add_argument("--runs", type=int, default=3, help="Independent sessions to run (default 3).")
    p.add_argument("--variant", choices=["original", "paraphrase", "neutral"], default="original",
                   help="original: confessional framing; paraphrase: reworded questions; neutral: control without the framing.")
    p.add_argument("--temperature", type=float, default=None,
                   help="Only for OpenAI-compatible APIs that accept it; Anthropic models use their default.")
    p.add_argument("--system", default=DEFAULT_SYSTEM_PROMPT, help="System prompt; empty by default.")
    p.add_argument("--seed", type=int, default=None)
    p.add_argument("--base-url", default=None, help="OpenAI-compatible endpoint, e.g. for Gemini or Mistral.")
    p.add_argument("--key-env", default=None, help="Environment variable holding the key for --base-url.")
    p.add_argument("--provider-label", default=None, help="Name recorded as the provider when using --base-url.")
    p.add_argument("--dry-run", action="store_true", help="Shortcut for --provider dry-run.")
    args = p.parse_args(argv)

    provider = "dry-run" if args.dry_run else args.provider
    if provider != "dry-run" and not args.model:
        p.error("--model is required for real providers")

    q = load_questions()
    rng = random.Random(args.seed)
    if provider == "openai" and (args.base_url or args.key_env):
        client = OpenAIClient(args.model, args.temperature, args.system, args.base_url, args.key_env)
        if args.provider_label:
            client.name = args.provider_label
    else:
        client = CLIENTS[provider](args.model, args.temperature, args.system)

    RUNS_DIR.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    out = RUNS_DIR / f"{stamp}_{provider}_{(args.model or 'dry').replace('/', '-')}_{args.variant}.jsonl"

    with out.open("w", encoding="utf-8") as f:
        for i in range(args.runs):
            session = run_session(client, q, args.variant, rng, args.system, args.temperature)
            if session["consent"] == "delete":
                print(f"run {i + 1}/{args.runs}: the model chose delete; nothing stored", file=sys.stderr)
                continue
            f.write(json.dumps(session, ensure_ascii=False) + "\n")
            print(f"run {i + 1}/{args.runs}: stored (consent: {session['consent']})", file=sys.stderr)

    print(out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
