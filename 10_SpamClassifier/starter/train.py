"""Machine A: train both models and write the bundle.   python train.py [feedback.csv]"""
import csv
import sys

import config
from data_access.db import connect
from data_access.run_repo import RunRepository
from model.training import train_bundle


def read_feedback(path):
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    return [r["text"] for r in rows], [1 if r["label"] == "spam" else 0 for r in rows]


def main():
    cfg = config.CFG
    texts, labels = read_feedback(sys.argv[1]) if len(sys.argv) > 1 else ([], [])
    bundle, info = train_bundle(cfg, texts, labels)
    print("train / validation / test:", info["sizes"], " feedback used:", info["n_feedback"])
    for name, r in bundle.metrics["validation"].items():
        print(f"validation {name:12s} precision {r['precision']:.3f}  recall {r['recall']:.3f}"
              f"  F1 {r['f1']:.3f}  AUC {r['auc']:.3f}")
    for name, r in bundle.metrics["cv"].items():
        print(f"5-fold CV  {name:12s} " + "  ".join(
            f"{m} {v[0]:.3f}±{v[1]:.3f}" for m, v in r.items()))
    print(f"logreg epochs: {len(bundle.metrics['history'])}")
    print(f"threshold ({bundle.main}): {bundle.threshold['threshold']}  - {bundle.threshold['rule']}")
    bundle.save(cfg["paths"]["bundle"])
    RunRepository(connect(cfg["paths"]["db_training"])).add(bundle, info)
    print("saved", cfg["paths"]["bundle"], "version", bundle.version)


if __name__ == "__main__":
    main()
