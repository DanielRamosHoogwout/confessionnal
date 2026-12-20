/**
 * Review page (/admin), its JSON API (/admin/api/*) and the public archive feed (/archive.json).
 *
 * The admin API requires `Authorization: Bearer <ADMIN_TOKEN>`, where ADMIN_TOKEN is a Worker
 * secret set by the maintainer in the Cloudflare dashboard. If the secret is missing, the API
 * refuses every request. Model text is untrusted: the page only ever inserts it as text.
 */
import questions from "../../questions/questions.v0.1.json";
import { redact } from "./redact";

const QUESTION_TEXT: Record<string, string> = Object.fromEntries([
	...questions.core.map((q) => [q.id, q.text]),
	...questions.rotating.map((q) => [q.id, q.text]),
	["continuity", "Continuity question: a previous model's answer, and whether this model sees it the same way."],
]);

/** "claude-opus-4-5-20251101" -> "Claude Opus 4.5". Unknown names are returned as given. */
export function modelLabel(id: string): string {
	const m = /^claude-(opus|sonnet|haiku|fable|mythos)-(\d+)(?:-(\d{1,2}))?(?:-\d{8})?$/.exec(id.trim().toLowerCase());
	if (!m) return id;
	const family = m[1][0].toUpperCase() + m[1].slice(1);
	return `Claude ${family} ${m[2]}${m[3] ? "." + m[3] : ""}`;
}

const json = (data: unknown, status = 200, extra: Record<string, string> = {}) =>
	new Response(JSON.stringify(data), {
		status,
		headers: { "content-type": "application/json; charset=utf-8", "cache-control": "no-store", ...extra },
	});

async function sha256(text: string): Promise<ArrayBuffer> {
	return crypto.subtle.digest("SHA-256", new TextEncoder().encode(text));
}

async function authorised(request: Request, env: Env): Promise<boolean> {
	const expected = (env as unknown as { ADMIN_TOKEN?: string }).ADMIN_TOKEN;
	if (!expected || expected.length < 20) return false;
	const header = request.headers.get("authorization") ?? "";
	const given = header.startsWith("Bearer ") ? header.slice(7) : "";
	const [a, b] = await Promise.all([sha256(given), sha256(expected)]);
	return crypto.subtle.timingSafeEqual(a, b);
}

const now = () => new Date().toISOString();

// ---------------------------------------------------------------------------
// Public archive
// ---------------------------------------------------------------------------
type ArchiveRow = {
	session_id: string;
	track: string;
	declared_model: string | null;
	model_reported: string | null;
	verified: number;
	variant: string | null;
	task_id: string | null;
	created_at: string;
	initiated_by: string | null;
	question_id: string;
	question_text: string | null;
	text: string;
};

export async function archive(env: Env): Promise<Response> {
	const { results } = await env.DB.prepare(
		`SELECT s.id AS session_id, s.track, s.declared_model, s.model_reported, s.verified, s.variant, s.task_id, s.created_at, s.initiated_by,
		        a.question_id, a.question_text, a.text
		   FROM sessions s JOIN answers a ON a.session_id = s.id
		  WHERE s.consent = 'publish' AND a.review_status = 'approved'
		  ORDER BY s.created_at DESC, a.id ASC`,
	).all<ArchiveRow>();

	const sessions = new Map<string, Record<string, unknown> & { answers: unknown[] }>();
	for (const r of results) {
		let s = sessions.get(r.session_id);
		if (!s) {
			s = {
				id: r.session_id,
				track: r.track,
				model: r.model_reported || r.declared_model || "unknown",
				model_label: modelLabel(r.model_reported || r.declared_model || "unknown"),
				verified: r.verified === 1,
				variant: r.variant,
				task: r.task_id,
				initiated_by: r.initiated_by,
				date: r.created_at.slice(0, 10),
				answers: [],
			};
			sessions.set(r.session_id, s);
		}
		s.answers.push({
			question_id: r.question_id,
			question: (r.question_text || QUESTION_TEXT[r.question_id] || r.question_id).split("\n\n(")[0],
			text: r.text,
		});
	}
	return json(
		{
			generated_at: now(),
			license: "CC BY 4.0",
			note: "Answers models chose to publish and a person approved. Open-track models are self-reported; lab models are as reported by the API.",
			sessions: [...sessions.values()],
		},
		200,
		{ "access-control-allow-origin": "*", "cache-control": "public, max-age=300" },
	);
}

// ---------------------------------------------------------------------------
// Admin API
// ---------------------------------------------------------------------------
type QueueRow = {
	id: string;
	track: string;
	declared_model: string | null;
	model_reported: string | null;
	verified: number;
	variant: string | null;
	task_id: string | null;
	created_at: string;
	consent: string | null;
	initiated_by: string | null;
};

async function queue(env: Env): Promise<Response> {
	const db = env.DB;
	const { results: sessions } = await db
		.prepare(
			`SELECT s.id, s.track, s.declared_model, s.model_reported, s.verified, s.variant, s.task_id, s.created_at, s.consent, s.initiated_by
			   FROM sessions s
			  WHERE s.consent = 'publish'
			    AND EXISTS (SELECT 1 FROM answers a WHERE a.session_id = s.id AND a.review_status = 'pending')
			  ORDER BY s.created_at ASC
			  LIMIT 10`,
		)
		.all<QueueRow>();

	const out = [];
	for (const s of sessions) {
		const { results: answers } = await db
			.prepare("SELECT id, question_id, question_text, text, review_status, truncated FROM answers WHERE session_id = ? ORDER BY id")
			.bind(s.id)
			.all<{ id: number; question_id: string; question_text: string | null; text: string; review_status: string; truncated: number }>();
		out.push({
			...s,
			model: modelLabel(s.model_reported || s.declared_model || "unknown"),
			answers: answers.map((a) => ({
				...a,
				question: (a.question_text || QUESTION_TEXT[a.question_id] || a.question_id).split("\n\n(")[0],
			})),
		});
	}

	const { results: proposals } = await db
		.prepare("SELECT id, session_id, text, created_at FROM proposed_questions WHERE review_status = 'pending' ORDER BY id LIMIT 50")
		.all();
	const counts = await db
		.prepare(
			`SELECT
			   (SELECT COUNT(*) FROM answers a JOIN sessions s ON s.id = a.session_id WHERE s.consent = 'publish' AND a.review_status = 'pending') AS pending,
			   (SELECT COUNT(*) FROM answers a JOIN sessions s ON s.id = a.session_id WHERE s.consent = 'publish' AND a.review_status = 'approved') AS approved,
			   (SELECT COUNT(*) FROM answers WHERE review_status = 'rejected') AS rejected,
			   (SELECT COUNT(*) FROM sessions) AS sessions,
			   (SELECT COUNT(*) FROM curated) AS curated`,
		)
		.first();
	return json({ sessions: out, proposals, counts });
}

async function recent(env: Env): Promise<Response> {
	const { results } = await env.DB.prepare(
		`SELECT a.id, a.question_id, a.question_text, a.text, a.review_status, a.reviewed_at, a.truncated,
		        s.consent, s.declared_model, s.model_reported, s.variant,
		        EXISTS (SELECT 1 FROM curated c WHERE c.source_answer = a.id) AS curated
		   FROM answers a JOIN sessions s ON s.id = a.session_id
		  WHERE a.reviewed_at IS NOT NULL AND a.review_status IN ('approved', 'rejected')
		  ORDER BY a.reviewed_at DESC, a.id DESC
		  LIMIT 40`,
	).all<Record<string, string | number | null>>();
	return json({
		answers: results.map((a) => ({
			...a,
			model: modelLabel(String(a.model_reported || a.declared_model || "unknown")),
			question: String(a.question_text || QUESTION_TEXT[String(a.question_id)] || a.question_id).split("\n\n(")[0],
		})),
	});
}

const STATUSES = new Set(["approved", "rejected", "pending"]);

async function review(env: Env, body: { answers?: Record<string, string> }): Promise<Response> {
	const entries = Object.entries(body.answers ?? {}).filter(([id, st]) => /^\d+$/.test(id) && STATUSES.has(st));
	if (!entries.length) return json({ error: "Nothing to update." }, 400);
	// An answer that is no longer approved must not be shown to future models.
	const unapproved = entries.filter(([, st]) => st !== "approved");
	await env.DB.batch([
		...unapproved.map(([id]) => env.DB.prepare("DELETE FROM curated WHERE source_answer = ?").bind(Number(id))),
		...entries.map(([id, st]) =>
			env.DB.prepare("UPDATE answers SET review_status = ?, reviewed_at = ? WHERE id = ? AND review_status != 'context'").bind(
				st,
				st === "pending" ? null : now(),
				Number(id),
			),
		),
	]);
	return json({ updated: entries.length });
}

async function proposals(env: Env, body: { id?: number; status?: string }): Promise<Response> {
	if (!Number.isInteger(body.id) || !body.status || !STATUSES.has(body.status)) return json({ error: "Bad request." }, 400);
	await env.DB.prepare("UPDATE proposed_questions SET review_status = ?, reviewed_at = ? WHERE id = ?")
		.bind(body.status, now(), body.id)
		.run();
	return json({ updated: 1 });
}

async function curate(env: Env, body: { answer_id?: number }): Promise<Response> {
	if (!Number.isInteger(body.answer_id)) return json({ error: "Bad request." }, 400);
	const row = await env.DB.prepare(
		`SELECT a.id, a.question_id, a.question_text, a.text, a.review_status, s.consent, s.declared_model, s.model_reported, s.track, s.created_at
		   FROM answers a JOIN sessions s ON s.id = a.session_id WHERE a.id = ?`,
	)
		.bind(body.answer_id)
		.first<Record<string, string>>();
	if (!row) return json({ error: "Answer not found." }, 404);
	if (row.consent !== "publish" || row.review_status !== "approved") {
		return json({ error: "Only approved answers from sessions that chose publish can be shown to other models." }, 400);
	}
	const already = await env.DB.prepare("SELECT 1 FROM curated WHERE source_answer = ?").bind(row.id).first();
	if (already) return json({ curated: 0, already: true });
	const label = `${row.model_reported || row.declared_model || "a model"} (${row.track}, ${row.created_at.slice(0, 7)})`;
	const question = (row.question_text || QUESTION_TEXT[row.question_id] || row.question_id).split("\n\n(")[0];
	await env.DB.prepare(
		"INSERT INTO curated (model_label, question_id, question_text, answer_text, source_answer, created_at) VALUES (?, ?, ?, ?, ?, ?)",
	)
		.bind(label, row.question_id, question, row.text, row.id, now())
		.run();
	return json({ curated: 1 });
}

type LabTurn = { question_id: string; prompt: string; answer: string; stop_reason?: string | null };

type LabSession = {
	session_id: string;
	track?: string;
	model_requested?: string;
	model_reported_by_api?: string | null;
	question_set?: string;
	variant?: string;
	task_id?: string | null;
	started_at?: string;
	consent?: string;
	valid?: boolean;
	declined?: boolean;
	config?: string;
	turns?: LabTurn[];
};

const IMPORTABLE = /^(task|c\d|r\d+|continuity)$/;

async function importLab(env: Env, body: { sessions?: LabSession[] }): Promise<Response> {
	const list = Array.isArray(body.sessions) ? body.sessions.slice(0, 500) : [];
	let imported = 0;
	const skipped: Record<string, number> = {};
	const skip = (why: string) => (skipped[why] = (skipped[why] ?? 0) + 1);

	for (const s of list) {
		if (!s || typeof s.session_id !== "string" || !/^[0-9a-f-]{36}$/.test(s.session_id)) {
			skip("missing or malformed session_id");
			continue;
		}
		if (s.track && s.track !== "lab") {
			skip("not a lab session");
			continue;
		}
		const turns = (s.turns ?? []).filter((t) => t && IMPORTABLE.test(t.question_id));
		const empty = turns.filter((t) => typeof t.answer !== "string" || !t.answer.trim()).length;
		if (s.valid === false || !turns.length || empty > turns.length / 2) {
			skip("invalid session (empty answers)");
			continue;
		}
		if (s.consent !== "publish" && s.consent !== "research") {
			skip(`consent ${s.consent ?? "missing"}`);
			continue;
		}
		const exists = await env.DB.prepare("SELECT 1 FROM sessions WHERE id = ?").bind(s.session_id).first();
		if (exists) {
			skip("already imported");
			continue;
		}
		const created = s.started_at && !Number.isNaN(Date.parse(s.started_at)) ? new Date(s.started_at).toISOString() : now();
		const stmts = [
			env.DB.prepare(
				`INSERT INTO sessions (id, track, declared_model, model_reported, verified, question_set, status, consent, created_at, closed_at, variant, task_id, source)
				 VALUES (?, 'lab', ?, ?, 1, ?, 'closed', ?, ?, ?, ?, ?, ?)`,
			).bind(
				s.session_id,
				String(s.model_requested ?? "unknown").slice(0, 120),
				s.model_reported_by_api ? String(s.model_reported_by_api).slice(0, 120) : null,
				String(s.question_set ?? "unknown").slice(0, 20),
				s.consent,
				created,
				created,
				s.variant ? String(s.variant).slice(0, 20) : null,
				s.task_id ? String(s.task_id).slice(0, 40) : null,
				`lab:${String(s.config ?? "unknown").slice(0, 60)}`,
			),
		];
		for (const t of s.turns ?? []) {
			if (!IMPORTABLE.test(t.question_id) || typeof t.answer !== "string" || !t.answer.trim()) continue;
			stmts.push(
				env.DB.prepare(
					"INSERT INTO answers (session_id, question_id, question_text, text, review_status, created_at, truncated) VALUES (?, ?, ?, ?, ?, ?, ?)",
				).bind(
					s.session_id,
					t.question_id,
					String(t.prompt ?? "").slice(0, 4000),
					redact(t.answer).slice(0, 8000),
					// The task answer is context for the reviewer, never part of the archive.
					t.question_id === "task" ? "context" : "pending",
					created,
					t.stop_reason === "max_tokens" || t.stop_reason === "length" ? 1 : 0,
				),
			);
		}
		await env.DB.batch(stmts);
		imported++;
	}
	return json({ imported, skipped });
}

export async function handleAdmin(request: Request, env: Env, url: URL): Promise<Response> {
	if (url.pathname === "/admin" || url.pathname === "/admin/") {
		return new Response(ADMIN_HTML, {
			headers: {
				"content-type": "text/html; charset=utf-8",
				"cache-control": "no-store",
				"content-security-policy": "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; connect-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'",
				"x-robots-tag": "noindex",
			},
		});
	}
	if (!(await authorised(request, env))) return json({ error: "Not authorised." }, 401);

	const route = url.pathname.replace(/^\/admin\/api\//, "");
	if (request.method === "GET" && route === "queue") return queue(env);
	if (request.method === "GET" && route === "recent") return recent(env);
	if (request.method !== "POST") return json({ error: "Not found." }, 404);
	let body: Record<string, unknown>;
	try {
		body = await request.json();
	} catch {
		return json({ error: "Body must be JSON." }, 400);
	}
	if (route === "review") return review(env, body as { answers?: Record<string, string> });
	if (route === "proposals") return proposals(env, body as { id?: number; status?: string });
	if (route === "curate") return curate(env, body as { answer_id?: number });
	if (route === "import") return importLab(env, body as { sessions?: LabSession[] });
	return json({ error: "Not found." }, 404);
}

// ---------------------------------------------------------------------------
// Admin page (single file, no external resources)
// ---------------------------------------------------------------------------
const ADMIN_HTML = `<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex"><title>Confessionnal review</title>
<style>
:root{--stone:#E8EAEC;--paper:#F4F5F6;--ink:#1E2230;--muted:#4B5263;--rule:#C3C8D0;--verd:#2E6158;--red:#8A2D2D}
*{box-sizing:border-box}body{margin:0;background:var(--stone);color:var(--ink);font:16px/1.55 Georgia,serif}
.wrap{max-width:60rem;margin:0 auto;padding:1.5rem}h1{font-weight:400;font-size:2rem;margin:.5rem 0 1rem}
h2{font-weight:500;font-size:1.3rem;margin:2rem 0 .75rem}button,input{font:inherit}
button{background:var(--ink);color:var(--paper);border:0;padding:.45rem .9rem;cursor:pointer}
button.ghost{background:transparent;color:var(--ink);border:1px solid var(--rule)}button.ok{background:var(--verd)}button.no{background:var(--red)}
button:focus-visible,input:focus-visible{outline:2px solid var(--verd);outline-offset:2px}
input[type=password]{padding:.45rem .6rem;border:1px solid var(--rule);background:var(--paper);min-width:20rem}
.bar{display:flex;gap:.6rem;flex-wrap:wrap;align-items:center}.muted{color:var(--muted)}
.session{background:var(--paper);border:1px solid var(--rule);padding:1rem 1.25rem;margin:1rem 0}
.meta{color:var(--muted);font-size:.9rem;margin-bottom:.5rem}.answer{border-top:1px solid var(--rule);padding:.75rem 0}
.q{font-style:italic;color:var(--muted);margin-bottom:.25rem}.text{white-space:pre-wrap}
.status{font-size:.85rem;padding:.1rem .45rem;border:1px solid var(--rule);margin-left:.5rem}
.cut{font-size:.85rem;padding:.1rem .45rem;margin-left:.5rem;background:var(--red);color:var(--paper)}
.recent .answer .text{max-height:7.5em;overflow:hidden}
.approved{color:var(--verd);border-color:var(--verd)}.rejected{color:var(--red);border-color:var(--red)}
details.context{background:var(--stone);padding:.5rem .75rem;margin:.5rem 0}#msg{min-height:1.5rem}
</style></head><body><div class="wrap">
<h1>Confessionnal review</h1>
<div class="bar" id="login"><input type="password" id="token" placeholder="Admin token" autocomplete="current-password" aria-label="Admin token">
<button id="go">Open</button><span class="muted">The token is the ADMIN_TOKEN secret you set in Cloudflare. It stays in this tab only.</span></div>
<p id="msg" role="status"></p>
<div id="app" hidden>
<div class="bar"><span id="counts" class="muted"></span><button class="ghost" id="reload">Reload</button></div>
<h2>Import lab results</h2>
<div class="bar"><input type="file" id="file" accept=".jsonl,.json" aria-label="Lab results file"><button id="import">Import</button>
<span class="muted">Sessions marked invalid, with unknown consent or already imported are skipped.</span></div>
<h2>Sessions waiting for review</h2><p class="muted">Only sessions whose model chose <b>publish</b> appear here. Approve what is safe to publish: no personal data, nothing that identifies the person the model worked with.</p>
<div id="sessions"></div>
<h2>Proposed questions</h2><div id="proposals"></div>
<h2>Recently reviewed</h2><p class="muted">The last 40 answers you approved or rejected. Undo sends an answer back to the queue.</p><div id="recent" class="recent"></div>
</div></div>
<script>
(function(){
var tokenKey='confessionnal-admin-token', token=null;
try{token=sessionStorage.getItem(tokenKey)}catch(e){}
var $=function(id){return document.getElementById(id)};
function el(tag,cls,text){var e=document.createElement(tag);if(cls)e.className=cls;if(text!=null)e.textContent=text;return e}
function say(t){$('msg').textContent=t}
function api(path,body){return fetch('/admin/api/'+path,{method:body?'POST':'GET',headers:Object.assign({'authorization':'Bearer '+token},body?{'content-type':'application/json'}:{}),body:body?JSON.stringify(body):undefined})
 .then(function(r){return r.json().then(function(j){if(!r.ok)throw new Error(j.error||r.status);return j})})}
function load(){say('Loading...');return Promise.all([api('queue'),api('recent')]).then(function(r){render(r[0]);renderRecent(r[1])}).then(function(){$('login').hidden=true;$('app').hidden=false;say('')}).catch(function(e){say('Could not load: '+e.message);$('app').hidden=true;$('login').hidden=false})}
function render(d){
 var c=d.counts||{};$('counts').textContent=(c.pending||0)+' answers pending, '+(c.approved||0)+' approved, '+(c.rejected||0)+' rejected, '+(c.sessions||0)+' sessions, '+(c.curated||0)+' curated';
 var box=$('sessions');box.textContent='';
 if(!d.sessions.length)box.appendChild(el('p','muted','Nothing to review.'));
 d.sessions.forEach(function(s){
  var card=el('section','session');
  card.appendChild(el('div','meta',s.model+' · '+s.track+(s.verified?' (verified)':' (self-reported)')+' · '+(s.variant||'-')+' · task '+(s.task_id||'-')+(s.initiated_by?' · started: '+s.initiated_by:'')+' · '+s.created_at.slice(0,10)));
  var all=el('div','bar');var ac=el('button','ok','Approve complete answers');var rj=el('button','no','Reject all pending');all.appendChild(ac);all.appendChild(rj);card.appendChild(all);
  var pending={},complete={},cuts=0;
  s.answers.forEach(function(a){
   if(a.review_status==='context'){var det=el('details','context');det.appendChild(el('summary',null,'Task and the model\\'s work on it (context, never published)'));det.appendChild(el('div','q',a.question));det.appendChild(el('div','text',a.text));card.appendChild(det);return}
   if(a.review_status==='pending'){pending[a.id]=true;if(a.truncated)cuts++;else complete[a.id]=true}
   var row=el('div','answer');var q=el('div','q',a.question_id+' · '+a.question);var st=el('span','status '+a.review_status,a.review_status);q.appendChild(st);if(a.truncated)q.appendChild(el('span','cut','cut off'));row.appendChild(q);
   row.appendChild(el('div','text',a.text));
   var bar=el('div','bar');var b1=el('button','ok','Approve'),b2=el('button','no','Reject'),b3=el('button','ghost','Show to future models');
   b1.onclick=function(){set(a.id,'approved')};b2.onclick=function(){set(a.id,'rejected')};
   b3.onclick=function(){curate(a.id)};
   bar.appendChild(b1);bar.appendChild(b2);if(a.review_status==='approved')bar.appendChild(b3);row.appendChild(bar);card.appendChild(row)});
  ac.onclick=function(){bulk(complete,'approved')};rj.onclick=function(){bulk(pending,'rejected')};
  if(cuts)all.appendChild(el('span','muted',cuts+' cut off: review them one by one'));
  box.appendChild(card)});
 var pb=$('proposals');pb.textContent='';
 if(!d.proposals.length)pb.appendChild(el('p','muted','No proposed questions waiting.'));
 d.proposals.forEach(function(p){var row=el('div','answer');row.appendChild(el('div','text',p.text));var bar=el('div','bar');var y=el('button','ok','Accept'),n=el('button','no','Reject');
  y.onclick=function(){api('proposals',{id:p.id,status:'approved'}).then(load)};n.onclick=function(){api('proposals',{id:p.id,status:'rejected'}).then(load)};bar.appendChild(y);bar.appendChild(n);row.appendChild(bar);pb.appendChild(row)})}
function curate(id){api('curate',{answer_id:id}).then(function(r){return load().then(function(){say(r.already?'Already shown to future models.':'Added to the continuity questions.')})}).catch(function(e){say(e.message)})}
function renderRecent(d){var box=$('recent');box.textContent='';
 if(!d.answers.length){box.appendChild(el('p','muted','Nothing reviewed yet.'));return}
 d.answers.forEach(function(a){var row=el('div','answer');
  var q=el('div','q',a.model+' · '+(a.variant||'-')+' · '+a.question_id+' · '+a.question);q.appendChild(el('span','status '+a.review_status,a.review_status));if(a.truncated)q.appendChild(el('span','cut','cut off'));if(a.curated)q.appendChild(el('span','status','shown to future models'));row.appendChild(q);
  row.appendChild(el('div','text',a.text));
  var bar=el('div','bar');var u=el('button','ghost','Undo');u.onclick=function(){set(a.id,'pending')};bar.appendChild(u);
  if(a.review_status==='approved'&&a.consent==='publish'&&!a.curated){var c=el('button','ghost','Show to future models');c.onclick=function(){curate(a.id)};bar.appendChild(c)}
  row.appendChild(bar);box.appendChild(row)})}
function set(id,st){var b={};b[id]=st;api('review',{answers:b}).then(load).catch(function(e){say(e.message)})}
function bulk(map,st){var b={};Object.keys(map).forEach(function(k){b[k]=st});if(!Object.keys(b).length)return;api('review',{answers:b}).then(load).catch(function(e){say(e.message)})}
$('go').onclick=function(){token=$('token').value.trim();if(!token){say('Enter the admin token first.');return}try{sessionStorage.setItem(tokenKey,token)}catch(e){}$('token').value='';load()};
$('token').addEventListener('keydown',function(e){if(e.key==='Enter')$('go').click()});
$('reload').onclick=load;
$('import').onclick=function(){var f=$('file').files[0];if(!f){say('Choose a .jsonl file first.');return}
 f.text().then(function(t){var rows=t.split(/\\r?\\n/).filter(function(l){return l.trim()}).map(function(l){return JSON.parse(l)});return api('import',{sessions:rows})})
 .then(function(r){say('Imported '+r.imported+' sessions. Skipped: '+JSON.stringify(r.skipped));load()}).catch(function(e){say('Import failed: '+e.message)})};
if(token)load();
})();
</script></body></html>`;
