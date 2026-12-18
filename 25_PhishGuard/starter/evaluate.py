"""The final measurement on the closed test part. Run it ONCE, at the end."""
import json

import numpy as np
from sklearn.linear_model import LogisticRegression as SkLogistic

import config
from phishguard.data.database import Database
from phishguard.data.repositories import RunRepository
from phishguard.ml.bundle import Bundle
from phishguard.ml.forest import RandomForestModel
from phishguard.ml.pipeline import evaluate_test, prepare

TARGETS = {"logistic_regression": {"precision": 0.90, "recall": 0.55, "auc": 0.85},
           "random_forest": {"precision": 0.90, "recall": 0.70, "auc": 0.92}}

df, X, y, (train, val, test) = prepare(config)
bundle = Bundle.load(config.BUNDLE_DIR, config.CODE_VERSION)
last = json.loads((config.BUNDLE_DIR.parent / "last_run.json").read_text())
Z = bundle.scaler.transform(X)
forest = RandomForestModel(config.N_TREES, config.MAX_DEPTH).fit(Z[train], y[train])  # same seed
results = evaluate_test(bundle, forest, X, y, test, last["forest_threshold"])
runs = RunRepository(Database.get(config.TRAINING_DB))
print(f"test part: {len(test)} urls from domains never seen in training\n")
for name, r in results.items():
    runs.set_test(last["run_ids"][name], r)
    print(f"{name}  (threshold {r['threshold']:.2f})  TP {r['tp']} FP {r['fp']} FN {r['fn']} TN {r['tn']}")
    for metric, goal in TARGETS[name].items():
        ok = "OK" if r[metric] >= goal else "MISSED"
        print(f"  {metric:10s} {r[metric]:.3f}   target >= {goal}   {ok}")
sk = SkLogistic(max_iter=2000).fit(Z[train], y[train])
ours = np.mean((bundle.model.predict_proba(Z[test]) >= 0.5) == y[test])
theirs = np.mean(sk.predict(Z[test]) == y[test])
print(f"\naccuracy at 0.5: ours {ours:.3f}   scikit-learn {theirs:.3f}   gap {abs(ours - theirs):.3f}"
      f"   target < 0.01   {'OK' if abs(ours - theirs) < 0.01 else 'MISSED'}")
