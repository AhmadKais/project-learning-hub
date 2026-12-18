import numpy as np

from model.data import load_messages, overlap, stratified_split


def test_load_removes_duplicates(data):
    texts, y = data
    assert len(texts) == len(set(texts)) == 5171
    assert 0.12 < y.mean() < 0.14


def test_bad_lines_are_skipped(tmp_path):
    f = tmp_path / "m.txt"
    f.write_text("ham\thello\nspam\tWIN now\nbroken line\nham\t\nham\thello\n", encoding="utf-8")
    texts, y = load_messages(f)
    assert texts == ["hello", "WIN now"] and list(y) == [0, 1]


def test_split_keeps_spam_share_and_no_overlap(data):
    texts, y = data
    tr, va, te = stratified_split(y, 42)
    assert len(tr) + len(va) + len(te) == len(y)
    for part in (tr, va, te):
        assert abs(y[part].mean() - y.mean()) < 0.01
    assert overlap(texts, tr, te) == 0 and overlap(texts, va, te) == 0
    assert np.array_equal(stratified_split(y, 42)[2], te)  # the same seed, the same test part
