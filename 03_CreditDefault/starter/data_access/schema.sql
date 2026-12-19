CREATE TABLE IF NOT EXISTS runs (
    id INTEGER PRIMARY KEY,
    model TEXT NOT NULL CHECK (model IN ('logistic', 'network')),
    settings TEXT NOT NULL,
    val_auc REAL,
    threshold REAL CHECK (threshold > 0 AND threshold < 1),
    created_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
);

CREATE TABLE IF NOT EXISTS epochs (
    run_id INTEGER NOT NULL REFERENCES runs(id) ON DELETE CASCADE,
    epoch INTEGER NOT NULL,
    train_loss REAL NOT NULL,
    val_loss REAL NOT NULL,
    train_auc REAL NOT NULL,
    val_auc REAL NOT NULL,
    PRIMARY KEY (run_id, epoch)
);

CREATE TABLE IF NOT EXISTS scores (
    customer_ref TEXT PRIMARY KEY,
    risk REAL NOT NULL CHECK (risk BETWEEN 0 AND 1),
    call INTEGER NOT NULL CHECK (call IN (0, 1)),
    reasons TEXT NOT NULL,
    model_version TEXT NOT NULL,
    scored_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    contacted_by TEXT,
    contacted_at TEXT
);
CREATE INDEX IF NOT EXISTS scores_risk ON scores (risk DESC);

CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY,
    username TEXT NOT NULL UNIQUE,
    pw_hash TEXT NOT NULL,
    role TEXT NOT NULL CHECK (role IN ('agent', 'manager'))
);

CREATE TABLE IF NOT EXISTS login_attempts (
    id INTEGER PRIMARY KEY,
    username TEXT NOT NULL,
    ok INTEGER NOT NULL CHECK (ok IN (0, 1)),
    at REAL NOT NULL
);
CREATE INDEX IF NOT EXISTS attempts_user ON login_attempts (username, at);

CREATE TABLE IF NOT EXISTS exports (
    id INTEGER PRIMARY KEY,
    username TEXT NOT NULL,
    rows INTEGER NOT NULL,
    at TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
);
