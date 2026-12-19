"""Write reports/evaluation.md and its figures. Figures are made without pyplot, so no window opens."""
from matplotlib.figure import Figure

from ml.evaluation import MODELS, mean_std


def fig_k_curve(table, scaling, p, path):
    fig = Figure(figsize=(6, 3.4))
    ax = fig.add_subplot(111)
    for alpha in sorted({r["alpha"] for r in table}):
        rows = [r for r in table if r["scaling"] == scaling and r["p"] == p and r["alpha"] == alpha]
        ax.plot([r["k"] for r in rows], [r["macro_f1"] for r in rows], "o-", label=f"alpha = {alpha}")
    ax.set_xlabel("k")
    ax.set_ylabel("macro-F1 (inner CV)")
    ax.set_title(f"{scaling}, p = {p}")
    ax.legend()
    fig.tight_layout()
    fig.savefig(path, dpi=110)


def fig_lines(xs, series, xlabel, ylabel, path):
    fig = Figure(figsize=(6, 3.4))
    ax = fig.add_subplot(111)
    for name, ys in series.items():
        ax.plot(xs[:len(ys)], ys, "o-" if len(xs) < 20 else "-", label=name)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.legend()
    fig.tight_layout()
    fig.savefig(path, dpi=110)


def model_table(results):
    lines = ["| model | macro-F1 | accuracy | recall (high) | µs per wine |", "|---|---|---|---|---|"]
    for m in MODELS:
        f1, f1s = mean_std(results[m], "macro_f1")
        acc, accs = mean_std(results[m], "accuracy")
        rh, rhs = mean_std(results[m], "recall_high")
        ms = mean_std(results[m], "ms")[0]
        lines.append(f"| {m} | {f1:.3f} ± {f1s:.3f} | {acc:.3f} ± {accs:.3f} | {rh:.3f} ± {rhs:.3f} "
                     f"| {ms * 1000:.1f} |")
    return lines


def write_report(path, info, results, folds, extra, features):
    L = ["# WineGrader - evaluation", "", f"{info['wines']} wines after removing {info['duplicates']} "
         f"exact copies. Nested cross-validation, {len(folds)} outer folds x 5 inner folds, "
         f"{info['minutes']:.1f} minutes.", "", "## The models on the same folds", ""]
    L += model_table(results)
    L += ["", f"Not nested (settings chosen on the reported folds): macro-F1 {extra['optimistic']:.3f} - "
          f"nested: {mean_std(results['knn-weighted'], 'macro_f1')[0]:.3f}.", "",
          "## What every outer fold chose", "",
          "| fold | scaling | p | alpha | k | network | weights changed |", "|---|---|---|---|---|---|---|"]
    for f in folds:
        changed = ", ".join(f"{n} x{w:g}" for n, w in zip(features, f["weights"]) if w != 1) or "none"
        L.append(f"| {f['fold']} | {f['scaling']} | {f['p']} | {f['alpha']} | {f['k']} | "
                 f"H={f['hidden']} lr={f['lr']} dropout={f['dropout']} | {changed} |")
    cm = sum_confusion(results["knn-weighted"])
    L += ["", "## k-NN with learned weights: the confusion matrix (all 5 test folds)", "",
          "| true \\ predicted | low | medium | high |", "|---|---|---|---|"]
    L += [f"| {g} | " + " | ".join(str(v) for v in row) + " |" for g, row in zip(["low", "medium", "high"], cm)]
    L += ["", "## Red and white", "", "| type | wines | accuracy |", "|---|---|---|"]
    L += [f"| {'red' if r['is_red'] else 'white'} | {r['n']} | {r['acc']} |" for r in extra["by_type"]]
    kd = extra["kd"]
    L += ["", "## Does the k-d tree pay?", "",
          f"Same neighbours as the linear search: {kd['same']} of {kd['queries']} queries.", "",
          "| index | distances per query | median ms |", "|---|---|---|",
          f"| linear | {kd['linear_calcs']:.0f} | {kd['linear_ms']:.2f} |",
          f"| k-d tree | {kd['tree_calcs']:.0f} | {kd['tree_ms']:.2f} |", "",
          "| features kept | share of the wines the tree looks at |", "|---|---|"]
    L += [f"| {r['features']} | {r['share']:.1%} |" for r in extra["curve"]]
    L += ["", f"scikit-learn KNeighborsClassifier, same k and p, uniform weights: {extra['sklearn']:.1%} "
          "of the predictions are the same.", "", "![k](figures/k_curve.png)", "",
          "![pruning](figures/pruning.png)", "", "![network](figures/network_curves.png)", ""]
    path.write_text("\n".join(L), encoding="utf-8")


def sum_confusion(rows):
    total = [[0] * 3 for _ in range(3)]
    for r in rows:
        for i in range(3):
            for j in range(3):
                total[i][j] += r["confusion"][i][j]
    return total
