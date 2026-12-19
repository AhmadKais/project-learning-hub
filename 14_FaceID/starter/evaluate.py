"""The closed test photos - run once at the end:   python evaluate.py"""
import sys
import time

import cv2
import numpy as np
from sklearn.linear_model import LogisticRegression

import config
from data_access.db import Database
from data_access.repositories import RunRepository
from ml.bundle import Bundle
from ml.dataset import labels, split_per_person
from ml.evaluator import accuracy, per_person
from ml.identifier import Identifier
from ml.nearest import NearestNeighbour
from ml.pipeline import load_all, strangers


def line(text, value, target, ok):
    print(f"{text:42s} {value:>14s}   target {target:12s} {'OK' if ok else 'MISSED'}")


if not (config.BUNDLE_DIR / "meta.json").exists():
    sys.exit("no model yet - run train.py first")
bundle = Bundle.load(config.BUNDLE_DIR)
m = bundle.meta
X, names = load_all(config)
y = labels(names, bundle.names)
train, val, test = split_per_person(names, config.SEED, config.SPLIT)
Z = bundle.pca.coefficients(X)
pred = bundle.model.predict(Z[test])
acc = accuracy(y[test], pred)

print(f"model {m['version']}: {m['people']} people, k={m['k']}, {len(test)} test photos\n")
line("test accuracy (softmax, ours)", f"{acc:.3f}", ">= 0.88", acc >= 0.88)
nn = NearestNeighbour(len(bundle.names)).fit(Z[train], y[train])
pixels = NearestNeighbour(len(bundle.names)).fit(X[train], y[train])
sk = LogisticRegression(max_iter=5000).fit(Z[train], y[train])
print(f"   1-NN in PCA space {accuracy(y[test], nn.predict(Z[test])):.3f} · 1-NN on raw pixels "
      f"{accuracy(y[test], pixels.predict(X[test])):.3f} · random {1 / len(bundle.names):.3f} · "
      f"sklearn LogisticRegression {accuracy(y[test], sk.predict(Z[test])):.3f}")
worst = sorted(per_person(bundle.names, y[test], pred).items(), key=lambda kv: kv[1])[:4]
print("   hardest people:", ", ".join(f"{n} {a:.0%}" for n, a in worst))
consented = np.array([not n.startswith("person_") for n in np.array(names)[test]])
for group, rows in (("olivetti", ~consented), ("consented", consented)):
    if rows.any():
        print(f"   group {group}: {accuracy(y[test][rows], pred[rows]):.3f} on {rows.sum()} photos")

pmax = bundle.model.predict_proba(Z[test]).max(axis=1)
s = strangers(X, names, config, m["k"], m["lr"], m["lam"])
line("strangers rejected (5 never-seen people)", f"{s['strangers_rejected']:.2f}", ">= 0.80",
     s["strangers_rejected"] >= 0.80)
line("known accepted (same experiment)", f"{s['known_accepted']:.2f}", ">= 0.85", s["known_accepted"] >= 0.85)
print(f"   the deployed {m['people']}-person model accepts "
      f"{(pmax >= bundle.rule.t_prob).mean():.2f} of its known test photos at t_prob "
      f"{bundle.rule.t_prob:.3f}")

identifier = Identifier(bundle)
rng = np.random.default_rng(3)
ramp = np.tile(np.linspace(0, 255, 64), (64, 1)).astype(np.uint8)
others = [rng.integers(0, 256, (64, 64)).astype(np.uint8) for _ in range(40)] + [ramp, ramp.T.copy()] * 10
detector_only = np.mean([identifier.identify_gray(g)["result"] == "not_a_face" for g in others])
error_only = np.mean([identifier.identify(g.ravel() / 255)["result"] == "not_a_face" for g in others])
line("not a face (40 noise + 20 ramps)", f"{detector_only:.2f}", "rejected", detector_only == 1)
print(f"   the reconstruction error alone would reject {error_only:.2f} (it misses the smooth ramps)")
raw = np.load(config.OLIVETTI)["images"]
rows = [i for i in test if i < len(raw)]
jpegs = [cv2.imencode(".jpg", raw[i])[1].tobytes() for i in rows]
start = time.perf_counter()
answers = [identifier.identify_jpeg(data)["result"] for data in jpegs]
ms = (time.perf_counter() - start) / len(jpegs) * 1000
found = np.mean([a != "not_a_face" for a in answers])
right = np.mean([a == names[i] for a, i in zip(answers, rows)])
print(f"   the whole path on {len(rows)} known JPEGs: face found {found:.2f}, right name {right:.2f}, "
      f"the rest unknown or a wrong name")
line("time for one identification", f"{ms:.1f} ms", "< 200 ms", ms < 200)

G = (X[train] - X[train].mean(0)) @ (X[train] - X[train].mean(0)).T
exact = np.linalg.eigvalsh(G)[::-1][:m["k"]]
from ml.power_iteration import top_eigen  # noqa: E402
ours = top_eigen(G, 20, config.POWER_TOL, config.POWER_MAX_ITER)[0]
print(f"   power iteration vs numpy.linalg.eigh: largest relative gap {np.abs(ours - exact[:20]).max() / exact[0]:.1e}")
RunRepository(Database(config.TRAIN_DB)).finish(m.get("run_id", 0), m["val_acc"], acc,
                                                 s["known_accepted"], s["strangers_rejected"])
