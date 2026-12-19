"""Stage 5: does the model make more mistakes for one group? And what happens without sex, age and
marriage in the model?  python check_fairness.py  ->  reports/fairness.md"""
import config
from ml.charts import table
from ml.fairness import by_group, gap, groups_of
from ml.metrics import auc
from ml.pipeline import Data, default_settings, train_both

data = Data(config)
y, te = data.y, data.test
groups = groups_of(data.X[te], config.FIELDS, config)
out = ["# CreditDefault - fairness", "", "Every number is on the test customers, at each model's threshold.", ""]
summary = []
for sensitive in (True, False):
    run = train_both(data, config, {**default_settings(config), "sensitive": sensitive})
    model = run[run["main"]]
    p, t = model.predict_proba(run["Z"][te]), run["threshold"]
    title = "with sex, age and marriage" if sensitive else "without sex, age and marriage"
    out += [f"## {title} - main model {run['main']}, threshold {t:.2f}, test AUC {auc(y[te], p):.4f}", ""]
    for name, g in groups.items():
        rows = by_group(y[te], p, g, t)
        out += [f"### By {name}", "", table(["group", "customers", "real default rate", "AUC", "called",
                                             "payers called (FPR)", "defaulters missed (FNR)"],
                [[r["group"], r["n"], f"{r['rate']:.1%}", f"{r['auc']:.3f}", f"{r['called']:.1%}",
                  f"{r['fpr']:.1%}", f"{r['fnr']:.1%}"] for r in rows]), ""]
        summary.append([title, name, f"{gap(rows, 'fpr'):.1%}", f"{gap(rows, 'fnr'):.1%}", f"{gap(rows, 'auc'):.3f}"])
    summary.append([title, "test AUC", f"{auc(y[te], p):.4f}", "", ""])
out += ["## The gaps (the biggest group minus the smallest)", "",
        table(["model", "by", "FPR gap", "FNR gap", "AUC gap"], summary), ""]
(config.REPORTS / "fairness.md").write_text("\n".join(out), encoding="utf-8")
print("\n".join(out))
