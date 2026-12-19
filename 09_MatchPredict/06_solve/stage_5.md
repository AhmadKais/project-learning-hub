# Stage 5 - The tournament simulation

Build guide for this stage: [`04_build/stage_5.md`](../04_build/stage_5.md)

Run the tests of this stage from your project folder:

```bash
python -m pytest -v tests/test_simulator.py
```

Try every function yourself first. Open the solution only after you tried and ran the test.

## 5.1 `GroupStage.fixtures` in `ml/simulator.py`

Every pair in every group plays once.

<details><summary>Solution</summary>

```python
def fixtures(self, teams):
    return [(g[i], g[j]) for g in self.groups for i in range(len(g)) for j in range(i + 1, len(g))]
```

</details>

## 5.2 `GroupStage.advance` in `ml/simulator.py`

3 points a win, 1 a draw. Sort every group by points (a tie is decided by rng.random()). Then, for every 2 groups A and B: winner A, second B, winner B, second A.

<details><summary>Solution</summary>

```python
def advance(self, teams, results, rng):
    points = {t: 0 for g in self.groups for t in g}
    for h, a, outcome in results:
        points[h] += (3, 1, 0)[outcome]
        points[a] += (0, 1, 3)[outcome]
    # no goals are simulated, so a tie on points is decided by drawing lots
    tables = [sorted(g, key=lambda t: (-points[t], rng.random())) for g in self.groups]
    order = []
    for i in range(0, len(tables), 2):      # winner of A against second of B, and the other way
        a, b = tables[i], tables[i + 1]
        order += [a[0], b[1], b[0], a[1]]
    return order
```

</details>

## 5.3 `KnockoutStage.advance` in `ml/simulator.py`

The home team goes on if it won, otherwise the away team (draws were already decided in play).

<details><summary>Solution</summary>

```python
def advance(self, teams, results, rng):
    return [h if outcome == 0 else a for h, a, outcome in results]
```

</details>

## 5.4 `check_groups` in `ml/simulator.py`

A list of 2, 4, 8 or 16 groups; every group is 4 names (strings); no team twice. Otherwise ValueError.

<details><summary>Solution</summary>

```python
def check_groups(groups):
    """2, 4, 8 or 16 groups of 4 different team names."""
    if not isinstance(groups, list) or len(groups) not in (2, 4, 8, 16):
        raise ValueError("2, 4, 8 or 16 groups")
    if any(not isinstance(g, list) or len(g) != 4 or not all(isinstance(t, str) for t in g) for g in groups):
        raise ValueError("every group is 4 team names")
    if len({t for g in groups for t in g}) != 4 * len(groups):
        raise ValueError("every team only once")
```

</details>

## 5.5 `TournamentSimulator.play` in `ml/simulator.py`

Keep the cumulative probabilities of every pair in a cache. Pick the outcome with one random number. In a knockout a draw is 50 / 50.

<details><summary>Solution</summary>

```python
def play(self, home, away, rng, knockout):
    if (home, away) not in self.cache:
        self.cache[(home, away)] = np.cumsum(self.predict(home, away))
    outcome = int(np.searchsorted(self.cache[(home, away)], rng.random() * self.cache[(home, away)][-1]))
    if knockout and outcome == 1:
        outcome = 0 if rng.random() < 0.5 else 2
    return outcome
```

</details>

## 5.6 `TournamentSimulator.run` in `ml/simulator.py`

runs times: the group stage, then knockout rounds until one team is left; count the winners. Return every team's share, the biggest first.

<details><summary>Solution</summary>

```python
def run(self, runs, seed=0):
    rng = np.random.default_rng(seed)
    wins = {t: 0 for g in self.groups for t in g}
    for _ in range(runs):
        teams = GroupStage(self.groups).play(None, self, rng)
        while len(teams) > 1:
            teams = KnockoutStage().play(teams, self, rng)
        wins[teams[0]] += 1
    return {t: w / runs for t, w in sorted(wins.items(), key=lambda kv: -kv[1])}
```

</details>

[<- stage 4](stage_4.md) · [all stages](README.md) · [stage 6a ->](stage_6a.md)
