# %% [markdown]
# # 01 · The faces, the preparation and the split per person
#
# **Read first:** `01_theory/00_intro.md` and `01_faces_as_numbers.md`.
# **Before:** run `python download_data.py` once in `solution/`.

# %%
import sys

import cv2
import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, "../solution")
import config
from ml.cropper import FaceCropper, NoFace
from ml.dataset import load_olivetti, split_per_person

raw = np.load(config.OLIVETTI)["images"]
X, names = load_olivetti(config.OLIVETTI)
print(raw.shape, "photos,", len(set(names)), "people,", X.shape[1], "numbers per photo")

# %% [markdown]
# ## One photo of each of the 40 people (AT&T Laboratories Cambridge)

# %%
fig, axes = plt.subplots(4, 10, figsize=(12, 5.4))
for p, ax in enumerate(axes.flat):
    ax.imshow(raw[p * 10], cmap="gray")
    ax.set_title(f"person_{p + 1:02d}", fontsize=7)
    ax.axis("off")
plt.show()

# %% [markdown]
# ## Histogram equalisation: a dark photo and a light photo look alike

# %%
dark = (raw[0] * 0.45).astype(np.uint8)
fig, axes = plt.subplots(2, 2, figsize=(7, 5))
for col, img in enumerate([dark, cv2.equalizeHist(dark)]):
    axes[0, col].imshow(img, cmap="gray", vmin=0, vmax=255)
    axes[0, col].axis("off")
    axes[1, col].hist(img.ravel(), bins=32)
axes[0, 0].set_title("dark")
axes[0, 1].set_title("equalised")
plt.tight_layout()
plt.show()

# %% [markdown]
# ## The face detector needs a border around a tightly cut face

# %%
cropper = FaceCropper()
plain = np.mean([cropper.find_face(cv2.resize(img, (192, 192))) is not None for img in raw])
border = np.mean([cropper.is_small_face(img) for img in raw])
ramp = np.tile(np.linspace(0, 255, 64), (64, 1)).astype(np.uint8)
print(f"found without a border: {plain:.3f}   with a 16 px border: {border:.3f}")
try:
    cropper.cut(ramp)
except NoFace as e:
    print("a ramp:", e)

# %% [markdown]
# ## The split per person: 6 / 2 / 2

# %%
train, val, test = split_per_person(names, config.SEED)
print(len(train), len(val), len(test))
names = np.array(names)
print("person_07 train photos:", sorted(int(i) % 10 for i in train[names[train] == "person_07"]))
print("person_07 test photos: ", sorted(int(i) % 10 for i in test[names[test] == "person_07"]))
