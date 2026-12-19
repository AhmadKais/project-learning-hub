"""Lesson 08 - arrows, distance, the dot product and cosine: Seif's wines and Ryan's faces."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "_viz"))
import numpy as np
from common import *  # noqa: F401,F403

L = Lesson(__file__)

N = np.array([1.0, 1.0])
WINES = {"A": (np.array([2.0, 1.0]), BLUE), "B": (np.array([4.0, 2.0]), ORANGE), "C": (np.array([0.0, 3.0]), AQUA)}


def cos(a, b):
    return a @ b / (np.linalg.norm(a) * np.linalg.norm(b))


def draw_arrow(ax, v, col, name, lw=3):
    ax.annotate("", v, (0, 0), arrowprops=dict(arrowstyle="-|>", color=col, lw=lw, mutation_scale=20))
    ax.text(v[0] + 0.08, v[1] + 0.08, name, color=col, fontsize=13, weight="bold")


def wine_axes(ax):
    ax.set_xlim(-0.3, 4.6)
    ax.set_ylim(-0.3, 3.5)
    ax.set_aspect("equal")
    ax.set_xlabel("alcohol (z-score)")
    ax.set_ylabel("sulphates (z-score)")


# ---------------------------------------------------------------- 1. wines as arrows, with the distances from N
if L.wanted("arrows"):
    fig, ax = plt.subplots(figsize=(9, 7))
    draw_arrow(ax, N, INK, "N (new)")
    for name, (v, col) in WINES.items():
        draw_arrow(ax, v, col, f"{name} {tuple(int(x) for x in v)}")
        ax.plot([N[0], v[0]], [N[1], v[1]], ls="--", color=col, lw=1.5)
        mid = (N + v) / 2
        ax.text(mid[0] + 0.05, mid[1] - 0.22, f"{np.linalg.norm(v - N):.2f}", color=col, fontsize=12)
    wine_axes(ax)
    ax.set_title("Each wine is an arrow; the dashed lines are the distances from N")
    caption(fig, "B has A's mix (same direction) but is an extreme wine: far from N.")
    L.save(fig, "arrows")

# ---------------------------------------------------------------- 2. all the points at distance 1: p = 2, p = 1, weighted
if L.wanted("minkowski"):
    t = np.linspace(0, 2 * np.pi, 400)
    fig, axes = plt.subplots(1, 3, figsize=(14, 5))
    shapes = [("p = 2  (straight line)", 2, (1, 1), BLUE), ("p = 1  (city blocks)", 1, (1, 1), ORANGE),
              ("p = 1, alcohol weight 2", 1, (2, 1), AQUA)]
    for ax, (title, p, w, col) in zip(axes, shapes):
        x, y = np.cos(t), np.sin(t)
        r = (w[0] * np.abs(x) ** p + w[1] * np.abs(y) ** p) ** (1 / p)
        ax.fill(x / r, y / r, color=col, alpha=0.2)
        ax.plot(x / r, y / r, color=col, lw=3)
        ax.plot(0, 0, "o", color=INK)
        ax.set_xlim(-1.3, 1.3)
        ax.set_ylim(-1.3, 1.3)
        ax.set_aspect("equal")
        ax.set_title(title, fontsize=13)
        ax.set_xlabel("alcohol difference")
    axes[0].set_ylabel("sulphates difference")
    caption(fig, "Every point on the line is at distance 1 from the centre. A weight of 2 makes alcohol differences "
                 "count double: the shape gets narrow.")
    L.save(fig, "minkowski")

# ---------------------------------------------------------------- 3. an arrow rotating away from N: cosine and distance
if L.wanted("rotate"):
    fig, ax = plt.subplots(figsize=(8, 7))
    angles = np.radians(np.r_[np.linspace(0, 180, 19), [180] * 4])
    base = np.arctan2(N[1], N[0])

    def upd(k):
        ax.clear()
        a = angles[k]
        v = 2 * np.array([np.cos(base + a), np.sin(base + a)])
        draw_arrow(ax, N, INK, "N")
        draw_arrow(ax, v, ORANGE, "")
        ax.text(-2.4, 2.25, f"angle {np.degrees(a):.0f}°   cosine {cos(N, v):+.2f}   distance {np.linalg.norm(v - N):.2f}",
                fontsize=14, weight="bold")
        ax.set_xlim(-2.5, 2.5)
        ax.set_ylim(-2.5, 2.6)
        ax.set_aspect("equal")
        ax.axhline(0, color=MUTED, lw=1)
        ax.axvline(0, color=MUTED, lw=1)
        ax.set_title("Cosine: 1 = same direction, 0 = 90°, −1 = opposite", fontsize=13)
    L.animate(fig, upd, len(angles), "rotate", fps=3)

# ---------------------------------------------------------------- 4. same mix, different wine: angle vs distance
if L.wanted("angle_vs_distance"):
    fig, axes = plt.subplots(1, 2, figsize=(14, 6))
    names = list(WINES)
    dist = [np.linalg.norm(WINES[n][0] - N) for n in names]
    cs = [cos(N, WINES[n][0]) for n in names]
    cols = [WINES[n][1] for n in names]
    for ax, vals, title, best in [(axes[0], dist, "distance from N (small = similar)", min),
                                  (axes[1], cs, "cosine with N (big = similar)", max)]:
        ax.bar(names, vals, color=cols)
        for i, v in enumerate(vals):
            ax.text(i, v + 0.03, f"{v:.3f}", ha="center", fontsize=13)
        ax.set_title(title, fontsize=13)
    caption(fig, "Cosine says B is as similar as A (same direction). Distance says B is far - for wines, distance is "
                 "right: 4 std of alcohol is a different wine.")
    L.save(fig, "angle_vs_distance")

# ---------------------------------------------------------------- 5. Seif: the 5 nearest red wines, raw vs z-scored
if L.wanted("wine_neighbours"):
    import pandas as pd
    r = pd.read_csv(data("winequality-red.csv"), sep=";")
    X = r.iloc[:, :-1].to_numpy(float)
    grade = np.where(r["quality"] <= 5, "low", np.where(r["quality"] == 6, "medium", "high"))
    colour = {"low": ORANGE, "medium": YELLOW, "high": BLUE}
    so2 = list(r.columns).index("total sulfur dioxide")
    fig, axes = plt.subplots(1, 2, figsize=(14, 5.2))
    for ax, A, title in [(axes[0], X, "raw numbers"), (axes[1], (X - X.mean(0)) / X.std(0), "z-scored (Lesson 02)")]:
        d = np.sqrt(((A - A[0]) ** 2).sum(1))
        d[0] = np.inf
        near = d.argsort()[:5]
        ax.bar([f"#{j + 1}" for j in near], d[near], color=[colour[grade[j]] for j in near])
        for i, j in enumerate(near):
            ax.text(i, d[j], grade[j], ha="center", va="bottom", fontsize=12)
        ax.set_title(f"the 5 nearest to wine #1 (low) - {title}", fontsize=13)
        ax.set_ylabel("distance (p = 2)")
    share = ((X[:, so2] - X[0, so2]) ** 2).sum() / ((X - X[0]) ** 2).sum()
    caption(fig, f"Raw: total SO₂ makes {share:.0%} of all the squared distances, so it decides alone. "
                 "Scaled: all 5 nearest are low, like wine #1.")
    L.save(fig, "wine_neighbours")

# ---------------------------------------------------------------- 6. Ryan: distances between faces in PCA numbers
if L.wanted("face_distances"):
    face = HUB / "14_FaceID" / "solution"
    sys.path.insert(0, str(face))
    from ml.dataset import labels, load_olivetti, split_per_person
    from ml.pca import PCA
    X, names = load_olivetti(data("14_FaceID", "olivetti/faces.npz"))
    y = labels(names, sorted(set(names)))
    tr, va, te = split_per_person(names, 42, (6, 2, 2))
    Z = PCA(50).fit(X[tr]).coefficients(X)

    def sq(A, B):
        return ((A[:, None] - B[None]) ** 2).sum(2)

    def nearest(A, B, by_angle=False):
        if by_angle:
            A = A / np.linalg.norm(A, axis=1, keepdims=True)
            B = B / np.linalg.norm(B, axis=1, keepdims=True)
        return y[tr][sq(A, B).argmin(1)]

    D = sq(Z[va], Z[tr])
    same = y[va][:, None] == y[tr][None]
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(14, 5.2), gridspec_kw={"width_ratios": [1.3, 1]})
    bins = np.linspace(0, D.max(), 50)
    a1.hist(D[~same], bins, color=MUTED, alpha=0.7, density=True, label=f"other people (mean {D[~same].mean():.0f})")
    a1.hist(D[same], bins, color=BLUE, alpha=0.7, density=True, label=f"same person (mean {D[same].mean():.0f})")
    a1.set_xlabel("squared distance, 50 PCA numbers")
    a1.set_title("validation photo → every training photo", fontsize=13)
    a1.legend()
    acc = [(nearest(X[te], X[tr]) == y[te]).mean(), (nearest(Z[te], Z[tr]) == y[te]).mean(),
           (nearest(Z[te], Z[tr], True) == y[te]).mean()]
    bars = a2.bar(["distance\nraw pixels", "distance\nPCA (Ryan)", "cosine\nPCA"], acc, color=[MUTED, BLUE, AQUA])
    for b, v in zip(bars, acc):
        a2.text(b.get_x() + b.get_width() / 2, v + 0.005, f"{v:.3f}", ha="center", fontsize=13)
    a2.set_ylim(0.8, 1.0)
    a2.set_title(f"1-NN accuracy on the {len(te)} test photos", fontsize=13)
    caption(fig, "Olivetti faces (AT&T Laboratories Cambridge), Ryan's normalise, split and PCA. "
                 "Cosine = distance after dividing every arrow by its length.")
    L.save(fig, "face_distances")
