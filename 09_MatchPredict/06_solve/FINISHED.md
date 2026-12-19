# The finished project

Everything below was run with the code in [`solution/`](../solution) on International Football
Results (Mart Jürisoo, CC0), 50,093 matches up to 17 November 2026. The full reports:
[`analysis.md`](../solution/reports/analysis.md) and [`results.md`](../solution/reports/results.md).

## Run it

```bash
cd solution
pip install -r requirements.txt
python -m pytest -q                       # 60 passed
python analyse.py                         # the data chapter
python evaluate.py                        # the grid, the test years, calibration, World Cup 2022 - about 1.5 min
python run_station.py                     # machine A (or: python train.py)
python make_cert.py                       # once (openssl)
python add_user.py dana journalist        # asks for a password
python add_user.py admin admin
python run_server.py                      # machine B
python deploy.py admin                    # from machine A
python run_client.py                      # the journalist
```

## Results

| Target from the proposal | Result |
|---|---|
| Elo = the hand calculation on 5 matches | yes - `test_elo_example` |
| gradient check < 1e-6 | yes (about 1e-11) |
| log loss on 2020+ ≤ 0.90 (frequencies: 1.05) | **0.873** (frequencies 1.051) |
| accuracy ≥ 57% | **60.4%** |
| calibration by continent measured | yes - Africa 0.926 … South America 0.790 |
| 10,000 tournaments < 10 s | **2.3 s** |
| a prediction < 10 ms | 0.03 ms in the model; 0.3 ms for a full round trip over TLS |

| Model, test years (6,717 matches) | log loss | Brier | accuracy |
|---|---|---|---|
| frequencies | 1.0507 | 0.6337 | 47.7% |
| Elo + fixed draw | 0.8939 | 0.5248 | 60.4% |
| **Elo + softmax** | **0.8726** | **0.5131** | **60.4%** |

Chosen on 2016-2019: K = 40, H = 100, the same K for every match, learning rate 1.0, best epoch 124.
World Cup 2022 with the ratings of the day before: Brazil 25.9%, **Argentina 24.0%** (the winner),
Netherlands 9.8%.

## The training station (machine A)

Training: the two loss curves grow live while the thread trains; at the end, today's top 10. The
Deploy box sends the bundle to the server with an admin login.

![train](screens/station_train.png)

The ratings of six teams since 1990, from the `ratings` table (one query per team, on the
(team, date) index).

![ratings over time](screens/station_ratings.png)

Every training run is saved with its settings and its validation log loss.

![runs](screens/station_runs.png)

## The journalist's application

The login. The yellow line at the bottom never goes away.

![login](screens/client_login.png)

Israel - Norway in Israel: the three probabilities and the ratings behind them. Every prediction
is saved in the server's database.

![predict](screens/client_predict.png)

A team that does not exist is refused before anything is sent, and the old chart is cleared.

![unknown team](screens/client_unknown_team.png)

The World Cup 2022 groups, 10,000 times, with **today's** ratings (so Spain leads, not Brazil).

![tournament](screens/client_tournament.png)

All 335 teams by rating, from the server.

![ratings](screens/client_ratings.png)

My predictions. The `result` column is filled when an admin sends the real result
(`add_result.py`).

![history](screens/client_history.png)
