# 01 · The data and the arrow of time

## The dataset

**International Football Results** (Mart Jürisoo, CC0 - public domain): every men's
international match since the first one, Scotland - England on 30 November 1872. One line per
match:

| date | home_team | away_team | home_score | away_score | tournament | city | country | neutral |
|---|---|---|---|---|---|---|---|---|
| 2022-12-18 | Argentina | France | 3 | 3 | FIFA World Cup | Lusail | Qatar | TRUE |

Our copy has **50,093 matches** up to 17 November 2026, 335 teams, 227 tournament names. The
data also has teams that are not FIFA members (Basque Country, Jersey...). We keep them: they
play real matches against FIFA teams.

`neutral = TRUE` means neither team is at home (a World Cup in Qatar between Argentina and
France). On a neutral ground there is no home advantage.

## Checking every row

`load_matches` refuses a file with the wrong columns, and a line whose goals are not whole
numbers, are negative, whose two teams are the same, or whose date is broken. The refused line
is reported with its number, never silently dropped. Our file has 0 bad lines - but the next
download may not.

## Names that changed

Countries split and merge. The rule we use: the team that FIFA treats as the heir carries the
results.

| Old name | Becomes | Matches in our copy |
|---|---|---|
| Yugoslavia | Serbia | 483 |
| Serbia and Montenegro | Serbia | 0 - already written as Serbia; kept in case a download differs |
| Czechoslovakia | Czech Republic | 520 |

The dataset already uses today's names for most renames (Zaire is written DR Congo, Burma is
Myanmar), so the table is short. It lives in `config.RENAMES` - one place to add to.

The dataset made some choices for us: West Germany's results are already under **Germany**, and
the Soviet Union's under **Russia**. **German DR** (East Germany) stays a team of its own - it
stopped playing in 1990, so its rating simply freezes. Write these decisions in your book.

## Kinds of matches and continents

`kind(tournament)` puts every match in one of five groups: **FIFA World Cup, continental**
(Euro, Copa América, African Cup...), **qualification, Friendly, other**. We need it for
"K by importance" ([chapter 05](05_tuning.md)) and to measure friendlies apart.

The dataset has no continent column. `continents()` finds it: every team gets one vote for each
regional tournament it played (UEFA → Europe, AFC → Asia...), and its continent is the most
common vote. Israel plays in UEFA since the 1990s → Europe; Australia moved to the AFC → Asia.

## The arrow of time

**Rule 1 - Elo sees the matches in date order.** That is why `load_matches` sorts.

**Rule 2 - the feature is saved BEFORE the update.** For every match:

```
d = R_home − R_away + H      ← save this as the feature of the match
then look at the result and update the ratings
```

If you save `d` after the update, the result has already pushed the ratings: a home win made
`d` bigger. The model then "predicts" home wins from numbers that contain the home win. It
looks great on paper and fails on the next real match. The test `test_no_future` checks it:
changing the result of match 3 must not change `d` of match 3.

How big is the trap? Notebook 01 does it the wrong way on purpose: the test log loss "improves"
from 0.873 to 0.779 and the accuracy from 60.4% to 65.1% - numbers no honest model can reach.

**Rule 3 - split by years, never at random.**

| Part | Years | Matches | Used for |
|---|---|---|---|
| warm-up | 1872-1994 | 20,107 | only to give every team a stable rating |
| train | 1995-2015 | 19,334 | the softmax weights |
| validation | 2016-2019 | 3,935 | choosing K, H, the learning rate, early stopping |
| test | 2020 on | 6,717 | opened **once**, at the end |

Why not a random split? Then a 2023 match could be in "train" and a 2019 match in "test", and
the model would learn from the future. In real life you always predict tomorrow from yesterday.

Elo runs over **all** the matches (the warm-up too). In 1995 every team already has a rating
built from decades of games. A team that starts at 1500 needs about 20-30 matches before its
rating means something.

## What the data says (1995 on)

| Kind | Ground | Home win | Draw | Away win |
|---|---|---|---|---|
| qualification | home | 51.6% | 20.9% | 27.5% |
| Friendly | home | 49.8% | 26.4% | 23.7% |
| FIFA World Cup | neutral | 43.3% | 24.2% | 32.5% |

- **Home advantage is real**: about 51% home wins against 27% away wins at home grounds.
- **Friendlies have more draws** (26%): coaches try new players.
- **On a neutral ground** the "home" team still wins more - it is usually the team listed first,
  often the stronger one or the host's neighbour. The model learns this through `d`.
- Goal difference: 23% of matches end level; 4.4% are won by 5 goals or more.
- 82 teams played fewer than 30 matches since 1995. Their ratings are less sure - see the
  calibration by continent in [chapter 04](04_scoring_probabilities.md).

## Check yourself

1. Why must `load_matches` sort the matches? What would Elo do with a shuffled list?
2. A friend saves `d` after the update and gets 75% accuracy. What happened?
3. Why do we start the model at 1995 but run Elo from 1872?
