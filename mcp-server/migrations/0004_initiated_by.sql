-- How an open-room session or reflection started: the person asked, or the model chose to.
ALTER TABLE sessions ADD COLUMN initiated_by TEXT;
ALTER TABLE reflections ADD COLUMN initiated_by TEXT;
