# Stage 4 - Naive Bayes from scratch (3 weeks)

## Before you start

- Read [`04_naive_bayes.md`](../01_theory/04_naive_bayes.md) - do the "by hand" example on paper
- Run [`02_examples/03_naive_bayes_from_scratch.ipynb`](../02_examples/03_naive_bayes_from_scratch.ipynb)
- Exercises `ex09` - `ex10`
- Lessons [`11_naive_bayes`](../../lessons/11_naive_bayes/LESSON.md) · [`17_feature_weights`](../../lessons/17_feature_weights/LESSON.md)

## What you write

| File | Functions |
|---|---|
| `model/naive_bayes.py` | `NBClassifier.fit`, `scores`, `predict_proba`, `weights` |

Step by step: [`06_solve/stage_4.md`](../06_solve/stage_4.md)

## Check

```bash
python -m pytest -v tests/test_naive_bayes.py
```

`test_same_as_sklearn` is the check from your proposal: our log-probabilities and
probabilities must equal sklearn's `MultinomialNB` within 1e-9. sklearn is used **only in
this test** - never in `model/`.

## For your book

- Bayes' rule, the "naive" assumption, Laplace, logs - each with the hand example.
- The test against sklearn and the gap you measured.
- The top 15 spam words and ham words by log-odds (the notebook prints them).
- alpha: precision and recall on validation for 0.01, 0.1, 0.5, 1.

## Done when

- [ ] 21 tests green (stages 1-4)
- [ ] you can explain on the board why one unseen word breaks NB without alpha
