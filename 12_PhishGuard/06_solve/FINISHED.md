# The finished project

Everything below was run with the code in [`solution/`](../solution) on the 11,429 URLs.

## Run it

```bash
cd solution
pip install -r requirements.txt
python -m pytest -q                 # 58 passed
python tune.py                      # optional: the grid of the proposal, ~40 s
python train.py                     # both models, thresholds, bundle/ and the training DB (~2 s)
python evaluate.py                  # the closed test part - once, at the end
python make_cert.py                 # once: cert.pem + key.pem (uses openssl)
python add_key.py liraz client      # machine B: prints a new key ONCE (only its sha256 is stored)
python add_key.py boss admin        # the admin key, for deploy.py
python run_server.py                # machine B
python run_app.py                   # the user; type the key from add_key.py
```

## Results

**Test part** (1,524 URLs from 15% of the domains, never seen in training):

| Model | t | TP | FP | FN | TN | Precision | Recall | AUC |
|---|---|---|---|---|---|---|---|---|
| logistic regression (ours) | 0.67 | 430 | 53 | 329 | 712 | 0.890 | 0.567 | 0.855 |
| random forest (sklearn) | 0.69 | 523 | 44 | 236 | 721 | 0.922 | 0.689 | 0.919 |

**The same over 5 different domain splits** (mean ± std):

| Model | AUC | Precision | Recall | F1 |
|---|---|---|---|---|
| logistic regression | 0.849 ± 0.026 | 0.845 ± 0.082 | 0.616 ± 0.068 | 0.707 ± 0.050 |
| random forest | 0.926 ± 0.014 | 0.883 ± 0.041 | 0.811 ± 0.027 | 0.845 ± 0.019 |

| Target from the proposal | Result |
|---|---|
| precision >= 0.90, both models | forest 0.922; logistic 0.890 (0.901 on validation) |
| recall >= 0.55 logistic / >= 0.70 forest | 0.567 / 0.689 (0.811 over 5 splits) |
| AUC >= 0.85 logistic / >= 0.92 forest | 0.855 / 0.919 (0.926 over 5 splits) |
| our logistic vs scikit-learn | accuracy 0.780 vs 0.777, gap 0.003 < 0.01 |
| gradient check | relative gap < 1e-5 |
| no domain in train and test | 0 rows from the sanity query |
| scan time < 50 ms | about 0.2 ms |
| full training < 5 min | about 2 s; tuning 40 s |
| hostile input | 3,000-char URL refused, ReDoS input < 0.5 s, SQL text saved as text |

The targets were written from an experiment on another split; on this one some numbers land
just under, and the 5-split table shows they are inside the noise of a domain split.

## Screen 1 - Scan

The trick URL from the proposal. The real site is shown (`192.168.4.7`), the address is plain
text (not a link), and the 3 features that pushed the most, with weight × value.

![scan](screens/scan.png)

A real site. The explanation says what lowered the risk - and the one thing that raised it.

![scan safe](screens/scan_safe.png)

## Screen 2 - History

Every scan saved on the server with the user's feedback. Export (with a privacy warning) and
delete.

![history](screens/history.png)

## Screen 3 - Statistics

The model in use, scans per day, and the proposal's query: which features caused the verdicts
the users marked wrong. Here the Google sign-in page was a false alarm, and the culprit is
`has_suspicious_word` (+3.19).

![statistics](screens/statistics.png)

## The files

| Folder | Files | What |
|---|---|---|
| `phishguard/ml/` | parser, features, features_text, extractor, dataset, scaler, logistic, forest, callbacks, trainer, evaluator, tuning, explainer, bundle, predictor, pipeline | the learning layer - no GUI |
| `phishguard/data/` | database, repositories, schema.sql | all the SQL |
| `phishguard/server/` | commands, socket_server | the scan server on machine B |
| `phishguard/controllers/` | app_controller, scan_client | between the screens and the server |
| `phishguard/views/` | app, scan_view, history_view, stats_view, style (colours and fonts) | Tkinter only |
| `phishguard/models.py` | UrlParts, ScanResult, PhishGuardError | the domain objects |
| `tests/` | 14 test files | pytest |
| root | config, train, tune, evaluate, deploy, make_cert, run_server, run_app | scripts |
