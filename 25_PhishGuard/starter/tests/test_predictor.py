import pytest

from phishguard.ml.explainer import reason_text, sentence
from phishguard.ml.predictor import Predictor
from phishguard.models import PhishGuardError, ScanResult


def test_scan_attack_url(small_bundle):
    r = Predictor(small_bundle).scan("http://www.paypal.com@192.168.4.7/verify-account/login.php")
    assert r.verdict == "suspicious" and r.host == "192.168.4.7"
    assert len(r.reasons) == 3 and len(r.raw_values) == 18
    assert r.elapsed_ms < 50
    assert sentence(r.verdict, r.reasons).startswith("Suspicious because")


def test_scan_normal_url(small_bundle):
    r = Predictor(small_bundle).scan("https://www.wikipedia.org/")
    assert r.verdict == "safe" and r.probability < r.threshold


def test_bad_url(small_bundle):
    with pytest.raises(PhishGuardError):
        Predictor(small_bundle).scan("x" * 3000)


def test_reason_wording():
    assert "IP" in reason_text("has_ip_host", 2.0, 1.5)
    assert reason_text("num_hyphens", -0.8, 0.4) == "num hyphens is lower than usual (raises the risk)"


def test_value_object_checks():
    with pytest.raises(ValueError):
        ScanResult("u", "h", "maybe", 0.5, 0.5, "v", [], {}, {}, 1.0)
