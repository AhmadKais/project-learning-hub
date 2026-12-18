# Stage 2 - Features and the split by time (2 weeks)

## Before you start

- Read [`02_time_split.md`](../01_theory/02_time_split.md) and [`03_features.md`](../01_theory/03_features.md)
- Run [`02_examples/02_split_and_features.ipynb`](../02_examples/02_split_and_features.ipynb)
- Exercises `ex04` - `ex07`
- Lesson [`02_feature_scaling`](../../lessons/02_feature_scaling/LESSON.md)

## What you write

| File | Functions |
|---|---|
| `ml/time_split.py` | `TimeSplit.indexes`, `TimeSplit.split`, `random_indexes` |
| `ml/encoder.py` | `clean`, `fit`, `raw_matrix`, `transform`, `feature_names`, `to_dict`, `from_dict` |

Step by step: [`06_solve/stage_2.md`](../06_solve/stage_2.md)

## Check

```bash
python -m pytest -v tests/test_time_split.py tests/test_encoder.py     # 6 green
```

```python
from ml.dataset import load_bookings
from ml.leak_check import drop_leaks
from ml.time_split import TimeSplit
from ml.encoder import Encoder
df, y = load_bookings("data/hotel_bookings.csv")
(tr, ytr), (va, yva), (te, yte) = TimeSplit().split(drop_leaks(df), y)
print(len(tr), len(va), len(te))                 # 78703 12828 27859
enc = Encoder().fit(tr)
print(enc.transform(tr).shape)                   # (78703, 98)
```

## For your book

- The split table (months, sizes, cancel rates 36.2% / 33.4% / 41.2%) and why not random.
- The feature table: the 12 numbers (log) and the 10 categories (one-hot), 98 columns in all.
- Why the encoder is fitted on train only and saved in the bundle.

## Done when

- [ ] 10 tests green (stages 1-2)
- [ ] you can show on paper what happens to a booking from Iceland
