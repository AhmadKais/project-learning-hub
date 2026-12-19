# The finished project

Everything below was run with the code in [`solution/`](../solution) on the real 119,390 bookings.

## Run it

```bash
cd solution
pip install -r requirements.txt
python download_data.py
python -m pytest -q                     # 49 passed
python train.py mlp                     # trains, saves bundles/v1 and a run in the database
python train.py compare                 # random split vs split by time
python server/make_cert.py              # once: cert.pem + key.pem (uses openssl)
python add_user.py dana reception
python run_server.py bundles/v1         # machine B
python run_client.py                    # reception (another terminal)
python run_trainer.py                   # machine A: the training screen
```

## Results (test = April-August 2017, 27,859 bookings)

| Model | Accuracy | AUC | F1 | Best epoch |
|---|---|---|---|---|
| nobody cancels | 58.8% | 0.500 | 0 | - |
| simple rule (non-refundable or > 100 days) | 59.5% | - | 0.585 | - |
| logistic regression | 76.3% | 0.862 | 0.661 | 6 |
| network, 32 hidden | 77.9% | 0.872 | 0.693 | 28 |

Threshold chosen by cost on validation (empty room 100 €, guest without room 300 €): 0.86
for the network, 0.96 for the logistic model.

| Check from the proposal | Result |
|---|---|
| random split vs. split by time (logistic, 10 epochs) | 82.1% / AUC 0.898 vs. 76.7% / 0.863 - the random split is too optimistic |
| each hotel alone (network) | City Hotel AUC 0.876 (cancel rate 43.9%), Resort Hotel 0.866 (35.1%) |
| the leaking column added | 99.4% - useless, see `01_theory/01_leakage.md` |
 Answer time of the server: about 16 ms.
All 98 features, 17 countries + "other", 18 agents + "other".

## The training station (machine A)

Settings on the left, the curves update after every epoch, the log shows the test result
and the AUC of each hotel. "Random vs time split" trains the same model on both splits.
The network stopped at epoch 36 and went back to the best epoch, 28.

![training station](screens/train_station.png)

## The reception app

Login - after a wrong password:

![login](screens/login.png)

A booking 210 days ahead through an online agent, no special requests: risk 0.66 (orange:
above 0.5 but under the threshold 0.86, so no flag). The reasons are in hotel words: "+" raises
the risk, "-" lowers it. Only the fields the reception needs are shown.

![booking](screens/booking.png)

"More details" opens the other fields. They already hold the usual values.

![more details](screens/booking_more.png)

All bookings for 15 July 2017 and the expected number of cancellations (the sum of the risks):

![arrival day](screens/arrival_day.png)

## The files

| Folder | Files | What |
|---|---|---|
| `ml/` | dataset, leak_check, time_split, encoder, models, trainer, callbacks, evaluator, explainer, bundle, pipeline, compare | the algorithms - no GUI, no network |
| `server/` | server, controller, fields, auth, make_cert | the TLS server on machine B |
| `data_access/` | db, repositories, schema.sql | all the SQL |
| `controllers/` | train_controller, reservations_controller | between screens and services |
| `views/` | train_view, reservations_app, login_view, booking_tab, date_tab, widgets, style (colours and fonts) | Tkinter |
| `tests/` | 14 test files | pytest |
| root | config, train, run_server, run_client, run_trainer, add_user, download_data | scripts |

Every Python file is at most 120 lines.
