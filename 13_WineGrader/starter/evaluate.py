"""Machine A: the whole honest measurement - nested CV, baselines, the k-d tree, red / white.
python evaluate.py      (about 3 minutes)"""
import json
import time

import numpy as np
from sklearn.neighbors import KNeighborsClassifier   # only to check our own k-NN

import config
from data_access.db import Database
from data_access.eval_repository import EvaluationRepository
from data_access.wine_repository import WineRepository
from ml.analysis import correlations
from ml.evaluation import nested_cv, optimistic, mean_std
from ml.knn import KNNClassifier
from ml.prune import compare, curve
from ml.report import fig_k_curve, fig_lines, write_report
from ml.scaler import make_scaler

CLASSIFIER = {"majority": "majority", "centroid": "centroid", "softmax": "softmax", "mlp": "mlp"}

db = Database.get(config.TRAIN_DB)
wines, evals = WineRepository(db), EvaluationRepository(db)
ids, X, y = wines.training_set()
if len(X) == 0:
    raise SystemExit("no wines - run import_data.py first")
start = time.time()
results, folds = nested_cv(X, y, config, lambda f, r, fold: print(
    f"fold {f}: k-NN {r['knn-weighted'][-1]['macro_f1']:.3f}, network {r['mlp'][-1]['macro_f1']:.3f}"
    f"  ({time.time() - start:.0f} s)", flush=True))
minutes = (time.time() - start) / 60
evals.save_folds(ids, [f["test"] for f in folds], config.SEED)
weighted_ids = []
for name, rows in results.items():
    for f, r in enumerate(rows):
        settings = folds[f] if name.startswith("knn") else {}
        if name == "knn-unscaled":
            settings = {**settings, "scaling": "none"}
        eid = evals.add(name, CLASSIFIER.get(name, "knn"), f, r, settings, "linear" if name.startswith("knn") else None)
        evals.add_predictions(eid, ids[folds[f]["test"]], r["pred"])
        if name == "knn-weighted":
            evals.add_weights(eid, config.FEATURES, folds[f]["weights"], 0)
            weighted_ids.append(eid)

f0 = folds[0]
test = f0["test"]
train = np.setdiff1d(np.arange(len(y)), test)
s = make_scaler(f0["scaling"]).fit(X[train])
A, B = s.transform(X[train]), s.transform(X[test])
kd = compare(A, B[:1000], np.array(f0["weights"]), f0["p"], f0["k"], config.LEAF_SIZE)
strong = np.argsort(-np.abs(correlations(X, y)))
rows = curve(A, B[:300], strong, f0["p"], f0["k"], config.LEAF_SIZE)

z = make_scaler("zscore").fit(X[train])
ours = KNNClassifier(f0["k"], f0["p"], 0).fit(z.transform(X[train]), y[train]).predict(z.transform(X[test]))
theirs = KNeighborsClassifier(f0["k"], weights="distance", p=f0["p"], algorithm="brute")
same = float(np.mean(ours == theirs.fit(z.transform(X[train]), y[train]).predict(z.transform(X[test]))))

figures = config.REPORTS / "figures"
figures.mkdir(parents=True, exist_ok=True)
fig_k_curve(f0["table"], f0["scaling"], f0["p"], figures / "k_curve.png")
fig_lines([r["features"] for r in rows], {"k-d tree": [r["share"] for r in rows]},
          "features kept", "share of wines checked", figures / "pruning.png")
h = f0["net_history"]
fig_lines(list(range(1, len(h) + 1)), {"train loss": [r["train_loss"] for r in h],
                                         "validation loss": [r["val_loss"] for r in h]},
          "epoch", "weighted cross-entropy", figures / "network_curves.png")
info = {"wines": len(y), "duplicates": wines.duplicates()["duplicates"], "minutes": minutes}
extra = {"optimistic": optimistic(X, y, config), "kd": kd, "curve": rows, "sklearn": same,
         "by_type": evals.by_type(weighted_ids)}
write_report(config.REPORTS / "evaluation.md", info, results, folds, extra, config.FEATURES)
f1, f1s = mean_std(results["knn-weighted"], "macro_f1")
summary = {"macro_f1": f1, "macro_f1_std": f1s, "recall_high": mean_std(results["knn-weighted"], "recall_high")[0],
           "accuracy": mean_std(results["knn-weighted"], "accuracy")[0],
           "mlp_macro_f1": mean_std(results["mlp"], "macro_f1")[0]}
(config.REPORTS / "last_eval.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")
print(f"k-NN macro-F1 {f1:.3f} ± {f1s:.3f}; wrote reports/evaluation.md ({minutes:.1f} min)")
