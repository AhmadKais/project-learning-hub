import json

import numpy as np
import pytest

from model.bundle import BundleError, ModelBundle
from model.email_parser import parse
from model.spam_filter import SpamFilter
from model.training import train_bundle


@pytest.fixture(scope="module")
def trained(tmp_path_factory):
    import copy

    import config
    c = copy.deepcopy(config.CFG)
    c["features"]["vocab_size"] = 1000
    c["models"]["epochs"] = 20
    return train_bundle(c, cv=False)[0]


def test_save_load_same_answers(trained, tmp_path, tokenizer):
    trained.save(tmp_path)
    again = ModelBundle.load(tmp_path, tokenizer)
    X = trained.features.transform([parse("WIN a FREE prize now! call 0906"), parse("see you at 5")])
    for name in ("naive_bayes", "logreg"):
        assert np.allclose(trained.models[name].predict_proba(X), again.models[name].predict_proba(X))
    assert again.threshold == trained.threshold


def test_changed_file_is_refused(trained, tokenizer):
    files = trained.to_files()
    files["threshold.json"] = json.dumps(dict(trained.threshold, threshold=0.01))
    with pytest.raises(BundleError, match="checksum"):
        ModelBundle.from_files(files, tokenizer)


def test_missing_file_is_refused(trained, tokenizer):
    files = trained.to_files()
    del files["nb_model.json"]
    with pytest.raises(BundleError, match="missing"):
        ModelBundle.from_files(files, tokenizer)


def test_only_json_no_pickle(trained, tmp_path):
    trained.save(tmp_path)
    for f in tmp_path.glob("*.json"):
        json.loads(f.read_text(encoding="utf-8"))
    assert not list(tmp_path.glob("*.pkl")) and not list(tmp_path.glob("*.pickle"))


def test_spam_filter_verdict(trained):
    v = SpamFilter(trained).check("WINNER!! You have won a £1000 prize. Call 09061701461 to claim")
    assert v.verdict == "spam" and v.probability > 0.9
    assert len(v.top_reasons) == 5 and v.explanation.startswith("Marked as spam")
    assert SpamFilter(trained).check("ok see you at home later").verdict == "ham"
