"""Machine A: the data chapter of the book - reports/analysis.md and reports/figures/."""
import numpy as np

import config
from data_access.db import Database
from data_access.wine_repository import WineRepository
from ml.analysis import correlations, fig_bars, fig_correlation, fig_histograms

repo = WineRepository(Database.get(config.TRAIN_DB))
ids, X, y = repo.training_set()
figures = config.REPORTS / "figures"
figures.mkdir(parents=True, exist_ok=True)
quality = np.array([r["quality"] for r in repo.db.read(
    "SELECT quality FROM wines WHERE dup_of IS NULL AND approved = 1 ORDER BY id")])
corr = correlations(X[:, :11], quality)
order = np.argsort(-np.abs(corr))
fig_histograms(X, y, config.FEATURES, figures / "histograms.png")
fig_correlation(X, config.FEATURES, figures / "correlation.png")
fig_bars([config.FEATURES[i] for i in order], corr[order], "correlation with quality", figures / "quality_corr.png")
red = X[:, 11] == 1
L = ["# WineGrader - the data", "", f"{len(X)} wines (copies removed): {red.sum()} red, {(~red).sum()} white.",
     "", "| grade | wines | share | red | white |", "|---|---|---|---|---|"]
for c, g in enumerate(config.GRADES):
    L.append(f"| {g} | {(y == c).sum()} | {(y == c).mean():.1%} | {(y[red] == c).sum()} | {(y[~red] == c).sum()} |")
dups = repo.duplicates()
L += ["", f"Exact copies in the original files: {dups['duplicates']} ({dups['pct']}%).", "",
      "| feature | mean red | mean white | correlation with quality |", "|---|---|---|---|"]
for i in order:
    L.append(f"| {config.FEATURES[i]} | {X[red, i].mean():.4g} | {X[~red, i].mean():.4g} | {corr[i]:+.3f} |")
L += ["", "Expected to matter most: " + ", ".join(config.FEATURES[i] for i in order[:3]) + ".", "",
      "![histograms](figures/histograms.png)", "", "![correlation](figures/correlation.png)", "",
      "![quality](figures/quality_corr.png)", ""]
(config.REPORTS / "analysis.md").write_text("\n".join(L), encoding="utf-8")
print("\n".join(L[:12]))
print("wrote reports/analysis.md")
