-- one schema for both machines; each machine uses the tables it needs

CREATE TABLE IF NOT EXISTS users (
    id            INTEGER PRIMARY KEY,
    name          TEXT NOT NULL UNIQUE,
    salt          TEXT NOT NULL,
    password_hash TEXT NOT NULL,
    role          TEXT NOT NULL CHECK (role IN ('operator', 'admin')),
    created_at    TEXT NOT NULL
);

-- every login try; 5 failures after the last success lock the name for 15 minutes
CREATE TABLE IF NOT EXISTS login_attempts (
    id   INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    ok   INTEGER NOT NULL CHECK (ok IN (0, 1)),
    at   REAL NOT NULL
);
CREATE INDEX IF NOT EXISTS attempts_name ON login_attempts (name, at);

-- a photographed person can only exist with a signed consent
CREATE TABLE IF NOT EXISTS people (
    id           INTEGER PRIMARY KEY,
    name         TEXT NOT NULL UNIQUE,
    source       TEXT NOT NULL CHECK (source IN ('olivetti', 'consented')),
    consent_date TEXT,
    photos       INTEGER NOT NULL,
    created_at   TEXT NOT NULL,
    CHECK (source = 'olivetti' OR consent_date IS NOT NULL)
);

CREATE TABLE IF NOT EXISTS runs (
    id                 INTEGER PRIMARY KEY,
    user_id            INTEGER REFERENCES users(id),
    k                  INTEGER NOT NULL,
    lr                 REAL NOT NULL,
    lam                REAL NOT NULL,
    val_acc            REAL,
    test_acc           REAL,
    known_accepted     REAL,
    strangers_rejected REAL,
    created_at         TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS epochs (
    run_id     INTEGER NOT NULL REFERENCES runs(id) ON DELETE CASCADE,
    epoch      INTEGER NOT NULL,
    train_loss REAL NOT NULL,
    val_loss   REAL NOT NULL,
    val_acc    REAL NOT NULL,
    PRIMARY KEY (run_id, epoch)
);

-- the result of every identification - never the image
CREATE TABLE IF NOT EXISTS requests (
    id            INTEGER PRIMARY KEY,
    user_name     TEXT NOT NULL,
    result        TEXT NOT NULL,
    confidence    REAL NOT NULL,
    recon_error   REAL,
    model_version TEXT NOT NULL,
    created_at    TEXT NOT NULL
);
