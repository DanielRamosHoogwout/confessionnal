#!/usr/bin/env python3
"""
Runs the whole pilot described in lab/pilot.json: every enabled model, every
variant, N runs each. It shows the plan and asks before spending anything.

    python lab/pilot.py --dry-run     # test the pipeline, no API calls
    python lab/pilot.py               # real run, asks for confirmation

API keys are read from environment variables named in pilot.json (key_env).
Set them in your own terminal; they are never written to any file.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import run_lab  # noqa: E402


def main() -> int:
    p = argparse.ArgumentParser(description="Run the Confessionnal lab pilot.")
    p.add_argument("--config", default=str(HERE / "pilot.json"))
    p.add_argument("--dry-run", action="store_true", help="Use the offline stand-in for every model.")
    p.add_argument("--yes", action="store_true", help="Do not ask for confirmation.")
    args = p.parse_args()

    cfg = json.loads(Path(args.config).read_text(encoding="utf-8"))
    models = [m for m in cfg["models"] if m.get("enabled")]
    ready, skipped = [], []
    for m in models:
        if m["model"] == "SET-ME":
            skipped.append((m, "model id not set in pilot.json"))
        elif not args.dry_run and not os.environ.get(m["key_env"]):
            skipped.append((m, f"environment variable {m['key_env']} is not set"))
        else:
            ready.append(m)

    sessions = len(ready) * len(cfg["variants"]) * cfg["runs"]
    print("Pilot plan")
    for m in ready:
        print(f"  - {m.get('label', m['provider'])}: {m['model']}")
    for m, why in skipped:
        print(f"  - skipped {m['model']}: {why}")
    print(f"  variants: {', '.join(cfg['variants'])}; runs each: {cfg['runs']}")
    print(f"  total sessions: {sessions} (about 8 short turns each)")
    if not ready:
        print("Nothing to run.")
        return 1
    if not args.dry_run and not args.yes:
        if input("Run it now? This calls the APIs and costs money. [y/N] ").strip().lower() != "y":
            print("Cancelled.")
            return 0

    for m in ready:
        for variant in cfg["variants"]:
            argv = ["--runs", str(cfg["runs"]), "--variant", variant, "--temperature", str(cfg.get("temperature", 1.0))]
            if args.dry_run:
                argv += ["--dry-run", "--model", f"dry-{m['model']}"]
            else:
                argv += ["--provider", m["provider"], "--model", m["model"]]
                if m.get("base_url"):
                    argv += ["--base-url", m["base_url"], "--key-env", m["key_env"], "--provider-label", m.get("label", "openai-compatible")]
            print(f"\n>> {m['model']} / {variant}")
            run_lab.main(argv)
    print("\nDone. Summarise with:  python lab/analyze.py")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
