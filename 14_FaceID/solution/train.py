"""Machine A: train the deployed model and write bundles/current.   python train.py"""
import config
from controllers.training import run_training
from data_access.db import Database

if __name__ == "__main__":
    bundle, history, s = run_training(config, Database(config.TRAIN_DB), config.K, config.LR, config.LAM)
    m = bundle.meta
    print(f"{m['people']} people, k={m['k']}, {len(history)} epochs (best {m['best_epoch']}), {m['seconds']} s")
    print(f"validation accuracy {m['val_acc']:.3f}")
    print(f"t_face {bundle.rule.t_face:.4f}   t_prob {bundle.rule.t_prob:.3f}")
    print(f"strangers, validation: known accepted {s['known_accepted_val']:.2f}, "
          f"rejected {s['strangers_rejected_val']:.2f}")
    print(f"strangers, test:       known accepted {s['known_accepted']:.2f}, "
          f"rejected {s['strangers_rejected']:.2f}")
    print("saved", config.BUNDLE_DIR)
