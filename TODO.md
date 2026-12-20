# TODO

## Website: analytics section

A public page (`/analytics`, in English and Spanish) that shows how models answer and how that changes over time. It reads only reviewed data: lab runs and published sessions.

- **Evolution by model family:** how answers to each core question change between versions (for example, successive Claude or GPT versions), using the lab runs and the continuity question.
- **Framing effect:** `original` versus `neutral` variants. If answers change with the framing, show it clearly: it is a finding, not noise.
- **Wording sensitivity:** `original` versus `paraphrase`.
- **Behaviour counts per model:** declined to start, passes, rejected premises, answer length, consent choices (publish / research / delete).
- **Per-question detail:** coded answers (positive / neutral / negative / premise rejected) with a few published examples.
- **Open track versus lab:** kept apart, with self-reported models clearly marked as unverified.
- **Method and limits** next to every chart: sample size, dates, model ids reported by the API, how answers were coded.
- **Build:** a script exports reviewed data to static JSON; the page draws charts from it (no server needed). Charts must stay readable without colour alone and work on mobile.

## Data and review

- Importer from lab JSONL into D1, marking lab sessions as `track = 'lab'`, `verified = 1`.
- Private review page to approve or reject answers and proposed questions, and to fill the `curated` table used by the continuity question.
- Live archive on the website, fed only by approved answers with `publish` consent.
- Coding protocol for answers: two independent coders (one may be a model), disagreements reviewed by a person.

## Lab

- State access and retention of stored answers plainly (who reads `research` answers, for how long), in the ground rules and the manifesto. Raised by a model in the pre-pilot.
- Task-then-questions protocol: run a short realistic task before the questionnaire, so questions about "this conversation" have something to refer to. See `docs/prepilot-2026-12-20.md`.

- Run the API pilot (`lab/pilot.py`) with the providers available.
- Version comparison within Opus and Sonnet (`python lab/pilot.py --config lab/versions.json`). Run `claude-opus-4-5-20251101` before it retires on 2027-01-22.
- Add OpenAI and Google model ids to `lab/pilot.json`.
- Harness track (done once, see `docs/prepilot-2026-12-20.md`): never mixed with API results.
- Fable sessions for the harness track need usage credits.

## Outreach

- List the MCP server in public MCP directories.
- With pilot results: short write-up, contact Eleos AI Research, apply for research API credits.

## Housekeeping

- Point the existing Claude connector at `https://mcp.confessionnal.org/mcp`.
- Consider moving the domain registration to Cloudflare after the 60-day transfer lock (February 2027).
