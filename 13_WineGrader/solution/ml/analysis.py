"""The data chapter: class shares, histograms, correlations, red against white."""
import numpy as np
from matplotlib.figure import Figure


def correlations(X, quality):
    return np.array([np.corrcoef(X[:, i], quality)[0, 1] for i in range(X.shape[1])])


def fig_histograms(X, y, features, path):
    fig = Figure(figsize=(12, 8))
    for i, name in enumerate(features):
        ax = fig.add_subplot(3, 4, i + 1)
        for c, colour in zip(range(3), ["#b03a2e", "#b9770e", "#1e8449"]):
            ax.hist(X[y == c, i], bins=30, alpha=0.5, color=colour, density=True)
        ax.set_title(name, fontsize=9)
    fig.legend(["low", "medium", "high"], loc="lower center", ncol=3)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(path, dpi=90)


def fig_correlation(X, features, path):
    fig = Figure(figsize=(7, 6))
    ax = fig.add_subplot(111)
    m = ax.imshow(np.corrcoef(X.T), cmap="RdBu_r", vmin=-1, vmax=1)
    ax.set_xticks(range(len(features)), features, rotation=90, fontsize=8)
    ax.set_yticks(range(len(features)), features, fontsize=8)
    fig.colorbar(m)
    fig.tight_layout()
    fig.savefig(path, dpi=90)


def fig_bars(names, values, title, path):
    fig = Figure(figsize=(6, 3.6))
    ax = fig.add_subplot(111)
    ax.barh(names, values, color=["#1e8449" if v > 0 else "#b03a2e" for v in values])
    ax.axvline(0, color="grey", lw=0.8)
    ax.set_title(title)
    ax.invert_yaxis()
    fig.tight_layout()
    fig.savefig(path, dpi=90)
