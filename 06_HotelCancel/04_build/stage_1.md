# Stage 1 - Load the data and find the leak (2 weeks)

## Before you start

- Read [`01_theory/00_intro.md`](../01_theory/00_intro.md) and [`01_leakage.md`](../01_theory/01_leakage.md)
- Run the notebook [`02_examples/01_data_and_leak.ipynb`](../02_examples/01_data_and_leak.ipynb)
- Exercises `ex01`, `ex02`, `ex03` in [`03_exercises/`](../03_exercises/exercises.py)

## What you write

| File | Functions |
|---|---|
| `ml/dataset.py` | `load_bookings`, `year_month` |
| `ml/leak_check.py` | `LeakCheck.column_score`, `scores`, `scan`, `drop_leaks` |

Step by step with the solutions: [`06_solve/stage_1.md`](../06_solve/stage_1.md)

## Check

```bash
python -m pytest -v tests/test_leak.py          # 4 green
```

Then in a Python shell, from your project folder:

```python
from ml.dataset import load_bookings
from ml.leak_check import LeakCheck
df, y = load_bookings("data/hotel_bookings.csv")
print(len(df), y.mean())                  # 119390  0.370...
print(LeakCheck().scan(df, y))            # [('reservation_status', 1.0)]
```

## For your book (chapter "data")

- A table of the data: rows, columns, source, licence, cancel rate (37.0%).
- Two charts: cancel rate by days booked ahead, and by deposit type. Explain the deposit
  surprise (99.4% of non-refundable bookings cancelled - 63% of them are groups).
- The leak report: the top 10 columns of `LeakCheck.scores`, and the 5 `AFTER_BOOKING`
  columns with one sentence each - why it is written after the booking.

## Done when

- [ ] 4 tests green
- [ ] you can explain to your teacher, without notes, why parking is a leak
