# The finished project

Everything below was run with the code in [`solution/`](../solution) on Default of Credit Card
Clients (Yeh & Lien 2009, UCI, CC BY 4.0), 30,000 customers. The full reports:
[`analysis.md`](../solution/reports/analysis.md), [`results.md`](../solution/reports/results.md),
[`fairness.md`](../solution/reports/fairness.md) and [`balance.md`](../solution/reports/balance.md).

## Run it

```bash
cd solution
pip install -r requirements.txt
python -m pytest -q                       # 55 passed
python analyse.py                         # the data chapter
python evaluate.py                        # grids, trend features, threshold, test customers - about 3 min
python check_fairness.py                  # with and without sex, age, marriage
python check_balance.py                   # class weights or only the threshold
python run_station.py                     # machine A (or: python train.py)
python make_cert.py                       # once (openssl)
python add_user.py dana agent             # asks for a password
python add_user.py boss manager
python run_server.py                      # machine B
python deploy.py boss                     # from machine A
python make_month_file.py                 # this month's customers (the test customers, without the answer)
python score_month.py                     # machine B: the risk list
python run_client.py                      # the agent
```

## Results

| Target from the proposal | Result |
|---|---|
| gradient check, relative gap < 1e-5 | yes - about 1e-9 (logistic, network, with class weights) |
| logistic AUC ≥ 0.74 | **0.7531** on the test customers |
| network AUC ≥ 0.76 | **0.7758** on the test customers |
| our logistic vs scikit-learn, gap < 0.01 | 0.7531 vs 0.7529 |
| errors by sex measured and reported | yes - and the sensitive fields are out (FPR gap 9.0% → 2.4%) |
| the threshold by cost, explained | 0.33 (a call 10, a missed debt 50) |

| Model, test customers (4,500) | threshold | AUC | accuracy | precision | recall | called |
|---|---|---|---|---|---|---|
| everyone pays | - | 0.5000 | 77.4% | - | 0% | 0 |
| logistic | 0.22 | 0.7531 | 76.0% | 47.6% | 60.4% | 1,293 |
| **network (main)** | **0.33** | **0.7758** | **79.0%** | **53.4%** | **55.7%** | **1,061** |

Chosen on the validation customers: trend features on, sex / age / marriage off, logistic lr 1.0
λ 0, network 8 hidden neurons lr 0.05 (best epoch 42), no class weights, threshold 0.33.

| Speed | |
|---|---|
| one customer in the scoring service | 0.4 ms |
| one score through the TLS server (round trip) | 0.7 ms |
| a month of 4,500 customers (`score_month.py`) | about 1 s |
| training both models with the chosen settings | about 20 s |

## The training station (machine A)

Training: both models' loss and AUC grow live while the thread trains - the logistic model in
blue, the network in red, train dotted, validation solid. The network stops early at epoch 52 and
keeps epoch 42. At the end: both validation AUCs, the main model, the threshold. The Deploy box
sends the bundle to the server with a manager login.

![train](screens/station_train.png)

ROC of both models on the validation customers, and the cost of every threshold for the main
model - the dashed line is the cheapest, 0.33.

![roc and cost](screens/station_roc.png)

Every training run is saved with its settings, validation AUC and threshold.

![runs](screens/station_runs.png)

## The agent's application

Login: the password goes over TLS; five wrong tries lock the account for 15 minutes.

![login](screens/desk_login.png)

The risk list: the riskiest 10% of this month's customers (450 of 4,500), each with three
reasons. Dana pressed "I called this customer" on C00750 - her name and the time are saved, and no
other agent can overwrite them.

![risk list](screens/desk_risk_list.png)

Export to CSV: the server writes in its `exports` table who exported and how many rows.

![export](screens/desk_export.png)

Score one customer: 23 fields as a 6-month grid. Two months late now and in the month before -
risk 53%, call, with three reasons. With a customer number the score is saved to the risk list.

![score a customer](screens/desk_customer.png)

A bad field: the server answers `invalid_field` with the field's name, and the box turns red.

![bad field](screens/desk_bad_field.png)
