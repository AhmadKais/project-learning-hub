"""Lesson 24 - training in practice: augmentation, class weights, label smoothing, early stopping + checkpoints."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "_viz"))
import numpy as np
from common import *  # noqa: F401,F403
from PIL import Image

L = Lesson(__file__)
rng = np.random.default_rng(0)
GRADES = ["low", "medium", "high"]
COUNTS = np.array([1988, 2323, 1009])          # Seif's 5,320 wines without the copies (Lesson 05)
FACE = np.load(data("14_FaceID", "olivetti/faces.npz"))["images"][0]   # Olivetti, AT&T Laboratories Cambridge

# ---------------------------------------------------------------- 1. augmentation
if L.wanted("augmentation"):
    face = FACE
    big = Image.fromarray(face)

    def augment(seed):
        r = np.random.default_rng(seed)
        im = big
        if r.random() < 0.5:
            im = im.transpose(Image.FLIP_LEFT_RIGHT)
        im = im.rotate(r.uniform(-10, 10), resample=Image.BILINEAR, fillcolor=40)
        dx, dy = r.integers(0, 7, 2)
        im = im.crop((dx, dy, dx + 58, dy + 58)).resize((64, 64))
        a = np.asarray(im).copy()
        if r.random() < 0.5:                                   # random erasing: a hand, glasses ...
            h, w = r.integers(8, 18, 2)
            y0, x0 = r.integers(0, 64 - h), r.integers(0, 64 - w)
            a[y0:y0 + h, x0:x0 + w] = r.integers(0, 255)
        return a

    fig, axes = plt.subplots(2, 6, figsize=(15, 5.6))
    axes[0, 0].imshow(face, cmap="gray", vmin=0, vmax=255)
    axes[0, 0].set_title("original", color=ORANGE, weight="bold")
    for k, ax in enumerate(axes.ravel()[1:], start=1):
        ax.imshow(augment(k), cmap="gray", vmin=0, vmax=255)
        ax.set_title(f"epoch {k}", fontsize=11)
    for ax in axes.ravel():
        ax.axis("off")
    caption(fig, "An Olivetti face (AT&T). Flip · rotate ≤ 10° · small crop · random erase - training set ONLY, "
                 "never validation / test / camera.")
    L.save(fig, "augmentation")

# ---------------------------------------------------------------- 2. imbalance and class weights (Seif's wines)
if L.wanted("class_weights"):
    w = COUNTS.sum() / (3 * COUNTS)
    cols = [ORANGE, YELLOW, BLUE]
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(13, 4.8))
    a1.bar(GRADES, COUNTS, color=cols)
    for i, c in enumerate(COUNTS):
        a1.text(i, c + 30, f"{c:,}", ha="center", fontsize=12)
    a1.set_title("Seif's wines per grade (without the copies)")
    a2.bar(GRADES, w, color=cols)
    for i, v in enumerate(w):
        a2.text(i, v + 0.03, f"{v:.2f}", ha="center", fontsize=12)
    a2.set_title("weight in the loss = total / (3 × count)")
    caption(fig, "A mistake on a 'high' wine costs 1.76; on a 'medium' wine 0.76.  "
                 "Without this the network rarely says 'high'.")
    L.save(fig, "class_weights")

# ---------------------------------------------------------------- 3. label smoothing (3 grades, truth = high)
if L.wanted("label_smoothing"):
    eps, K = 0.1, 3
    onehot = np.eye(K)[2]
    smooth = (1 - eps) * onehot + eps / K
    fig, (a1, a2, a3) = plt.subplots(1, 3, figsize=(16, 4.4))
    a1.bar(GRADES, onehot, color=MUTED)
    a1.set_title("normal target: 100 % high")
    a2.bar(GRADES, smooth, color=ORANGE)
    for i, v in enumerate(smooth):
        a2.text(i, v + 0.02, f"{v:.3f}", ha="center", fontsize=11)
    a2.set_title("smoothed target (ε = 0.1): 0.933 / 0.033")
    for ax in (a1, a2):
        ax.set_ylim(0, 1.1)
    p = np.linspace(0.15, 0.995, 200)

    def ce(target, p_high):
        rest = (1 - p_high) / 2
        return -(target * np.log(np.array([rest, rest, p_high]))).sum()

    a3.plot(p, [ce(onehot, q) for q in p], color=MUTED, label="normal: best at p = 1")
    lsc = [ce(smooth, q) for q in p]
    a3.plot(p, lsc, color=ORANGE, label=f"smoothed: best at p ≈ {p[np.argmin(lsc)]:.2f}")
    a3.plot(p[np.argmin(lsc)], min(lsc), "o", color=ORANGE, ms=10)
    a3.set_xlabel("the network's probability for 'high'")
    a3.set_ylabel("loss")
    a3.set_title("the loss stops rewarding over-confidence")
    a3.legend()
    L.save(fig, "label_smoothing")

# ---------------------------------------------------------------- 4. early stopping with patience 8 (an illustration)
if L.wanted("early_stopping"):
    ep = np.arange(1, 51)
    train = 1.8 * np.exp(-ep / 9) + 0.25 + rng.normal(0, 0.01, 50)
    val = 1.75 * np.exp(-ep / 8) + 0.95 + 0.0009 * (ep - 18).clip(0) ** 2 + rng.normal(0, 0.015, 50)
    acc = 0.68 - 0.4 * np.exp(-ep / 7) - 0.0004 * (ep - 20).clip(0) ** 2 + rng.normal(0, 0.004, 50)
    best, best_ep, wait, stop = -1, 0, 0, None
    hist = []
    for e, a in zip(ep, acc):
        if a > best:
            best, best_ep, wait = a, e, 0
        else:
            wait += 1
        hist.append((best, best_ep, wait))
        if wait >= 8:
            stop = e
            break
    stop = int(stop or len(ep))
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(15, 5))

    def upd(f):
        k = min(f, stop - 1)
        e = ep[: k + 1]
        best, best_ep, wait = hist[k]
        a1.clear()
        a1.plot(e, train[: k + 1], color=BLUE, label="training loss")
        a1.plot(e, val[: k + 1], color=ORANGE, label="validation loss")
        a1.set_xlim(0, 51)
        a1.set_ylim(0, 2.6)
        a1.set_xlabel("epoch")
        a1.set_title("train loss falls, validation loss turns up")
        a1.legend(loc="upper right")
        a2.clear()
        a2.plot(e, acc[: k + 1], "o-", color=GREEN, ms=4)
        a2.plot(best_ep, best, "*", color=ORANGE, ms=22, label=f"checkpoint: epoch {best_ep} saved")
        a2.set_xlim(0, 51)
        a2.set_ylim(0.25, 0.72)
        a2.set_xlabel("epoch")
        a2.set_ylabel("validation accuracy")
        done = f >= stop - 1
        a2.set_title(f"epochs without improvement: {wait} / 8" + ("   →  STOP" if done else ""),
                     color=RED if done else INK)
        a2.legend(loc="lower right")
    L.animate(fig, upd, stop + 3, "early_stopping", fps=4)
    print(f"  illustration: best epoch {hist[stop - 1][1]}, stop at {stop}")

# ================================================================ expanded lesson: more pictures
# ---------------------------------------------------------------- 5. never the same picture twice: random augmentation, animated
if L.wanted("augment_live"):
    from PIL import Image as _Im
    base = np.asarray(Image.fromarray(FACE).resize((96, 96), Image.BILINEAR))
    r = np.random.default_rng(4)
    fig, axes = plt.subplots(1, 2, figsize=(10, 5.2))

    def upd(k):
        img = _Im.fromarray(base)
        flip = r.random() < 0.5
        ang = r.uniform(-10, 10)
        if flip:
            img = img.transpose(_Im.FLIP_LEFT_RIGHT)
        img = img.rotate(ang, fillcolor=40)
        a = np.asarray(img).copy()
        dx, dy = r.integers(0, 9, 2)
        a = np.pad(a, 4, constant_values=40)[dy:dy + 96, dx:dx + 96]
        erased = r.random() < 0.5
        if erased:
            ex, ey = r.integers(10, 70, 2)
            a[ey:ey + 18, ex:ex + 24] = 0
        for ax in axes:
            ax.clear()
            ax.axis("off")
        axes[0].imshow(base, cmap="gray", vmin=0, vmax=255)
        axes[0].set_title("the stored training face")
        axes[1].imshow(a, cmap="gray", vmin=0, vmax=255)
        axes[1].set_title(f"epoch {k + 1}: what the network sees\nflip {'yes' if flip else 'no'} · "
                          f"rotate {ang:+.0f}° · shift ({dx - 4}, {dy - 4}) · erase {'yes' if erased else 'no'}",
                          fontsize=11)
    L.animate(fig, upd, 16, "augment_live", fps=2)

# ---------------------------------------------------------------- 6. Seif's network with and without class weights
if L.wanted("per_class_real"):
    wine = HUB / "13_WineGrader" / "solution"
    sys.path.insert(0, str(wine))
    import config
    import ml.netfit as netfit
    from ml.folds import stratified_holdout
    from ml.loader import find_duplicates, load_both, to_grade
    from ml.mlp import NeuralNetClassifier
    from ml.scaler import make_scaler
    X, q, _ = load_both(config)
    keep = find_duplicates(X, q) == -1
    X, y = X[keep], np.array([to_grade(v) for v in q[keep]])
    tr, te = stratified_holdout(y, 0.2, 42)
    sc = make_scaler("zscore").fit(X[tr])
    A, B = sc.transform(X[tr]), sc.transform(X[te])
    weighted = netfit.class_weights
    res = {}
    for name, cw in [("with class weights", weighted), ("without", lambda yy, classes=3: np.ones(classes))]:
        netfit.class_weights = cw
        runs = []
        for seed in range(3):
            pred = NeuralNetClassifier(config, 32, 0.05, 0.2, seed).fit(A, y[tr]).predict(B)
            P = [((pred == c) & (y[te] == c)).sum() / max((pred == c).sum(), 1) for c in range(3)]
            R = [((pred == c) & (y[te] == c)).sum() / (y[te] == c).sum() for c in range(3)]
            runs.append(P + R + [(pred == y[te]).mean()])
        res[name] = np.mean(runs, 0)
    netfit.class_weights = weighted
    fig, axes = plt.subplots(1, 2, figsize=(14, 5), sharey=True)
    xx = np.arange(3)
    for ax, (name, r) in zip(axes, res.items()):
        ax.bar(xx - 0.2, r[:3], 0.4, color=BLUE, label="precision")
        ax.bar(xx + 0.2, r[3:6], 0.4, color=AQUA, label="recall")
        for x, v in zip(np.r_[xx - 0.2, xx + 0.2], r[:6]):
            ax.text(x, v + 0.01, f"{v:.2f}", ha="center", fontsize=11)
        ax.set_xticks(xx, [f"{g}\n({(y[te] == c).sum()} test wines)" for c, g in enumerate(GRADES)])
        ax.set_ylim(0, 1)
        ax.set_title(f"{name} - accuracy {r[6]:.2f}", fontsize=13)
    axes[0].legend(loc="upper left")
    caption(fig, f"Seif's NeuralNetClassifier (32 hidden, dropout 0.2), {len(tr):,} training and {len(te):,} test wines, "
                 "the average of 3 runs.")
    print("  ", {k: v.round(3).tolist() for k, v in res.items()})
    L.save(fig, "per_class_real")
