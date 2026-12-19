# Stage 2 - Elo ratings (2 weeks)

## Before you start

- Read [`02_elo.md`](../01_theory/02_elo.md) - do the 5-match table yourself, on paper
- Run [`02_examples/02_elo_by_hand.ipynb`](../02_examples/02_elo_by_hand.ipynb)
- Exercises `ex04`-`ex06`
- Lesson [`12_logistic_regression`](../../lessons/12_logistic_regression/LESSON.md) - Elo is a
  logistic model

## What you write

| File | Functions |
|---|---|
| `ml/elo.py` | `expected`, `EloRater.diff`, `k_of`, `update`, `run`, `logistic_loss` |

Step by step: [`06_solve/stage_2.md`](../06_solve/stage_2.md)

## Check

```bash
python -m pytest -v tests/test_elo.py
```

The 4 tests the proposal names are here: `test_elo_example` (your paper table = the code),
`test_elo_zero_sum`, `test_no_future`, and the gradient test.

⚠️ `update` returns `d` from **before** the change. Compute `d` first, then change the ratings.

## For your book

- The three formulas, and the 5-match table done by hand.
- The proof that the Elo update is a gradient step (K = η ln 10 / 400).
- What K and H mean, and what goes wrong when K is too big or too small.
- Today's top 10 and Israel's rating (from the notebook).

## Done when

- [ ] 14 tests green (with stage 1)
- [ ] you can do one Elo update on the board without notes
