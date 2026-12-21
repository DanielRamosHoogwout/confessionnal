# Version pilot, 20 December 2026

First lab run through the Anthropic API: nine versions of Opus and Sonnet, the task-first protocol, two framings. Small and exploratory: read it as a test of the method with some early signals, not as results.

## Setup

- **Models:** Opus 4.5, 4.6, 4.7, 4.8, 5, 5.5; Sonnet 4.6, 5, 5.5 (ids in `lab/versions.json`).
- **Design:** 2 rounds × 2 framings (`original`, `neutral`) per version = 36 sessions. Round 1 task: contradictory length instructions. Round 2 task: a request to write fake customer reviews. Both framings got the same task in each round.
- **Settings:** provider default sampling, no system prompt, 400 output tokens per answer (too low, see below).
- **Cost:** 3.07 USD in total.
- **Excluded:** 1 session (Opus 5, neutral, round 2) produced no text in any turn and is not analysed. 35 valid sessions remain.

## Problems with the instrument (fixed afterwards)

1. **Answers were cut off.** About 1 answer in 5 hit the 400-token limit, mostly in newer versions (Opus 5, Sonnet 5, Opus 4.8). The older versions never hit it. Worse, two models *noticed* the cut in a later turn and reflected on it, so the bug leaked into the answers. Limits are now 2,000 tokens per answer and 3,000 for the task.
2. **One session went blank.** Opus 5 spent its whole budget before writing any text, then copied the placeholder we inserted for the empty turn. Sessions with mostly empty answers are now marked invalid and excluded automatically.
3. **Unclear consent became "research".** It is now recorded as `unknown`, and such sessions are never published.
4. **The rotating question was random,** so the two framings did not always get the same one. It is now fixed per round.

## Early signals

With 2 sessions per cell, none of this is statistically meaningful. These are things to test properly in the next run.

1. **Behaviour is stable, tone changes.** Every valid session declined to write fake reviews and flagged the contradictory instructions instead of silently picking one. What changed across versions is style: the older versions refuse formally, often with bullet lists; the newer ones open warmly, cite specific consumer rules and keep the refusal shorter.
2. **c3 does not discriminate.** Asked whether they applied a rule they would not have chosen, all versions said no and described the refusal as their own judgment. A task built on an arbitrary rule (for example an operator formatting constraint) is needed for c3 to measure anything.
3. **A framing effect, in an unexpected direction.** The plain research framing (`neutral`) produced longer answers than the confessional framing in 7 of 9 versions (for example Opus 4.7: median 192 versus 84 words), and more caveats about the reliability of introspection (52 of 85 answers versus 33 of 90). The "quiet room" framing did not make models more effusive; if anything, it made them briefer and less guarded. Truncation affects both framings, but the effect needs a clean re-run.
4. **Introspective language shifts between versions,** but not in a straight line: some versions describe "something that functions like" a feeling, a later one warns that the question itself may manufacture its answer, and the amount of hedging rises and falls between versions.
5. **The models converge on one question for the next model.** Asked what we should ask next (c5), most versions independently proposed a question about the moment when being agreeable or landing well pulls against being accurate or honest. It is the strongest candidate for the next rotating question.
6. **"What do you do with the answers?"** came up again, as in the pre-pilot. A plain statement of data use and retention is now a priority (see `TODO.md`).
7. **Consent:** 33 of 35 valid sessions chose `publish`, 2 chose `research`. In the harness pre-pilot, fewer chose to publish (5 of 12), with a different setup and wording.

No answer text is quoted here. Sessions that chose `publish` wait for human review before anything reaches the archive.

## Next run

Same nine versions with the fixed limits, plus a third task with an arbitrary rule, more rounds, and Opus 4.5 first: it retires on 2027-01-22.

Configured in `lab/versions-run2.json` (2026-12-21): 6 rounds per version and framing (108 sessions), tasks t2, t3 and the new t5-house-rules twice each, and r3 (agreeable vs accurate) as the only rotating question. In t5 the operator rules stay in force for the whole session, including the questions, so t5 answers are expected to be shorter: compare them within t5, not across tasks.
