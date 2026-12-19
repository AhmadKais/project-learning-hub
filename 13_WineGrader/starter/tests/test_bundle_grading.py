import json

import pytest

from ml.bundle import Bundle
from ml.errors import BundleError, WineGraderError
from ml.grading import GradingService, check_wine
from tests.conftest import real_wine


def test_round_trip(bundle_dir, cfg):
    b = Bundle.load(bundle_dir, cfg.FEATURES)
    assert b.X.shape == (200, 12) and b.model["k"] == 5 and b.meta["model_version"].startswith(cfg.MODEL_VERSION + "-")


def test_changed_weights_refused(bundle_dir, cfg):
    model = json.loads((bundle_dir / "model.json").read_text())
    model["weights"][10] = 9.0
    (bundle_dir / "model.json").write_text(json.dumps(model))
    with pytest.raises(BundleError, match="changed"):
        Bundle.load(bundle_dir, cfg.FEATURES)


def test_feature_order_mismatch_refused(bundle_dir, cfg):
    other = cfg.FEATURES[::-1]
    with pytest.raises(BundleError, match="feature order"):
        Bundle.load(bundle_dir, other)


def test_missing_file(bundle_dir, cfg):
    (bundle_dir / "scaler.json").unlink()
    with pytest.raises(BundleError, match="missing"):
        Bundle.load(bundle_dir, cfg.FEATURES)


def test_only_json(bundle_dir):
    assert sorted(p.name for p in bundle_dir.iterdir()) == ["meta.json", "model.json", "scaler.json", "train.json"]


@pytest.mark.parametrize("wine, word", [(real_wine()[:11], "12 numbers"), (real_wine(ph=15), "ph"),
                                        (real_wine(alcohol="9"), "alcohol"), (real_wine(is_red=0.5), "is_red"),
                                        (real_wine(chlorides=float("nan")), "chlorides"),
                                        (real_wine(density=True), "density")])
def test_bad_wines_refused(cfg, wine, word):
    with pytest.raises(WineGraderError, match=word):
        check_wine(wine, cfg)


def test_grade_with_explanation(bundle_dir, cfg):
    service = GradingService(Bundle.load(bundle_dir, cfg.FEATURES), cfg)
    answer = service.grade(real_wine(alcohol=13.5))
    assert answer["grade"] == "high" and 0 < answer["confidence"] <= 1
    assert len(answer["neighbours"]) == 5
    wine_id, grade, dist, raw = answer["neighbours"][0]
    assert 1 <= wine_id <= 200 and grade in cfg.GRADES and len(raw) == 12 and 8 <= raw[10] <= 14


def test_audit_flags_a_strange_label(bundle_dir, cfg):
    service = GradingService(Bundle.load(bundle_dir, cfg.FEATURES), cfg)
    assert service.audit(real_wine(alcohol=13.8), 3)          # strong wine marked low: suspicious
    assert not service.audit(real_wine(alcohol=13.8), 8)
