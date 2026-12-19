CREATE TABLE IF NOT EXISTS scans (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    url TEXT NOT NULL,
    host TEXT NOT NULL,
    scanned_at TEXT NOT NULL,
    probability REAL NOT NULL CHECK (probability BETWEEN 0 AND 1),
    threshold REAL NOT NULL,
    verdict TEXT NOT NULL CHECK (verdict IN ('safe', 'suspicious')),
    model_version TEXT NOT NULL,
    top_reasons TEXT NOT NULL,
    elapsed_ms REAL NOT NULL,
    user_feedback TEXT CHECK (user_feedback IN ('correct', 'wrong'))
);
CREATE INDEX IF NOT EXISTS idx_scans_time ON scans(scanned_at);
CREATE INDEX IF NOT EXISTS idx_scans_host ON scans(host);

CREATE TABLE IF NOT EXISTS features_log (
    scan_id INTEGER NOT NULL REFERENCES scans(id) ON DELETE CASCADE,
    feature_name TEXT NOT NULL,
    raw_value REAL NOT NULL,
    contribution REAL NOT NULL,
    PRIMARY KEY (scan_id, feature_name)
);

CREATE TABLE IF NOT EXISTS training_runs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    started_at TEXT NOT NULL,
    model_type TEXT NOT NULL CHECK (model_type IN ('logreg', 'forest')),
    lr REAL, reg REAL, epochs INTEGER, n_trees INTEGER, max_depth INTEGER,
    n_train INTEGER NOT NULL,
    threshold REAL NOT NULL,
    val_f1 REAL NOT NULL,
    test_precision REAL, test_recall REAL, test_f1 REAL,
    duration_sec REAL NOT NULL,
    model_version TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS run_metrics (
    run_id INTEGER NOT NULL REFERENCES training_runs(id) ON DELETE CASCADE,
    epoch INTEGER NOT NULL,
    train_loss REAL NOT NULL, val_loss REAL NOT NULL,
    val_precision REAL NOT NULL, val_recall REAL NOT NULL, val_f1 REAL NOT NULL,
    lr REAL NOT NULL,
    PRIMARY KEY (run_id, epoch)
);

CREATE TABLE IF NOT EXISTS dataset_urls (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    url TEXT NOT NULL UNIQUE,
    registrable_domain TEXT NOT NULL,
    label INTEGER NOT NULL CHECK (label IN (0, 1)),
    source TEXT NOT NULL,
    split TEXT NOT NULL CHECK (split IN ('train', 'val', 'test')),
    added_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_dataset_domain ON dataset_urls(registrable_domain);

CREATE TABLE IF NOT EXISTS access_keys (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    key_hash TEXT NOT NULL UNIQUE,
    role TEXT NOT NULL CHECK (role IN ('client', 'admin')),
    created_at TEXT NOT NULL
);
