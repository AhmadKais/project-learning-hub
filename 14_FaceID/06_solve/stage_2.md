# Stage 2 - PCA: the Gram trick and power iteration

Build guide for this stage: [`04_build/stage_2.md`](../04_build/stage_2.md)

Run the tests of this stage from your project folder:

```bash
python -m pytest -v tests/test_power_iteration.py tests/test_pca.py
```

Try every function yourself first. Open the solution only after you tried and ran the test.

## 2.1 `top_eigen` in `ml/power_iteration.py`

For each of the k values: start from a random unit vector; repeat v = G @ v, divide by its length, until it stops changing (tol) or max_iter. lam = v @ G @ v. Save (lam, v), then remove it from G: G = G - lam * outer(v, v). Return (values, vectors as columns). A zero vector must not crash.

<details><summary>Solution</summary>

```python
def top_eigen(G, k, tol=1e-10, max_iter=2000, seed=0):
    """Return (values, vectors) - vectors are the columns, biggest value first."""
    G = np.array(G, dtype=float)
    rng = np.random.default_rng(seed)
    values, vectors = [], []
    for _ in range(k):
        v = rng.normal(size=len(G))
        v /= np.linalg.norm(v)
        for _ in range(max_iter):
            w = G @ v
            size = np.linalg.norm(w)
            if size == 0:
                break
            w /= size
            done = np.abs(w - v).max() < tol
            v = w
            if done:
                break
        lam = v @ G @ v
        values.append(lam)
        vectors.append(v)
        G = G - lam * np.outer(v, v)
    return np.array(values), np.array(vectors).T
```

</details>

## 2.2 `PCA.fit` in `ml/pca.py`

mean of the train photos; A = X - mean; G = A @ A.T (N x N, small); the top k eigenvectors of G with top_eigen; faces = A.T @ vecs, each column divided by its length. Keep total = trace(G), and scale = the std of the train coefficients.

<details><summary>Solution</summary>

```python
def fit(self, X):
    self.mean = X.mean(axis=0)
    A = X - self.mean
    G = A @ A.T
    self.values, vecs = top_eigen(G, self.k, self.tol, self.max_iter)
    faces = A.T @ vecs
    self.faces = faces / np.linalg.norm(faces, axis=0)
    self.total = np.trace(G)
    self.scale = self.project(X).std(axis=0)
    return self
```

</details>

## 2.3 `PCA.project` in `ml/pca.py`

(X - mean) @ faces: 4096 numbers -> k numbers.

<details><summary>Solution</summary>

```python
def project(self, X):
    return (X - self.mean) @ self.faces
```

</details>

## 2.4 `PCA.reconstruct` in `ml/pca.py`

mean + Z @ faces.T: k numbers -> back to 4096.

<details><summary>Solution</summary>

```python
def reconstruct(self, Z):
    return self.mean + Z @ self.faces.T
```

</details>

## 2.5 `PCA.recon_error` in `ml/pca.py`

For each photo: the mean of (photo - its rebuilt copy) squared.

<details><summary>Solution</summary>

```python
def recon_error(self, X):
    """Mean squared distance between each photo and its rebuilt copy."""
    rebuilt = self.reconstruct(self.project(X))
    return ((X - rebuilt) ** 2).mean(axis=1)
```

</details>

## 2.6 `PCA.coefficients` in `ml/pca.py`

project, then divide by scale, so every coefficient has std 1 on train.

<details><summary>Solution</summary>

```python
def coefficients(self, X):
    """The k numbers the classifier sees, each with std 1 on train."""
    return self.project(X) / self.scale
```

</details>

## 2.7 `PCA.explained` in `ml/pca.py`

The cumulative sum of the eigenvalues divided by total: the share of the variance kept by 1, 2 ... k components.

<details><summary>Solution</summary>

```python
def explained(self):
    """Share of the variance kept by the first 1, 2 ... k components."""
    return np.cumsum(self.values) / self.total
```

</details>

[<- stage 1](stage_1.md) · [all stages](README.md) · [stage 3 ->](stage_3.md)
