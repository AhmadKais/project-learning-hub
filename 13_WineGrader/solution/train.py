"""Machine A: the final model on all the wines, then the bundle in bundles/current.
python train.py     (about a minute)"""
import json
import time

import config
from data_access.db import Database
from data_access.eval_repository import EvaluationRepository
from data_access.wine_repository import WineRepository
from ml.bundle import save_bundle
from ml.callbacks import Checkpoint, HistoryLogger
from ml.scaler import make_scaler
from ml.tuning import tune_knn
from ml.weights import learn_weights

db = Database.get(config.TRAIN_DB)
ids, X, y = WineRepository(db).training_set()
if len(X) == 0:
    raise SystemExit("no wines - run import_data.py first")
start = time.time()
best, table = tune_knn(X, y, config, config.SEED)
print(f"tuning: {len(table)} settings -> {best['scaling']}, p = {best['p']}, alpha = {best['alpha']}, "
      f"k = {best['k']} (inner macro-F1 {best['macro_f1']:.3f}, recall of high {best['recall_high']:.3f})")
scaler = make_scaler(best["scaling"]).fit(X)
Xs = scaler.transform(X)
log = HistoryLogger(lambda r: print(f"  round {r['step']}: macro-F1 {r['score']:.4f}"))
keep = Checkpoint("score", "max")
w, score = learn_weights(Xs, y, best["k"], best["p"], best["alpha"], config, [log, keep], config.SEED)
w = keep.state
print("weights:", ", ".join(f"{n} {v:g}" for n, v in zip(config.FEATURES, w) if v != 1) or "all 1")

evals = EvaluationRepository(db)
result = {"accuracy": 0.0, "macro_f1": keep.best, "recall_high": best["recall_high"], "confusion": [[0] * 3] * 3}
eid = evals.add("final-train", "knn", -1, result, best, config.SERVER_INDEX)
for row in log.rows:
    evals.add_weights(eid, config.FEATURES, row["weights"], row["step"])
last = config.REPORTS / "last_eval.json"
results = json.loads(last.read_text()) if last.exists() else {}
save_bundle(config.BUNDLE_DIR, scaler, Xs, y, ids, best, w, config, results)
print(f"wrote {config.BUNDLE_DIR} ({len(y)} wines, {time.time() - start:.0f} s) - now: python deploy.py ADMIN_KEY")
