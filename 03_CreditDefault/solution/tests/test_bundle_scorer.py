import hashlib
import json

import pytest

from ml.bundle import BundleError, load_bundle, unpack
from ml.scorer import BadCustomer, ScoringService
from tests.conftest import customer


def test_bundle_round_trip(bundle_dir):
    model, meta = load_bundle(bundle_dir)
    assert model["main"] in ("logistic", "network") and 0 < model["threshold"] < 1
    assert len(model["logistic"]["w"]) == len(model["preprocessor"]["names"]) == 26


def test_bundle_hash(bundle_dir):
    """One changed number in model.json and the bundle is refused."""
    path = bundle_dir / "model.json"
    path.write_text(path.read_text(encoding="utf-8").replace('"threshold": 0.', '"threshold": 0.0', 1),
                    encoding="utf-8")
    with pytest.raises(BundleError, match="changed"):
        load_bundle(bundle_dir)


def test_broken_bundles_refused(bundle_dir, tmp_path):
    model = json.loads((bundle_dir / "model.json").read_text(encoding="utf-8"))
    for i, broken in enumerate([{k: v for k, v in model.items() if k != "threshold"}, {**model, "main": "tree"},
                                {**model, "logistic": {"w": [0.0], "b": 0.0}}]):
        text = json.dumps(broken)
        with pytest.raises(BundleError):
            unpack(tmp_path / f"x{i}", text, json.dumps({"sha256": hashlib.sha256(text.encode()).hexdigest()}))
    with pytest.raises(BundleError):
        unpack(tmp_path / "y", "not json", "{}")


def test_score(bundle_dir, cfg):
    service = ScoringService(load_bundle(bundle_dir)[0], cfg)
    late = service.score(customer(PAY_0=3, PAY_2=3))
    on_time = service.score(customer(PAY_0=-1, PAY_2=-1, PAY_3=-1, BILL_AMT1=1000, PAY_AMT1=1000))
    assert late["risk"] > on_time["risk"] and late["call"] and len(late["reasons"]) == 3


def test_server_input(bundle_dir, cfg):
    """A missing field, a wrong value, text instead of a number -> a clear error, never a crash."""
    service = ScoringService(load_bundle(bundle_dir)[0], cfg)
    for bad, field in [({k: v for k, v in customer().items() if k != "AGE"}, "AGE"), (customer(AGE=7), "AGE"),
                       (customer(PAY_0="2"), "PAY_0"), (customer(LIMIT_BAL=True), "LIMIT_BAL")]:
        with pytest.raises(BadCustomer) as e:
            service.score(bad)
        assert e.value.field == field
    with pytest.raises(BadCustomer):
        service.score([1, 2, 3])
    assert service.score(customer(EDUCATION=6))["risk"] >= 0       # an unknown code is "other", not an error
