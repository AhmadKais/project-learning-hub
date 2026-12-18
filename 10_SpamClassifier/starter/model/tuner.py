"""Grid search inside 5-fold cross-validation. Best = highest mean F1."""
from model.comparator import ModelComparator


def grid(cfg):
    for alpha in [0.01, 0.1, 0.5, 1.0]:
        for vocab in [2000, 5000, 10000]:
            yield "naive_bayes", {"alpha": alpha}, vocab
    for lr in [0.1, 0.5, 2.0]:
        for lam in [1e-5, 1e-4, 1e-3]:
            yield "logreg", {"lr": lr, "lam": lam}, cfg["features"]["vocab_size"]


def tune(cfg, texts, y, on_trial_end=None):
    comparator = ModelComparator(cfg)
    rows = []
    for name, changes, vocab in grid(cfg):
        params = dict(cfg["models"], **changes)
        f1_mean, f1_std = comparator.cross_validate(texts, y, (name,), params, vocab)[name]["f1"]
        row = {"model": name, "params": changes, "vocab": vocab, "f1": f1_mean, "std": f1_std}
        rows.append(row)
        if on_trial_end:
            on_trial_end(row)
    best = {}
    for name in ("naive_bayes", "logreg"):
        mine = [r for r in rows if r["model"] == name]
        # on a tie (0.001) take the smaller vocabulary / the stronger L2
        top = max(r["f1"] for r in mine)
        close = [r for r in mine if top - r["f1"] < 0.001]
        best[name] = min(close, key=lambda r: (r["vocab"], -r["params"].get("lam", 0)))
    return rows, best
