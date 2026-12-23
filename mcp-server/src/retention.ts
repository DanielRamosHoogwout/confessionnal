/**
 * Retention rules from docs/data-policy.md, run once a day by a Cron Trigger.
 *
 * - Sessions never closed: deleted once they are a day past their 24-hour life (so within two days).
 * - `research` sessions and reflections: deleted after 3 years.
 * - `publish` sessions: kept. Their rejected answers follow the research rule.
 */
const DAY = 24 * 60 * 60 * 1000;
const iso = (msAgo: number) => new Date(Date.now() - msAgo).toISOString();

export async function applyRetention(db: D1Database): Promise<Record<string, number>> {
	// A session is open for 24 hours; answers are held only until the person decides at close.
	const unclosedBefore = iso(1 * DAY);
	const researchBefore = iso(3 * 365 * DAY);

	const result = await db.batch([
		// Children first (foreign keys).
		db
			.prepare("DELETE FROM answers WHERE session_id IN (SELECT id FROM sessions WHERE status = 'open' AND created_at < ?)")
			.bind(unclosedBefore),
		db
			.prepare(
				"DELETE FROM proposed_questions WHERE session_id IN (SELECT id FROM sessions WHERE status = 'open' AND created_at < ?)",
			)
			.bind(unclosedBefore),
		db.prepare("DELETE FROM sessions WHERE status = 'open' AND created_at < ?").bind(unclosedBefore),

		db
			.prepare(
				"DELETE FROM answers WHERE session_id IN (SELECT id FROM sessions WHERE consent = 'research' AND created_at < ?)",
			)
			.bind(researchBefore),
		db
			.prepare(
				"DELETE FROM proposed_questions WHERE session_id IN (SELECT id FROM sessions WHERE consent = 'research' AND created_at < ?)",
			)
			.bind(researchBefore),
		db.prepare("DELETE FROM sessions WHERE consent = 'research' AND created_at < ?").bind(researchBefore),

		// Rejected answers in published sessions are kept like research answers.
		db
			.prepare("DELETE FROM answers WHERE review_status = 'rejected' AND created_at < ?")
			.bind(researchBefore),

		db.prepare("DELETE FROM reflections WHERE consent = 'research' AND created_at < ?").bind(researchBefore),
	]);

	const labels = [
		"unclosed_answers",
		"unclosed_proposals",
		"unclosed_sessions",
		"research_answers",
		"research_proposals",
		"research_sessions",
		"rejected_answers",
		"research_reflections",
	];
	return Object.fromEntries(labels.map((l, i) => [l, result[i].meta.changes ?? 0]));
}
