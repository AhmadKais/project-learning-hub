import math
import time

from phishguard.ml.extractor import FEATURE_NAMES, FeatureExtractor
from phishguard.ml.features import entropy
from phishguard.ml.scaler import Scaler

E = FeatureExtractor()


def values(url):
    return dict(zip(FEATURE_NAMES, E.extract(url)[1]))


def test_eighteen_features_in_order():
    assert len(FEATURE_NAMES) == len(set(FEATURE_NAMES)) == 18
    assert FEATURE_NAMES[:3] == ["url_length", "host_length", "path_depth"]


def test_attack_url():
    v = values("http://www.paypal.com@192.168.4.7/verify-account/login.php")
    assert v["has_at_sign"] == 1 and v["has_ip_host"] == 1 and v["uses_https"] == 0
    assert v["has_suspicious_word"] == 3  # verify, account, login
    assert v["path_depth"] == 2


def test_brand_in_path_not_host():
    assert values("http://evil.ru/paypal/login")["brand_in_path_not_host"] == 1
    assert values("https://www.paypal.com/signin")["brand_in_path_not_host"] == 0


def test_subdomains_and_rare_tld():
    v = values("http://a.b.secure.example.xyz/")
    assert v["num_subdomains"] == 3 and v["tld_is_rare"] == 1


def test_entropy_by_hand():
    assert entropy("aaaa") == 0
    assert entropy("abab") == 1.0
    assert abs(entropy("abcd") - math.log2(4)) < 1e-12


def test_redos_input_is_fast():
    start = time.time()
    E.extract("http://a.com/" + "a1-" * 600 + "!")
    assert time.time() - start < 0.5


def test_scaler_uses_train_numbers():
    import numpy as np
    s = Scaler().fit(np.array([[1.0, 5.0], [3.0, 5.0]]))
    assert list(s.mean) == [2.0, 5.0] and list(s.std) == [1.0, 1.0]  # std 0 becomes 1
    assert s.transform([[4.0, 5.0]]).tolist() == [[2.0, 0.0]]
