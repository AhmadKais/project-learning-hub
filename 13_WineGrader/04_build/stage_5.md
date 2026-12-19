# Stage 5 - The k-d tree (2 weeks)

## Before you start

- Read [`04_kdtree.md`](../01_theory/04_kdtree.md) - draw the 2-feature example on paper
- Run the first part of [`02_examples/03_kdtree_tuning_weights.ipynb`](../02_examples/03_kdtree_tuning_weights.ipynb)
- Exercises `ex10`, `ex11`
- Lesson [`16_kdtree`](../../lessons/16_kdtree/LESSON.md)

## What you write

| File | Functions |
|---|---|
| `ml/kdtree.py` | `KDTreeIndex.split`, `push`, `search` |

## Check

```bash
python -m pytest -v tests/test_kdtree.py
```

`test_tree_same_neighbours_as_linear` is the check of the proposal: 1,000 random queries, the
tree and the linear search return **exactly** the same (distance, row) lists - with weights, for
p = 1 and p = 2. A tree that is a little wrong is worse than no tree: it is wrong in silence.

## For your book

- How the tree is built (widest feature, cut by position) - a drawing for 2 features.
- The search and the pruning rule; why the gap is multiplied by the weight.
- The heap of (-distance, -row) and why equal distances must be ordered by row.
- Build O(N log N); search O(log N) in few dimensions, O(N) at worst. The measurement comes
  in stage 8.

## Done when

- [ ] 34 tests green (stages 1-5)
