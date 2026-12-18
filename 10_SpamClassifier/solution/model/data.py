"""Load the messages, remove duplicates, and split 70/15/15 by class."""
import numpy as np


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


def overlap(texts, a, b):
    """How many texts are in both parts - must be 0."""
    return len({texts[i] for i in a} & {texts[i] for i in b})
