# Stage 7a - The bundle, the grading service, the database (1 week)

## Before you start

- Read [`08_two_machines_security.md`](../01_theory/08_two_machines_security.md) (the bundle and the database parts)
- Lesson [`33_databases`](../../lessons/33_databases/LESSON.md)

## What you write

| File | Functions |
|---|---|
| `ml/bundle.py` | `Bundle.load` |
| `ml/grading.py` | `check_wine`, `GradingService.grade`, `GradingService.audit` |
| `data_access/eval_repository.py` | `EvaluationRepository.add` |
| `data_access/server_repository.py` | `ServerRepository.take_pending` |

## Check

```bash
python -m pytest -v tests/test_bundle_grading.py tests/test_repositories.py
```

- `test_changed_weights_refused` - change one weight in `model.json` by hand: the sha256 no
  longer matches, the bundle is refused.
- `test_feature_order_mismatch_refused` - the contract of the proposal.
- `test_bad_wines_refused` - 11 numbers, pH 15, text, is_red 0.5, NaN, True: all refused with
  the name of the value.

## For your book

- The 4 files of the bundle and what each holds. Why JSON and not pickle.
- The feature order: what would happen without the check (wrong answers in silence).
- The tables (wines, folds, evaluations, learned_weights, confusion, predictions, api_keys,
  gradings, pending_wines) as an ERD; the CHECK constraints; `foreign_keys = ON` and CASCADE.
- The queries of the proposal: the tuning table, weight stability, red against white.

## Done when

- [ ] 66 tests green (stages 1-7a)
