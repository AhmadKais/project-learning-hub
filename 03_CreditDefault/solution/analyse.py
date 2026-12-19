"""Stage 1: look at the data before any model.  python analyse.py  ->  reports/analysis.md"""
import numpy as np
from matplotlib.figure import Figure

import config
from ml.charts import save, table
from ml.fairness import age_band
from ml.loader import read_customers
from ml.preprocess import signed_log

config.REPORTS.mkdir(exist_ok=True)
ids, X, y, errors = read_customers(config.DATA_CSV, config.FIELDS)
col = {f: X[:, i] for i, f in enumerate(config.FIELDS)}
out = ["# CreditDefault - the data", "",
       f"- {len(y):,} customers, {len(errors)} bad rows, {len(config.FIELDS)} fields",
       f"- {y.sum():,} did not pay next month: **{y.mean():.1%}**. "
       f"'Everyone pays' is right {1 - y.mean():.1%} of the time.",
       f"- {int(np.sum(col['BILL_AMT1'] < 0))} customers have a negative bill this month (a credit).", ""]


def rate_table(title, labels):
    rows = [[g, int(np.sum(labels == g)), f"{y[labels == g].mean():.1%}"] for g in sorted(set(labels))]
    return [f"## Default rate by {title}", "", table([title, "customers", "default rate"], rows), ""]


edu = np.array([config.EDUCATION.get(int(e), "other") for e in col["EDUCATION"]])
out += rate_table("education", edu)
out += rate_table("age", np.array([age_band(a) for a in col["AGE"]]))
out += rate_table("sex", np.where(col["SEX"] == 2, "female", "male"))
pay0 = np.clip(col["PAY_0"], -2, 3).astype(int)
out += rate_table("status this month (PAY_0: -2/-1/0 = no delay, 3 = 3 or more months late)", pay0)
out += ["The status of this month says the most: two months late, and 69% of the customers do not pay.", ""]

pay = np.column_stack([col[c] for c in config.PAY_COLS])
growing = pay[:, 0] > pay[:, 1:].mean(axis=1)
out += [f"Late payments growing (this month later than the 5 before): {growing.mean():.1%} of the customers, "
        f"default rate {y[growing].mean():.1%} against {y[~growing].mean():.1%}.", ""]

fig = Figure(figsize=(8, 3))
for i, (values, title) in enumerate([(col["BILL_AMT1"], "bill this month"),
                                     (signed_log(col["BILL_AMT1"]), "sign(x) log(1 + |x|)")]):
    ax = fig.add_subplot(1, 2, i + 1)
    ax.hist(values, bins=60, color="#3a6ea5")
    ax.set_title(title, fontsize=9)
save(fig, config.REPORTS / "bill_log.png")
corr = [(f, np.corrcoef(col[f], y)[0, 1]) for f in config.FIELDS]
corr.sort(key=lambda kv: -abs(kv[1]))
out += ["## The fields that move with default the most (correlation)", "",
        table(["field", "correlation"], [[f, f"{c:+.3f}"] for f, c in corr[:8]]), "",
        "![](bill_log.png)"]
(config.REPORTS / "analysis.md").write_text("\n".join(out) + "\n", encoding="utf-8")
print("\n".join(out))
