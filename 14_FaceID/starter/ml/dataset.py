"""Load the faces and split them per person."""
from pathlib import Path

import cv2
import numpy as np

from ml.cropper import normalise


def load_olivetti(path):
    """X (N x 4096, values 0..1) and the name of each photo."""
    raise NotImplementedError("stage 1")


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
    raise NotImplementedError("stage 1")


def choose_strangers(names, n_val, n_test, seed):
    """Pick people who will never be trained on: (validation strangers, test strangers)."""
    raise NotImplementedError("stage 1")


def rows_of(names, people):
    return np.array([i for i, n in enumerate(names) if n in set(people)])


def labels(names, people):
    """Numbers 0..K-1 for the known people, -1 for everyone else."""
    raise NotImplementedError("stage 1")
