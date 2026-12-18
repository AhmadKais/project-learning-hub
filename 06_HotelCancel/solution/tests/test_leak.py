from ml.leak_check import AFTER_BOOKING, LeakCheck, drop_leaks


def test_status_column_is_flagged(sample):
    df, y = sample
    flagged = [c for c, s in LeakCheck().scan(df, y)]
    assert "reservation_status" in flagged


def test_normal_columns_not_flagged(sample):
    df, y = sample
    flagged = [c for c, s in LeakCheck().scan(df, y)]
    assert "lead_time" not in flagged and "country" not in flagged


def test_drop_leaks(sample):
    df, y = sample
    left = drop_leaks(df)
    assert not set(AFTER_BOOKING) & set(left.columns)
    assert "lead_time" in left.columns


def test_column_score_perfect_column():
    import numpy as np
    y = np.array([0, 1, 0, 1])
    assert LeakCheck().column_score(np.array(["a", "b", "a", "b"]), y) == 1.0
