"""Machine A: the grid of the proposal with 5-fold CV grouped by domain (train + validation only)."""
import numpy as np

import config
from phishguard.ml.pipeline import prepare
from phishguard.ml.tuning import tune

df, X, y, (train, val, test) = prepare(config)
keep = np.concatenate([train, val])  # never the test part
results = tune(X[keep], y[keep], df["domain"].values[keep])
for kind in ("logistic_regression", "random_forest"):
    best = max((r for r in results if r[0] == kind), key=lambda r: r[2]["f1"][0])
    print(f"best {kind}: {best[1]}  F1 {best[2]['f1'][0]:.3f} ± {best[2]['f1'][1]:.3f}")
print("copy the best values into config.py")
