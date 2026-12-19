"""Download the Olivetti faces (AT&T Laboratories Cambridge, 400 photos of 40 people) and save
a few JPEG samples to try the app with.   python download_data.py"""
import shutil

import cv2
import numpy as np
from sklearn.datasets import fetch_olivetti_faces

import config
from ml.dataset import load_olivetti, split_per_person

cache = config.DATA_DIR / "_download"
faces = fetch_olivetti_faces(data_home=str(cache), shuffle=False)
config.OLIVETTI.parent.mkdir(parents=True, exist_ok=True)
images = (faces.images * 255).round().astype(np.uint8)
np.savez_compressed(config.OLIVETTI, images=images, target=faces.target.astype(np.int16))
shutil.rmtree(cache, ignore_errors=True)
print("saved", config.OLIVETTI, images.shape)

# samples: test photos of two known people, and two things that are not faces
_, names = load_olivetti(config.OLIVETTI)
_, _, test = split_per_person(names, config.SEED, config.SPLIT)
config.SAMPLES.mkdir(parents=True, exist_ok=True)
for i in [next(i for i in test if names[i] == who) for who in ("person_01", "person_07")]:
    cv2.imwrite(str(config.SAMPLES / f"{names[i]}_test.jpg"), images[i])
rng = np.random.default_rng(1)
cv2.imwrite(str(config.SAMPLES / "noise.jpg"), rng.integers(0, 256, (64, 64)).astype(np.uint8))
cv2.imwrite(str(config.SAMPLES / "gradient.jpg"), np.tile(np.linspace(0, 255, 64), (64, 1)).astype(np.uint8))
print("samples in", config.SAMPLES)
