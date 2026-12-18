"""Read config.yaml once. Paths become absolute."""
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent


def load(path=ROOT / "config.yaml"):
    with open(path, encoding="utf-8") as f:
        cfg = yaml.safe_load(f)
    for section in ("data", "paths"):
        for name, value in cfg[section].items():
            if isinstance(value, str):
                cfg[section][name] = ROOT / value
    for name in ("cert", "key"):
        cfg["server"][name] = ROOT / cfg["server"][name]
    return cfg


CFG = load()
