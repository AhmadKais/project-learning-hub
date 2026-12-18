import config
from phishguard.ml.dataset import domain_split, load_urls, shared_domains


def test_clean_data():
    df = load_urls(config.DATA_CSV)
    assert len(df) > 11000 and df["url"].is_unique
    assert 0.45 < df["label"].mean() < 0.55


def test_split_by_domain_has_no_leak():
    df = load_urls(config.DATA_CSV)
    train, val, test = domain_split(df, 42)
    assert len(train) + len(val) + len(test) == len(df)
    assert not shared_domains(df, train, test) and not shared_domains(df, train, val)
    assert list(domain_split(df, 42)[2]) == list(test)  # the same seed, the same split
