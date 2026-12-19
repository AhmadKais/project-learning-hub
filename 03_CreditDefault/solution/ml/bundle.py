"""The model bundle: model.json (the preprocessor, both models, the threshold) and meta.json with its sha256."""
import hashlib
import json
import shutil
import time
from pathlib import Path

NEEDED = {"model_version", "main", "threshold", "preprocessor", "logistic", "network"}


class BundleError(Exception):
    pass


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def save_bundle(folder, pre, logistic, network, main, threshold, cfg, results=None):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    version = cfg.MODEL_VERSION + time.strftime("-%Y%m%d-%H%M%S")   # new for every training
    model = {"model_version": version, "main": main, "threshold": threshold,
             "preprocessor": pre.to_dict(),
             "logistic": {k: v.tolist() for k, v in logistic.get_params().items()},
             "network": {k: v.tolist() for k, v in network.get_params().items()}}
    (folder / "model.json").write_text(json.dumps(model), encoding="utf-8")
    meta = {"model_version": version, "created": time.strftime("%Y-%m-%d %H:%M"),
            "results": results or {}, "sha256": sha(folder / "model.json")}
    (folder / "meta.json").write_text(json.dumps(meta, indent=1), encoding="utf-8")
    return folder


def load_bundle(folder):
    folder = Path(folder)
    if not (folder / "model.json").is_file() or not (folder / "meta.json").is_file():
        raise BundleError("model.json or meta.json is missing")
    meta = json.loads((folder / "meta.json").read_text(encoding="utf-8"))
    if sha(folder / "model.json") != meta.get("sha256"):
        raise BundleError("model.json was changed after training - refusing to load")
    model = json.loads((folder / "model.json").read_text(encoding="utf-8"))
    missing = NEEDED - set(model)
    if missing:
        raise BundleError(f"missing in model.json: {', '.join(sorted(missing))}")
    n = len(model["preprocessor"]["names"])
    if len(model["logistic"]["w"]) != n or len(model["network"]["W1"]) != n:
        raise BundleError("the weights do not fit the features")
    if model["main"] not in ("logistic", "network") or not 0 < model["threshold"] < 1:
        raise BundleError("main must be logistic or network, and the threshold between 0 and 1")
    return model, meta


def unpack(folder, model_text, meta_text):
    """Write a bundle that came over the network to a NEW folder and check it there."""
    folder = Path(folder)
    folder.mkdir(parents=True)
    (folder / "model.json").write_text(model_text, encoding="utf-8")
    (folder / "meta.json").write_text(meta_text, encoding="utf-8")
    try:
        return load_bundle(folder)
    except (BundleError, ValueError, KeyError, TypeError, AttributeError) as e:
        shutil.rmtree(folder, ignore_errors=True)
        raise BundleError(f"bundle refused, the old model stays: {e}")
