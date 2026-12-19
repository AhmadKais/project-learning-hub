# 03 · Power iteration and deflation

## Words you need

| Word | Meaning |
|---|---|
| power iteration | multiply a vector by the matrix again and again until it stops turning |
| converge | the change between two steps becomes tiny (tol = 1e-10) |
| deflation | removing a found eigenvector from the matrix, to find the next one |
| Rayleigh quotient | λ = vᵀ G v for a unit vector v |

## Why it works

Any vector is a mix of the eigenvectors. Each multiplication by G stretches each part by its
eigenvalue - the part with the biggest λ grows fastest, and after enough steps it is all that
is left (after dividing by the length each time).

## By hand: G = [[2, 1], [1, 2]] (eigenvalues 3 and 1)

Start with v = (1, 0):

| step | v = G v / length | λ = vᵀ G v |
|---|---|---|
| 1 | (0.894, 0.447) | 2.800 |
| 2 | (0.781, 0.625) | 2.976 |
| 3 | (0.733, 0.681) | 2.997 |
| 4 | (0.716, 0.698) | 3.000 |
| 5 | (0.710, 0.704) | 3.000 |

It goes to (0.707, 0.707) and λ = 3. **Deflation**: G - 3 v vᵀ ≈ [[0.5, -0.5], [-0.5, 0.5]],
whose biggest eigenvalue is the second one, 1.

## The code (pseudo-code of the proposal)

```
for j in 1..k:
    v = random unit vector
    repeat: v = G @ v;  v = v / |v|   until it stops changing
    lam = v @ G @ v;  save (lam, v)
    G = G - lam * outer(v, v)          # deflation
```

Time: O(k · T · N²) - for k = 50, N = 240 it takes about half a second.

## Is it right?

`test_values_like_numpy_eigh`: the values match `numpy.linalg.eigh` to 1e-6 (relative). On
the real faces the gap for the first 20 values is **8 x 10⁻¹⁶** - rounding only; for all 100 it
is 5 x 10⁻⁷ (the small values converge more slowly), still under the 1e-6 target. numpy is the judge; our code
is what runs.

## Common mistakes

- No division by the length: the numbers grow to infinity.
- Stopping after a fixed 10 steps: two close eigenvalues need many more.
- Forgetting deflation: you find the same vector k times.
