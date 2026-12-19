# Stage 1 - The faces: load, prepare, split per person (2 weeks)

## Before you start

- Read [`00_intro.md`](../01_theory/00_intro.md) and [`01_faces_as_numbers.md`](../01_theory/01_faces_as_numbers.md)
- Run [`02_examples/01_faces_and_preparation.ipynb`](../02_examples/01_faces_and_preparation.ipynb)
- Exercises `ex01` - `ex03`
- Lessons [`19_images_as_numbers`](../../lessons/19_images_as_numbers/LESSON.md) ·
  [`05_cross_validation_leakage`](../../lessons/05_cross_validation_leakage/LESSON.md)

## What you write

| File | Functions |
|---|---|
| `ml/cropper.py` | `normalise` |
| `ml/dataset.py` | `load_olivetti`, `split_per_person`, `choose_strangers`, `labels` |

Step by step: [`06_solve/stage_1.md`](../06_solve/stage_1.md)

## Check

```bash
python -m pytest -v tests/test_dataset.py
```

## For your book

- The dataset: source, 400 photos, 40 people, what changes between photos, the credit.
- A grid of the 40 people and the bias problem (most are men with light skin).
- The preparation steps, and what histogram equalisation does (before / after).
- The split table 6 / 2 / 2 and why the same photo never appears twice.

## Done when

- [ ] 6 tests green
