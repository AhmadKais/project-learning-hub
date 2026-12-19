"""Lesson 34 - PCA and eigenfaces: the direction of the biggest spread, power iteration, the Gram trick, rebuilding faces."""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "_viz"))
import numpy as np
from common import *  # noqa: F401,F403

sys.path.insert(0, str(HUB / "14_FaceID" / "solution"))
from ml.pca import PCA                       # Ryan's real code  # noqa: E402
from ml.power_iteration import top_eigen     # noqa: E402

L = Lesson(__file__)
rng = np.random.default_rng(0)

# two neighbouring pixels on a cheek: when one is bright, the other is bright too
cheek = rng.normal(0.55, 0.15, 300)
P = np.column_stack([cheek + rng.normal(0, 0.04, 300), cheek * 0.9 + 0.06 + rng.normal(0, 0.04, 300)])
Pc = P - P.mean(axis=0)


def cartoon_set(n=240, size=64):
    """n drawn faces: a different mouth, light and small shift for each (no real people)."""
    X = []
    for i in range(n):
        r = np.random.default_rng(i)
        face = cartoon_face(size, ["smile", "frown", "open", "flat"][i % 4], r.uniform(0.7, 1.2), seed=i)
        face = np.roll(face, (r.integers(-2, 3), r.integers(-2, 3)), axis=(0, 1))
        X.append(face.ravel() / 255)
    return np.array(X)


# ---------------------------------------------------------------- 1. the cloud and its best direction
if L.wanted("pca_2d"):
    vals, vecs = np.linalg.eigh(Pc.T @ Pc)
    vecs = vecs * np.sign(vecs[0])           # a direction and its opposite are the same line: point right
    u = vecs[:, -1]
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(14, 6))
    a1.scatter(P[:, 0], P[:, 1], s=14, color=BLUE, alpha=0.6)
    m = P.mean(axis=0)
    for s, col, lab in [(np.sqrt(vals[-1] / len(P)), ORANGE, "direction 1: the biggest spread"),
                        (np.sqrt(vals[0] / len(P)), AQUA, "direction 2: what is left")]:
        v = vecs[:, -1] if col == ORANGE else vecs[:, 0]
        a1.annotate("", m + 2.2 * s * v, m, arrowprops=dict(arrowstyle="-|>", color=col, lw=3))
        a1.text(*(m + 2.4 * s * v), lab, color=col, fontsize=12, weight="bold")
    a1.set_xlabel("pixel 1 (left cheek)")
    a1.set_ylabel("pixel 2 (next to it)")
    a1.set_aspect("equal")
    a1.set_title("300 photos, 2 pixels each")
    z = Pc @ u
    a2.scatter(z, rng.normal(0, 0.01, len(z)), s=14, color=ORANGE, alpha=0.6)
    a2.set_yticks([])
    a2.set_ylim(-0.2, 0.2)
    a2.set_xlabel("one number per photo: its position along direction 1")
    a2.set_title(f"2 numbers → 1 number, {vals[-1] / vals.sum():.0%} of the spread kept")
    L.save(fig, "pca_2d")

# ---------------------------------------------------------------- 2. turning the line: which direction spreads the shadows most?
if L.wanted("turn_line"):
    angles = np.linspace(0, np.pi, 37)
    spread = [np.var(Pc @ np.array([np.cos(a), np.sin(a)])) for a in angles]
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(14, 6))

    def draw(i):
        a1.clear()
        a2.clear()
        u = np.array([np.cos(angles[i]), np.sin(angles[i])])
        shadow = np.outer(Pc @ u, u)
        a1.scatter(Pc[:, 0], Pc[:, 1], s=10, color=MUTED, alpha=0.5)
        a1.scatter(shadow[:, 0], shadow[:, 1], s=10, color=ORANGE)
        a1.plot([-0.6 * u[0], 0.6 * u[0]], [-0.6 * u[1], 0.6 * u[1]], color=ORANGE, lw=2)
        a1.set_xlim(-0.6, 0.6)
        a1.set_ylim(-0.6, 0.6)
        a1.set_aspect("equal")
        a1.set_title(f"the line at {np.degrees(angles[i]):.0f}°: shadows of the photos on it")
        a2.plot(np.degrees(angles), spread, color=INK2)
        a2.scatter([np.degrees(angles[i])], [spread[i]], s=120, color=ORANGE, zorder=3)
        a2.set_xlabel("angle of the line (degrees)")
        a2.set_ylabel("spread (variance) of the shadows")
        a2.set_title("PCA picks the angle at the top")
    L.animate(fig, draw, len(angles), "turn_line", fps=6)

# ---------------------------------------------------------------- 3. power iteration: multiply, normalise, repeat
if L.wanted("power_iteration"):
    G = Pc.T @ Pc
    best = np.linalg.eigh(G)[1][:, -1]
    v = np.array([-0.2, 1.0]) / np.hypot(-0.2, 1.0)
    path = [v]
    for _ in range(7):
        v = G @ v
        v = v / np.linalg.norm(v)
        path.append(v)
    fig, ax = plt.subplots(figsize=(8, 8))

    def draw(i):
        ax.clear()
        ax.scatter(Pc[:, 0] * 2.5, Pc[:, 1] * 2.5, s=8, color=GRID)
        ax.plot([-1.2 * best[0], 1.2 * best[0]], [-1.2 * best[1], 1.2 * best[1]], color=ORANGE, ls="--", lw=1.5)
        for j in range(i + 1):
            col = BLUE if j == i else MUTED
            ax.annotate("", path[j], (0, 0), arrowprops=dict(arrowstyle="-|>", color=col, lw=3 if j == i else 1))
        angle = np.degrees(np.arccos(min(1.0, abs(path[i] @ best))))
        ax.set_xlim(-1.2, 1.2)
        ax.set_ylim(-1.2, 1.2)
        ax.set_aspect("equal")
        ax.set_title(f"step {i}: v = G·v, then length 1   -   {angle:.1f}° from the answer (dashed)")
    L.animate(fig, draw, len(path), "power_iteration", fps=1)

# ---------------------------------------------------------------- 4. the Gram trick: the same answer from a small matrix
if L.wanted("gram_trick"):
    fig, ax = plt.subplots(figsize=(14, 6))
    blank(ax)
    box(ax, 0.03, 0.12, 0.42, 0.7, "A.T @ A\n4,096 × 4,096\n= 16.8 million numbers\n\nnp.linalg.eigh: 6.8 s",
        color=RED, fontsize=14)
    box(ax, 0.6, 0.42, 0.13, 0.13, "A @ A.T\n240 × 240", color=GREEN, fontsize=11)
    ax.text(0.665, 0.33, "57,600 numbers\neigh: 0.008 s", ha="center", fontsize=12)
    ax.text(0.83, 0.62, "the same top\neigenvalues:\n8943.15\n4556.06\n3015.03", ha="center", fontsize=12)
    arrow(ax, (0.73, 0.48), (0.93, 0.48), text="faces = A.T @ v", fontsize=12)
    ax.set_title("240 training photos of 4,096 pixels: the big matrix or the small one (measured on the Olivetti faces)")
    L.save(fig, "gram_trick")

# ---------------------------------------------------------------- 5. the average face and the first eigenfaces
if L.wanted("eigenfaces"):
    X = cartoon_set()
    pca = PCA(6).fit(X)
    fig, axes = plt.subplots(1, 7, figsize=(15, 3.2))
    axes[0].imshow(pca.mean.reshape(64, 64), cmap="gray")
    axes[0].set_title("average face")
    for i in range(6):
        axes[i + 1].imshow(pca.faces[:, i].reshape(64, 64), cmap="RdBu_r")
        axes[i + 1].set_title(f"eigenface {i + 1}\n{pca.values[i] / pca.total:.0%} of the spread", fontsize=11)
    for a in axes:
        a.set_xticks([])
        a.set_yticks([])
        a.grid(False)
    fig.suptitle("240 drawn faces (red = add brightness, blue = take it away)", y=1.06)
    L.save(fig, "eigenfaces")

# ---------------------------------------------------------------- 6. rebuilding a face from k numbers, and a non-face
if L.wanted("rebuild"):
    X = cartoon_set()
    pca = PCA(50).fit(X[1:])
    noise = rng.random((1, 4096))
    fig, axes = plt.subplots(2, 5, figsize=(14, 6.4))
    for row, (img, name) in enumerate([(X[:1], "a new face"), (noise, "random noise")]):
        axes[row, 0].imshow(img.reshape(64, 64), cmap="gray", vmin=0, vmax=1)
        axes[row, 0].set_title(name)
        for j, k in enumerate([1, 5, 20, 50]):
            z = pca.project(img)[:, :k]
            rebuilt = pca.mean + z @ pca.faces[:, :k].T
            err = ((img - rebuilt) ** 2).mean()
            axes[row, j + 1].imshow(rebuilt.reshape(64, 64), cmap="gray", vmin=0, vmax=1)
            axes[row, j + 1].set_title(f"k = {k}: error {err:.4f}", fontsize=11)
    for a in axes.ravel():
        a.set_xticks([])
        a.set_yticks([])
        a.grid(False)
    fig.suptitle("rebuilt from k numbers: a face comes back, noise does not", y=1.0)
    L.save(fig, "rebuild")

# ---------------------------------------------------------------- 7. how much is kept with k numbers (Olivetti if downloaded)
if L.wanted("explained"):
    path = data("14_FaceID", "olivetti/faces.npz")
    if path.exists():
        from ml.dataset import load_olivetti, split_per_person
        X, names = load_olivetti(path)
        X = X[split_per_person(names, 42)[0]]
        where = "the 240 Olivetti training photos"
    else:
        X, where = cartoon_set(), "240 drawn faces (run download_data.py in 14_FaceID for the real ones)"
    start = time.time()
    pca = PCA(100).fit(X)
    kept = pca.explained()
    print(f"  fit in {time.time() - start:.1f} s; kept at 20/50/100: {kept[19]:.3f} {kept[49]:.3f} {kept[99]:.3f}")
    fig, ax = plt.subplots(figsize=(12, 5.5))
    ax.plot(range(1, 101), kept, color=BLUE)
    for k in (20, 50, 100):
        ax.scatter([k], [kept[k - 1]], s=80, color=ORANGE, zorder=3)
        ax.annotate(f"k = {k}: {kept[k - 1]:.1%}", (k, kept[k - 1]), (k - 8, kept[k - 1] - 0.12), fontsize=12)
    ax.set_xlabel("k (numbers kept per photo, out of 4,096)")
    ax.set_ylabel("share of the spread kept")
    ax.set_ylim(0, 1)
    ax.set_title(f"How much of the faces k numbers keep - {where}")
    L.save(fig, "explained")

# ---------------------------------------------------------------- 8. check: power iteration = numpy
if L.wanted("check"):
    G = rng.normal(size=(50, 50))
    G = G @ G.T
    mine, _ = top_eigen(G, 3)
    print("  power iteration:", np.round(mine, 4), " numpy:", np.round(np.linalg.eigvalsh(G)[::-1][:3], 4))
