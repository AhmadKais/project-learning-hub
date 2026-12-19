from ml.dataset import labels, split_per_person
from ml.pipeline import strangers
from ml.tuning import grid_search, train_one


def test_grid_has_every_setting_best_first(faces, cfg):
    _, X, names = faces
    y = labels(names, sorted(set(names)))
    train, val, _ = split_per_person(names, cfg.SEED)
    rows = grid_search(X, y, train, val, cfg)
    assert len(rows) == 2
    assert rows[0]["val_acc"] >= rows[1]["val_acc"]


def test_made_up_faces_are_learned(faces, cfg):
    _, X, names = faces
    y = labels(names, sorted(set(names)))
    train, val, test = split_per_person(names, cfg.SEED)
    pca, model, history, stopper = train_one(X, y, train, val, 10, 0.1, 0.001, cfg)
    assert (model.predict(pca.coefficients(X[test])) == y[test]).mean() >= 0.9
    assert 1 <= stopper.best_epoch <= len(history)


def test_stranger_experiment(faces, cfg):
    _, X, names = faces
    s = strangers(X, names, cfg, 10, 0.1, 0.001)
    assert not set(s["strangers_val"]) & set(s["strangers_test"])
    assert s["known_accepted_val"] >= cfg.MIN_KNOWN_ACCEPTED
    assert 0 <= s["strangers_rejected"] <= 1
