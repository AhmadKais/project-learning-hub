# Stage 8 - Measure the k-d tree and finish

Build guide for this stage: [`04_build/stage_8.md`](../04_build/stage_8.md)

Run the tests of this stage from your project folder:

```bash
python -m pytest -v tests/test_prune.py
```

Try every function yourself first. Open the solution only after you tried and ran the test.

## 8.1 `compare` in `ml/prune.py`

Build both indexes; query every wine with both, time each; count the queries with the same answer. Return same, queries, the mean distance count of each and the median ms of each.

<details><summary>Solution</summary>

```python
def compare(Xtr, Xq, w, p, k, leaf):
    lin = LinearIndex().build(Xtr, w, p)
    tree = KDTreeIndex(leaf).build(Xtr, w, p)
    same, t_lin, t_tree = 0, [], []
    for v in Xq:
        t = time.perf_counter()
        a = lin.query(v, k)
        t_lin.append(time.perf_counter() - t)
        t = time.perf_counter()
        b = tree.query(v, k)
        t_tree.append(time.perf_counter() - t)
        same += a == b
    return {"same": same, "queries": len(Xq), "linear_calcs": lin.mean_calcs(),
            "tree_calcs": tree.mean_calcs(), "linear_ms": 1000 * float(np.median(t_lin)),
            "tree_ms": 1000 * float(np.median(t_tree))}
```

</details>

## 8.2 `curve` in `ml/prune.py`

For m = 2, 4 ... 12: a tree on only the m strongest features; query; the share of the wines it had to look at.

<details><summary>Solution</summary>

```python
def curve(Xtr, Xq, order, p, k, leaf, sizes=(2, 4, 6, 8, 10, 12)):
    """Keep only the m strongest features and see how much of the data the tree must look at."""
    rows = []
    for m in sizes:
        cols = list(order[:m])
        tree = KDTreeIndex(leaf).build(Xtr[:, cols], np.ones(m), p)
        for v in Xq:
            tree.query(v[cols], k)
        rows.append({"features": m, "share": tree.mean_calcs() / len(Xtr)})
    return rows
```

</details>

[<- stage 7b](stage_7b.md) · [all stages](README.md)
