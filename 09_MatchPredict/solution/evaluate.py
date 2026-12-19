"""Stages 4-5: choose K and H, compare with the baselines, open the test years ONCE, calibration,
and time the simulation.  python evaluate.py  (about 2 minutes)  ->  reports/results.md"""
import json
import time

import numpy as np

import config
from ml import charts
from ml.bundle import load_bundle, save_bundle
from ml.callbacks import HistoryLogger
from ml.evaluator import by_group, calibration, report
from ml.matches import kind
from ml.pipeline import Data, all_models, importance_of, train_model
from ml.predictor import Predictor
from ml.simulator import TournamentSimulator
from ml.tuning import grid_elo, grid_lr, gaps

R = config.REPORTS
R.mkdir(exist_ok=True)
data = Data(config)
y, tr, va, te = data.y, data.train, data.val, data.test
out = ["# MatchPredict - results", ""]

start = time.time()
best, table = grid_elo(data.matches, y, tr, va, config)
imp = importance_of(best["importance"], config)
best_lr, lr_rows = grid_lr(gaps(data.matches, best["k"], best["h"], config.START_RATING, imp), y, tr, va, config)
rows = sorted(table, key=lambda r: r["val_loss"])
out += [f"## Tuning on the validation years ({time.time() - start:.0f} s)", "",
        charts.table(["K", "H", "K by importance?", "validation log loss"],
                     [[r["k"], r["h"], r["importance"], f"{r['val_loss']:.4f}"] for r in rows[:8] + rows[-3:]]),
        "", "(the 8 best and the 3 worst of 40)", "",
        "Learning rate: " + ", ".join(f"{r['lr']} -> {r['val_loss']:.5f}" for r in lr_rows), "",
        f"Chosen: K = {best['k']}, H = {best['h']}, {best['importance']}, lr = {best_lr['lr']}", "",
        "![](grid.png)", ""]
charts.grid(table, config.KS, config.HS, R / "grid.png")

log = HistoryLogger()
rater, model, d = train_model(data, best["k"], best["h"], imp, best_lr["lr"], config, [log])
charts.learning_curve(log.rows, model.stopper.best_epoch, R / "learning_curve.png")
models = all_models(data, d, model)
rows = []
for name, m in models.items():
    v, t = report(m.predict_proba(d[va]), y[va]), report(m.predict_proba(d[te]), y[te])
    rows.append([name, f"{v['log_loss']:.4f}", f"{t['log_loss']:.4f}", f"{t['brier']:.4f}", f"{t['accuracy']:.1%}"])
p = model.predict_proba(d[te])
test = report(p, y[te])
out += ["## The test years (2020 on) - opened once", "",
        charts.table(["model", "val log loss", "test log loss", "test Brier", "test accuracy"], rows), "",
        f"Targets: log loss <= 0.90 -> {test['log_loss']:.4f}; accuracy >= 57% -> {test['accuracy']:.1%}", "",
        f"W = {np.round(model.net.W, 3).tolist()}, b = {np.round(model.net.b, 3).tolist()}, "
        f"best epoch {model.stopper.best_epoch}", "", "![](learning_curve.png)", ""]

cal = calibration(p[:, 0], y[te] == 0)
charts.calibration(cal, R / "calibration.png")
out += ["## Calibration (test years)", "", charts.table(["p(home) bin", "matches", "predicted", "actual"],
        [[r["bin"], r["n"], f"{r['predicted']:.3f}", f"{r['actual']:.3f}"] for r in cal]), "",
        "![](calibration.png)", ""]
test_matches = [data.matches[i] for i in te]
for title, groups in [("continent of the home team", [data.continents.get(m.home, "unknown") for m in test_matches]),
                      ("friendly or not", ["friendly" if kind(m.tournament) == "Friendly" else "tournament"
                                           for m in test_matches])]:
    g = by_group(p, y[te], groups)
    out += [f"### By {title}", "", charts.table(["group", "matches", "log loss", "accuracy"],
            [[k, v["n"], f"{v['log_loss']:.4f}", f"{v['accuracy']:.1%}"] for k, v in g.items()]), ""]

top = [t for t, _ in rater.top(5)] + ["Israel"]
history = []
train_model(data, best["k"], best["h"], imp, best_lr["lr"], config, history=history)
since = {t: [(dt, r) for team, dt, r in history if team == t and dt >= "1990"] for t in top}
charts.ratings_over_time(since, R / "ratings.png")
out += ["## Today's top 10", "", charts.table(["team", "rating"], [[t, round(r)] for t, r in rater.top(10)]),
        "", f"Israel: {rater.rating('Israel'):.0f}", "", "![](ratings.png)", ""]

before = Data(config, until="2022-11-20")
r22, m22, _ = train_model(before, best["k"], best["h"], imp, best_lr["lr"], config)
groups = json.loads((config.ROOT / "data" / "worldcup_2022.json").read_text(encoding="utf-8"))["groups"]
sim = TournamentSimulator(lambda h, a: m22.predict_proba([r22.diff(h, a, True)])[0], groups)
start = time.time()
chances = sim.run(config.SIM_RUNS, config.SEED)
sim_time = time.time() - start
out += [f"## World Cup 2022 with the ratings from the day before it ({config.SIM_RUNS:,} runs, {sim_time:.1f} s)", "",
        charts.table(["team", "chance to win"], [[t, f"{c:.1%}"] for t, c in list(chances.items())[:8]]), "",
        f"Argentina won it. Our chance for Argentina: {chances['Argentina']:.1%}", ""]

save_bundle(config.BUNDLE_DIR, rater, model.net, config, data.continents,
            {"test_logloss": round(test["log_loss"], 4), "accuracy": round(test["accuracy"], 4)})
predictor = Predictor(load_bundle(config.BUNDLE_DIR)[0])
start = time.perf_counter()
for _ in range(1000):
    predictor.predict("Israel", "Norway", False)
out += [f"One prediction: {(time.perf_counter() - start):.3f} ms (target < 10 ms). "
        f"Israel - Norway at home: {predictor.predict('Israel', 'Norway', False)}", ""]
(R / "results.md").write_text("\n".join(out), encoding="utf-8")
print("\n".join(out))
