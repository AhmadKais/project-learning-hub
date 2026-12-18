from ml.dataset import year_month
from ml.time_split import TimeSplit, random_indexes


def test_test_is_after_train(sample):
    df, y = sample
    tr, va, te = TimeSplit().indexes(df)
    ym = year_month(df)
    assert ym[tr].max() < ym[va].min()
    assert ym[va].max() < ym[te].min()
    assert len(tr) + len(va) + len(te) == len(df)


def test_split_returns_frames(sample):
    df, y = sample
    (a, ya), (b, yb), (c, yc) = TimeSplit().split(df, y)
    assert len(a) == len(ya) and len(c) == len(yc)
    assert a.index[0] == 0


def test_random_indexes_cover_everything():
    a, b, c = random_indexes(100)
    assert sorted(list(a) + list(b) + list(c)) == list(range(100))
