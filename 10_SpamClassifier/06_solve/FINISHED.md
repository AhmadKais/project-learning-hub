# The finished project

Everything below was run with the code in [`solution/`](../solution) on the 5,171 unique SMS.

## Run it

```bash
cd solution
pip install -r requirements.txt
python -m pytest -q                 # 57 passed
python tune.py                      # optional: the grid search, ~1.5 min
python train.py                     # both models + 5-fold CV + threshold -> bundle/  (~8 s)
python evaluate.py                  # the locked test part - once, at the end
python server/make_cert.py          # once: server/cert.pem + key.pem (uses openssl)
python add_key.py dana client       # machine B: prints a new key ONCE (only its sha256 is stored)
python add_key.py boss admin        # the admin key: retrain from feedback and deploy
python run_server.py                # machine B
python run_app.py                   # the user's computer; type the key from add_key.py
```

## Results

**5-fold cross-validation** (train + validation, 4,395 messages):

| Model | Precision | Recall | F1 | AUC |
|---|---|---|---|---|
| Naive Bayes (alpha 0.1) | 0.979 ± 0.016 | 0.897 ± 0.028 | 0.936 ± 0.012 | 0.988 ± 0.002 |
| Logistic regression (lr 2, lam 1e-5) | 0.984 ± 0.004 | 0.897 ± 0.023 | 0.939 ± 0.011 | 0.994 ± 0.004 |

**The locked test part** (776 messages, 98 spam), thresholds chosen on validation:

| Model | t | Precision | Recall | F1 | AUC | False alarms / 1000 ham |
|---|---|---|---|---|---|---|
| Naive Bayes (main) | 0.56 | 0.979 | 0.949 | 0.964 | 0.997 | 2.9 |
| Logistic regression | 0.50 | 0.989 | 0.939 | 0.963 | 0.996 | 1.5 |

| Target from the proposal | Result |
|---|---|
| precision >= 0.98 | NB 0.979 (93 of 95 - 2 false alarms), LogReg 0.989 |
| recall >= 0.85, F1 >= 0.90 | yes, both |
| false alarms <= 20 per 1000 ham | 2.9 and 1.5 |
| F1 std <= 0.03 | 0.012 and 0.011 |
| LogReg AUC >= 0.97 | 0.996 |
| NB equals sklearn within 1e-9 | yes (`test_same_as_sklearn`) |
| gradient check gap <= 1e-6 | yes (`test_gradient_check`) |
| classify <= 50 ms | about 1.5 ms |
| training <= 3 min | about 8 s with CV; the grid search 1.5 min |

The two false alarms of Naive Bayes on the test part are "Are you free now? can i call now?"
and "Dhoni have luck to win some big title. so we will win:)" - ham full of spam words.

## Tab 1 - check a message

The verdict, the probability, the threshold, the model and the time. The five features that
decided, with their weight (+ spam, - ham), and one sentence. "The verdict is wrong" sends
feedback. The history below comes from the server's database. One of the 6 verdicts was marked
wrong, so the alert (more than 5% wrong this week) is on in the status bar.

![check a message](screens/check.png)

## Tab 2 - retrain with the feedback

Gets the feedback from the server (admin key), trains both models again with it, shows the
logistic regression's loss live (early stopping stopped at epoch 64), and compares with the
model on the server. "Deploy to the server" sends the new bundle.

![retrain](screens/retrain.png)

## Tab 3 - compare the models

Mean ± std over 5 folds, precision-recall and ROC curves on validation, and the confusion
matrix of the main model.

![compare](screens/compare.png)

## The files

| Folder | Files | What |
|---|---|---|
| `model/` | email_parser, tokenizer, hand_features, features, classifier, naive_bayes, logreg, callbacks, metrics, threshold, comparator, tuner, explainer, bundle, spam_filter, data, training | the machine learning - no GUI, no network, no SQL |
| `server/` | protocol, socket_server, make_cert | the TLS server on machine B |
| `data_access/` | db, scan_repo, feedback_repo, run_repo, schema.sql | all the SQL |
| `presenter/` | presenter, scan_client | the app logic and the network client |
| `view/` | main_window, check_tab, train_tab, compare_tab, style (colours and fonts) | Tkinter only |
| `tests/` | 14 test files | pytest |
| root | config.py, config.yaml, train, tune, evaluate, deploy, run_server, run_app | scripts |
