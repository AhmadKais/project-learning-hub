"""Machine A: train both models, choose the thresholds on validation, write bundle/."""
import json

import config
from phishguard.data.database import Database
from phishguard.data.repositories import DatasetRepository, RunRepository
from phishguard.ml.pipeline import train_all


def main():
    bundle, forest, result, df, parts = train_all(config)
    db = Database.get(config.TRAINING_DB)
    datasets = DatasetRepository(db)
    datasets.save_split(df, parts)
    leaks = datasets.leaking_domains()
    print(f"urls {len(df)}  train/val/test {result['sizes']}  domains shared by train and test: {len(leaks)}")
    h = result["history"]
    print(f"logistic: {len(h)} epochs, best F1 at epoch {result['best_epoch']}, last lr {h[-1]['lr']}")
    runs = RunRepository(db)
    ids = {}
    for name, params, history in [("logistic_regression", {"lr": config.LR, "reg": config.REG}, h),
                                  ("random_forest", {"n_trees": config.N_TREES,
                                                     "max_depth": config.MAX_DEPTH}, [])]:
        m = result["models"][name]
        print(f"{name:20s} threshold {m['threshold']:.2f}   validation: precision "
              f"{m['val']['precision']:.3f}  recall {m['val']['recall']:.3f}  F1 {m['val']['f1']:.3f}"
              f"  AUC {m['val_auc']:.3f}")
        info = {"n_train": result["sizes"][0], "threshold": m["threshold"], "val_f1": m["val"]["f1"],
                "duration": result["duration"], "version": bundle.meta["version"] + "-" + name[:6]}
        ids[name] = runs.add("logreg" if name.startswith("log") else "forest", params, info, history)
    bundle.save(config.BUNDLE_DIR)
    (config.BUNDLE_DIR.parent / "last_run.json").write_text(json.dumps(
        {"run_ids": ids, "forest_threshold": result["models"]["random_forest"]["threshold"]}))
    print("saved", config.BUNDLE_DIR, bundle.meta["version"])


if __name__ == "__main__":
    main()
