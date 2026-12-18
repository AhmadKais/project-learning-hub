# Stage 3 - Words become numbers: TF-IDF and the hand features

Build guide for this stage: [`04_build/stage_3.md`](../04_build/stage_3.md)

Run the tests of this stage from your project folder:

```bash
python -m pytest -v tests/test_features.py
```

Try every function yourself first. Open the solution only after you tried and ran the test.

## 3.1 `FeatureEngineer.fit` in `model/features.py`

Learn from the TRAIN messages only. df = in how many messages every token appears. Keep the vocab_size tokens with the biggest df (on a tie, abc order) in self.vocab {token: column}. idf = log(N / (1 + df)) + 1. hand_max = the biggest value of every hand feature (0 becomes 1).

<details><summary>Solution</summary>

```python
def fit(self, messages):
    """Learn the vocabulary, the IDF and the hand-feature scale from TRAIN messages."""
    df = Counter()
    for m in messages:
        df.update(set(self.tokenizer.tokens(m.text, self.ngram)))
    best = sorted(df.items(), key=lambda t: (-t[1], t[0]))[:self.vocab_size]
    self.vocab = {w: i for i, (w, _) in enumerate(best)}
    n = len(messages)
    self.idf = np.array([math.log(n / (1 + c)) + 1 for _, c in best])
    hand = np.array([hand_vector(m) for m in messages])
    self.hand_max = hand.max(axis=0)
    self.hand_max[self.hand_max == 0] = 1.0
    return self
```

</details>

## 3.2 `FeatureEngineer.tfidf_row` in `model/features.py`

For one message: tf = count of the token / number of tokens, value = tf * idf, only for tokens in the vocabulary. Divide by the length of the vector (L2) so long and short messages are equal. Return (columns, values).

<details><summary>Solution</summary>

```python
def tfidf_row(self, msg):
    tokens = self.tokenizer.tokens(msg.text, self.ngram)
    counts = Counter(t for t in tokens if t in self.vocab)
    cols = [self.vocab[t] for t in counts]
    vals = np.array([counts[t] / len(tokens) * self.idf[self.vocab[t]] for t in counts])
    norm = np.sqrt((vals ** 2).sum())
    return cols, (vals / norm if norm > 0 else vals)
```

</details>

## 3.3 `FeatureEngineer.transform` in `model/features.py`

Build a scipy sparse matrix (csr) with one row per message: the TF-IDF columns, then the 7 hand features divided by hand_max and clipped to [0, 1].

<details><summary>Solution</summary>

```python
def transform(self, messages):
    rows, cols, vals = [], [], []
    d = len(self.vocab)
    for i, m in enumerate(messages):
        c, v = self.tfidf_row(m)
        hand = np.clip(np.array(hand_vector(m)) / self.hand_max, 0, 1)
        rows += [i] * (len(c) + len(hand))
        cols += c + list(range(d, d + len(hand)))
        vals += list(v) + list(hand)
    return sp.csr_matrix((vals, (rows, cols)), shape=(len(messages), d + len(HAND_NAMES)))
```

</details>

## 3.4 `FeatureEngineer.from_dict` in `model/features.py`

The opposite of to_dict: build a FeatureEngineer from the saved vocabulary, idf and hand_max.

<details><summary>Solution</summary>

```python
@staticmethod
def from_dict(d, tokenizer):
    fe = FeatureEngineer(tokenizer, len(d["vocab"]), d["ngram"])
    fe.vocab = {w: i for i, w in enumerate(d["vocab"])}
    fe.idf = np.array(d["idf"])
    fe.hand_max = np.array(d["hand_max"])
    return fe
```

</details>

[<- stage 2](stage_2.md) · [all stages](README.md) · [stage 4 ->](stage_4.md)
