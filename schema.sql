CREATE TABLE IF NOT EXISTS budget (
  bucket TEXT PRIMARY KEY,
  expires INTEGER NOT NULL,
  n INTEGER NOT NULL
);
CREATE INDEX IF NOT EXISTS budget_expiry ON budget(expires);
