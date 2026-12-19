"""Small made-up faces, so the tests run in seconds and without downloading anything."""
import sys
import types
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).parent.parent))

import config  # noqa: E402
from ml.cropper import FaceCropper, normalise  # noqa: E402


def make_faces(people=8, per_person=10, seed=0):
    """Each 'person' is a few soft blobs; every photo moves them a little and adds noise."""
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:64, 0:64]
    images, names = [], []
    for p in range(people):
        blobs = rng.uniform(12, 52, (4, 2))
        for _ in range(per_person):
            img = np.full((64, 64), 60.0)
            for cy, cx in blobs + rng.normal(0, 1.0, (4, 2)):
                img += 150 * np.exp(-((yy - cy) ** 2 + (xx - cx) ** 2) / 60)
            img += rng.normal(0, 6, (64, 64))
            images.append(np.clip(img, 0, 255).astype(np.uint8))
            names.append(f"person_{p + 1:02d}")
    return np.array(images), names


class FakeCropper(FaceCropper):
    """The real Haar detector cannot see made-up faces: every small picture counts as a face."""

    def is_small_face(self, gray):
        return gray.std() > 0


@pytest.fixture
def faces():
    images, names = make_faces()
    return images, np.array([normalise(i) for i in images]), names


@pytest.fixture
def cfg(tmp_path):
    c = types.SimpleNamespace(**{k: getattr(config, k) for k in dir(config) if k.isupper()})
    c.K, c.EPOCHS, c.PATIENCE, c.BATCH = 10, 200, 20, 16
    c.K_GRID, c.LR_GRID, c.LAM_GRID = [5, 10], [0.1], [0.001]
    c.STRANGERS_VAL, c.STRANGERS_TEST = 2, 2
    c.OLIVETTI = tmp_path / "olivetti" / "faces.npz"
    c.CONSENTED = tmp_path / "consented"
    c.BUNDLE_DIR = tmp_path / "bundles" / "current"
    c.SERVER_BUNDLE = tmp_path / "bundles" / "server"
    return c


@pytest.fixture
def small_bundle(faces, cfg):
    from ml.pipeline import train_final
    _, X, names = faces
    bundle, history, s, split = train_final(X, names, cfg, cfg.K, 0.1, 0.001)
    return bundle
