import json

import pytest

from ml.bundle import BundleError, load_bundle, unpack
from ml.predictor import Predictor, UnknownTeam


def test_bundle_round_trip(bundle_dir):
    model, meta = load_bundle(bundle_dir)
    assert model["k"] == 40 and len(model["W"]) == 2 and meta["model_version"].startswith("mp-1.0-")
    assert len(model["ratings"]) == 8 and "Pink" in model["ratings"]


def test_bundle_hash(bundle_dir):
    """One changed byte in model.json and the bundle is refused."""
    path = bundle_dir / "model.json"
    text = path.read_text(encoding="utf-8")
    path.write_text(text.replace('"k": 40', '"k": 41'), encoding="utf-8")
    with pytest.raises(BundleError, match="changed"):
        load_bundle(bundle_dir)


def test_missing_key_or_bad_shape_refused(tmp_path, bundle_dir):
    import hashlib
    model = json.loads((bundle_dir / "model.json").read_text(encoding="utf-8"))
    for broken in [{k: v for k, v in model.items() if k != "h"}, {**model, "b": [0, 0]}, {**model, "ratings": {}}]:
        text = json.dumps(broken)
        meta = json.dumps({"sha256": hashlib.sha256(text.encode()).hexdigest()})
        with pytest.raises(BundleError):
            unpack(tmp_path / f"x{len(text)}", text, meta)


def test_predict(bundle_dir):
    p = Predictor(load_bundle(bundle_dir)[0])
    a = p.predict("Red", "Pink", neutral=True)
    assert a["home_win"] > a["away_win"] and abs(a["home_win"] + a["draw"] + a["away_win"] - 1) < 0.01
    assert p.predict("Pink", "Red", True)["home_win"] < a["away_win"] + 0.05
    assert p.predict("Gold", "Grey", False)["home_win"] > p.predict("Gold", "Grey", True)["home_win"]
    with pytest.raises(UnknownTeam):
        p.predict("Red", "Atlantis", True)


def test_new_result_moves_the_ratings(bundle_dir):
    p = Predictor(load_bundle(bundle_dir)[0])
    before = p.rater.rating("Pink")
    p.add_result("Pink", "Red", 3, 0, neutral=False)
    assert p.rater.rating("Pink") > before
