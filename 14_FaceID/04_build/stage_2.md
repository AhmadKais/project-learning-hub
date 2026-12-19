# Stage 2 - PCA with the Gram trick, power iteration (2 weeks)

## Before you start

- Read [`02_pca_gram_trick.md`](../01_theory/02_pca_gram_trick.md) and [`03_power_iteration.md`](../01_theory/03_power_iteration.md) - do both hand examples on paper
- Run [`02_examples/02_pca_and_eigenfaces.ipynb`](../02_examples/02_pca_and_eigenfaces.ipynb)
- Exercises `ex04` - `ex09`
- Lesson [`00_math_toolkit`](../../lessons/00_math_toolkit/LESSON.md) (vectors, matrices)

## What you write

| File | Functions |
|---|---|
| `ml/power_iteration.py` | `top_eigen` |
| `ml/pca.py` | `PCA.fit`, `project`, `reconstruct`, `recon_error`, `coefficients`, `explained` |

Step by step: [`06_solve/stage_2.md`](../06_solve/stage_2.md)

## Check

```bash
python -m pytest -v tests/test_power_iteration.py tests/test_pca.py
```

`test_values_like_numpy_eigh` is the check of the proposal: our values against
`numpy.linalg.eigh`, a gap under 1e-6.

## For your book

- Why AᵀA is too big and the Gram trick in 3 lines of algebra.
- The 3-photo example and the 2 x 2 power iteration table.
- The mean face and 16 eigenfaces; what the first ones show (light, glasses, expression).
- The variance curve (k = 20: 70%, k = 50: 85%) and a face rebuilt with k = 5, 20, 50, 100.

## Done when

- [ ] 16 tests green (stages 1-2)
