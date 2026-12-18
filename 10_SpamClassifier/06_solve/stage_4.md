# Stage 4 - Naive Bayes from scratch

Build guide for this stage: [`04_build/stage_4.md`](../04_build/stage_4.md)

Run the tests of this stage from your project folder:

```bash
python -m pytest -v tests/test_naive_bayes.py
```

Try every function yourself first. Open the solution only after you tried and ran the test.

## 4.1 `NBClassifier.fit` in `model/naive_bayes.py`

log_prior = log of the share of ham and of spam. For each class sum the feature values of its rows, add alpha to every sum (Laplace, so no word has probability 0), divide by the total of the class and take the log. Keep a 2 x d array in self.log_prob.

<details><summary>Solution</summary>

```python
def fit(self, X, y, X_val=None, y_val=None, callbacks=()):
    self.log_prior = np.log([np.mean(y == 0), np.mean(y == 1)])
    counts = np.vstack([np.asarray(X[y == c].sum(axis=0)).ravel() for c in (0, 1)])
    # in how many messages of each class a feature appears (for the vocabulary table)
    self.doc_counts = np.vstack([np.asarray((X[y == c] > 0).sum(axis=0)).ravel() for c in (0, 1)])
    counts = counts + self.alpha  # Laplace: an unseen word never gives 0
    self.log_prob = np.log(counts / counts.sum(axis=1, keepdims=True))
    return self
```

</details>

## 4.2 `NBClassifier.scores` in `model/naive_bayes.py`

log P(class) + sum of x * log P(word | class), for both classes, for every row: X @ log_prob.T + log_prior. In log space a product of hundreds of tiny numbers does not become 0.0.

<details><summary>Solution</summary>

```python
def scores(self, X):
    # log space: a product of hundreds of small numbers would become 0.0
    return np.asarray(X @ self.log_prob.T) + self.log_prior
```

</details>

## 4.3 `NBClassifier.predict_proba` in `model/naive_bayes.py`

P(spam) = sigmoid(score of spam - score of ham).

<details><summary>Solution</summary>

```python
def predict_proba(self, X):
    s = self.scores(X)
    return sigmoid(s[:, 1] - s[:, 0])
```

</details>

## 4.4 `NBClassifier.weights` in `model/naive_bayes.py`

The log-odds of every feature: log P(word | spam) - log P(word | ham). Positive = a spam word.

<details><summary>Solution</summary>

```python
def weights(self):
    return self.log_prob[1] - self.log_prob[0]
```

</details>

[<- stage 3](stage_3.md) · [all stages](README.md) · [stage 5 ->](stage_5.md)
