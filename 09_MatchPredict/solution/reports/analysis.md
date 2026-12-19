# MatchPredict - the data

- 50,093 matches 1872-11-30 .. 2026-11-17, 0 bad rows
- 335 teams after merging old names (3 renames)
- used by the model (from 1995): 29,986; train 19,334, validation 3,935, test 6,717

## Results by match kind (1995 on)

| kind | ground | matches | home win | draw | away win |
|---|---|---|---|---|---|
| FIFA World Cup | home ground | 56 | 53.6% | 19.6% | 26.8% |
| FIFA World Cup | neutral | 496 | 43.3% | 24.2% | 32.5% |
| continental | home ground | 2498 | 51.5% | 22.4% | 26.1% |
| continental | neutral | 3506 | 43.4% | 23.4% | 33.1% |
| qualification | home ground | 10335 | 51.6% | 20.9% | 27.5% |
| qualification | neutral | 1257 | 40.5% | 18.4% | 41.1% |
| Friendly | home ground | 7714 | 49.8% | 26.4% | 23.7% |
| Friendly | neutral | 1988 | 40.7% | 27.8% | 31.4% |
| other | home ground | 880 | 51.1% | 20.9% | 28.0% |
| other | neutral | 1256 | 44.0% | 21.1% | 34.9% |

Always guessing 'home win' is right 48.9% of the time in the training years.

## Goal difference (home - away, cut at 5)

| difference | -5 | -4 | -3 | -2 | -1 | 0 | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| share | 1.7% | 1.5% | 3.5% | 7.3% | 14.3% | 23.2% | 20.7% | 12.7% | 7.0% | 3.7% | 4.4% |

Teams with fewer than 30 matches since 1995: 82 - their ratings are less sure.

![](goal_difference.png) ![](matches_per_year.png)
