# SpamClassifier - your starter

The important functions are empty: they say `raise NotImplementedError("stage N")`.
Fill them stage by stage with [`../04_build/`](../04_build/README.md).

A spam filter for SMS and e-mail. Two models written from scratch (Naive Bayes and
logistic regression), a TLS classification server, a SQLite history, and a Tkinter app
with three tabs.

```
model/        the machine learning: parser, tokenizer, features, the two models, bundle
server/       the classification server (machine B): protocol commands + TLS socket
data_access/  all the SQL: schema.sql and one repository per table
presenter/    the app logic (MVP) and the network client
view/         the Tkinter window and its three tabs - no logic
tests/        pytest
data/         SMSSpamCollection (UCI, CC BY 4.0) and stopwords.txt
config.yaml   every setting
```

## Run it

```
pip install -r requirements.txt
python tune.py                # optional, 2 minutes: grid search with 5-fold CV
python train.py               # machine A: trains both models, writes bundle/
python evaluate.py            # ONCE, at the end: the locked test part
python server/make_cert.py    # once: server/cert.pem + key.pem (needs openssl)
python add_key.py dana client # machine B: prints a new key ONCE (only its sha256 is stored)
python add_key.py boss admin  # the admin key: retrain from feedback and deploy
python run_server.py          # machine B
python run_app.py             # the user's computer; type the key from add_key.py
python -m pytest -q tests
```

Two computers: run `python server/make_cert.py <server-ip>` and `python run_server.py <server-ip>`
on machine B, copy `server/cert.pem` to the other computers, and run `python run_app.py <server-ip>`.
`python deploy.py <server-ip>` sends a new bundle to a running server.

## Results (test part, 776 messages, 98 spam)

| model | threshold | precision | recall | F1 | AUC | false alarms per 1000 ham |
|---|---|---|---|---|---|---|
| Naive Bayes (main) | 0.56 | 0.979 | 0.949 | 0.964 | 0.997 | 2.9 |
| logistic regression | 0.50 | 0.989 | 0.939 | 0.963 | 0.996 | 1.5 |

5-fold CV F1: Naive Bayes 0.936 ± 0.012, logistic regression 0.939 ± 0.011.
One message takes about 1.5 ms; training both models with CV takes about 8 seconds.
