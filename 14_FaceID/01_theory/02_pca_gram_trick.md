# 02 · PCA and the Gram trick

## Words you need

| Word | Meaning |
|---|---|
| variance | how much the numbers spread around their mean |
| principal component | the direction with the most variance (then the next, at a right angle) |
| eigenvector / eigenvalue | v with M v = λ v: M only stretches v, by λ |
| Gram matrix | A Aᵀ: how much each pair of photos looks alike |
| reconstruction error | how far a photo is from its copy rebuilt from k numbers |

## The idea

All 240 centred training photos are points in a 4,096-dimensional space - but faces do not fill
it. They lie close to a much smaller "face space". PCA finds its axes: the eigenvectors of the
covariance AᵀA (A = the photos minus the mean face). Shown as pictures they are the
**eigenfaces**. The first ones are usually light (bright left vs right side), the next ones
face shape, glasses and expression.

## The problem: AᵀA is huge

AᵀA is 4,096 x 4,096 = **16.8 million** numbers. But there are only N = 240 photos.

## The Gram trick

If **A Aᵀ v = λ v** (240 x 240 - only 57,600 numbers), multiply both sides by Aᵀ:

    Aᵀ A (Aᵀ v) = λ (Aᵀ v)

So **Aᵀ v is an eigenvector of the big matrix with the same λ**. Find the small eigenvectors,
multiply by Aᵀ, make each column length 1 - those are the eigenfaces. 291 times less memory.

## By hand: 3 "photos" of 4 pixels

| photo | pixels |
|---|---|
| a | 1 2 3 4 |
| b | 2 2 3 3 |
| c | 4 3 2 1 |

mean = 2.33 2.33 2.67 2.67. A = the photos minus the mean.

    A Aᵀ = |  3.78   1.11  -4.89 |
           |  1.11   0.44  -1.56 |
           | -4.89  -1.56   6.44 |

Its biggest eigenvalue is **10.54**; Aᵀ v made length 1 is the eigenface
**(0.665, 0.241, -0.241, -0.665)** - "bright on the left, dark on the right". The 4 x 4
matrix AᵀA gives the same value 10.54 and the same vector (up to the sign).
The coefficients of the three photos on it: -1.93, -0.60, 2.54 - photo c is the "reverse" one.

## Project and rebuild

    z = (x - mean) @ faces            4,096 numbers -> k numbers
    x' = mean + z @ faces.T           k numbers -> back to 4,096
    error = mean((x - x')²)

| k | variance kept (our 240 photos) |
|---|---|
| 5 | 43% |
| 20 | 70% |
| 50 | 85% |
| 100 | 94% |

k is chosen by validation accuracy (k = 50), not by "95% of the variance" - the proposal
explains why: what matters is recognition, not rebuilding.

## Common mistakes

- Fitting PCA on train + test - the test photos shape the eigenfaces (`test_mean_and_scale_come_from_train_only`).
- Forgetting to normalise the columns of Aᵀ v to length 1.
- Comparing eigenfaces without the sign: v and -v are the same direction.
