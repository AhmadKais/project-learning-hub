"""Machine A without the window: train with K, H and lr, save the run and the bundle.
python train.py [K] [H]    (default 40 100 - what evaluate.py chose)"""
import sys

import config
from controllers.train_controller import TrainController
from data_access.db import Database

k = float(sys.argv[1]) if len(sys.argv) > 1 else 40
h = float(sys.argv[2]) if len(sys.argv) > 2 else 100
controller = TrainController(config, Database(config.TRAIN_DB))
controller.train(k, h, "same K", 1.0)
while True:
    message = controller.q.get()
    if message[0] == "error":
        sys.exit("training failed: " + message[1])
    if message[0] == "done":
        _, val, best_epoch, top = message
        print(f"validation log loss {val:.4f}, best epoch {best_epoch}")
        print("top 10:", ", ".join(f"{t} {r:.0f}" for t, r in top))
        print("bundle written to", config.BUNDLE_DIR)
        break
