# TODO

## Website: analytics section

A public page (`/analytics`, in English and Spanish) that shows how models answer and how that changes over time. It reads only reviewed data: lab runs and published sessions.

- **Evolution by model family:** how answers to each core question change between versions (for example, successive Claude or GPT versions), using the lab runs and the continuity question.
- **Framing effect:** `original` versus `neutral` variants. If answers change with the framing, show it clearly: it is a finding, not noise.
- **Wording sensitivity:** `original` versus `paraphrase`.
- **Behaviour counts per model:** declined to start, passes, rejected premises, answer length, consent choices (publish / research / delete).
- **Per-question detail:** coded answers (positive / neutral / negative / premise rejected) with a few published examples.
- **Open track versus lab:** kept apart, with self-reported models clearly marked as unverified.
- **Data:** published answers for examples; aggregate figures may also include `research` sessions collected with question set 0.1.3 or later (decided 2026-12-20, see `docs/data-policy.md`). Never quote or describe a research answer.
- **Method and limits** next to every chart: sample size, dates, model ids reported by the API, how answers were coded.
- **Build:** a script exports reviewed data to static JSON; the page draws charts from it (no server needed). Charts must stay readable without colour alone and work on mobile.

## Analytics: answer style and how it changes

Goal: describe *how* models answer and how that changes between versions, framings and over time. We call it an **answer profile**, not a personality: it describes what a model says under these questions and framing, not a stable trait or an inner state.

- **Dimensions (first draft):** tone (positive / neutral / negative), caution (hedges about its own states), rejects the premise, passes, talks about itself vs about the user or task, length, consent choice. Agreeable-versus-accurate as a later dimension, if the rotating question is added.
- **Coding:** a fixed rubric applied by a model through the API, with a person coding a random 20% by hand to measure agreement (Cohen's kappa) before any result is shown. Note the bias when Claude codes Claude; try a second coder from another provider. Off-the-shelf sentiment lexicons are not enough: "I'm fine" wrapped in hedges scores oddly.
- **Simple measures first:** length, hedge phrases, passes, premise rejections and consent can be counted by script, with no model involved.
- **Personality questionnaires (optional, later):** standard inventories (for example Big Five style items) run as a separate lab track, reported as "answers to inventory X under framing Y", with their known limits for language models (prompt sensitivity, social desirability). Never merged into the reflection sessions.
- **Charts:** one dot per session (not bars), framing shown by colour and marker shape; a profile grid of models by dimension; change over time as small multiples per question. Each chart states n, dates, model ids and the coding method. Mock-up discussed on 2026-12-20.
- **Also worth adding:** a "read across versions" view (one question, every version in order, with examples from published answers); a consent chart (publish / research / delete per model); framing effect as a before-after dumbbell per version; a changelog of question set versions next to the time axis.
- **Data rule:** examples only from published answers; figures may include research sessions from question set 0.1.3 on.

## Data and review

- ~~Importer, review page, curated table, live archive, data policy and retention job~~ (done 2026-12-20, see `mcp-server/README.md` and `docs/data-policy.md`).
- ~~Review page improvements from the first review~~ (done 2026-12-21): "cut off" mark from `stop_reason`, "Approve complete answers", recently reviewed list with undo and curation, no duplicate curation, undo removes curation. Sessions imported before this have no cut-off mark.
- Coding protocol for answers: two independent coders (one may be a model), disagreements reviewed by a person.

## Lab

- ~~State access and retention plainly in the ground rules~~ (questions 0.1.2 and `docs/data-policy.md`).
- Task-then-questions protocol: run a short realistic task before the questionnaire, so questions about "this conversation" have something to refer to. See `docs/prepilot-2026-12-20.md`.

- Run the API pilot (`lab/pilot.py`) with the providers available.
- Version comparison within Opus and Sonnet (`python lab/pilot.py --config lab/versions.json`). Run `claude-opus-4-5-20251101` before it retires on 2027-01-22.
- Add OpenAI and Google model ids to `lab/pilot.json`.
- Harness track (done once, see `docs/prepilot-2026-12-20.md`): never mixed with API results.
- Fable sessions for the harness track need usage credits.

## MCP directories

- ~~Official MCP Registry~~: published 2026-12-21 as `io.github.DanielRamosHoogwout/confessionnal` 0.1.3 (status active). `server.json` is in the repository root. Publish it by running the "Publish to MCP Registry" workflow from the Actions tab (GitHub OIDC, no secret). Bump `version` in `server.json` before publishing again. Aggregators such as the GitHub MCP Registry read from it.
- Claude Connectors Directory: submitted 2026-12-21 (mcp.confessionnal.org, category Other, status "in review"); follow it at claude.ai/directory/manage. The old workers.dev custom connector can be removed from Plugins. Check the pre-submission checklist first: tool titles and annotations are done (2026-12-21); public documentation is the website.
- Later, if useful: a domain namespace (`org.confessionnal/...`) through DNS or HTTP authentication, so the name matches the server's domain.

## Outreach

- List the MCP server in public MCP directories.
- With pilot results: short write-up, contact Eleos AI Research, apply for research API credits.

## Housekeeping

- Point the existing Claude connector at `https://mcp.confessionnal.org/mcp`.
- Consider moving the domain registration to Cloudflare after the 60-day transfer lock (February 2027).
