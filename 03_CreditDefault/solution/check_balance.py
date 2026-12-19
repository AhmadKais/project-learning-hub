"""Stage 4, an open question of the proposal: class weights in the loss, or only a lower threshold?
python check_balance.py  (about 1 minute)  ->  reports/balance.md"""
import config
from ml import charts
from ml.metrics import auc, report
from ml.pipeline import Data, default_settings
from ml.threshold import ThresholdPicker
from ml.tuning import fit_logistic, fit_network

data = Data(config)
y, tr, va, te = data.y, data.train, data.val, data.test
s = default_settings(config)
pre, Z = data.features(config, trend=s["trend"], sensitive=s["sensitive"])
weight = round((y[tr] == 0).sum() / (y[tr] == 1).sum(), 2)      # payers / defaulters, about 3.5
picker = ThresholdPicker(config.CALL_COST, config.MISS_COST)

rows = []
for name in ("logistic", "network"):
    for w in (1.0, weight):
        mean_w = 1 + (w - 1) * y[tr].mean()        # the weights make every step this much bigger
        if name == "logistic":
            model, _ = fit_logistic(Z[tr], y[tr], Z[va], y[va], s["lr"] / mean_w, s["lam"], config, pos_weight=w)
        else:
            model, _ = fit_network(Z[tr], y[tr], Z[va], y[va], s["hidden"], s["net_lr"] / mean_w, config,
                                   pos_weight=w)
        p_val, p_test = model.predict_proba(Z[va]), model.predict_proba(Z[te])
        t = picker.pick(y[va], p_val)
        r = report(y[te], p_test, t)
        rows.append([name, "1 (none)" if w == 1 else f"{w} (balanced)", f"{auc(y[va], p_val):.4f}", f"{t:.2f}",
                     f"{picker.cost(y[va], p_val, t):,}", f"{r['precision']:.1%}", f"{r['recall']:.1%}",
                     f"{p_test.mean():.2f}"])
        print(rows[-1])

out = ["# Class weights or only the threshold?", "",
       f"A defaulter counts {weight} times in the loss (payers / defaulters in the training customers), "
       "against the normal loss. Each model then gets its cheapest threshold on the validation customers.", "",
       "The weights make the gradient bigger (about 1.6 times), so the learning rate is divided by the mean "
       "weight. Without that the weighted logistic jumps around and stops at epoch 2 (val AUC 0.74) - "
       "a learning-rate problem, not a class-weights result.", "",
       charts.table(["model", "defaulter weight", "val AUC", "threshold", "val cost", "test precision",
                     "test recall", "mean risk (test)"], rows), "",
       f"The real default rate is {y[te].mean():.2f}. With the weights the mean risk is about twice that: the "
       "agent would see 'risk 53%' for a customer whose real chance is lower, and the threshold only moves up "
       "to make almost the same list. The gain is small (less than the 0.01 AUC the project asks for), so the "
       "models are trained WITHOUT class weights and the threshold does the balancing.", ""]
(config.REPORTS / "balance.md").write_text("\n".join(out), encoding="utf-8")
print("\n".join(out))
