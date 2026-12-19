"""Pictures for the reports. Figure without pyplot, so no window opens."""
from matplotlib.figure import Figure


def save(fig, path):
    fig.tight_layout()
    fig.savefig(path, dpi=110)


def learning_curve(rows, best_epoch, path):
    fig = Figure(figsize=(6.5, 3.6))
    ax = fig.add_subplot()
    ax.plot([r["epoch"] for r in rows], [r["train_loss"] for r in rows], label="train (1995-2015)")
    ax.plot([r["epoch"] for r in rows], [r["val_loss"] for r in rows], label="validation (2016-2019)")
    ax.axvline(best_epoch, color="gray", linestyle="--", label=f"best epoch {best_epoch}")
    ax.set_xlabel("epoch")
    ax.set_ylabel("log loss")
    ax.legend()
    save(fig, path)


def calibration(rows, path, title="p(home win) - predicted against what happened"):
    fig = Figure(figsize=(4.8, 4.4))
    ax = fig.add_subplot()
    ax.plot([0, 1], [0, 1], color="gray", linestyle="--", label="perfect")
    ax.plot([r["predicted"] for r in rows], [r["actual"] for r in rows], "o-", label="our model")
    ax.set_xlabel("predicted")
    ax.set_ylabel("actual share of home wins")
    ax.set_title(title, fontsize=9)
    ax.legend()
    save(fig, path)


def ratings_over_time(history, path):
    """history: team -> list of (date, rating)."""
    fig = Figure(figsize=(7.5, 3.8))
    ax = fig.add_subplot()
    for team, rows in history.items():
        ax.plot([int(d[:4]) + int(d[5:7]) / 12 for d, _ in rows], [r for _, r in rows], label=team, linewidth=1)
    ax.set_ylabel("Elo rating")
    ax.legend(fontsize=7, ncol=4)
    save(fig, path)


def grid(table, ks, hs, path):
    fig = Figure(figsize=(5, 3.4))
    ax = fig.add_subplot()
    same = {(r["k"], r["h"]): r["val_loss"] for r in table if r["importance"] == "same K"}
    for h in hs:
        ax.plot(ks, [same[(k, h)] for k in ks], "o-", label=f"H = {h}")
    ax.set_xlabel("K")
    ax.set_ylabel("validation log loss")
    ax.legend(fontsize=8)
    save(fig, path)


def table(header, rows):
    """A markdown table."""
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    lines += ["| " + " | ".join(str(x) for x in r) + " |" for r in rows]
    return "\n".join(lines)
