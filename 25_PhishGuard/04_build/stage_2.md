# Stage 2 - The data and the split by domain (2 weeks)

## Before you start

- Read [`02_data_and_domain_split.md`](../01_theory/02_data_and_domain_split.md)
- Run the start and the end of [`02_examples/02_data_and_domain_split.ipynb`](../02_examples/02_data_and_domain_split.ipynb)
- Exercise `ex06`
- Lesson [`05_cross_validation_leakage`](../../lessons/05_cross_validation_leakage/LESSON.md)

## What you write

| File | Functions |
|---|---|
| `phishguard/ml/dataset.py` | `load_urls`, `domain_split`, `shared_domains` |

Step by step: [`06_solve/stage_2.md`](../06_solve/stage_2.md)

## Check

```bash
python -m pytest -v tests/test_dataset.py
```

## For your book

- The dataset: source, licence, 11,430 rows -> 11,429 after cleaning, 6,502 domains, 50%
  phishing. Why not the 549,000-row Kaggle file (no `http://`, unclear licence).
- Why split by domain: the notebook shows a split by row would put 672 domains in both parts.
- The table of the three parts.

## Done when

- [ ] 10 tests green (stages 1-2)
