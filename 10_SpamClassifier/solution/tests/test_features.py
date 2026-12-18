import numpy as np

from model.email_parser import parse
from model.features import FeatureEngineer


def fitted(tokenizer, texts):
    return FeatureEngineer(tokenizer, 300).fit([parse(t) for t in texts])


def test_shape_and_l2_norm(tokenizer, small):
    texts, y = small
    fe = fitted(tokenizer, texts)
    X = fe.transform([parse(t) for t in texts[:20]]).toarray()
    assert X.shape == (20, 307) and len(fe.feature_names()) == 307
    norms = np.sqrt((X[:, :300] ** 2).sum(axis=1))
    assert np.allclose(norms[norms > 0], 1.0)
    assert X[:, 300:].min() >= 0 and X[:, 300:].max() <= 1


def test_vocab_comes_from_train_only(tokenizer):
    fe = fitted(tokenizer, ["cheap pills now", "cheap watch"])
    assert "cheap" in fe.vocab and "lottery" not in fe.vocab
    x = fe.transform([parse("lottery lottery")]).toarray()[0]
    assert x[:len(fe.vocab)].sum() == 0  # an unknown word gives nothing, no crash


def test_idf_rare_word_counts_more(tokenizer):
    fe = fitted(tokenizer, ["cheap pills", "cheap watch", "cheap shoes"])
    assert fe.idf[fe.vocab["pills"]] > fe.idf[fe.vocab["cheap"]]


def test_dict_round_trip(tokenizer, small):
    texts, _ = small
    fe = fitted(tokenizer, texts)
    fe2 = FeatureEngineer.from_dict(fe.to_dict(), tokenizer)
    m = [parse(texts[0])]
    assert np.allclose(fe.transform(m).toarray(), fe2.transform(m).toarray())
