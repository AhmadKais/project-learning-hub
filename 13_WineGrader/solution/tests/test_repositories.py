import numpy as np
import pytest

import config
from data_access.db import Database
from data_access.eval_repository import EvaluationRepository
from data_access.server_repository import ServerRepository
from data_access.wine_repository import WineRepository
from tests.conftest import real_wine


@pytest.fixture
def db():
    return Database(":memory:")


def test_evaluations(db):
    wines, evals = WineRepository(db), EvaluationRepository(db)
    ids = wines.add_many(np.array([real_wine(), real_wine(is_red=0)]), [5, 6], np.array([-1, -1]))
    result = {"accuracy": 0.5, "macro_f1": 0.4, "recall_high": 0.0, "confusion": [[1, 0, 0], [1, 0, 0], [0, 0, 0]]}
    eid = evals.add("knn-weighted", "knn", 0, result, {"k": 5, "p": 1, "alpha": 0.5, "scaling": "zscore"}, "linear")
    evals.add_predictions(eid, ids, [0, 0])
    evals.add_weights(eid, config.FEATURES, np.ones(12), 0)
    evals.save_folds(ids, [[0], [1]], 42)
    assert db.read("SELECT SUM(count) AS n FROM confusion")[0]["n"] == 2
    assert {r["is_red"]: r["acc"] for r in evals.by_type([eid])} == {1: 1.0, 0: 0.0}
    assert evals.weight_stability([eid])[0]["mean_w"] == 1.0
    db.write("DELETE FROM evaluations WHERE id = ?", (eid,))
    assert db.read("SELECT COUNT(*) AS n FROM predictions")[0]["n"] == 0      # CASCADE


def test_server_repository(db):
    repo = ServerRepository(db)
    repo.add_key("seif", "h1", "lab")
    assert repo.find_key("h1") == {"name": "seif", "role": "lab"} and repo.find_key("nope") is None
    repo.add_grading("seif", real_wine(), {"grade": "low", "confidence": 0.8, "model_version": "wg-1.0"})
    assert repo.history("seif")[0]["wine"] == real_wine() and repo.history("other") == []
    repo.add_pending("seif", real_wine(), 8, True)
    assert len(repo.take_pending()) == 1 and repo.take_pending() == []      # handed over once
