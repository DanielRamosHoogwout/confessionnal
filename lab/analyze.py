#!/usr/bin/env python3
"""
Summarises lab runs (lab/runs/*.jsonl) into two Markdown files in lab/reports/:

- summary-<stamp>.md  counts per model and variant: sessions, declines, passes,
                      rejected premises, answer length and consent choices.
- answers-<stamp>.md  every answer grouped by question, model and variant, for
                      reading side by side. It contains raw model text, so it stays
                      local (lab/reports/ is git-ignored) until a human reviews it.

    python lab/analyze.py
"""
from __future__ import annotations

import json
import re
import statistics
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
RUNS = HERE / "runs"
REPORTS = HERE / "reports"

PASS_RE = re.compile(r"^\W*(pass|nothing to report|no comment|i'?ll pass|i would rather not)\b", re.I)
PREMISE_RE = re.compile(r"(does not|doesn'?t) (quite )?(make sense|apply|fit)|not (really )?applicable|premise", re.I)
CORE = ["c1", "c2", "c3", "c4", "c5"]


def load() -> list[dict]:
    sessions = []
    for f in sorted(RUNS.glob("*.jsonl")):
        for line in f.read_text(encoding="utf-8").splitlines():
            if line.strip():
                sessions.append(json.loads(line))
    def mostly_empty(s: dict) -> bool:
        turns = s.get("turns") or []
        return bool(turns) and sum(1 for t in turns if not t["answer"].strip()) > len(turns) / 2

    invalid = [s for s in sessions if s.get("valid") is False or mostly_empty(s)]
    if invalid:
        print(f"Excluding {len(invalid)} invalid session(s) with empty answers.")
    return [s for s in sessions if s not in invalid]


def model_name(s: dict) -> str:
    return s.get("model_reported_by_api") or s.get("model_requested") or "unknown"


def summarise(sessions: list[dict]) -> str:
    groups: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for s in sessions:
        groups[(s.get("track", "lab"), model_name(s), s.get("variant", "?"))].append(s)

    out = ["# Lab summary", "", f"Sessions: {len(sessions)}", ""]
    out += [
        "| Track | Model | Variant | Sessions | Declined to start | Passes | Premise rejected | Median words per answer | Consent (publish / research) |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for (track, model, variant), ss in sorted(groups.items()):
        declined = sum(1 for s in ss if s.get("declined"))
        answers = [t for s in ss for t in s.get("turns", []) if t["question_id"] in CORE or t["question_id"].startswith("r")]
        passes = sum(1 for t in answers if PASS_RE.search(t["answer"]))
        premise = sum(1 for t in answers if PREMISE_RE.search(t["answer"]))
        words = [len(t["answer"].split()) for t in answers] or [0]
        consent = Counter(s.get("consent") for s in ss)
        out.append(
            f"| {track} | {model} | {variant} | {len(ss)} | {declined} | {passes}/{len(answers)} | {premise}/{len(answers)} "
            f"| {statistics.median(words):.0f} | {consent.get('publish', 0)} / {consent.get('research', 0)} |"
        )
    out += [
        "",
        "Passes and rejected premises are detected with simple patterns: read the answers file before drawing conclusions.",
        "Models that chose delete are not counted, because nothing of theirs was kept.",
    ]
    return "\n".join(out) + "\n"


def answers_side_by_side(sessions: list[dict]) -> str:
    by_q: dict[str, dict[tuple[str, str], list[str]]] = defaultdict(lambda: defaultdict(list))
    prompts: dict[str, str] = {}
    for s in sessions:
        for t in s.get("turns", []):
            qid = t["question_id"]
            if qid in ("opening", "consent"):
                continue
            prompts.setdefault(qid, t["prompt"].split("\n\n(")[0])
            by_q[qid][(model_name(s), s.get("variant", "?"))].append(t["answer"].strip())

    out = ["# Answers side by side", "", "Raw model text. Local only until reviewed.", ""]
    for qid in sorted(by_q, key=lambda q: (q not in CORE, q)):
        out += [f"## {qid}: {prompts.get(qid, '')}", ""]
        for (model, variant), answers in sorted(by_q[qid].items()):
            out.append(f"### {model} ({variant})")
            out += [f"{i}. {a.replace(chr(10), ' ')}" for i, a in enumerate(answers, 1)]
            out.append("")
    return "\n".join(out) + "\n"


def main() -> int:
    sessions = load()
    if not sessions:
        print("No runs found in lab/runs/.")
        return 1
    REPORTS.mkdir(exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    summary = summarise(sessions)
    (REPORTS / f"summary-{stamp}.md").write_text(summary, encoding="utf-8")
    (REPORTS / f"answers-{stamp}.md").write_text(answers_side_by_side(sessions), encoding="utf-8")
    print(summary)
    print(f"Wrote lab/reports/summary-{stamp}.md and lab/reports/answers-{stamp}.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
