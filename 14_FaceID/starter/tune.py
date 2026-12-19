"""The grid of the proposal on the validation photos:   python tune.py"""
import time

import config
from ml.dataset import labels, split_per_person
from ml.pipeline import load_all
from ml.tuning import grid_search

start = time.time()
X, names = load_all(config)
y = labels(names, sorted(set(names)))
train, val, _ = split_per_person(names, config.SEED, config.SPLIT)
rows = grid_search(X, y, train, val, config)
print(f"{'k':>4} {'lr':>6} {'lam':>6} {'val acc':>8} {'val CE':>7} {'epochs':>7}")
for r in rows:
    print(f"{r['k']:4d} {r['lr']:6g} {r['lam']:6g} {r['val_acc']:8.3f} {r['val_ce']:7.4f} {r['epochs']:7d}")
print(f"best: k={rows[0]['k']} lr={rows[0]['lr']} lam={rows[0]['lam']}  ({time.time() - start:.0f} s)")
