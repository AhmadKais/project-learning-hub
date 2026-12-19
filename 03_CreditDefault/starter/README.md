# CreditDefault - your starter

The important functions are empty: they say `raise NotImplementedError("stage N")`.
Fill them stage by stage with [`../04_build/`](../04_build/README.md).

Run everything from this folder.

```bash
pip install -r requirements.txt
python -m pytest -q                       # 55 tests
python analyse.py                         # reports/analysis.md + a figure
python evaluate.py                        # the grid, trend features, the threshold, the test customers (about 3 min)
python check_fairness.py                  # errors by sex, age, marriage - with and without them (about 40 s)
python check_balance.py                   # class weights in the loss, or only the threshold? (about 1 min)
python run_station.py                     # machine A: train both models with live curves, ROC, deploy
python train.py                           # the same training without the window
python make_month_file.py                 # machine A: data/this_month.csv (the test customers, without the answer)
python make_cert.py                       # once: cert.pem + key.pem (openssl)
python add_user.py dana agent             # machine B: asks for the password, stores only its bcrypt hash
python add_user.py boss manager
python run_server.py                      # machine B
python deploy.py boss                     # machine A -> the server (or the Deploy box in the station)
python score_month.py                     # machine B: score this month's customers -> the risk list
python run_client.py                      # the agent's desk
```

The data is `data/credit_default.csv` - Default of Credit Card Clients (Yeh & Lien, 2009), UCI Machine
Learning Repository, CC BY 4.0. The UCI file is an Excel sheet with columns X1..X23; this copy is the same
30,000 rows as CSV with the original column names.
