# Stage 1 - Load the messages and split them fairly

Build guide for this stage: [`04_build/stage_1.md`](../04_build/stage_1.md)

Run the tests of this stage from your project folder:

```bash
python -m pytest -v tests/test_data.py
```

Try every function yourself first. Open the solution only after you tried and ran the test.

## 1.1 `load_messages` in `model/data.py`

Read the file line by line: "ham<TAB>text" or "spam<TAB>text". Skip a line with a bad label or an empty text, and skip a text you have already seen (an exact duplicate could land in train AND in test). Return the list of texts and a numpy array of labels (1 = spam, 0 = ham).

<details><summary>Solution</summary>

```python
def load_messages(path):
    texts, labels, seen = [], [], set()
    with open(path, encoding="utf-8") as f:
        for line in f:
            label, _, text = line.rstrip("\n").partition("\t")
            if label not in ("ham", "spam") or not text.strip():
                continue  # a broken line
            if text in seen:
                continue  # exact duplicate: it could land in train AND test
            seen.add(text)
            texts.append(text)
            labels.append(1 if label == "spam" else 0)
    return texts, np.array(labels)
```

</details>

## 1.2 `stratified_split` in `model/data.py`

Split the row numbers 70% / 15% / 15% so that every part keeps the same share of spam: shuffle the ham rows and the spam rows SEPARATELY with np.random.default_rng(seed), cut each list at 70% and 85%, and join. Return three sorted numpy arrays: train, validation, test.

<details><summary>Solution</summary>

```python
def stratified_split(y, seed=42, parts=(0.70, 0.15)):
    """Every part keeps the same share of spam."""
    rng = np.random.default_rng(seed)
    train, val, test = [], [], []
    for c in (0, 1):
        idx = rng.permutation(np.where(y == c)[0])
        a, b = int(parts[0] * len(idx)), int((parts[0] + parts[1]) * len(idx))
        train += list(idx[:a])
        val += list(idx[a:b])
        test += list(idx[b:])
    return np.array(sorted(train)), np.array(sorted(val)), np.array(sorted(test))
```

</details>

## 1.3 `overlap` in `model/data.py`

How many texts are in part a AND in part b? (Make a set of the texts of each part.) The answer must always be 0.

<details><summary>Solution</summary>

```python
def overlap(texts, a, b):
    """How many texts are in both parts - must be 0."""
    return len({texts[i] for i in a} & {texts[i] for i in b})
```

</details>

[all stages](README.md) · [stage 2 ->](stage_2.md)
