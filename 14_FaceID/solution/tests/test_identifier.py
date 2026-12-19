import numpy as np

from conftest import FakeCropper, make_faces
from ml.cropper import to_jpeg
from ml.dataset import split_per_person
from ml.identifier import Identifier


def test_a_known_test_photo_gets_its_name(faces, small_bundle):
    images, X, names = faces
    _, _, test = split_per_person(names, 42)
    identifier = Identifier(small_bundle, FakeCropper())
    answers = [identifier.identify(X[i])["result"] for i in test]
    assert np.mean([a == names[i] for a, i in zip(answers, test)]) >= 0.7


def test_noise_is_not_a_face(small_bundle):
    noise = np.random.default_rng(5).uniform(0, 1, 4096)
    assert Identifier(small_bundle, FakeCropper()).identify(noise)["result"] == "not_a_face"


def test_a_stranger_is_mostly_unknown(small_bundle):
    images, _ = make_faces(people=3, seed=99)
    identifier = Identifier(small_bundle, FakeCropper())
    results = [identifier.identify_gray(img)["result"] for img in images]
    assert np.mean([r in ("unknown", "not_a_face") for r in results]) >= 0.6


def test_the_answer_has_the_rebuilt_face(faces, small_bundle):
    answer = Identifier(small_bundle, FakeCropper()).identify_jpeg(to_jpeg(faces[1][0]))
    assert answer["recon"].shape == (64, 64) and answer["recon"].dtype == np.uint8
    assert set(answer) >= {"result", "confidence", "recon_error", "t_face", "t_prob"}


def test_no_face_found_is_an_answer_not_a_crash(small_bundle):
    flat = np.full((300, 300), 128, np.uint8)
    answer = Identifier(small_bundle).identify_gray(flat)
    assert answer["result"] == "not_a_face" and "no face" in answer["reason"]
