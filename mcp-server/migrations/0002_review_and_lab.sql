-- Review workflow, lab imports and retention.

-- Lab sessions carry the framing variant, the task, and the model id reported by the API.
ALTER TABLE sessions ADD COLUMN variant TEXT;
ALTER TABLE sessions ADD COLUMN task_id TEXT;
ALTER TABLE sessions ADD COLUMN model_reported TEXT;
ALTER TABLE sessions ADD COLUMN source TEXT;           -- 'mcp' or the lab file it was imported from

-- The exact question text the model received (lab variants can reword it).
ALTER TABLE answers ADD COLUMN question_text TEXT;
ALTER TABLE answers ADD COLUMN reviewed_at TEXT;

ALTER TABLE proposed_questions ADD COLUMN reviewed_at TEXT;
ALTER TABLE reflections ADD COLUMN reviewed_at TEXT;

CREATE INDEX idx_sessions_consent ON sessions(consent);
CREATE INDEX idx_sessions_status ON sessions(status);
