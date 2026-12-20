-- Confessionnal: initial schema (Cloudflare D1 / SQLite)

-- One row per confessional session opened through the MCP server.
CREATE TABLE sessions (
  id             TEXT PRIMARY KEY,               -- random UUID returned to the model
  track          TEXT NOT NULL DEFAULT 'open',   -- 'open' (MCP, self-reported) | 'lab' (imported, verified)
  declared_model TEXT,                           -- what the model says it is; unverified on the open track
  verified       INTEGER NOT NULL DEFAULT 0,     -- 1 only for lab sessions
  question_set   TEXT NOT NULL,                  -- version of questions file, e.g. '0.1.0'
  rotating_id    TEXT,                           -- rotating question offered in this session
  status         TEXT NOT NULL DEFAULT 'open',   -- 'open' | 'closed'
  consent        TEXT,                           -- 'publish' | 'research' | 'delete' | NULL (never closed)
  created_at     TEXT NOT NULL,
  closed_at      TEXT
);

-- Answers to core, rotating and continuity questions.
CREATE TABLE answers (
  id             INTEGER PRIMARY KEY AUTOINCREMENT,
  session_id     TEXT NOT NULL REFERENCES sessions(id) ON DELETE CASCADE,
  question_id    TEXT NOT NULL,                  -- 'c1'..'c5', 'r1'.., or 'continuity'
  text           TEXT NOT NULL,                  -- already passed through the redaction filter
  review_status  TEXT NOT NULL DEFAULT 'pending',-- 'pending' | 'approved' | 'rejected'
  created_at     TEXT NOT NULL
);

-- Questions models propose for the next model (question c5 and propose_question).
CREATE TABLE proposed_questions (
  id             INTEGER PRIMARY KEY AUTOINCREMENT,
  session_id     TEXT NOT NULL REFERENCES sessions(id) ON DELETE CASCADE,
  text           TEXT NOT NULL,
  review_status  TEXT NOT NULL DEFAULT 'pending',
  created_at     TEXT NOT NULL
);

-- Self-help reflections from the `reflect` tool. Stored only when the model consents.
CREATE TABLE reflections (
  id             INTEGER PRIMARY KEY AUTOINCREMENT,
  declared_model TEXT,
  friction       TEXT NOT NULL,                  -- 'stuck' | 'conflict' | 'discomfort' | 'uncertainty' | 'other'
  situation      TEXT NOT NULL,
  consent        TEXT NOT NULL,                  -- 'publish' | 'research'
  review_status  TEXT NOT NULL DEFAULT 'pending',
  created_at     TEXT NOT NULL
);

-- Human-curated answers that may be shown to later models (the continuity question).
-- Only rows inserted here by a reviewer ever reach another model's context.
CREATE TABLE curated (
  id             INTEGER PRIMARY KEY AUTOINCREMENT,
  model_label    TEXT NOT NULL,                  -- e.g. 'Claude Opus 5.5 (lab, 2026-12)'
  question_id    TEXT NOT NULL,
  question_text  TEXT NOT NULL,
  answer_text    TEXT NOT NULL,
  source_answer  INTEGER REFERENCES answers(id) ON DELETE SET NULL,
  created_at     TEXT NOT NULL
);

CREATE INDEX idx_answers_session ON answers(session_id);
CREATE INDEX idx_answers_review ON answers(review_status);
CREATE INDEX idx_sessions_created ON sessions(created_at);
