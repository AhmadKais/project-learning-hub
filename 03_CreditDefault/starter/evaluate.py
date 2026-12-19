"""Stages 4-5: tune both models on the validation customers, trend features or not, choose the threshold
by cost, then open the test customers ONCE.  python evaluate.py  (about 3 minutes)  ->  reports/results.md"""
import time

import numpy as np

import config
from ml import charts
from ml.callbacks import HistoryLogger
from ml.metrics import auc, report
from ml.models import EveryonePays
from ml.pipeline import Data, train_both
from ml.threshold import ThresholdPicker, call_everyone_cost, call_nobody_cost
from ml.tuning import grid_logistic, grid_network

R = config.REPORTS
R.mkdir(exist_ok=True)
data = Data(config)
y, tr, va, te = data.y, data.train, data.val, data.test
out = ["# CreditDefault - results", "", f"{len(y):,} customers, default rate {y.mean():.1%}; "
       f"train {len(tr):,}, validation {len(va):,}, test {len(te):,} (random, seed {config.SEED})", ""]

start = time.time()
pre, Z = data.features(config, trend=True, sensitive=config.USE_SENSITIVE)
best_log, log_rows = grid_logistic(Z[tr], y[tr], Z[va], y[va], config)
best_net, net_rows = grid_network(Z[tr], y[tr], Z[va], y[va], config)
out += [f"## Tuning on the validation customers ({time.time() - start:.0f} s)", "",
        charts.table(["lr", "lambda", "best epoch", "val AUC"],
                     [[r["lr"], r["lam"], r["epoch"], f"{r['val_auc']:.4f}"] for r in log_rows]), "",
        charts.table(["hidden", "lr", "best epoch", "val AUC"],
                     [[r["hidden"], r["lr"], r["epoch"], f"{r['val_auc']:.4f}"] for r in net_rows]), ""]

settings = {"sensitive": config.USE_SENSITIVE, "lr": best_log["lr"], "lam": best_log["lam"],
            "hidden": best_net["hidden"], "net_lr": best_net["lr"]}
rows, runs = [], {}
for trend in (False, True):
    log_hist, net_hist = HistoryLogger(), HistoryLogger()
    runs[trend] = train_both(data, config, {**settings, "trend": trend}, [log_hist], [net_hist])
    runs[trend]["history"] = (log_hist.rows, net_hist.rows)
    rows.append(["with" if trend else "without", f"{runs[trend]['val']['logistic']:.4f}",
                 f"{runs[trend]['val']['network']:.4f}"])
trend = runs[True]["val"]["logistic"] > runs[False]["val"]["logistic"]
run = runs[trend]
out += ["## Trend features (made by hand) against the hidden layer", "",
        charts.table(["trend features", "logistic val AUC", "network val AUC"], rows), "",
        f"Chosen: {'with' if trend else 'without'} trend features. Main model: **{run['main']}** "
        f"(the network must be {config.CLEARLY_BETTER} AUC better to be the main model).", ""]
charts.learning_curves(run["history"][0], R / "curves_logistic.png", "logistic regression")
charts.learning_curves(run["history"][1], R / "curves_network.png", "the small network")

Z, t = run["Z"], run["threshold"]
picker = ThresholdPicker(config.CALL_COST, config.MISS_COST)
main_model = run[run["main"]]
table = picker.table(y[va], main_model.predict_proba(Z[va]))
charts.cost_curve(table, t, R / "cost.png")
out += [f"## The threshold (a call costs {config.CALL_COST}, a missed default {config.MISS_COST})", "",
        f"On the validation customers: threshold **{t:.2f}**, "
        f"cost {picker.cost(y[va], main_model.predict_proba(Z[va]), t):,}"
        f" - call everyone {call_everyone_cost(y[va], config.CALL_COST):,}, call nobody "
        f"{call_nobody_cost(y[va], config.MISS_COST):,}.", "", "Other prices give other thresholds:", ""]
ratio_rows = []
for call, miss in [(10, 20), (10, 50), (10, 100), (10, 1000)]:
    p_val = main_model.predict_proba(Z[va])
    tt = ThresholdPicker(call, miss).pick(y[va], p_val)
    ratio_rows.append([call, miss, f"{tt:.2f}", f"{np.mean(p_val >= tt):.0%}"])
out += [charts.table(["call", "missed default", "threshold", "customers called"], ratio_rows), "", "![](cost.png)", ""]

models = {"everyone pays": EveryonePays(y[tr].mean()), "logistic": run["logistic"], "network": run["network"]}
rows = []
for name, m in models.items():
    p = m.predict_proba(Z[te])
    own = picker.pick(y[va], m.predict_proba(Z[va]))       # every model gets its own threshold
    for th in ([0.5] if name == "everyone pays" else [0.5, own]):
        r = report(y[te], p, th)
        rows.append([name, f"{th:.2f}", f"{r['auc']:.4f}", f"{r['accuracy']:.1%}", f"{r['precision']:.1%}",
                     f"{r['recall']:.1%}", r["called"]])
out += ["## The test customers - opened once", "",
        charts.table(["model", "threshold", "AUC", "accuracy", "precision", "recall", "called"], rows), "",
        "(the second threshold of each model is its cheapest one on the validation customers)", "",
        "Targets: logistic AUC >= 0.74, network AUC >= 0.76.", "", "![](roc.png)", ""]
charts.roc({n: (y[te], m.predict_proba(Z[te])) for n, m in models.items() if n != "everyone pays"}, R / "roc.png")

top = int(config.RISK_LIST_PART * len(te))
lists = [set(np.argsort(-run[n].predict_proba(Z[te]))[:top]) for n in ("logistic", "network")]
out += [f"The top 10% lists of the two models share {len(lists[0] & lists[1]) / top:.0%} of their customers.", ""]
try:
    from sklearn.linear_model import LogisticRegression
    sk = LogisticRegression(C=1e6, max_iter=5000).fit(Z[tr], y[tr])
    sk_auc = auc(y[te], sk.predict_proba(Z[te])[:, 1])
    out += [f"scikit-learn's logistic regression, same features: test AUC {sk_auc:.4f}", ""]
except ImportError:
    out += ["(scikit-learn is not installed - the comparison is skipped)", ""]
(R / "results.md").write_text("\n".join(out), encoding="utf-8")
print("\n".join(out))
