"""One training run of machine A: data, run row, bundle. Used by train.py and by the training window."""
from data_access.repositories import PeopleRepository, RunRepository
from ml.callbacks import HistoryLogger
from ml.dataset import labels, split_per_person
from ml.evaluator import per_person
from ml.pipeline import load_all, train_final


def olivetti_people(people):
    """The 40 Olivetti people are in the people table too (source olivetti, no consent needed)."""
    have = people.names()
    for p in range(1, 41):
        if f"person_{p:02d}" not in have:
            people.add(f"person_{p:02d}", "olivetti", 10)


def run_training(cfg, db, k, lr, lam, callbacks=(), user_id=None):
    people, runs = PeopleRepository(db), RunRepository(db)
    olivetti_people(people)
    X, names = load_all(cfg, allowed=people.names())
    run_id = runs.start(k, lr, lam, user_id)
    bundle, history, s, _ = train_final(X, names, cfg, k, lr, lam, [HistoryLogger(runs, run_id), *callbacks])
    bundle.meta["run_id"] = run_id
    runs.finish(run_id, bundle.meta["val_acc"], None, s["known_accepted"], s["strangers_rejected"])
    bundle.save(cfg.BUNDLE_DIR)
    return bundle, history, s


def validation_by_person(cfg, bundle):
    """{name: validation accuracy} - who is recognised less well?"""
    X, names = load_all(cfg, allowed=set(bundle.names))
    y = labels(names, bundle.names)
    _, val, _ = split_per_person(names, cfg.SEED, cfg.SPLIT)
    pred = bundle.model.predict(bundle.pca.coefficients(X[val]))
    return per_person(bundle.names, y[val], pred)
