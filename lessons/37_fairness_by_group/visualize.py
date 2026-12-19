"""Lesson 37 - fairness by group: one line, two groups; Kosai's gaps measured fairly; small groups; Dani's continents."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "_viz"))
import numpy as np
from common import *  # noqa: F401,F403

L = Lesson(__file__)


def wilson(k, n, z=1.96):
    """A 95 % interval for k successes out of n - honest even when n is small."""
    p = k / n
    mid = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return mid - half, mid + half


def kosai():
    """Kosai's two models (with and without sex, age, marriage) on the test customers - his real code."""
    sys.path.insert(0, str(HUB / "03_CreditDefault" / "solution"))
    import config
    from ml.fairness import groups_of
    from ml.pipeline import Data, default_settings, train_both
    d = Data(config)
    out = {"y": d.y[d.test], "groups": groups_of(d.X[d.test], config.FIELDS, config)}
    for sensitive in (True, False):
        run = train_both(d, config, {**default_settings(config), "sensitive": sensitive})
        out[sensitive] = (run[run["main"]].predict_proba(run["Z"][d.test]), run["threshold"])
    return out


def rates(y, p, t):
    called = p >= t
    return (called & (y == 0)).sum() / (y == 0).sum(), (~called & (y == 1)).sum() / (y == 1).sum()


# ---------------------------------------------------------------- 1. one line, two groups
if L.wanted("two_groups"):
    rng = np.random.default_rng(0)
    fig, axes = plt.subplots(1, 2, figsize=(14, 5.5), sharey=True)
    for ax, name, shift in [(axes[0], "group A", 0.0), (axes[1], "group B", 0.12)]:
        payers = np.clip(rng.normal(0.22 + shift, 0.1, 4000), 0, 1)
        defaulters = np.clip(rng.normal(0.5 + shift, 0.15, 1200), 0, 1)
        bins = np.linspace(0, 1, 41)
        ax.hist(payers, bins, color=BLUE, alpha=0.7, label="pays")
        ax.hist(defaulters, bins, color=ORANGE, alpha=0.7, label="defaults")
        ax.axvline(0.4, color=INK, lw=2)
        fpr = (payers >= 0.4).mean()
        fnr = (defaulters < 0.4).mean()
        ax.set_title(f"{name}: payers called {fpr:.0%}, defaulters missed {fnr:.0%}")
        ax.set_xlabel("risk the model gives")
        ax.legend()
    fig.suptitle("The same line (0.40) for everyone - but group B's scores sit higher, so B's payers are called more often",
                 y=1.02)
    L.save(fig, "two_groups")

# ---------------------------------------------------------------- 2. Kosai: the gap, measured three ways
if L.wanted("kosai_gaps"):
    k = kosai()
    y, sex = k["y"], k["groups"]["sex"]
    pw, tw = k[True]
    pn, tn = k[False]
    share = (pn >= tn).mean()
    t_same = np.quantile(pw, 1 - share)
    setups = [(f"with sex, age, marriage\nline {tw:.2f} (calls {np.mean(pw >= tw):.0%})", pw, tw),
              (f"with them, line moved to {t_same:.2f}\n(calls {share:.0%}, like the next)", pw, t_same),
              (f"without them\nline {tn:.2f} (calls {share:.0%})", pn, tn)]
    fig, ax = plt.subplots(figsize=(13, 6))
    for i, (label, p, t) in enumerate(setups):
        f = [rates(y[sex == g], p[sex == g], t)[0] for g in ("female", "male")]
        ax.bar([i - 0.18, i + 0.18], f, width=0.34, color=[MAGENTA, BLUE])
        for x, v in zip([i - 0.18, i + 0.18], f):
            ax.text(x, v + 0.005, f"{v:.1%}", ha="center", fontsize=11)
        ax.text(i, max(f) + 0.035, f"gap {abs(f[1] - f[0]) * 100:.1f} points", ha="center", fontsize=12, weight="bold")
        print(f"  {label.splitlines()[0]}: female {f[0]:.3f} male {f[1]:.3f}")
    ax.set_xticks(range(3), [s[0] for s in setups])
    ax.bar([0], [0], color=MAGENTA, label="women")
    ax.bar([0], [0], color=BLUE, label="men")
    ax.legend(loc="upper right")
    ax.set_ylim(0, 0.38)
    ax.set_ylabel("payers called (false positive rate)")
    ax.set_title("Kosai's test customers: compare at the same share called, or the line does half the work")
    L.save(fig, "kosai_gaps")

# ---------------------------------------------------------------- 3. small groups: the error bar is the message
if L.wanted("small_group"):
    rows = [("married", 2099, 0.248, 0.447), ("single", 2346, 0.208, 0.441), ("other", 55, 0.182, 0.300)]
    fig, ax = plt.subplots(figsize=(12, 5))
    for i, (g, n, rate, fnr) in enumerate(rows):
        bad = round(n * rate)
        missed = round(bad * fnr)
        lo, hi = wilson(missed, bad)
        ax.errorbar([missed / bad], [i], xerr=[[missed / bad - lo], [hi - missed / bad]], fmt="o", color=BLUE,
                    capsize=6, ms=9, lw=2)
        ax.text(hi + 0.02, i, f"{missed} of {bad} defaulters missed: {missed / bad:.0%}  (95 %: {lo:.0%} – {hi:.0%})",
                va="center", fontsize=12)
    ax.set_yticks(range(3), [r[0] for r in rows])
    ax.set_xlim(0, 1.2)
    ax.set_xlabel("defaulters missed (false negative rate), model without sex, age, marriage")
    ax.set_title("'other' has 10 defaulters: its 30 % could be anything from 11 % to 60 %")
    L.save(fig, "small_group")

# ---------------------------------------------------------------- 4. Dani: the same check for probabilities
if L.wanted("dani_continents"):
    rows = [("South America", 370, 0.7895), ("Asia", 1376, 0.8338), ("unknown", 86, 0.8648), ("Europe", 2112, 0.8669),
            ("North America", 1083, 0.8810), ("Oceania", 137, 0.9023), ("Africa", 1553, 0.9263)]     # reports/results.md
    fig, ax = plt.subplots(figsize=(12, 5.5))
    names, ns, ll = zip(*rows)
    ax.barh(names[::-1], ll[::-1], color=[ORANGE if v > 0.9 else BLUE for v in ll[::-1]])
    for i, (n, v) in enumerate(zip(ns[::-1], ll[::-1])):
        ax.text(v + 0.003, i, f"{v:.3f}   ({n:,} matches)", va="center", fontsize=11)
    ax.axvline(0.8726, color=INK2, ls="--", lw=1.5)
    ax.text(0.8735, 6.6, "all matches: 0.873", fontsize=11, color=INK2)
    ax.set_xlim(0.75, 0.99)
    ax.set_xlabel("test log-loss (lower is better), by the continent of the home team")
    ax.set_title("Dani's MatchPredict: the predictions are clearly worse for African home teams")
    L.save(fig, "dani_continents")
