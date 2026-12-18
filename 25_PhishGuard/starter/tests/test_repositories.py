import config
from phishguard.data.database import Database
from phishguard.data.repositories import DatasetRepository, ScanRepository
from phishguard.ml.dataset import domain_split, load_urls
from phishguard.ml.predictor import Predictor


def repo():
    return ScanRepository(Database.get(":memory:"))


def test_scan_with_its_18_features(small_bundle):
    scans = repo()
    r = Predictor(small_bundle).scan("http://evil.ru/paypal/login")
    sid = scans.add(r)
    rows = scans.db.read("SELECT * FROM features_log WHERE scan_id = ?", (sid,))
    assert len(rows) == 18 and scans.history()[0]["url"] == "http://evil.ru/paypal/login"


def test_sql_injection_is_only_text(small_bundle):
    scans = repo()
    url = "http://a.com/?q=';DROP TABLE scans;--"
    scans.add(Predictor(small_bundle).scan(url))
    assert scans.history()[0]["url"] == url


def test_feedback_stats_and_wrong_features(small_bundle):
    scans = repo()
    sid = scans.add(Predictor(small_bundle).scan("http://192.168.1.1/login"))
    assert scans.set_feedback(sid, "wrong") and not scans.set_feedback(999, "wrong")
    assert scans.daily_stats()[0]["scans"] == 1
    assert len(scans.wrong_features()) == 5


def test_delete_cascades(small_bundle):
    scans = repo()
    scans.add(Predictor(small_bundle).scan("http://a.com/"))
    scans.delete_all()
    assert scans.db.read("SELECT COUNT(*) AS n FROM features_log")[0]["n"] == 0


def test_leak_query_returns_nothing():
    df = load_urls(config.DATA_CSV)
    data = DatasetRepository(Database.get(":memory:"))
    data.save_split(df, domain_split(df, 42))
    assert data.leaking_domains() == []
