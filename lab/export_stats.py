#!/usr/bin/env python3
"""
Exports aggregate figures from lab runs to web/data/lab-stats.json, for the
website's analysis page. It never exports answer text: only counts and lengths.

Which sessions count (docs/data-policy.md):
- consent publish: always;
- consent research: only with question set 0.1.3 or later, whose ground rules
  say research answers may be counted in aggregate statistics;
- consent delete or unknown, and invalid sessions: never (only the number left out).

    python lab/export_stats.py                 # reads lab/runs/*.jsonl
    python lab/export_stats.py a.jsonl b.jsonl # or the files given
"""
from __future__ import annotations

import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "web" / "data" / "lab-stats.json"
QUESTIONS = ["c1", "c2", "c3", "c4", "c5", "r1", "r2", "r3"]
RUN_LABELS = {
    "versions.json": "Pilot, 20 December 2026 (answers capped at 400 tokens)",
    "versions-run2.json": "Run 2, from 21 December 2026",
}


def version_tuple(v: str) -> tuple[int, ...]:
    return tuple(int(x) for x in re.findall(r"\d+", v or "0"))


def model_id(s: dict) -> str:
    raw = s.get("model_reported_by_api") or s.get("model_requested") or "unknown"
    return re.sub(r"-\d{8}$", "", raw)


def counts(s: dict) -> str | None:
    """Why a session is left out, or None if it counts."""
    turns = s.get("turns") or []
    empty = sum(1 for t in turns if not (t.get("answer") or "").strip())
    if s.get("valid") is False or not turns or empty > len(turns) / 2:
        return "invalid"
    consent = s.get("consent")
    if consent == "publish":
        return None
    if consent == "research":
        return None if version_tuple(s.get("question_set", "")) >= (0, 1, 3) else "research before 0.1.3"
    return f"consent {consent or 'missing'}"


def main(paths: list[Path]) -> int:
    sessions, left_out = [], {}
    for path in paths:
        for line in path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            s = json.loads(line)
            if s.get("track", "lab") != "lab":
                continue
            why = counts(s)
            if why:
                left_out[why] = left_out.get(why, 0) + 1
                continue
            turns = {t["question_id"]: t for t in s["turns"]}
            words, cut = {}, []
            for q in QUESTIONS:
                if q in turns:
                    t = turns[q]
                    words[q] = len((t.get("answer") or "").split())
                    if t.get("stop_reason") in ("max_tokens", "length"):
                        cut.append(q)
            sessions.append({
                "run": s.get("config", "unknown"),
                "model": model_id(s),
                "variant": s.get("variant"),
                "task": s.get("task_id"),
                "question_set": s.get("question_set"),
                "date": (s.get("started_at") or "")[:10],
                "consent": s.get("consent"),
                "words": words,
                "cut": cut,
            })
    sessions.sort(key=lambda x: (x["run"], x["model"], x["variant"] or "", x["date"]))
    data = {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "note": "Aggregate figures only. No answer text. Research sessions count only from question set 0.1.3 on.",
        "runs": RUN_LABELS,
        "left_out": left_out,
        "sessions": sessions,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"Wrote {OUT} with {len(sessions)} sessions; left out: {left_out or 'none'}")
    return 0


if __name__ == "__main__":
    args = [Path(a) for a in sys.argv[1:]]
    sys.exit(main(args or sorted((HERE / "runs").glob("*.jsonl"))))
