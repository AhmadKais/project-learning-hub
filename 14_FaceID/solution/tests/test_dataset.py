import numpy as np

from ml.dataset import choose_strangers, labels, load_consented, load_olivetti, rows_of, split_per_person


def test_load_olivetti_names_and_values(tmp_path, faces):
    images, _, _ = faces
    np.savez(tmp_path / "f.npz", images=images[:20], target=np.repeat([0, 1], 10))
    X, names = load_olivetti(tmp_path / "f.npz")
    assert X.shape == (20, 4096)
    assert 0 <= X.min() and X.max() <= 1
    assert names[0] == "person_01" and names[-1] == "person_02"


def test_split_is_6_2_2_for_every_person(faces):
    _, _, names = faces
    train, val, test = split_per_person(names, 42)
    names = np.array(names)
    for person in set(names):
        assert [(names[part] == person).sum() for part in (train, val, test)] == [6, 2, 2]


def test_no_photo_in_two_parts(faces):
    train, val, test = split_per_person(faces[2], 42)
    assert not set(train) & set(val) and not set(train) & set(test) and not set(val) & set(test)
    assert len(train) + len(val) + len(test) == len(faces[2])


def test_same_seed_same_split(faces):
    a = split_per_person(faces[2], 1)
    b = split_per_person(faces[2], 1)
    c = split_per_person(faces[2], 2)
    assert all((x == y).all() for x, y in zip(a, b))
    assert not (a[0] == c[0]).all()


def test_strangers_are_two_different_groups(faces):
    val, test = choose_strangers(faces[2], 2, 2, 42)
    assert len(val) == 2 and len(test) == 2 and not set(val) & set(test)


def test_labels_and_rows():
    names = ["a", "b", "a", "c"]
    assert list(labels(names, ["a", "b"])) == [0, 1, 0, -1]
    assert list(rows_of(names, ["c", "b"])) == [1, 3]


def test_load_consented_when_the_last_person_was_deleted(tmp_path):
    X, names = load_consented(tmp_path)      # the folder is there, nobody is in it
    assert X.shape == (0, 4096) and names == []
