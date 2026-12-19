# Stage 1 - The faces: load, prepare and split per person

Build guide for this stage: [`04_build/stage_1.md`](../04_build/stage_1.md)

Run the tests of this stage from your project folder:

```bash
python -m pytest -v tests/test_dataset.py
```

Try every function yourself first. Open the solution only after you tried and ran the test.

## 1.1 `normalise` in `ml/cropper.py`

Histogram equalisation of a 64 x 64 grey picture (cv2.equalizeHist), then values 0..1 in ONE row of 4096 numbers. The same step for every photo - training and server.

<details><summary>Solution</summary>

```python
def normalise(gray64):
    """Histogram equalisation, then values 0..1 in one row of 4096."""
    return cv2.equalizeHist(gray64.astype(np.uint8)).ravel() / 255.0
```

</details>

## 1.2 `load_olivetti` in `ml/dataset.py`

Load the npz WITHOUT pickle. images -> one normalised row per photo (normalise). target 0..39 -> the names person_01 .. person_40. Return (X, names).

<details><summary>Solution</summary>

```python
def load_olivetti(path):
    """X (N x 4096, values 0..1) and the name of each photo."""
    data = np.load(path, allow_pickle=False)
    X = np.array([normalise(img) for img in data["images"]])
    names = [f"person_{p + 1:02d}" for p in data["target"]]
    return X, names
```

</details>

## 1.3 `split_per_person` in `ml/dataset.py`

For every person (sorted names) shuffle their photo numbers with the seed: the first 6 to train, the next 2 to validation, the rest to test. Return three numpy arrays of row numbers.

<details><summary>Solution</summary>

```python
def split_per_person(names, seed, sizes=(6, 2, 2)):
    """For each person: sizes[0] photos to train, sizes[1] to validation, the rest to test."""
    rng = np.random.default_rng(seed)
    names = np.array(names)
    train, val, test = [], [], []
    for name in sorted(set(names)):
        rows = rng.permutation(np.where(names == name)[0])
        train += list(rows[:sizes[0]])
        val += list(rows[sizes[0]:sizes[0] + sizes[1]])
        test += list(rows[sizes[0] + sizes[1]:])
    return np.array(train), np.array(val), np.array(test)
```

</details>

## 1.4 `choose_strangers` in `ml/dataset.py`

Shuffle the sorted list of people with the seed. The first n_val are the validation strangers, the next n_test the test strangers.

<details><summary>Solution</summary>

```python
def choose_strangers(names, n_val, n_test, seed):
    """Pick people who will never be trained on: (validation strangers, test strangers)."""
    people = sorted(set(names))
    order = np.random.default_rng(seed).permutation(len(people))
    val = [people[i] for i in order[:n_val]]
    test = [people[i] for i in order[n_val:n_val + n_test]]
    return val, test
```

</details>

## 1.5 `labels` in `ml/dataset.py`

0..K-1 for the people in the list (in its order), -1 for every name that is not in it.

<details><summary>Solution</summary>

```python
def labels(names, people):
    """Numbers 0..K-1 for the known people, -1 for everyone else."""
    index = {p: i for i, p in enumerate(people)}
    return np.array([index.get(n, -1) for n in names])
```

</details>

[all stages](README.md) · [stage 2 ->](stage_2.md)
