-- Answers that hit the token limit in the lab (stop_reason = max_tokens), shown as "cut off" in review.
ALTER TABLE answers ADD COLUMN truncated INTEGER NOT NULL DEFAULT 0;
CREATE INDEX IF NOT EXISTS idx_answers_reviewed ON answers (reviewed_at);
