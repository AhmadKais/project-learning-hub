CREATE TABLE IF NOT EXISTS scans (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    subject TEXT,
    body_excerpt TEXT NOT NULL,
    scanned_at TEXT NOT NULL,
    probability REAL NOT NULL CHECK (probability BETWEEN 0 AND 1),
    threshold REAL NOT NULL,
    verdict TEXT NOT NULL CHECK (verdict IN ('ham', 'spam')),
    model_name TEXT NOT NULL CHECK (model_name IN ('naive_bayes', 'logreg')),
    model_version TEXT NOT NULL,
    top_reasons TEXT NOT NULL,
    elapsed_ms REAL NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_scans_time ON scans(scanned_at);
CREATE INDEX IF NOT EXISTS idx_scans_verdict ON scans(verdict);

CREATE TABLE IF NOT EXISTS training_runs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    started_at TEXT NOT NULL,
    model_version TEXT NOT NULL UNIQUE,
    n_samples INTEGER NOT NULL,
    n_feedback INTEGER NOT NULL,
    threshold REAL NOT NULL,
    notes TEXT
);

CREATE TABLE IF NOT EXISTS feedback (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    scan_id INTEGER NOT NULL REFERENCES scans(id),
    correct_label TEXT NOT NULL CHECK (correct_label IN ('ham', 'spam')),
    submitted_at TEXT NOT NULL,
    used_in_training INTEGER NOT NULL DEFAULT 0,
    training_run_id INTEGER REFERENCES training_runs(id)
);

CREATE TABLE IF NOT EXISTS metrics (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    training_run_id INTEGER NOT NULL REFERENCES training_runs(id),
    model_name TEXT NOT NULL CHECK (model_name IN ('naive_bayes', 'logreg')),
    metric_name TEXT NOT NULL,
    mean_value REAL NOT NULL,
    std_value REAL NOT NULL
);

CREATE TABLE IF NOT EXISTS vocabulary_stats (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    training_run_id INTEGER NOT NULL REFERENCES training_runs(id),
    token TEXT NOT NULL,
    log_odds REAL NOT NULL,
    count_spam INTEGER NOT NULL,
    count_ham INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS access_keys (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    key_hash TEXT NOT NULL UNIQUE,
    role TEXT NOT NULL CHECK (role IN ('client', 'admin')),
    created_at TEXT NOT NULL
);
