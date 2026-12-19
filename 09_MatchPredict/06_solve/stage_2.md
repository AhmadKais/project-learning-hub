# Stage 2 - Elo ratings

Build guide for this stage: [`04_build/stage_2.md`](../04_build/stage_2.md)

Run the tests of this stage from your project folder:

```bash
python -m pytest -v tests/test_elo.py
```

Try every function yourself first. Open the solution only after you tried and ran the test.

## 2.1 `expected` in `ml/elo.py`

1 / (1 + 10 ** (-d / 400)).

<details><summary>Solution</summary>

```python
def expected(d):
    """The expected score of the home team when it is d points stronger."""
    return 1 / (1 + 10 ** (-d / 400))
```

</details>

## 2.2 `EloRater.diff` in `ml/elo.py`

rating(home) - rating(away) + H, and + 0 on a neutral ground.

<details><summary>Solution</summary>

```python
def diff(self, home, away, neutral):
    return self.rating(home) - self.rating(away) + (0 if neutral else self.h)
```

</details>

## 2.3 `EloRater.k_of` in `ml/elo.py`

No importance table -> K. With one -> K * importance[kind(tournament)].

<details><summary>Solution</summary>

```python
def k_of(self, match):
    if self.importance is None:
        return self.k
    return self.k * self.importance[kind(match.tournament)]
```

</details>

## 2.4 `EloRater.update` in `ml/elo.py`

d = diff BEFORE the result. change = k_of(match) * (score - expected(d)). The home team gets + change, the away team - change. Return d.

<details><summary>Solution</summary>

```python
def update(self, match):
    """Rate one played match. Returns d from BEFORE the result was known."""
    d = self.diff(match.home, match.away, match.neutral)
    change = self.k_of(match) * (score(match) - expected(d))
    self.ratings[match.home] = self.rating(match.home) + change
    self.ratings[match.away] = self.rating(match.away) - change
    return d
```

</details>

## 2.5 `EloRater.run` in `ml/elo.py`

update every match in order and collect the d's. With a history list: after each match append (team, date, new rating) for the home team and the away team.

<details><summary>Solution</summary>

```python
def run(self, matches, history=None):
    """All the matches in time order. d[i] uses only the matches before match i."""
    ds = []
    for m in matches:
        ds.append(self.update(m))
        if history is not None:
            history.append((m.home, m.date, self.ratings[m.home]))     # the order of the ratings table
            history.append((m.away, m.date, self.ratings[m.away]))
    return ds
```

</details>

## 2.6 `logistic_loss` in `ml/elo.py`

-(s ln E + (1 - s) ln(1 - E)) with E = expected(d).

<details><summary>Solution</summary>

```python
def logistic_loss(d, s):
    """The loss whose gradient step is the Elo update (s = 1, 0.5 or 0)."""
    e = expected(d)
    return -(s * math.log(e) + (1 - s) * math.log(1 - e))
```

</details>

[<- stage 1](stage_1.md) · [all stages](README.md) · [stage 3 ->](stage_3.md)
