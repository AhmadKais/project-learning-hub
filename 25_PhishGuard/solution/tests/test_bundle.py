import json

import numpy as np
import pytest

import config
from phishguard.ml.bundle import Bundle, BundleError


def test_save_and_load(small_bundle, tmp_path):
    small_bundle.save(tmp_path)
    again = Bundle.load(tmp_path, config.CODE_VERSION)
    assert np.allclose(again.model.w, small_bundle.model.w) and again.threshold == 0.6
    assert sorted(p.name for p in tmp_path.iterdir()) == ["features.json", "meta.json",
                                                          "model.json", "scaler.json"]


def test_changed_weight_is_refused(small_bundle):
    files = small_bundle.to_files()
    model = json.loads(files["model.json"])
    model["threshold"] = 0.99
    files["model.json"] = json.dumps(model)
    with pytest.raises(BundleError, match="modified"):
        Bundle.from_files(files, config.CODE_VERSION)


def test_swapped_feature_order_is_refused(small_bundle):
    files = small_bundle.to_files()
    names = json.loads(files["features.json"])
    names[0], names[1] = names[1], names[0]
    files["features.json"] = json.dumps(names)
    with pytest.raises(BundleError, match="contract"):
        Bundle.from_files(files, config.CODE_VERSION)


def test_other_code_version_is_refused(small_bundle):
    with pytest.raises(BundleError, match="code version"):
        Bundle.from_files(small_bundle.to_files(), "9.9")


def test_missing_file_is_refused(small_bundle):
    files = small_bundle.to_files()
    del files["scaler.json"]
    with pytest.raises(BundleError, match="missing"):
        Bundle.from_files(files, config.CODE_VERSION)
