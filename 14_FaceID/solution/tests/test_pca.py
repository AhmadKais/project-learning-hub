import numpy as np

from ml.pca import PCA


def test_gram_trick_gives_the_big_matrix_components():
    X = np.random.default_rng(0).normal(size=(10, 30))  # small: we can afford the 30 x 30 matrix
    pca = PCA(4).fit(X)
    A = X - X.mean(axis=0)
    big = np.linalg.eigh(A.T @ A)[1][:, ::-1][:, :4]
    for j in range(4):
        assert abs(abs(pca.faces[:, j] @ big[:, j]) - 1) < 1e-6


def test_faces_are_unit_length_and_at_right_angles(faces):
    pca = PCA(8).fit(faces[1][:40])
    assert np.allclose(pca.faces.T @ pca.faces, np.eye(8), atol=1e-6)


def test_all_components_rebuild_the_photo():
    X = np.random.default_rng(1).normal(size=(6, 20))
    pca = PCA(5).fit(X)  # 6 photos have at most 5 directions
    assert pca.recon_error(X).max() < 1e-10


def test_explained_grows_to_at_most_one(faces):
    kept = PCA(10).fit(faces[1]).explained()
    assert (np.diff(kept) > 0).all() and kept[-1] <= 1


def test_mean_and_scale_come_from_train_only(faces):
    X = faces[1]
    pca = PCA(5).fit(X[:30])
    assert np.allclose(pca.mean, X[:30].mean(axis=0))
    assert np.allclose(pca.coefficients(X[:30]).std(axis=0), 1)
