from data_access.db import Database
from data_access.repositories import RequestRepository, RunRepository, UserRepository
from server.auth import check_password, hash_password


def test_runs_epochs_and_the_compare_query():
    runs = RunRepository(Database(":memory:"))
    for k, acc in ((20, 0.91), (50, 0.94), (50, 0.92)):
        run = runs.start(k, 0.1, 0.001)
        runs.add_epoch(run, 1, 2.0, 2.5, 0.5)
        runs.finish(run, acc)
    assert runs.compare_k() == [{"k": 20, "best_val_acc": 0.91, "runs": 1}, {"k": 50, "best_val_acc": 0.94, "runs": 2}]
    assert len(runs.epochs(run)) == 1
    runs.delete(run)
    assert runs.epochs(run) == []  # ON DELETE CASCADE


def test_requests_keep_the_result_only():
    db = Database(":memory:")
    requests = RequestRepository(db)
    for result in ("person_07", "unknown", "unknown", "not_a_face"):
        requests.add("op", result, 0.5, 0.01, "fid-1.0")
    day = requests.results_by_day()[0]
    assert (day["known"], day["unknown"], day["not_a_face"], day["total"]) == (1, 2, 1, 4)
    columns = [r["name"] for r in db.read("PRAGMA table_info(requests)")]
    assert not any("image" in c or "photo" in c for c in columns)


def test_sql_injection_is_only_text():
    users = UserRepository(Database(":memory:"))
    users.add("x'); DROP TABLE users; --", "00", "hash", "operator")
    assert users.get("x'); DROP TABLE users; --")["role"] == "operator"


def test_passwords():
    salt, digest = hash_password("secret")
    user = {"salt": salt, "password_hash": digest}
    assert check_password(user, "secret") and not check_password(user, "Secret")
    assert hash_password("secret")[1] != digest  # a new salt every time
    assert not check_password(None, "secret")
