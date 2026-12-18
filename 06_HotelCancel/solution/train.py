"""Train from the command line: python train.py mlp   (or logistic, or compare)"""
import sys

import config
from data_access.db import connect
from data_access.repositories import RunRepository
from ml.compare import random_vs_time
from ml.pipeline import train_run


def next_version():
    config.BUNDLES.mkdir(exist_ok=True)
    return len([p for p in config.BUNDLES.iterdir() if p.is_dir()]) + 1


def main():
    kind = sys.argv[1] if len(sys.argv) > 1 else "logistic"
    if kind == "compare":
        for name, m in random_vs_time(config.DATA_CSV).items():
            print(f"{name:6s} split: acc {m['acc']:.3f}  auc {m['auc']:.3f}")
        return
    lr = 0.05 if kind == "logistic" else 0.02
    bundle, r = train_run(config.DATA_CSV, kind, lr=lr,
                          room_price=config.ROOM_PRICE, compensation=config.COMPENSATION)
    for h in r["history"]:
        print(f"epoch {h['epoch']:2d}  train {h['train_loss']:.4f}  val {h['val_loss']:.4f}"
              f"  auc {h['val_auc']:.3f}")
    print("sizes train/val/test:", r["sizes"])
    print(f"nobody cancels: acc {r['nobody']:.3f}")
    print(f"simple rule:    acc {r['rule']['acc']:.3f}  f1 {r['rule']['f1']:.3f}")
    t = r["test"]
    print(f"{kind}: acc {t['acc']:.3f}  auc {t['auc']:.3f}  f1 {t['f1']:.3f}")
    print(f"threshold by cost: {r['threshold']}  acc {r['test_at_t']['acc']:.3f}")
    for hotel, h in r["by_hotel"].items():
        print(f"{hotel:12s} auc {h['auc']:.3f}  cancel rate {h['rate']:.3f}")
    folder = config.BUNDLES / f"v{next_version()}"
    bundle.save(folder)
    RunRepository(connect(config.DB_PATH)).add(kind, t["auc"], r["threshold"], str(folder),
                                               r["history"])
    print("saved", folder)


if __name__ == "__main__":
    main()
