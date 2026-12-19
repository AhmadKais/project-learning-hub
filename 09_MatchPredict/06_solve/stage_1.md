# Stage 1 - The data: read, check, merge old names, split by years

Build guide for this stage: [`04_build/stage_1.md`](../04_build/stage_1.md)

Run the tests of this stage from your project folder:

```bash
python -m pytest -v tests/test_matches.py
```

Try every function yourself first. Open the solution only after you tried and ran the test.

## 1.1 `Match.outcome` in `ml/matches.py`

0 if the home team scored more, 1 if the goals are equal, 2 if the away team scored more.

<details><summary>Solution</summary>

```python
@property
def outcome(self):
    """0 = home win, 1 = draw, 2 = away win."""
    if self.home_goals > self.away_goals:
        return 0
    return 1 if self.home_goals == self.away_goals else 2
```

</details>

## 1.2 `load_matches` in `ml/matches.py`

Refuse a header that is not the 9 columns (DataError). For every line: the goals must be whole numbers, not negative; old names go through renames; a team cannot play itself; the date has 10 characters. A bad line -> "line N: why". Sort the good matches by date (Elo must see them in time order). Return (matches, errors).

<details><summary>Solution</summary>

```python
def load_matches(path, renames):
    matches, errors = [], []
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != COLUMNS:
            raise DataError(f"{path.name}: not the columns of results.csv")
        for line, r in enumerate(reader, start=2):
            try:
                hg, ag = int(r["home_score"]), int(r["away_score"])
            except ValueError:
                errors.append(f"line {line}: the score is not a number")
                continue
            home, away = renames.get(r["home_team"], r["home_team"]), renames.get(r["away_team"], r["away_team"])
            if hg < 0 or ag < 0 or home == away or len(r["date"]) != 10:
                errors.append(f"line {line}: bad match")
                continue
            matches.append(Match(r["date"], home, away, hg, ag, r["tournament"], r["neutral"] == "TRUE"))
    matches.sort(key=lambda m: m.date)          # Elo must see the matches in time order
    return matches, errors
```

</details>

## 1.3 `kind` in `ml/matches.py`

"FIFA World Cup" and "Friendly" stay as they are; a name with "qualification" -> "qualification"; a name with a word of CONTINENTS (or Copa América) -> "continental"; the rest -> "other".

<details><summary>Solution</summary>

```python
def kind(tournament):
    """The importance group of a match: World Cup, continental, qualification, friendly, other."""
    if tournament in ("FIFA World Cup", "Friendly"):
        return tournament
    if "qualification" in tournament:
        return "qualification"
    if any(w in tournament for words in CONTINENTS.values() for w in words) or tournament == "Copa América":
        return "continental"
    return "other"
```

</details>

## 1.4 `continents` in `ml/matches.py`

For every match whose tournament has a word of a continent in CONTINENTS: one vote for that continent to both teams (a Counter per team). Every team's continent = its most common vote.

<details><summary>Solution</summary>

```python
def continents(matches):
    """A team's continent = the continent of the regional tournaments it played most."""
    votes = {}
    for m in matches:
        for name, words in CONTINENTS.items():
            if any(w in m.tournament for w in words):
                for team in (m.home, m.away):
                    votes.setdefault(team, Counter())[name] += 1
    return {team: c.most_common(1)[0][0] for team, c in votes.items()}
```

</details>

## 1.5 `split_years` in `ml/matches.py`

Row numbers by year, never at random: train = first..train_end, validation = (train_end, val_end], test = after val_end. Matches before `first` are in none (they only warm the ratings up).

<details><summary>Solution</summary>

```python
def split_years(matches, first, train_end, val_end):
    """Row numbers of train, validation and test - by year, never at random."""
    train = [i for i, m in enumerate(matches) if first <= m.year <= train_end]
    val = [i for i, m in enumerate(matches) if train_end < m.year <= val_end]
    test = [i for i, m in enumerate(matches) if m.year > val_end]
    return train, val, test
```

</details>

[all stages](README.md) · [stage 2 ->](stage_2.md)
