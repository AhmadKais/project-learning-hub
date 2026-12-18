"""Machine A: python tune.py   (a few minutes) - prints every trial and the best settings."""
import numpy as np

import config
from model.data import load_messages, stratified_split
from model.tuner import tune


def show(row):
    print(f"{row['model']:12s} {str(row['params']):32s} vocab {row['vocab']:6d}  "
          f"F1 {row['f1']:.3f} ± {row['std']:.3f}", flush=True)


cfg = config.CFG
texts, y = load_messages(cfg["data"]["messages"])
train, val, test = stratified_split(y, cfg["data"]["seed"])
keep = np.array(sorted(list(train) + list(val)))  # never the test part
rows, best = tune(cfg, [texts[i] for i in keep], y[keep], show)
print("\nbest:")
for name, row in best.items():
    show(row)
print("copy the best values into config.yaml")
