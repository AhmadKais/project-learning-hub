import numpy as np

from ml.encoder import Encoder
from ml.leak_check import drop_leaks
from ml.time_split import TimeSplit


def train_part(sample):
    df, y = sample
    return TimeSplit().split(drop_leaks(df), y)[0][0]


def test_scaled_train_has_mean_zero(sample):
    tr = train_part(sample)
    X = Encoder(min_count=50).fit(tr).transform(tr)
    assert np.allclose(X.mean(axis=0), 0, atol=1e-9)
    assert X.shape[1] == len(Encoder(min_count=50).fit(tr).feature_names())


def test_unknown_country_becomes_other(sample, clean_booking):
    enc = Encoder(min_count=50).fit(train_part(sample))
    clean_booking["country"] = "XYZ"
    x = enc.transform(clean_booking)
    names = enc.feature_names()
    raw = x[0] * enc.std + enc.mean
    assert round(raw[names.index("country=other")], 6) == 1


def test_dict_round_trip(sample, clean_booking):
    enc = Encoder(min_count=50).fit(train_part(sample))
    enc2 = Encoder.from_dict(enc.to_dict())
    assert np.allclose(enc.transform(clean_booking), enc2.transform(clean_booking))
