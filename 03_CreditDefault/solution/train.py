"""Machine A without the window: train both models with the settings in config.py, save the runs and
the bundle.  python train.py"""
import sys

import config
from controllers.train_controller import TrainController
from data_access.db import Database
from ml.pipeline import default_settings

controller = TrainController(config, Database(config.TRAIN_DB))
controller.train(default_settings(config))
while True:
    message = controller.q.get()
    if message[0] == "error":
        sys.exit("training failed: " + message[1])
    if message[0] == "done":
        _, val, main, threshold, result = message
        print(f"validation AUC: logistic {val['logistic']:.4f}, network {val['network']:.4f}")
        print(f"main model: {main}, threshold {threshold:.2f} -> precision {result['precision']:.1%}, "
              f"recall {result['recall']:.1%} on the validation customers")
        print("bundle written to", config.BUNDLE_DIR)
        break
