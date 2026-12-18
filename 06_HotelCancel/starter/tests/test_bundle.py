import numpy as np
import pytest

from ml.bundle import Bundle, BundleError
from ml.encoder import Encoder
from ml.leak_check import drop_leaks
from ml.models import MLP


@pytest.fixture
def saved(tmp_path, sample, clean_booking):
    df, y = sample
    enc = Encoder(min_count=50).fit(drop_leaks(df))
    model = MLP(len(enc.mean), hidden=4)
    Bundle(model, enc, 0.7).save(tmp_path)
    return tmp_path, model.predict_proba(enc.transform(clean_booking))


def test_load_gives_same_answer(saved, clean_booking):
    folder, p = saved
    b = Bundle.load(folder)
    assert b.threshold == 0.7
    assert np.allclose(b.model.predict_proba(b.encoder.transform(clean_booking)), p)


def test_changed_byte_is_refused(saved):
    folder, _ = saved
    data = bytearray((folder / "model.npz").read_bytes())
    data[-10] ^= 1
    (folder / "model.npz").write_bytes(bytes(data))
    with pytest.raises(BundleError):
        Bundle.load(folder)


def test_missing_files(tmp_path):
    with pytest.raises(BundleError):
        Bundle.load(tmp_path)
