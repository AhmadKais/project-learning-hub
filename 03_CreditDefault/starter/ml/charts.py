"""Pictures for the reports. Figure without pyplot, so no window opens."""
from matplotlib.figure import Figure

from ml.metrics import roc_curve


def save(fig, path):
    fig.tight_layout()
    fig.savefig(path, dpi=110)


def roc(curves, path):
    """curves: name -> (y, p)."""
    fig = Figure(figsize=(4.8, 4.4))
    ax = fig.add_subplot()
    ax.plot([0, 1], [0, 1], "--", color="gray", label="guessing")
    for name, (y, p) in curves.items():
        fpr, tpr = roc_curve(y, p)
        ax.plot(fpr, tpr, label=name)
    ax.set_xlabel("payers we call (false positive rate)")
    ax.set_ylabel("defaulters we find (recall)")
    ax.legend()
    save(fig, path)


def cost_curve(table, chosen, path):
    fig = Figure(figsize=(6, 3.4))
    ax = fig.add_subplot()
    ax.plot([t for t, _ in table], [c for _, c in table])
    ax.axvline(chosen, color="gray", linestyle="--", label=f"chosen {chosen:.2f}")
    ax.set_xlabel("threshold")
    ax.set_ylabel("cost on the validation customers")
    ax.legend()
    save(fig, path)


def learning_curves(rows, path, title):
    fig = Figure(figsize=(8, 3.2))
    left, right = fig.add_subplot(1, 2, 1), fig.add_subplot(1, 2, 2)
    epochs = [r["epoch"] for r in rows]
    for key, ax in (("loss", left), ("auc", right)):
        ax.plot(epochs, [r["train_" + key] for r in rows], label="train")
        ax.plot(epochs, [r["val_" + key] for r in rows], label="validation")
        ax.set_xlabel("epoch")
        ax.set_ylabel(key)
        ax.legend()
    fig.suptitle(title, fontsize=9)
    save(fig, path)


def table(header, rows):
    """A markdown table."""
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    lines += ["| " + " | ".join(str(x) for x in r) + " |" for r in rows]
    return "\n".join(lines)
