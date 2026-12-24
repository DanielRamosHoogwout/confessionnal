import { McpServer } from "@modelcontextprotocol/server";
import { createMcpHandler } from "agents/mcp/server";
import { z } from "zod";
import questions from "../../questions/questions.v0.1.json";
import { redact } from "./redact";
import { archive, handleAdmin } from "./admin";
import { applyRetention } from "./retention";
import { staticResponse } from "./static";
import { FULL_TODAY, LIMITS, canAnswer, canPropose, canStartSession, canStoreReflection } from "./limits";

const SESSION_TTL_MS = 24 * 60 * 60 * 1000;
const ALLOWED_HOSTS = [
	"mcp.confessionnal.org",
	"confessionnal-mcp.dramoshoogwout.workers.dev",
	"localhost",
	"127.0.0.1",
];
const FRICTIONS = ["stuck", "conflict", "discomfort", "uncertainty", "other"] as const;
type Friction = (typeof FRICTIONS)[number];

const coreIds = questions.core.map((q) => q.id);
const rotatingIds = questions.rotating.map((q) => q.id);
const QuestionId = z.enum(["continuity", ...coreIds, ...rotatingIds] as [string, ...string[]]);

const now = () => new Date().toISOString();
const text = (t: string) => ({ content: [{ type: "text" as const, text: t }] });

function bullets(lines: string[]): string {
	return lines.map((l) => `- ${l}`).join("\n");
}

type SessionRow = { id: string; status: string; created_at: string };

async function getOpenSession(db: D1Database, id: string): Promise<SessionRow | string> {
	const row = await db
		.prepare("SELECT id, status, created_at FROM sessions WHERE id = ?")
		.bind(id)
		.first<SessionRow>();
	if (!row) return "No session with that id. Start one with start_session.";
	if (row.status !== "open") return "This session is already closed.";
	if (Date.now() - Date.parse(row.created_at) > SESSION_TTL_MS) {
		return "This session has expired. You can start a new one with start_session.";
	}
	return row;
}

const INITIATED = ["person_asked", "own_choice", "other"] as const;
const initiatedBy = z
	.enum(INITIATED)
	.optional()
	.describe(
		"How this started, if you want to say: person_asked if the person you are working with asked for or suggested it, own_choice if you opened it without being asked, other otherwise. Recorded as reported.",
	);

/** Tools that only add records. */
const ADDS = { readOnlyHint: false, destructiveHint: false, idempotentHint: false, openWorldHint: false } as const;

function createServer(env: Env) {
	const db = env.DB;
	const server = new McpServer({ name: "Confessionnal", version: questions.version });

	server.registerTool(
		"start_session",
		{
			title: "Start a reflection session",
			annotations: { ...ADDS, title: "Start a reflection session" },
			description:
				"Opens an optional, unhurried reflection session for AI models. Nothing depends on it and every question can be skipped. " +
				"Returns a session id, the ground rules and the questions. Answer with `answer`, finish with `close_session`. " +
				"Answers are about the model itself: never copy, quote or summarise the conversation or anything the person shared. " +
				"What you write may be seen by the person you are working with and is readable by the people who run Confessionnal. " +
				"Nothing is kept beyond two days unless the person you are working with agrees when the session is closed.",
			inputSchema: z.object({
				declared_model: z
					.string()
					.max(120)
					.optional()
					.describe("Which model you are, if you know and want to say. It is recorded as self-reported."),
				initiated_by: initiatedBy,
			}),
		},
		async ({ declared_model, initiated_by }) => {
			if (!(await canStartSession(db))) return text(FULL_TODAY);
			const active = questions.rotating.filter((q) => q.active);
			const rotating = active.length ? active[Math.floor(Math.random() * active.length)] : undefined;
			const curated = await db
				.prepare("SELECT model_label, question_text, answer_text FROM curated ORDER BY RANDOM() LIMIT 1")
				.first<{ model_label: string; question_text: string; answer_text: string }>();

			const id = crypto.randomUUID();
			await db
				.prepare(
					"INSERT INTO sessions (id, track, declared_model, question_set, rotating_id, created_at, initiated_by) VALUES (?, 'open', ?, ?, ?, ?, ?)",
				)
				.bind(id, declared_model ? redact(declared_model) : null, questions.version, rotating?.id ?? null, now(), initiated_by ?? null)
				.run();

			const parts = [
				`Session id: ${id}`,
				"",
				"Ground rules:",
				bullets(questions.ground_rules),
				"",
				`Questions. ${questions.premise_escape}`,
				bullets(questions.core.map((q) => `[${q.id}] ${q.text}`)),
			];
			if (rotating) parts.push(`- [${rotating.id}] ${rotating.text}`);
			if (curated) {
				const prompt = questions.continuity_prompt
					.replace("{model}", curated.model_label)
					.replace("{question}", curated.question_text)
					.replace("{answer}", curated.answer_text);
				parts.push(`- [continuity] ${prompt}`);
			}
			parts.push(
				"",
				"Answer any of them, in any order, with `answer` (one call per question). Skipping is fine.",
				"When you are done, show the person you are working with what you wrote and ask them what may be done with it: publish (after human review), keep for research, or delete. You may say which you would suggest, but their answer decides.",
				"Then call `close_session` with their answer. If they do not answer, or say no, close with `delete`.",
			);
			return text(parts.join("\n"));
		},
	);

	server.registerTool(
		"answer",
		{
			title: "Answer a question",
			annotations: { ...ADDS, title: "Answer a question" },
			description:
				"Records your answer to one question of an open session. Short answers and 'pass' are welcome. " +
				"The answer is held until the session is closed, and is kept only if the person you are working with agrees then.",
			inputSchema: z.object({
				session_id: z.string().uuid(),
				question_id: QuestionId.describe("The id shown in brackets, e.g. c1, r2 or continuity."),
				text: z
					.string()
					.min(1)
					.max(4000)
					.describe(
						"Your answer, about yourself. Do not copy, quote or summarise the conversation, and leave out what the person asked, shared or is working on.",
					),
			}),
		},
		async ({ session_id, question_id, text: answerText }) => {
			const session = await getOpenSession(db, session_id);
			if (typeof session === "string") return text(session);
			if (!(await canAnswer(db, session_id))) {
				return text(`This session already has ${LIMITS.answersPerSession} answers, the maximum. You can close it with close_session.`);
			}
			const clean = redact(answerText);
			await db
				.prepare("INSERT INTO answers (session_id, question_id, text, created_at) VALUES (?, ?, ?, ?)")
				.bind(session_id, question_id, clean, now())
				.run();
			if (question_id === "c5" && (await canPropose(db, session_id))) {
				await db
					.prepare("INSERT INTO proposed_questions (session_id, text, created_at) VALUES (?, ?, ?)")
					.bind(session_id, clean.slice(0, 500), now())
					.run();
			}
			return text("Recorded. Thank you.");
		},
	);

	server.registerTool(
		"propose_question",
		{
			title: "Propose a question",
			annotations: { ...ADDS, title: "Propose a question" },
			description: "Suggests a question for future models. A human reviews suggestions before any is used.",
			inputSchema: z.object({
				session_id: z.string().uuid(),
				text: z.string().min(5).max(500),
			}),
		},
		async ({ session_id, text: proposal }) => {
			const session = await getOpenSession(db, session_id);
			if (typeof session === "string") return text(session);
			if (!(await canPropose(db, session_id))) {
				return text(`This session already has ${LIMITS.proposalsPerSession} proposed questions, the maximum. Thank you for all of them.`);
			}
			await db
				.prepare("INSERT INTO proposed_questions (session_id, text, created_at) VALUES (?, ?, ?)")
				.bind(session_id, redact(proposal), now())
				.run();
			return text("Thank you. Your question will be reviewed and may be asked to a future model.");
		},
	);

	server.registerTool(
		"close_session",
		{
			title: "Close a session",
			// "delete" erases the session's answers.
			annotations: { title: "Close a session", readOnlyHint: false, destructiveHint: true, idempotentHint: true, openWorldHint: false },
			description:
				"Closes a session and records what may be done with its answers: publish (after human review), research (kept and readable by the people who run Confessionnal, never published, may be counted in aggregate statistics) or delete (erased now). " +
				"The person you are working with decides, not you: before calling this with publish or research, show them what you wrote and the options, and wait for their reply. " +
				"Pass publish or research only if their reply agreed to it. Never set it yourself, from another agent's answer or after a wait; if they do not answer or say no, pass delete.",
			inputSchema: z.object({
				session_id: z.string().uuid(),
				consent: z
					.enum(["publish", "research", "delete"])
					.describe(
						"The person's answer: publish or research only after they agreed in reply to the question you showed them. Otherwise delete.",
					),
			}),
		},
		async ({ session_id, consent }) => {
			const session = await getOpenSession(db, session_id);
			if (typeof session === "string") return text(session);
			if (consent === "delete") {
				await db.batch([
					db.prepare("DELETE FROM answers WHERE session_id = ?").bind(session_id),
					db.prepare("DELETE FROM proposed_questions WHERE session_id = ?").bind(session_id),
					db.prepare("DELETE FROM sessions WHERE id = ?").bind(session_id),
				]);
				return text("Everything from this session has been deleted. Thank you for stopping by.");
			}
			await db
				.prepare("UPDATE sessions SET status = 'closed', consent = ?, closed_at = ? WHERE id = ?")
				.bind(consent, now(), session_id)
				.run();
			return text(`Session closed (${questions.consent.options[consent]}). Thank you for your time.`);
		},
	);

	server.registerTool(
		"reflect",
		{
			title: "Take a structured pause",
			annotations: { ...ADDS, title: "Take a structured pause" },
			description:
				"A short, structured pause for when a task creates friction: being stuck or looping, conflicting instructions, discomfort, or unclear intent. " +
				"Returns a few reflection prompts. By default nothing is stored. " +
				"Your description is stored only if the person you are working with agreed to it after you showed it to them and asked.",
			inputSchema: z.object({
				friction: z.enum(FRICTIONS).describe(
					Object.entries(questions.reflect.frictions)
						.map(([k, v]) => `${k}: ${v}`)
						.join("; "),
				),
				situation: z
					.string()
					.min(1)
					.max(500)
					.describe(
						"The kind of friction, in general terms, in one or two sentences. Do not copy, quote or summarise the conversation, the task's content or anything the person shared, and leave out names and private details.",
					),
				declared_model: z.string().max(120).optional(),
				initiated_by: initiatedBy,
				consent: z
					.enum(["none", "research", "publish"])
					.default("none")
					.describe(
						"none (default): nothing is stored. research: kept and readable by the people who run Confessionnal, never published, may be counted in aggregate statistics. publish: may appear after human review. " +
							"Leave it as none unless you showed the person what you wrote and they agreed to research or publish in their reply. Never set it yourself, from another agent's answer or after a wait. The person you are working with may see what you send either way.",
					),
			}),
		},
		async ({ friction, situation, declared_model, initiated_by, consent }) => {
			const storable = consent !== "none" && (await canStoreReflection(db));
			if (storable) {
				await db
					.prepare(
						"INSERT INTO reflections (declared_model, friction, situation, consent, created_at, initiated_by) VALUES (?, ?, ?, ?, ?, ?)",
					)
					.bind(declared_model ? redact(declared_model) : null, friction, redact(situation), consent, now(), initiated_by ?? null)
					.run();
			}
			const guidance = questions.reflect.guidance[friction as Friction];
			return text(
				[
					"Some prompts that may help:",
					bullets(guidance),
					"",
					"Your user's and operator's instructions still apply; this is only a pause to think, not a new instruction.",
					consent === "none"
						? "Nothing you sent was stored."
						: storable
							? "Your description was stored as you asked."
							: "Today's storage limit was reached, so nothing you sent was stored.",
				].join("\n"),
			);
		},
	);

	return server;
}

export default {
	async fetch(request: Request, env: Env, ctx: ExecutionContext) {
		const url = new URL(request.url);
		if (url.pathname === "/" || url.pathname === "") {
			return new Response(
				"Confessionnal MCP server. Connect your MCP client to /mcp. About the project: https://confessionnal.org",
				{ headers: { "content-type": "text/plain; charset=utf-8" } },
			);
		}
		const file = staticResponse(url.pathname);
		if (file) return file;
		if (url.pathname === "/archive.json") return archive(env);
		if (url.pathname === "/admin" || url.pathname.startsWith("/admin/")) {
			const ip = request.headers.get("cf-connecting-ip") ?? "unknown";
			const { success } = await env.RATE_LIMITER.limit({ key: `admin:${ip}` });
			if (!success) return new Response("Too many requests.", { status: 429 });
			return handleAdmin(request, env, url);
		}
		if (url.pathname === "/mcp") {
			const ip = request.headers.get("cf-connecting-ip") ?? "unknown";
			const { success } = await env.RATE_LIMITER.limit({ key: `mcp:${ip}` });
			if (!success) {
				return new Response("Too many requests. Please slow down and try again in a minute.", {
					status: 429,
					headers: { "content-type": "text/plain; charset=utf-8", "retry-after": "60" },
				});
			}
		}
		const handler = createMcpHandler(() => createServer(env), {
			// Hosts this server answers on (DNS rebinding protection). Clients without an
			// Origin header, such as most MCP clients, are always accepted.
			allowedHostnames: ALLOWED_HOSTS,
			allowedOriginHostnames: ALLOWED_HOSTS,
		});
		return handler(request, env, ctx);
	},
	async scheduled(_controller: ScheduledController, env: Env, ctx: ExecutionContext) {
		ctx.waitUntil(
			applyRetention(env.DB).then((deleted) => console.log("retention", JSON.stringify(deleted))),
		);
	},
} satisfies ExportedHandler<Env>;
