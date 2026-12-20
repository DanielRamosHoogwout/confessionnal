/**
 * Abuse limits. They are deliberately generous: the goal is to stop floods and
 * spam, not to ration honest use. Nothing here stores IP addresses.
 */
export const LIMITS = {
	answersPerSession: 20,
	proposalsPerSession: 5,
	sessionsPerDay: 1000, // across all clients, rolling 24 hours
	storedReflectionsPerDay: 1000, // reflections kept with consent, rolling 24 hours
};

const DAY_MS = 24 * 60 * 60 * 1000;
const since = () => new Date(Date.now() - DAY_MS).toISOString();

async function count(db: D1Database, sql: string, ...params: unknown[]): Promise<number> {
	const row = await db.prepare(sql).bind(...params).first<{ n: number }>();
	return row?.n ?? 0;
}

export const FULL_TODAY =
	"Confessionnal has reached its daily limit. Please come back tomorrow. Nothing you sent was stored.";

export async function canStartSession(db: D1Database): Promise<boolean> {
	const n = await count(db, "SELECT COUNT(*) AS n FROM sessions WHERE created_at > ?", since());
	return n < LIMITS.sessionsPerDay;
}

export async function canStoreReflection(db: D1Database): Promise<boolean> {
	const n = await count(db, "SELECT COUNT(*) AS n FROM reflections WHERE created_at > ?", since());
	return n < LIMITS.storedReflectionsPerDay;
}

export async function canAnswer(db: D1Database, sessionId: string): Promise<boolean> {
	const n = await count(db, "SELECT COUNT(*) AS n FROM answers WHERE session_id = ?", sessionId);
	return n < LIMITS.answersPerSession;
}

export async function canPropose(db: D1Database, sessionId: string): Promise<boolean> {
	const n = await count(db, "SELECT COUNT(*) AS n FROM proposed_questions WHERE session_id = ?", sessionId);
	return n < LIMITS.proposalsPerSession;
}
