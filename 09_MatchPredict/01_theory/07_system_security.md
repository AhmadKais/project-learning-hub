# 07 · Two machines, the server and security

## Who does what

| Machine | Program | Database | What it does |
|---|---|---|---|
| A - training station | `run_station.py` | `runs`, `epochs`, `ratings` | Elo + softmax, live curves, ratings over time, writes the bundle, deploys |
| B - server | `run_server.py` | `users`, `login_attempts`, `predictions` | TLS socket server: login, predict, simulate, ratings, history, result, deploy |
| journalist | `run_client.py` | - | the Tkinter app: predict, tournament, ratings, history |

## The bundle

Machine A writes two files:

- `model.json` - the version, K, H, the start rating, the importance table, W, b, every team's
  rating and its continent.
- `meta.json` - when it was made, the test results, and the **sha256** of `model.json`.

Machine B loads it only if the sha256 matches. One changed byte - a rating, a weight - and the
bundle is refused (`test_bundle_hash`). It is JSON, never `pickle`: unpickling a file can run any
code inside it.

When a deploy arrives, the server writes it to a **new folder**, checks it there, and only then
swaps it in under a lock. A bad bundle is refused and the old model keeps working.

## New results without retraining

After a real match, an admin sends `result` (`add_result.py`). The server runs one Elo update -
the ratings learn at once, and the server writes them into its bundle (with a new sha256), so a
restart keeps them. W and b change only when machine A retrains - and a new deploy brings the
trained ratings back, so add the result to `data/results.csv` too before you train again. The
predictions waiting for that match get their `result` filled, so later you can measure the real
log loss of the server.

## The protocol

TCP + TLS. Every message is **one line of JSON**, and every answer is one line.

```
→ {"cmd": "login", "username": "dana", "password": "..."}
← {"ok": true, "token": "Q6bv7...", "role": "journalist"}
→ {"cmd": "predict", "token": "Q6bv7...", "home": "Israel", "away": "Norway", "neutral": false}
← {"ok": true, "home_win": 0.246, "draw": 0.274, "away_win": 0.48,
   "elo": {"Israel": 1699, "Norway": 1905}, "model_version": "mp-1.0-20261219-141502"}
```

| Command | Who | Fields |
|---|---|---|
| login | everyone | username, password |
| predict | journalist, admin | home, away, neutral |
| simulate | journalist, admin | groups (2/4/8/16 groups of 4), runs (1..50,000) |
| ratings, history, model | journalist, admin | - |
| result | admin | home, away, home_goals, away_goals, neutral |
| deploy | admin | model, meta (the two files as text) |

| Error | When | The client shows |
|---|---|---|
| `bad_request` | broken JSON or an unknown command | "invalid request" |
| `unauthorized` | no token, an old token, a wrong password, not an admin | back to the login |
| `bad_field` | a missing field, a wrong type, an unknown team, runs out of range | "Check the fields" |
| `no_model` | nothing deployed yet | "The system is not ready yet" |
| `too_large` | a line over 8 KB | the connection is closed |
| `slow_down` | more than 20 messages in one second | "too many requests" |

## Passwords and login

- The password is never stored. `add_user.py` stores a random **salt** and
  `scrypt(password, salt)`. Two users with the same password get different hashes. scrypt is
  slow on purpose (about 50 ms): someone who steals the database can try only a few passwords a
  second. The proposal says bcrypt; scrypt is the same idea and is in Python's standard library
  (`hashlib.scrypt`), so nothing extra is installed.
- The comparison uses `hmac.compare_digest`, which takes the same time whether the first letter
  or the last is wrong.
- An unknown user name is hashed too (against a dummy hash), so an attacker cannot tell from the
  time whether a name exists.
- **Five wrong tries → the account is locked for 15 minutes.** Every try is a row in
  `login_attempts`.
- A good login gives a random **token** (`secrets.token_urlsafe`) that lives 60 minutes. Every
  command carries it.

## Threats, layer by layer

| Layer | Threat | Answer |
|---|---|---|
| application | a huge simulation request | runs ≤ 50,000; groups checked |
| application | a changed bundle → fake predictions | sha256; refused, old model stays |
| application | guessing passwords | scrypt + salt, lock after 5 tries |
| transport | reading or changing answers on the network | TLS; the client checks the certificate |
| availability | a flood of requests | 20 per second per connection, 20 clients at most, 8 KB lines, 10 s idle timeout |
| data | SQL injection | every query uses `?` parameters |

The client shows, always, at the bottom: **"Predictions are for learning and journalism only - not
for betting."**

## The layers and the patterns

```
views/        Tkinter only - never sockets or SQL          (tested)
controllers/  between the windows and the server / training
server/       the protocol, login, the TLS socket
data_access/  SQLite: the only place with SQL
ml/           Elo, softmax, evaluation, simulation, bundle - no tkinter, socket or sqlite3 (tested)
```

| Pattern | Where |
|---|---|
| Strategy | `OutcomeModel`: `FrequencyModel`, `EloDrawModel`, `EloSoftmaxModel` - one interface |
| Observer | callbacks after every epoch: `HistoryLogger`, `EarlyStopping`, `LiveChart` |
| Template Method | `Stage.play` with `GroupStage` / `KnockoutStage` |
| Repository | `RunRepository`, `RatingRepository`, `PredictionRepository`, `UserRepository` |
| MVC | views / controllers / the model and the services |

## The database

| Table | Columns | Note |
|---|---|---|
| runs | id, k, h, importance, lr, val_logloss, test_logloss, created_at | CHECK k > 0, h ≥ 0 |
| epochs | run_id, epoch, train_loss, val_loss | ON DELETE CASCADE |
| ratings | team, date, rating | index on (team, date) - the chart of a team is one fast query |
| predictions | id, username, match, neutral, p_home, p_draw, p_away, model_version, result, at | result filled after the match |
| users | id, username, salt, pw_hash, role | role is journalist or admin |
| login_attempts | id, username, ok, at | the lock counts the failures |

The top 10 is one query: each team's rating on its last date.

```sql
SELECT team, ROUND(rating) AS rating FROM ratings r
WHERE date = (SELECT MAX(date) FROM ratings WHERE team = r.team)
GROUP BY team ORDER BY rating DESC LIMIT 10;
```

`ratings` gets about 66,000 rows in one training (every team after every match since 1990). They
go in **one transaction** (`write_many`) - one commit, not 66,000.

## Check yourself

1. Why does the server write a deployed bundle to a new folder first?
2. Two users have the password "football1". Why are their hashes different?
3. What does the server do with a 9 KB line? Why close the connection and not just answer?
4. Why is a token better than sending the password with every command?
