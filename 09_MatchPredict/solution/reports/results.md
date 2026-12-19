# MatchPredict - results

## Tuning on the validation years (76 s)

| K | H | K by importance? | validation log loss |
|---|---|---|---|
| 40 | 100 | same K | 0.8905 |
| 60 | 100 | same K | 0.8909 |
| 40 | 50 | same K | 0.8917 |
| 60 | 100 | K by importance | 0.8921 |
| 30 | 100 | same K | 0.8923 |
| 40 | 100 | K by importance | 0.8925 |
| 60 | 50 | same K | 0.8927 |
| 30 | 50 | same K | 0.8929 |
| 20 | 0 | same K | 0.9048 |
| 20 | 150 | K by importance | 0.9066 |
| 20 | 0 | K by importance | 0.9087 |

(the 8 best and the 3 worst of 40)

Learning rate: 0.1 -> 0.89048, 0.3 -> 0.89048, 1.0 -> 0.89047

Chosen: K = 40, H = 100, same K, lr = 1.0

![](grid.png)

## The test years (2020 on) - opened once

| model | val log loss | test log loss | test Brier | test accuracy |
|---|---|---|---|---|
| frequencies | 1.0511 | 1.0507 | 0.6337 | 47.7% |
| elo + fixed draw | 0.9148 | 0.8939 | 0.5248 | 60.4% |
| elo + softmax | 0.8905 | 0.8726 | 0.5131 | 60.4% |

Targets: log loss <= 0.90 -> 0.8726; accuracy >= 57% -> 60.4%

W = [[1.472, 0.027, -1.499], [0.174, -0.254, 0.08]], b = [0.084, -0.077, -0.007], best epoch 124

![](learning_curve.png)

## Calibration (test years)

| p(home) bin | matches | predicted | actual |
|---|---|---|---|
| 0.0-0.1 | 350 | 0.057 | 0.046 |
| 0.1-0.2 | 578 | 0.155 | 0.111 |
| 0.2-0.3 | 721 | 0.251 | 0.215 |
| 0.3-0.4 | 844 | 0.347 | 0.320 |
| 0.4-0.5 | 828 | 0.451 | 0.438 |
| 0.5-0.6 | 795 | 0.549 | 0.516 |
| 0.6-0.7 | 794 | 0.650 | 0.623 |
| 0.7-0.8 | 828 | 0.749 | 0.713 |
| 0.8-0.9 | 677 | 0.848 | 0.826 |
| 0.9-1.0 | 302 | 0.935 | 0.944 |

![](calibration.png)

### By continent of the home team

| group | matches | log loss | accuracy |
|---|---|---|---|
| Africa | 1553 | 0.9263 | 56.5% |
| Asia | 1376 | 0.8338 | 62.6% |
| Europe | 2112 | 0.8669 | 60.9% |
| North America | 1083 | 0.8810 | 59.8% |
| Oceania | 137 | 0.9023 | 62.8% |
| South America | 370 | 0.7895 | 64.9% |
| unknown | 86 | 0.8648 | 66.3% |

### By friendly or not

| group | matches | log loss | accuracy |
|---|---|---|---|
| friendly | 1673 | 0.8959 | 58.8% |
| tournament | 5044 | 0.8648 | 60.9% |

## Today's top 10

| team | rating |
|---|---|
| Spain | 2166 |
| Argentina | 2111 |
| England | 2081 |
| France | 2057 |
| Portugal | 2016 |
| Brazil | 1987 |
| Colombia | 1973 |
| Belgium | 1972 |
| Germany | 1956 |
| Switzerland | 1950 |

Israel: 1699

![](ratings.png)

## World Cup 2022 with the ratings from the day before it (10,000 runs, 2.3 s)

| team | chance to win |
|---|---|
| Brazil | 25.9% |
| Argentina | 24.0% |
| Netherlands | 9.8% |
| Spain | 8.4% |
| France | 5.1% |
| Belgium | 4.0% |
| England | 3.4% |
| Germany | 3.1% |

Argentina won it. Our chance for Argentina: 24.0%

One prediction: 0.024 ms (target < 10 ms). Israel - Norway at home: {'home_win': 0.246, 'draw': 0.274, 'away_win': 0.48, 'elo': {'Israel': 1699, 'Norway': 1905}, 'model_version': 'mp-1.0'}
