import numpy as np

from ml.encoder import Encoder
from ml.explainer import Explainer, describe
from ml.leak_check import drop_leaks
from ml.models import LogisticGD


def test_describe():
    b = {"lead_time": 210, "total_of_special_requests": 0}
    assert describe("lead_time", b) == "booked 210 days ahead"
    assert describe("total_of_special_requests", b) == "no special requests"
    assert describe("deposit_type=Non Refund", b) == "deposit: Non Refund"
    assert describe("agent=0", b) == "no travel agent"
    assert describe("country=other", b) == "guest from a less common country"
    assert describe("previous_cancellations", {"previous_cancellations": 2}) == \
        "cancelled 2 times before"


def test_reasons_follow_the_weights(sample, clean_booking):
    df, y = sample
    enc = Encoder(min_count=50).fit(drop_leaks(df))
    model = LogisticGD(len(enc.mean))
    model.w[enc.feature_names().index("lead_time")] = 3.0  # only lead time matters
    reasons = Explainer(model, enc).reasons(clean_booking)
    assert reasons == ["+ booked 210 days ahead"]


def test_contributions_zero_for_average_row(sample):
    df, y = sample
    enc = Encoder(min_count=50).fit(drop_leaks(df))
    model = LogisticGD(len(enc.mean))
    model.w[:] = 1.0
    assert np.all(Explainer(model, enc).contributions(np.zeros(len(enc.mean))) == 0)
