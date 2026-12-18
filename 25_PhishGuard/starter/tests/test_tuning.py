import config
from phishguard.ml.dataset import load_urls
from phishguard.ml.extractor import FeatureExtractor
from phishguard.ml.tuning import cross_validate, domain_folds


def test_folds_never_share_a_domain():
    domains = ["a.com", "a.com", "b.com", "c.com", "c.com", "d.com", "e.com", "f.com"]
    folds = domain_folds(domains, k=3)
    for train, test in folds:
        assert not {domains[i] for i in train} & {domains[i] for i in test}
    assert sorted(i for _, test in folds for i in test) == list(range(8))


def test_cross_validate_gives_mean_and_std():
    df = load_urls(config.DATA_CSV).sample(1500, random_state=1)
    X = FeatureExtractor().matrix(df["url"])
    r = cross_validate("logistic_regression", {"lr": 0.1, "reg": 0.001}, X, df["label"].values,
                       df["domain"].values, k=3)
    mean, std = r["f1"]
    assert 0.5 < mean < 1 and 0 <= std < 0.2
