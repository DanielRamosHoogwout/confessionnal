#!/usr/bin/env python3
"""
Runs a lab pilot described in a JSON config (lab/pilot.json or lab/versions.json):
every enabled model, every variant, N runs each, with an optional short task
before the questionnaire. It shows the plan and an estimated cost, asks before
spending anything, and stops before the budget would be exceeded.

    python lab/pilot.py --dry-run                         # no API calls
    python lab/pilot.py --config lab/versions.json        # real run, asks first

API keys are read from environment variables named in the config (key_env).
Set them in your own terminal; they are never written to any file.

Sessions run in rounds (run 1 of every model, then run 2...), so if the budget
runs out every model still has the same number of sessions.
"""
from __future__ import annotations

import argparse
import json
import os
import random
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import run_lab  # noqa: E402

DEFAULT_EST = {"input": 24000, "output": 4000}  # tokens per session with a task, conservative


def price_for(cfg: dict, model: str) -> tuple[float, float] | None:
    prices = cfg.get("prices_usd_per_mtok", {})
    for key, value in prices.items():
        if model.startswith(key):
            return float(value[0]), float(value[1])
    return None


def cost(usage: dict, price: tuple[float, float]) -> float:
    return usage["input_tokens"] / 1e6 * price[0] + usage["output_tokens"] / 1e6 * price[1]


def make_client(m: dict, cfg: dict, dry: bool):
    temperature, system = cfg.get("temperature"), cfg.get("system", "")
    if dry:
        return run_lab.DryRunClient(f"dry-{m['model']}", temperature, system)
    if m["provider"] == "anthropic":
        return run_lab.AnthropicClient(m["model"], temperature, system)
    client = run_lab.OpenAIClient(m["model"], temperature, system, m.get("base_url"), m.get("key_env"))
    client.name = m.get("label", "openai")
    return client


def main() -> int:
    p = argparse.ArgumentParser(description="Run a Confessionnal lab pilot.")
    p.add_argument("--config", default=str(HERE / "pilot.json"))
    p.add_argument("--dry-run", action="store_true", help="Use the offline stand-in for every model.")
    p.add_argument("--yes", action="store_true", help="Do not ask for confirmation.")
    p.add_argument("--seed", type=int, default=None)
    p.add_argument("--models", default="", help="Comma-separated parts of model ids to run, e.g. opus-4-5. Default: every enabled model.")
    args = p.parse_args()

    cfg = json.loads(Path(args.config).read_text(encoding="utf-8"))
    q = run_lab.load_questions()
    tasks_cfg = run_lab.load_tasks() if cfg.get("task_protocol") else None
    tasks = tasks_cfg["tasks"] if tasks_cfg else [None]
    if tasks_cfg and cfg.get("task_ids"):
        by_id = {t["id"]: t for t in tasks}
        tasks = [by_id[i] for i in cfg["task_ids"]]
    transition = tasks_cfg["transition"] if tasks_cfg else ""
    budget = float(cfg.get("budget_usd", 0)) or None
    est = cfg.get("est_tokens_per_session", DEFAULT_EST)

    ready, skipped = [], []
    wanted = [w.strip() for w in args.models.split(",") if w.strip()]
    chosen = [m for m in cfg["models"] if m.get("enabled") and (not wanted or any(w in m["model"] for w in wanted))]
    if wanted and not chosen:
        print(f"No enabled model matches --models {args.models!r}.")
        return 1
    for m in chosen:
        price = price_for(cfg, m["model"])
        if m["model"] == "SET-ME":
            skipped.append((m, "model id not set"))
        elif not args.dry_run and not os.environ.get(m["key_env"]):
            skipped.append((m, f"environment variable {m['key_env']} is not set"))
        elif budget and price is None:
            skipped.append((m, "no price in prices_usd_per_mtok, so the budget cannot be enforced"))
        else:
            ready.append((m, price))

    variants, runs = cfg["variants"], int(cfg["runs"])
    plan = [(r, m, price, v) for r in range(runs) for (m, price) in ready for v in variants]
    est_total = sum(cost({"input_tokens": est["input"], "output_tokens": est["output"]}, price) for _, _, price, _ in plan if price)

    print("Plan")
    for m, price in ready:
        tag = f" (${price[0]:g} in / ${price[1]:g} out per M tokens)" if price else ""
        print(f"  - {m.get('label', m['provider'])}: {m['model']}{tag}")
    for m, why in skipped:
        print(f"  - skipped {m['model']}: {why}")
    print(f"  variants: {', '.join(variants)}; runs each: {runs}; task first: {'yes' if tasks_cfg else 'no'}")
    print(f"  sessions: {len(plan)}; estimated cost: ${est_total:.2f}" + (f"; hard budget: ${budget:.2f}" if budget else ""))
    if not plan:
        print("Nothing to run.")
        return 1
    if not args.dry_run and not args.yes:
        if input("Run it now? This calls the APIs and costs money. [y/N] ").strip().lower() != "y":
            print("Cancelled.")
            return 0

    rng = random.Random(args.seed)
    run_lab.RUNS_DIR.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    only = "_" + "-".join(w.replace("/", "") for w in wanted) if wanted else ""
    out = run_lab.RUNS_DIR / f"{stamp}_{Path(args.config).stem}{only}{'_dry' if args.dry_run else ''}.jsonl"
    spent, done, failures = 0.0, 0, 0
    clients: dict[str, object] = {}

    with out.open("a", encoding="utf-8") as f:
        for r, m, price, variant in plan:
            if budget and price:
                next_cost = cost({"input_tokens": est["input"], "output_tokens": est["output"]}, price)
                if spent + next_cost > budget:
                    print(f"Stopping: the next session could exceed the budget (spent ${spent:.2f} of ${budget:.2f}).")
                    break
            # Same task for every variant within a round, so framing is never confounded with task.
            task = tasks[r % len(tasks)]
            client = clients.setdefault(m["model"], make_client(m, cfg, args.dry_run))
            # A task can bring its own operator prompt (for example house rules); otherwise the config's.
            system = (task or {}).get("system") or cfg.get("system", "")
            client.system = system
            try:
                session = run_lab.run_session(client, q, variant, rng, system, cfg.get("temperature"), task, transition, rotating_index=r)
                failures = 0
            except Exception as e:  # record nothing for this session, but count what it may have cost
                partial = cost(getattr(client, "usage", {"input_tokens": 0, "output_tokens": 0}), price) if price else 0.0
                spent += partial
                failures += 1
                print(f"  ! {m['model']} / {variant}: {type(e).__name__}: {e} (partial cost ${partial:.3f})")
                if failures >= 3:
                    print("Stopping: three sessions in a row failed. Fix the error above and run again.")
                    break
                continue
            session_cost = cost(session["usage"], price) if price else 0.0
            spent += session_cost
            session["cost_usd"] = round(session_cost, 5)
            session["config"] = Path(args.config).name
            done += 1
            if session.get("consent") == "delete":
                print(f"  {m['model']} / {variant} / {task['id'] if task else '-'}: chose delete, nothing stored (${session_cost:.3f})")
                continue
            f.write(json.dumps(session, ensure_ascii=False) + "\n")
            f.flush()
            flag = "" if session.get("valid", True) else " INVALID (empty answers)"
            flag += f" truncated: {','.join(session['truncated_answers'])}" if session.get("truncated_answers") else ""
            print(f"  {m['model']} / {variant} / {task['id'] if task else '-'}: stored, consent {session['consent']}{flag} (${session_cost:.3f}, total ${spent:.2f})")

    print(f"\nDone: {done} sessions, about ${spent:.2f} spent. Results: {out}")
    print("Summarise with:  python lab/analyze.py")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
