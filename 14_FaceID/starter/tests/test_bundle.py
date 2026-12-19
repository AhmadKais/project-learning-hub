import json

import numpy as np
import pytest

from ml.bundle import Bundle, BundleError


def test_save_and_load_give_the_same_answers(small_bundle, faces, tmp_path):
    small_bundle.save(tmp_path / "b")
    again = Bundle.load(tmp_path / "b")
    Z1 = small_bundle.pca.coefficients(faces[1][:10])
    Z2 = again.pca.coefficients(faces[1][:10])
    assert np.allclose(small_bundle.model.predict_proba(Z1), again.model.predict_proba(Z2))
    assert again.names == small_bundle.names and again.rule.t_prob == small_bundle.rule.t_prob


def test_a_changed_file_is_refused(small_bundle, tmp_path):
    small_bundle.save(tmp_path / "b")
    t = json.loads((tmp_path / "b" / "thresholds.json").read_text())
    t["t_prob"] = 0.0  # someone tries to accept everybody
    (tmp_path / "b" / "thresholds.json").write_text(json.dumps(t))
    with pytest.raises(BundleError, match="sha256"):
        Bundle.load(tmp_path / "b")


def test_a_missing_file_is_refused(small_bundle, tmp_path):
    small_bundle.save(tmp_path / "b")
    (tmp_path / "b" / "faces.npy").unlink()
    with pytest.raises(BundleError, match="missing"):
        Bundle.load(tmp_path / "b")


def test_a_pickled_file_is_never_loaded(small_bundle, tmp_path):
    small_bundle.save(tmp_path / "b")
    np.save(tmp_path / "b" / "mean.npy", np.array([{"evil": 1}], dtype=object))  # needs pickle
    meta = json.loads((tmp_path / "b" / "meta.json").read_text())
    from ml.bundle import sha256
    meta["sha256"]["mean.npy"] = sha256(tmp_path / "b" / "mean.npy")
    (tmp_path / "b" / "meta.json").write_text(json.dumps(meta))
    with pytest.raises(ValueError):
        Bundle.load(tmp_path / "b")
