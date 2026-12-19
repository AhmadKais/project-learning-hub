import cv2
import numpy as np
import pytest

import config
from ml.cropper import FaceCropper, ImageError, NoFace, normalise, to_jpeg


@pytest.fixture(scope="module")
def cropper():
    return FaceCropper()


def test_too_big_is_refused_before_decoding(cropper):
    with pytest.raises(ImageError, match="2 MB"):
        cropper.decode(b"\xff\xd8\xff" + b"0" * (2 * 1024 * 1024))


def test_only_jpeg(cropper):
    png = cv2.imencode(".png", np.zeros((8, 8), np.uint8))[1].tobytes()
    with pytest.raises(ImageError, match="JPEG"):
        cropper.decode(png)
    with pytest.raises(ImageError, match="could not be read"):
        cropper.decode(b"\xff\xd8\xff" + b"not really a jpeg")


def test_noise_and_a_ramp_have_no_face(cropper):
    rng = np.random.default_rng(0)
    ramp = np.tile(np.linspace(0, 255, 64), (64, 1)).astype(np.uint8)
    for gray in (rng.integers(0, 256, (64, 64)).astype(np.uint8), ramp, np.full((400, 300), 90, np.uint8)):
        with pytest.raises(NoFace):
            cropper.cut(gray)


def test_normalise_and_jpeg_round_trip():
    x = normalise(np.random.default_rng(1).integers(0, 200, (64, 64)))
    assert x.shape == (4096,) and x.min() == 0 and x.max() == 1  # equalised to the full range
    back = cv2.imdecode(np.frombuffer(to_jpeg(x), np.uint8), cv2.IMREAD_GRAYSCALE)
    assert back.shape == (64, 64)


@pytest.mark.skipif(not config.OLIVETTI.exists(), reason="run download_data.py first")
def test_the_detector_finds_real_faces(cropper):
    images = np.load(config.OLIVETTI)["images"][::10]
    found = 0
    for img in images:
        try:
            found += cropper.cut(img).shape == (64, 64)
        except NoFace:
            pass
    assert found / len(images) >= 0.9
