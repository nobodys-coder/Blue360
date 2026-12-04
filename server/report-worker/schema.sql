CREATE TABLE IF NOT EXISTS reports (
  id       INTEGER PRIMARY KEY AUTOINCREMENT,
  created  TEXT NOT NULL,
  day      TEXT NOT NULL,
  ip_hash  TEXT NOT NULL,
  country  TEXT,
  version  TEXT,
  dongle   TEXT,
  body     TEXT NOT NULL,
  status   TEXT NOT NULL DEFAULT 'new'
);
CREATE INDEX IF NOT EXISTS reports_ip_day ON reports (ip_hash, day);
