# Stage 2 - Data analysis and reliability (2 weeks)

## Before you start

- Finish [`02_examples/01_data_and_copies.ipynb`](../02_examples/01_data_and_copies.ipynb)
- Lesson [`01_what_is_learning`](../../lessons/01_what_is_learning/LESSON.md)

## What you write

| File | Functions |
|---|---|
| `ml/loader.py` | `outliers` |
| `ml/analysis.py` | `correlations` |
| `data_access/wine_repository.py` | `WineRepository.duplicates` |

## Check

```bash
python -m pytest -v tests/test_analysis.py
python analyse.py
```

`analyse.py` writes `reports/analysis.md` and three figures to `reports/figures/`.

## For your book (the data chapter)

- The table of grades: 37% low, 44% medium, 19% high - for red and white.
- Histograms of the features per grade; the correlation matrix.
- The correlation of every feature with quality, sorted. **Write your guess now**: which
  features will get a high weight? (alcohol, density, volatile acidity). In stage 6 you compare.
- The 72 far values: you report them and you do not delete them - why.
- Two biases you will measure later: colour (3 of 4 wines are white) and grade (high is rare).

## Done when

- [ ] 13 tests green (stages 1-2)
- [ ] the data chapter is written, with the figures
