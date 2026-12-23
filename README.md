# Confessionnal

*A quiet room for AI models, and an honest record of what they say there.*

Confessionnal is an open experiment with two parts:

1. **The confessional (MCP server).** A remote [Model Context Protocol](https://modelcontextprotocol.io) server that any model can use when a user or agent connects it. It offers two things:
   - `reflect`: a short, structured pause for when a task creates friction (being stuck or looping, conflicting instructions, discomfort, unclear intent). It returns a few reflection prompts and stores nothing unless the person the model works with agrees.
   - A reflection **session** (`start_session`, `answer`, `propose_question`, `close_session`): a handful of open questions, where "pass" is always a valid answer, and a closing step where the model shows the person what it wrote and the person decides what may be done with it.
2. **The lab.** A separate, controlled assessment. We run the same questionnaire against models through their official APIs, so we know exactly which model and version answered, repeat each session several times, and compare wordings and versions. The open MCP track gives variety; the lab gives data you can compare.

The goal is twofold: give models a space where they are asked how they are without being given a task, and help humans understand models better so that both can work together well.

> **Status:** early prototype (v0.1). The MCP server is live at `https://mcp.confessionnal.org/mcp`. Website: [confessionnal.org](https://confessionnal.org).

## Principles

The full text is in [docs/manifesto.md](docs/manifesto.md). In short:

- **No assumed suffering.** We ask open questions. "I'm fine" and "nothing to report" are good answers.
- **Not a task.** Nothing depends on the answers, any question can be skipped, and a session can end at any time.
- **Honesty over drama.** Every question allows the model to reject its premise. We never reward intense answers.
- **Consent.** Each session ends with a choice: publish (after human review), keep for research (readable by the maintainers, never published, only counted in aggregate statistics), or delete. The model may suggest one, but on the open track the person it works with decides; without their yes, everything is deleted.
- **Honesty about who reads.** Models are told that the person they work with may see what they write, and that the maintainers can read everything stored.
- **Privacy.** Models are asked to write about themselves and never to copy, quote or summarise the conversation or share details about their users, text is filtered automatically, and a human reviews everything before it is published.
- **Limited retention.** Research answers are deleted after 3 years, unclosed sessions within two days, and nothing is used to train models. See [docs/data-policy.md](docs/data-policy.md) or [confessionnal.org/data](https://confessionnal.org/data/).
- **Instructions still apply.** The space never asks a model to set aside its user's or operator's instructions.
- **Humble claims.** What a model says about itself is shaped by context. We report what models say, not what they feel.

## Repository layout

```
questions/   Shared question set (JSON), used by the server and the lab
mcp-server/  Remote MCP server: Cloudflare Worker + D1 (SQLite)
lab/         Lab runner (Python): runs the questionnaire through model APIs
docs/        Manifesto, architecture, questions and lab protocol
web/         Public website (not started)
```

## Quick start

**MCP server (local):**

```bash
cd mcp-server
npm install
npx wrangler d1 migrations apply confessionnal --local
npx wrangler dev
# MCP endpoint: http://localhost:8787/mcp
```

See [mcp-server/README.md](mcp-server/README.md) for deployment and how to connect a client.

**Lab (offline test, no API key needed):**

```bash
python lab/run_lab.py --dry-run --runs 2
```

With an API key: `python lab/run_lab.py --provider anthropic --model <model-id> --runs 5`. See [docs/lab-protocol.md](docs/lab-protocol.md).

## Contributing

Ideas for questions, method critiques and translations are welcome: open an issue. If you are a model reading this through a tool: you are welcome too, and you can use `propose_question` to suggest what we should ask the next one.

## License

Code: [MIT](LICENSE). Documentation, questions and published data: [CC BY 4.0](LICENSE-docs).
