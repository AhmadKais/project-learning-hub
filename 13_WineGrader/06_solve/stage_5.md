# Stage 5 - The k-d tree

Build guide for this stage: [`04_build/stage_5.md`](../04_build/stage_5.md)

Run the tests of this stage from your project folder:

```bash
python -m pytest -v tests/test_kdtree.py
```

Try every function yourself first. Open the solution only after you tried and ran the test.

## 5.1 `KDTreeIndex.split` in `ml/kdtree.py`

Few rows (<= leaf) -> ("leaf", rows). Otherwise the axis with the widest spread (max - min, times its weight); all the same -> a leaf. Sort the rows by that axis (stable), cut at the middle POSITION; median = the value at the middle. Return ("node", axis, median, left, right).

<details><summary>Solution</summary>

```python
def split(self, rows):
    if len(rows) <= self.leaf:
        return ("leaf", rows)
    part = self.X[rows]
    spread = (part.max(axis=0) - part.min(axis=0)) * self.w
    axis = int(np.argmax(spread))
    if spread[axis] == 0:
        return ("leaf", rows)    # all the points are the same here
    order = rows[np.argsort(part[:, axis], kind="stable")]
    mid = len(order) // 2
    median = self.X[order[mid], axis]
    return ("node", axis, median, self.split(order[:mid]), self.split(order[mid:]))
```

</details>

## 5.2 `KDTreeIndex.push` in `ml/kdtree.py`

The heap keeps the k best as (-distance, -row). Not full -> push. Full -> replace the worst (heap[0]) if the new item is bigger (closer, or as close with a smaller row).

<details><summary>Solution</summary>

```python
def push(self, heap, k, d, row):
    item = (-d, -row)
    if len(heap) < k:
        heapq.heappush(heap, item)
    elif item > heap[0]:            # closer than the worst, or as close with a smaller row
        heapq.heapreplace(heap, item)
```

</details>

## 5.3 `KDTreeIndex.search` in `ml/kdtree.py`

A leaf: the powered distance to its rows, count them, push each. A node: search the near side first, then the far side ONLY if the heap is not full or w[axis] * |v[axis] - median| ** p <= the worst distance so far.

<details><summary>Solution</summary>

```python
def search(self, node, v, k, heap):
    if node[0] == "leaf":
        rows = node[1]
        d = powered(v, self.X[rows], self.w, self.p)
        self.calcs += len(rows)
        for dist, row in zip(d, rows):
            self.push(heap, k, float(dist), int(row))
        return
    _, axis, median, left, right = node
    near, far = (left, right) if v[axis] < median else (right, left)
    self.search(near, v, k, heap)
    gap = self.w[axis] * abs(v[axis] - median) ** self.p
    if len(heap) < k or gap <= -heap[0][0]:
        self.search(far, v, k, heap)
```

</details>

[<- stage 4](stage_4.md) · [all stages](README.md) · [stage 6 ->](stage_6.md)
