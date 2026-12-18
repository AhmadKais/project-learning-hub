# Stage 3 - TF-IDF and the hand features (2 weeks)

## Before you start

- Read [`03_tfidf.md`](../01_theory/03_tfidf.md) - do the "by hand" table on paper
- Run [`02_examples/02_tfidf_by_hand.ipynb`](../02_examples/02_tfidf_by_hand.ipynb)
- Exercises `ex07` - `ex08`
- Lessons [`07_tfidf`](../../lessons/07_tfidf/LESSON.md) · [`02_feature_scaling`](../../lessons/02_feature_scaling/LESSON.md)

## What you write

| File | Functions |
|---|---|
| `model/features.py` | `FeatureEngineer.fit`, `tfidf_row`, `transform`, `from_dict` |

Step by step: [`06_solve/stage_3.md`](../06_solve/stage_3.md)

## Check

```bash
python -m pytest -v tests/test_features.py
```

## The size of the vector

The proposal says 5,007 (5,000 words + 7). `config.yaml` has `vocab_size: 2000` because the
grid search in stage 6 chose 2,000 words (F1 0.936 against 0.933 for 5,000). Start with
5,000; after stage 6 write in the book which size won and why: **2,007**.

## For your book

- The TF-IDF formulas and the hand example with 4 messages.
- Why sparse: 3,619 x 2,007 with only 0.7% non-zero.
- Why `fit` only on train, and what happens to an unknown word.

## Done when

- [ ] 17 tests green (stages 1-3)
- [ ] `features.json` of a bundle lists the 7 hand features and the size
