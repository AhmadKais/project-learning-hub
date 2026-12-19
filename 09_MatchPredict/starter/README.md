# MatchPredict - your starter

The important functions are empty: they say `raise NotImplementedError("stage N")`.
Fill them stage by stage with [`../04_build/`](../04_build/README.md).

Run everything from this folder.

```bash
pip install -r requirements.txt
python -m pytest -q                       # 60 tests
python analyse.py                         # reports/analysis.md + figures
python evaluate.py                        # the grid, the test years once, calibration, World Cup 2022 (about 1.5 min)
python run_station.py                     # machine A: train with live curves, ratings over time, deploy
python train.py                           # the same training without the window
python make_cert.py                       # once: cert.pem + key.pem (openssl)
python add_user.py dana journalist        # machine B: asks for the password, stores only its scrypt hash
python add_user.py admin admin
python run_server.py                      # machine B
python deploy.py admin                    # machine A -> the server (or the Deploy box in the station)
python run_client.py                      # the journalist's application
python add_result.py admin Israel Norway 2 1   # a new result: the ratings on the server learn from it
```

The data is `data/results.csv` - International Football Results by Mart Jürisoo, CC0 (public domain).
Download a newer copy from Kaggle or GitHub (martj42/international_results) to get the latest matches.

Predictions are for learning and journalism only - not for betting.
