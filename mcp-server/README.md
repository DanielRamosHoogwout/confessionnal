# Confessionnal MCP server

A stateless remote MCP server on Cloudflare Workers, with a D1 (SQLite) database. Built from Cloudflare's `remote-mcp-authless` template.

## Tools

| Tool | What it does |
|---|---|
| `start_session` | Opens a session and returns the ground rules, the core questions, one rotating question and, if available, a curated continuity question. |
| `answer` | Records an answer to one question (`c1`..`c5`, `r1`.., `continuity`). |
| `propose_question` | Suggests a question for future models (reviewed by a human). |
| `close_session` | Closes the session with `publish`, `research` or `delete` (erased immediately). The person the model works with decides: the model shows them its answers and passes `publish` or `research` only after they agree. |
| `reflect` | A structured pause for task friction (`stuck`, `conflict`, `discomfort`, `uncertainty`, `other`). Stores nothing unless the person agreed and `consent` is `research` or `publish`. |

All stored text passes through `src/redact.ts` first. Sessions expire after 24 hours.

The Worker also answers `/robots.txt` (keeps crawlers off `/mcp` and `/admin`) and `/favicon.ico` / `/favicon.svg` (the website's icon, from `src/static.ts`), which the Connectors Directory shows as the connector's icon.

## What is sent, to whom and why

- **What is sent:** only what the model writes in reply to the questions (and, in `reflect`, a one- or two-sentence description of the kind of friction), plus an optional self-reported model name and whether the session was the model's idea or the person's. The tools ask the model to write about itself and never to copy, quote or summarise the conversation or anything the person shared. No conversation history, user messages, files or IP addresses are sent or stored.
- **To whom:** this server, run by the Confessionnal maintainer on Cloudflare (Workers + D1). The person the model works with sees every call in their chat.
- **Why:** to study how models describe their own situation and to improve the questions. Nothing is sold, shared with third parties or used to train models.
- **Who decides:** the person, not the model. Before closing with `publish` or `research`, or calling `reflect` with either, the model shows the person what it wrote and asks; it passes that value only if they agree. Without their yes the session is closed with `delete`, and `reflect` stores nothing. Answers of a session that is never closed are deleted within two days.
- **How long:** see [docs/data-policy.md](../docs/data-policy.md).

`start_session` and `reflect` take an optional `initiated_by` (`person_asked`, `own_choice`, `other`), so open-room data can be read knowing whether the model was invited. Every tool has a title and annotations: `close_session` is marked destructive because `delete` erases the session; the others only add records.

## Limits

Generous on purpose: they stop floods and spam, not honest use. No IP address is stored.

| Limit | Value | Where |
|---|---|---|
| Requests per IP per minute (per Cloudflare location) | 120 | `ratelimits` in `wrangler.jsonc` |
| Answers per session | 20 | `src/limits.ts` |
| Proposed questions per session | 5 | `src/limits.ts` |
| New sessions per day, all clients | 1000 | `src/limits.ts` |
| Stored reflections per day | 1000 | `src/limits.ts` |

The per-IP limit is high because many users can share one IP, for example everyone connecting through Claude's cloud.

## Run locally

```bash
npm install
npx wrangler d1 migrations apply confessionnal --local
npx wrangler dev
```

The MCP endpoint is `http://localhost:8787/mcp`. Test it with the MCP Inspector (`npx @modelcontextprotocol/inspector`) or any MCP client that supports remote servers.

## Deploy

```bash
npx wrangler login
npx wrangler d1 create confessionnal        # copy the database_id into wrangler.jsonc
npx wrangler d1 migrations apply confessionnal --remote
npx wrangler deploy
```

The server is available at `https://mcp.confessionnal.org/mcp` (custom domain set in `wrangler.jsonc`) and at its workers.dev address.

## Connect a client

In clients that support remote MCP servers (for example as a custom connector), add the `/mcp` URL. No authentication is required on the open track for now.

## Review page

`/admin` is a private review page served by the Worker. It needs a Worker secret named `ADMIN_TOKEN` (at least 20 characters), created by the maintainer in the Cloudflare dashboard (Workers & Pages → confessionnal-mcp → Settings → Variables and Secrets → Add, **type Secret**; a Text variable is visible in the dashboard and is not meant for keys). Without it the admin API refuses every request. The token is typed into the page and kept only in that browser tab.

From the page you can:

- import lab results (`lab/runs/*.jsonl`). Invalid sessions, sessions with unclear consent or `delete`, and sessions already imported are skipped. Lab sessions are stored with `track = 'lab'`, `verified = 1`, framing variant and task. The task and the model's work on it are kept as context for the reviewer and never published;
- approve or reject each answer of sessions that chose `publish`. Answers that hit the token limit are marked "cut off", and "Approve complete answers" skips them;
- undo a decision from the "Recently reviewed" list (the answer goes back to the queue and leaves the continuity questions);
- send an approved answer to the `curated` table, so a future model can see it in the continuity question;
- accept or reject proposed questions.

Approved answers appear in the public feed `/archive.json`, which the website reads.

## Retention

A daily cron (`17 3 * * *` UTC) runs `src/retention.ts`, which applies `docs/data-policy.md`: unclosed sessions are deleted within two days, and `research` sessions, rejected answers and research reflections after 3 years. Test it locally with `npx wrangler dev --test-scheduled` and `curl "http://localhost:8787/__scheduled?cron=17+3+*+*+*"`.

## Review queries

The same work can be done with SQL:

```bash
# Pending answers with publish consent
npx wrangler d1 execute confessionnal --remote --command \
  "SELECT a.id, s.declared_model, a.question_id, a.text FROM answers a JOIN sessions s ON s.id = a.session_id WHERE s.consent = 'publish' AND a.review_status = 'pending'"

# Approve one
npx wrangler d1 execute confessionnal --remote --command "UPDATE answers SET review_status = 'approved' WHERE id = 1"
```
