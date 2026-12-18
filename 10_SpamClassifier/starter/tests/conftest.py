import copy
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import config  # noqa: E402
from model.data import load_messages  # noqa: E402
from model.tokenizer import Tokenizer, load_stopwords  # noqa: E402


@pytest.fixture(scope="session")
def data():
    return load_messages(config.CFG["data"]["messages"])


@pytest.fixture(scope="session")
def small(data):
    """600 messages (100 spam) - enough for fast tests."""
    texts, y = data
    rng = np.random.default_rng(0)
    idx = np.concatenate([rng.choice(np.where(y == 0)[0], 500, replace=False),
                          rng.choice(np.where(y == 1)[0], 100, replace=False)])
    return [texts[i] for i in idx], y[idx]


@pytest.fixture
def tokenizer():
    return Tokenizer(load_stopwords(config.CFG["data"]["stopwords"]))


@pytest.fixture
def cfg(tmp_path):
    c = copy.deepcopy(config.CFG)
    c["paths"]["bundle"] = tmp_path / "bundle"
    c["paths"]["db_server"] = tmp_path / "server.db"
    c["paths"]["db_training"] = tmp_path / "training.db"
    c["features"]["vocab_size"] = 1000
    c["models"]["epochs"] = 20
    return c
