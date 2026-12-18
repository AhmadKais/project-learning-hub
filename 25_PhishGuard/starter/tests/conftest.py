import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import config  # noqa: E402


@pytest.fixture(scope="session")
def small_bundle():
    """A logistic model trained on 2,000 real URLs - enough for the bundle, predictor and server tests."""
    from phishguard.ml.bundle import Bundle
    from phishguard.ml.dataset import load_urls
    from phishguard.ml.extractor import FeatureExtractor
    from phishguard.ml.logistic import LogisticRegression
    from phishguard.ml.scaler import Scaler
    df = load_urls(config.DATA_CSV).sample(2000, random_state=0)
    X = FeatureExtractor().matrix(df["url"])
    scaler = Scaler().fit(X)
    model = LogisticRegression(0.1, 0.001).fit(scaler.transform(X), df["label"].values, epochs=20)
    meta = {"version": "pg-test", "trained_at": "2027-01-01", "code_version": config.CODE_VERSION,
            "val": {"precision": 0.9, "recall": 0.6, "f1": 0.72}}
    return Bundle(model, scaler, 0.6, meta)


@pytest.fixture
def toy():
    rng = np.random.default_rng(0)
    X = rng.normal(size=(300, 4))
    y = (X[:, 0] - X[:, 1] + 0.5 * X[:, 2] > 0).astype(int)
    return X, y
