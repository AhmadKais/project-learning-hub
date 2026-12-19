"""Does the model make more mistakes for one group of customers?"""
import numpy as np

from ml.metrics import auc, confusion


def age_band(age):
    return "21-29" if age < 30 else "30-39" if age < 40 else "40-49" if age < 50 else "50+"


def groups_of(X, fields, cfg):
    """Every customer's sex, age band and marital status, in words."""
    sex = np.where(X[:, fields.index("SEX")] == 2, "female", "male")
    age = np.array([age_band(a) for a in X[:, fields.index("AGE")]])
    marriage = np.array([cfg.MARRIAGE.get(int(m), "other") for m in X[:, fields.index("MARRIAGE")]])
    return {"sex": sex, "age": age, "marriage": marriage}


def by_group(y, p, groups, t):
    """For every group: how many, the real default rate, AUC, the share we call, and the two kinds of
    mistakes - payers we bother (false positive rate) and defaulters we miss (false negative rate)."""
    rows = []
    for g in sorted(set(groups)):
        inside = groups == g
        tp, fp, fn, tn = confusion(y[inside], p[inside], t)
        rows.append({"group": g, "n": int(inside.sum()), "rate": float(y[inside].mean()),
                     "auc": auc(y[inside], p[inside]), "called": (tp + fp) / inside.sum(),
                     "fpr": fp / (fp + tn) if fp + tn else 0.0, "fnr": fn / (fn + tp) if fn + tp else 0.0})
    return rows


def gap(rows, key):
    values = [r[key] for r in rows]
    return max(values) - min(values)
