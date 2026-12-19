CREATE TABLE IF NOT EXISTS runs (
    id INTEGER PRIMARY KEY,
    k REAL NOT NULL CHECK (k > 0),
    h REAL NOT NULL CHECK (h >= 0),
    importance TEXT NOT NULL,
    lr REAL NOT NULL,
    val_logloss REAL,
    test_logloss REAL,
    created_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
);

CREATE TABLE IF NOT EXISTS epochs (
    run_id INTEGER NOT NULL REFERENCES runs(id) ON DELETE CASCADE,
    epoch INTEGER NOT NULL,
    train_loss REAL NOT NULL,
    val_loss REAL NOT NULL,
    PRIMARY KEY (run_id, epoch)
);

CREATE TABLE IF NOT EXISTS ratings (
    team TEXT NOT NULL,
    date TEXT NOT NULL,
    rating REAL NOT NULL
);
CREATE INDEX IF NOT EXISTS ratings_team_date ON ratings (team, date);

CREATE TABLE IF NOT EXISTS predictions (
    id INTEGER PRIMARY KEY,
    username TEXT NOT NULL,
    match TEXT NOT NULL,
    neutral INTEGER NOT NULL CHECK (neutral IN (0, 1)),
    p_home REAL NOT NULL CHECK (p_home BETWEEN 0 AND 1),
    p_draw REAL NOT NULL CHECK (p_draw BETWEEN 0 AND 1),
    p_away REAL NOT NULL CHECK (p_away BETWEEN 0 AND 1),
    model_version TEXT NOT NULL,
    result TEXT CHECK (result IN ('home', 'draw', 'away')),
    at TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
);

CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY,
    username TEXT NOT NULL UNIQUE,
    salt TEXT NOT NULL,
    pw_hash TEXT NOT NULL,
    role TEXT NOT NULL CHECK (role IN ('journalist', 'admin'))
);

CREATE TABLE IF NOT EXISTS login_attempts (
    id INTEGER PRIMARY KEY,
    username TEXT NOT NULL,
    ok INTEGER NOT NULL CHECK (ok IN (0, 1)),
    at REAL NOT NULL
);
CREATE INDEX IF NOT EXISTS attempts_user ON login_attempts (username, at);
