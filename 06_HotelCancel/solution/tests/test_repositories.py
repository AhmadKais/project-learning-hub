from data_access.db import connect
from data_access.repositories import BookingRepository, RunRepository


def test_forecast_is_sum_of_risks(tmp_path, clean_booking):
    repo = BookingRepository(connect(tmp_path / "t.db"))
    b = clean_booking
    repo.add(b, 0.2)
    repo.add(b, 0.5)
    assert repo.forecast("2017-07-15") == (2, 0.7)
    assert [r["cancel_prob"] for r in repo.by_date("2017-07-15")] == [0.5, 0.2]
    assert repo.forecast("2017-07-16") == (0, 0.0)


def test_run_with_epochs(tmp_path):
    con = connect(tmp_path / "t.db")
    history = [{"epoch": 1, "train_loss": 0.6, "val_loss": 0.6, "val_auc": 0.8}]
    run_id = RunRepository(con).add("mlp", 0.87, 0.85, "bundles/v1", history)
    assert con.execute("SELECT COUNT(*) FROM epochs WHERE run_id = ?", (run_id,)).fetchone()[0] == 1
