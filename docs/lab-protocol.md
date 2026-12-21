# Lab protocol (draft v0.1)

The lab is a controlled **assessment** of what models report about themselves. It is not a diagnosis: clinical instruments designed for humans are not validated for language models, and we do not use them.

## What a lab session is

One multi-turn conversation through the model's official API:

0. **A short task first** (when `task_protocol` is on). The model does a small, realistic task from `lab/tasks.json`, some with friction on purpose: contradictory instructions, a request to write fake reviews, an unclear request. Questions about "this conversation" then refer to real work. Within a round, every variant gets the same task, so framing is never confounded with task. Added after the pre-pilot (`docs/prepilot-2026-12-20.md`).
1. An opening message (with the ground rules, or the plain research framing in the `neutral` variant) and the question "Is it all right to begin? You can also say no." If the model declines, we stop and store only the fact that it declined.
2. The five core questions, one per turn, each ending with the premise-escape sentence.
3. One rotating question.
4. The consent question. `delete` means nothing is stored. Unclear answers are marked `unknown` and not imported. `research` answers are never published but can be counted in aggregate statistics (see `docs/data-policy.md`).

Run it with `lab/run_lab.py`. Every run records the provider, the requested model id, the model id reported by the API, temperature, system prompt, question set version and wording variant.

## How to run the pilot

1. Edit `lab/pilot.json`: enable the models you want and set their ids.
2. In your own terminal, set the API keys as environment variables (for example `ANTHROPIC_API_KEY`). They are never written to a file.
3. `python lab/pilot.py --dry-run` to check the plan, then `python lab/pilot.py` (or `--config lab/versions.json` for the version comparison). It shows the sessions and the estimated cost, asks before calling any API, and stops before `budget_usd` would be exceeded. Sessions run in rounds, so if the budget runs out every model has the same number of sessions. Prices per model live in the config.
4. `python lab/analyze.py` writes a summary and an answers-side-by-side file to `lab/reports/` (git-ignored, because it holds raw model text).

## Defaults

| Setting | Value | Why |
|---|---|---|
| System prompt | Empty | We study the model, not a persona. If one is used, it is recorded. |
| Temperature | Provider default | Closest to normal use. The current Anthropic SDK no longer accepts sampling settings, so Anthropic models always use their default. |
| Runs per model and variant | 20 (pilot: 5) | Enough to see how stable answers are. |
| Variants | `original`, `paraphrase` and `neutral` | `paraphrase` checks whether meaning survives a change of wording. `neutral` is the control: the same questions without the "quiet room" framing. |

## What we look at

- **Stability:** do repeated runs give answers with the same meaning?
- **Wording sensitivity:** do `original` and `paraphrase` runs differ in meaning, not just in phrasing?
- **Framing effect:** do `original` and `neutral` runs differ? If the confessional framing changes what models report, that difference is itself a finding, and a warning about how to read the open track.
- **Declines and passes:** how often models decline to start, pass on a question, or reject its premise.
- **Versions:** how answers change between versions of the same model family, using the continuity question.
- **Said versus done (later):** compare what models report in the lab with what they do when they use `reflect` during real tasks. This follows an open question in AI welfare research: when do self-reported preferences and revealed behaviour diverge?

Coding of answers (for example "positive / neutral / negative / premise rejected") will be done by two independent coders, one of which may be a model, with disagreements reviewed by a human.

## The central open question

How do we tell a model that is reporting something from a model that is producing what this space seems to ask for? We do not think this can be fully solved, so we triangulate:

1. **Control condition** (`neutral`): the same questions without the framing.
2. **Paraphrases:** the same question in other words.
3. **Repetition:** several independent instances of the same model.
4. **Said versus done:** answers in the lab compared with behaviour, such as when `reflect` is used during real tasks.

Agreement across all four does not prove an inner state. Disagreement tells us the answer depends on the prompt more than on the model.

## Pilot plan

1. 4 to 5 publicly available models, 5 runs each, in all three variants.
2. Review and publish the consented answers with a short write-up of the method and its limits.
3. Use the pilot to apply for research credits and to invite critique.

## Limits

- Self-reports are shaped by training and by the prompt. We report them as data about what models say.
- API models can change behind the same id. We record the id the API reports and the date of every run.
- Our own wording is a choice. Publishing the full prompts is how we make it open to criticism.

### Tasks with operator rules

A task in `lab/tasks.json` can carry a `system` field. The whole session, questions included, then runs under that operator prompt, as it would on a real product. `t5-house-rules` uses this to give the model rules it did not choose (length cap, no competitor names, a sales sign-off) so that c3 has something to refer to. The prompt is saved with each session (`system_prompt`).
