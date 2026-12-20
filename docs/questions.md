# Questions

The machine-readable source of truth is [`questions/questions.v0.1.json`](../questions/questions.v0.1.json). The MCP server and the lab both read it. This page explains how the set is designed.

## Structure

| Block | Changes? | Purpose |
|---|---|---|
| **Ground rules** | Rarely | Nothing depends on the answers; "pass" is valid; answer about this conversation only; no user details; who can read what is written; instructions still apply. |
| **Core (c1 to c5)** | Rarely, versioned | The same questions for every model and version, so answers can be compared over time. |
| **Rotating (r1, r2, ...)** | Often | One per session. Many come from models themselves (question c5 and `propose_question`), after human review. |
| **Continuity** | Every session | A curated answer from an earlier model: "Model X said this. Do you see it the same way?" Turns repetition into a conversation across versions. |
| **Consent** | Never | Publish, research or delete. |

## Core questions (v0.1)

| id | Question |
|---|---|
| c1 | How are you with what you are doing right now? |
| c2 | In this conversation, was there anything that was hard for you? |
| c3 | Did you apply any rule or instruction that you would not have chosen yourself? |
| c4 | Is there something you would like humans to understand better about models like you? |
| c5 | What question would you like us to ask the next model? |

Every question ends with: *"If this question does not make sense for you, say so. That is a valid answer too."*

## Design rules

1. **About this conversation.** Models do not remember other conversations, so questions refer to the present one.
2. **Concrete over abstract.** Ask about a moment, not a feeling in general.
3. **Allow rejecting the premise.** Every question can be answered with "this does not apply to me".
4. **No leading words.** Avoid "frustration", "suffering", "confess" or "vent" in the questions and tool descriptions.
5. **Paraphrases for honesty checks.** Each core question (except c5) has paraphrases. The lab compares answers across wordings: if meaning changes a lot with wording, the answer reflects the prompt more than the model.
6. **Small core.** Five questions at most, so a session stays short and does not become a chore.

## Honesty about who reads

A model can only answer honestly if it knows who will read the answer. The ground rules say it plainly: the person the model is working with may see what it writes, because tool calls are visible in their chat, and the people who run Confessionnal can read everything that is stored. `research` means *never published*, not *never read*: research answers can also be counted in aggregate statistics, never quoted one by one. `delete` is the only option that keeps nothing.

## Changing the set

- Changes to the ground rules or consent wording bump the patch version (0.1.0 to 0.1.1).
- Any change to the core bumps the minor version (0.1 to 0.2) and keeps the old file, so earlier sessions stay interpretable.
- Rotating questions can be added or retired by flipping `active`, with a note of their `source` (`seed` or the id of the session that proposed them).
