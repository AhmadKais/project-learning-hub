# 07 · Two machines, the server and security

## Who does what

| Machine | Program | Database | What it does |
|---|---|---|---|
| A - training station | `run_station.py` | `runs`, `epochs` | trains both models with live curves, ROC and cost, writes the bundle, deploys |
| B - server | `run_server.py`, `score_month.py` | `scores`, `users`, `login_attempts`, `exports` | TLS socket server: login, score, risk list, contacted, export, model, deploy |
| agent | `run_client.py` | - | the Tkinter app: the risk list, "I called", export, score one customer |

Once a month machine B runs `score_month.py` on the month's file (`make_month_file.py` makes one
from the test customers, without the answer): every customer is scored and saved - 4,500 customers
in about one second - and the risk list is ready for the agents in the morning.

## The bundle

Machine A writes two files:

- `model.json` - the version, which model is the main one, **the threshold**, the preprocessor
  (feature names, mean, std, trend, sensitive), and the weights of both models (the logistic for
  the reasons, the network for the risk).
- `meta.json` - when it was made, the validation results, and the **sha256** of `model.json`.

Machine B loads it only if the sha256 matches, every key is there, the shapes fit the number of
features, and 0 < threshold < 1. One changed byte and the bundle is refused (`test_bundle_hash`).
It is JSON, never `pickle`: unpickling a file can run any code inside it.

A deploy is written to a **new folder**, checked there, and only then swapped in under a lock. A
bad bundle is refused and the old model keeps working.

## The protocol

TCP + TLS. Every message is **one line of JSON**, and every answer is one line.

```
→ {"cmd": "login", "username": "dana", "password": "..."}
← {"ok": true, "token": "Q6bv7...", "role": "agent"}
→ {"cmd": "score", "token": "Q6bv7...", "customer_ref": "C00042",
   "customer": {"LIMIT_BAL": 50000, "SEX": 1, ..., "PAY_AMT6": 1000}}
← {"ok": true, "risk": 0.526, "call": true, "model_version": "cd-1.0-20261219-141502",
   "reasons": ["late in 2 of the last 6 months", "late payments are growing", "2 months late now"]}
```

| Command | Who | Fields |
|---|---|---|
| login | everyone | username, password |
| score | agent, manager | customer (the 23 fields), customer_ref (optional: then it is saved) |
| risk_list | agent, manager | - (the top 10% by risk) |
| contacted | agent, manager | customer_ref |
| export | agent, manager | - (the list; the server writes who exported and how many) |
| model | agent, manager | - |
| deploy | manager | model, meta (the two files as text) |

| Error | When | The client shows |
|---|---|---|
| `bad_request` | broken JSON or an unknown command | "Invalid request" |
| `unauthorized` | no token, an old token, a wrong password, not a manager | back to the login |
| `invalid_field` | a missing field, not a number, out of range, a bad customer_ref - **with the field's name** | the box turns red |
| `no_model` | nothing deployed yet | "The system is not ready yet" |
| `too_large` | a line over 8 KB (2 MB for a logged-in manager) | the connection is closed |
| `slow_down` | more than 20 messages in one second | "too many requests" |

## Personal data

A risk list is sensitive. So:

- The server stores only an internal number (`customer_ref`, "C" and digits - checked by a regular
  expression). **Never a name or an ID card number.** "Dana Cohen" as a customer_ref is refused.
- Every export is written in the `exports` table (who, how many rows, when).
- "I called" keeps the first agent: a second agent cannot overwrite it (`contacted_by IS NULL` in the
  UPDATE), so nobody calls the same customer twice and nobody hides who called.

## Passwords and login

- The password is never stored. `add_user.py` stores a **bcrypt** hash; bcrypt puts a random salt
  inside it, so two users with the same password get different hashes, and it is slow on purpose.
- An unknown user name is checked against a dummy hash, so an attacker cannot tell from the time
  whether a name exists.
- **Five wrong tries → the account is locked for 15 minutes.** Every try is a row in
  `login_attempts`; the lock counts the failures after the last success.
- A good login gives a random **token** (`secrets.token_urlsafe`) that lives 60 minutes.

## Threats, layer by layer

| Layer | Threat | Answer |
|---|---|---|
| application | a changed bundle → wrong risks | sha256 and checks; refused, old model stays |
| application | a strange customer (age 7, text in a bill) | every field checked; `invalid_field` with its name, never a crash |
| application | guessing passwords | bcrypt, lock after 5 tries |
| transport | reading the risk list on the network | TLS; the client checks the certificate |
| availability | a flood | 20 messages a second, 20 clients at most, 8 KB lines, 10 s idle timeout |
| data | SQL injection | every query uses `?` parameters |
| privacy | names in the database, a leaked list | only C-numbers; every export logged |

## The layers and the patterns

```
views/        Tkinter only - never sockets, SQL or ml      (tested)
controllers/  between the windows and the server / training
server/       the protocol, login, the TLS socket
data_access/  SQLite: the only place with SQL
ml/           loader, features, models, threshold, fairness, reasons, bundle - no tkinter, socket or sqlite3 (tested)
```

| Pattern | Where |
|---|---|
| Strategy | `Classifier`: `EveryonePays`, `LogisticGD`, `SmallMLP` - one interface (forward, backward, step) |
| Observer | callbacks after every epoch: `HistoryLogger`, `EarlyStopping`, `LiveChart` |
| Repository | `RunRepository`, `ScoreRepository`, `UserRepository` |
| Facade | `ScoringService` - check, risk, decision and reasons behind one `score()` |
| MVC | views / controllers / the model and the services |

## The database

| Table | Columns | Note |
|---|---|---|
| runs | id, model, settings, val_auc, threshold, created_at | CHECK model in (logistic, network), 0 < threshold < 1 |
| epochs | run_id, epoch, train/val loss, train/val AUC | ON DELETE CASCADE |
| scores | customer_ref, risk, call, reasons, model_version, scored_at, contacted_by, contacted_at | index on risk - the top 10% is one fast query |
| users | id, username, pw_hash, role | role is agent or manager |
| login_attempts | id, username, ok, at | the lock counts the failures |
| exports | id, username, rows, at | every export |

A new month's score keeps the "called by": the upsert changes the risk and the reasons, not who
called.

## Check yourself

1. Why is the threshold inside the bundle and not in the server's config?
2. An agent types "Dana Cohen" as the customer number. What happens, and why?
3. What does the server do with a 9 KB line from an agent, and from a logged-in manager?
4. Why does a second "I called" not change contacted_by?
