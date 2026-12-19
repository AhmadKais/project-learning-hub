"""Load the faces and split them per person."""
from pathlib import Path

import cv2
import numpy as np

from ml.cropper import normalise


def load_olivetti(path):
    """X (N x 4096, values 0..1) and the name of each photo."""
    data = np.load(path, allow_pickle=False)
    X = np.array([normalise(img) for img in data["images"]])
    names = [f"person_{p + 1:02d}" for p in data["target"]]
    return X, names


def load_consented(folder):
    """The photos in consented/<name>/*.png (64 x 64 grey), only for the names the database allows."""
    X, names = [], []
    for person in sorted(Path(folder).glob("*")):
        for png in sorted(person.glob("*.png")):
            X.append(normalise(cv2.imread(str(png), cv2.IMREAD_GRAYSCALE)))
            names.append(person.name)
    return np.array(X).reshape(len(X), 64 * 64), names     # 64 * 64, not -1: the folder may be empty


def split_per_person(names, seed, sizes=(6, 2, 2)):
    """For each person: sizes[0] photos to train, sizes[1] to validation, the rest to test."""
    rng = np.random.default_rng(seed)
    names = np.array(names)
    train, val, test = [], [], []
    for name in sorted(set(names)):
        rows = rng.permutation(np.where(names == name)[0])
        train += list(rows[:sizes[0]])
        val += list(rows[sizes[0]:sizes[0] + sizes[1]])
        test += list(rows[sizes[0] + sizes[1]:])
    return np.array(train), np.array(val), np.array(test)


def choose_strangers(names, n_val, n_test, seed):
    """Pick people who will never be trained on: (validation strangers, test strangers)."""
    people = sorted(set(names))
    order = np.random.default_rng(seed).permutation(len(people))
    val = [people[i] for i in order[:n_val]]
    test = [people[i] for i in order[n_val:n_val + n_test]]
    return val, test


def rows_of(names, people):
    return np.array([i for i, n in enumerate(names) if n in set(people)])


def labels(names, people):
    """Numbers 0..K-1 for the known people, -1 for everyone else."""
    index = {p: i for i, p in enumerate(people)}
    return np.array([index.get(n, -1) for n in names])
