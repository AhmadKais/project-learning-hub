CREATE TABLE IF NOT EXISTS wines (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    is_red INTEGER NOT NULL CHECK (is_red IN (0, 1)),
    fixed_acidity REAL NOT NULL CHECK (fixed_acidity BETWEEN 0 AND 20),
    volatile_acidity REAL NOT NULL CHECK (volatile_acidity BETWEEN 0 AND 2),
    citric_acid REAL NOT NULL CHECK (citric_acid BETWEEN 0 AND 2),
    residual_sugar REAL NOT NULL CHECK (residual_sugar BETWEEN 0 AND 80),
    chlorides REAL NOT NULL CHECK (chlorides BETWEEN 0 AND 1),
    free_so2 REAL NOT NULL CHECK (free_so2 BETWEEN 0 AND 300),
    total_so2 REAL NOT NULL CHECK (total_so2 BETWEEN 0 AND 500),
    density REAL NOT NULL CHECK (density BETWEEN 0.9 AND 1.1),
    ph REAL NOT NULL CHECK (ph BETWEEN 0 AND 14),
    sulphates REAL NOT NULL CHECK (sulphates BETWEEN 0 AND 3),
    alcohol REAL NOT NULL CHECK (alcohol BETWEEN 0 AND 20),
    quality INTEGER NOT NULL CHECK (quality BETWEEN 0 AND 10),
    grade TEXT NOT NULL CHECK (grade IN ('low', 'medium', 'high')),
    source TEXT NOT NULL CHECK (source IN ('uci', 'manual')),
    approved INTEGER NOT NULL DEFAULT 1 CHECK (approved IN (0, 1)),
    flagged INTEGER NOT NULL DEFAULT 0 CHECK (flagged IN (0, 1)),
    dup_of INTEGER REFERENCES wines(id)
);
CREATE INDEX IF NOT EXISTS wines_grade ON wines (grade, is_red);

CREATE TABLE IF NOT EXISTS folds (
    wine_id INTEGER NOT NULL REFERENCES wines(id) ON DELETE CASCADE,
    split_seed INTEGER NOT NULL,
    outer_fold INTEGER NOT NULL CHECK (outer_fold BETWEEN 0 AND 4),
    PRIMARY KEY (wine_id, split_seed)
);

CREATE TABLE IF NOT EXISTS evaluations (
    id INTEGER PRIMARY KEY,
    ran_at TEXT NOT NULL,
    run TEXT NOT NULL,
    classifier TEXT NOT NULL CHECK (classifier IN ('knn', 'softmax', 'mlp', 'centroid', 'majority')),
    k INTEGER,
    p INTEGER CHECK (p IN (1, 2)),
    alpha REAL CHECK (alpha BETWEEN 0 AND 1),
    scaling TEXT CHECK (scaling IN ('zscore', 'minmax', 'none')),
    index_type TEXT CHECK (index_type IN ('linear', 'kdtree')),
    outer_fold INTEGER NOT NULL,
    accuracy REAL NOT NULL,
    macro_f1 REAL NOT NULL,
    recall_high REAL NOT NULL,
    median_predict_ms REAL NOT NULL,
    avg_distance_calcs REAL NOT NULL
);
CREATE INDEX IF NOT EXISTS eval_settings ON evaluations (classifier, k, p, alpha, scaling);

CREATE TABLE IF NOT EXISTS learned_weights (
    eval_id INTEGER NOT NULL REFERENCES evaluations(id) ON DELETE CASCADE,
    feature TEXT NOT NULL,
    weight REAL NOT NULL CHECK (weight >= 0),
    round INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS confusion (
    eval_id INTEGER NOT NULL REFERENCES evaluations(id) ON DELETE CASCADE,
    true_grade TEXT NOT NULL,
    pred_grade TEXT NOT NULL,
    count INTEGER NOT NULL CHECK (count > 0)
);

CREATE TABLE IF NOT EXISTS predictions (
    eval_id INTEGER NOT NULL REFERENCES evaluations(id) ON DELETE CASCADE,
    wine_id INTEGER NOT NULL REFERENCES wines(id) ON DELETE CASCADE,
    pred_grade TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS api_keys (
    name TEXT PRIMARY KEY,
    key_hash TEXT NOT NULL UNIQUE,
    role TEXT NOT NULL CHECK (role IN ('lab', 'admin'))
);

CREATE TABLE IF NOT EXISTS gradings (
    id INTEGER PRIMARY KEY,
    key_name TEXT NOT NULL,
    wine TEXT NOT NULL,
    grade TEXT NOT NULL,
    confidence REAL NOT NULL,
    model_version TEXT NOT NULL,
    at TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
);

CREATE TABLE IF NOT EXISTS pending_wines (
    id INTEGER PRIMARY KEY,
    key_name TEXT NOT NULL,
    wine TEXT NOT NULL,
    quality INTEGER NOT NULL CHECK (quality BETWEEN 0 AND 10),
    flagged INTEGER NOT NULL CHECK (flagged IN (0, 1)),
    at TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
);
