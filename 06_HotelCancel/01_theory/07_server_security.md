# 07 · The server: TLS, JSON lines, bcrypt, sha256 and SQL

## Words you need

| Word | Meaning |
|---|---|
| socket | one end of a network connection |
| TLS | encryption for the connection (the "s" in https) |
| hash | a fingerprint of data; one changed byte gives a totally different hash |
| salt | random text added to a password before hashing, so equal passwords get different hashes |
| SQL injection | an attack that sneaks SQL code inside user input |

## The conversation

The reception app opens a TCP connection to machine B, wrapped in **TLS** (encrypted). Each
message is **one line of JSON**; the server answers with one line.

```mermaid
sequenceDiagram
    participant R as Reception app
    participant S as Server (machine B)
    participant D as SQLite
    R->>S: {"cmd": "login", "name": "dana", "password": "..."}
    S->>D: SELECT user, check bcrypt
    S-->>R: {"ok": true, "role": "reception"}
    R->>S: {"cmd": "booking", "lead_time": 210, ...}
    S->>S: check fields, encoder, model, reasons
    S->>D: INSERT booking with its risk
    S-->>R: {"ok": true, "cancel_prob": 0.656, "reasons": [...], "flag": false}
```

| cmd | Who | Answer |
|---|---|---|
| `login` | everyone | role, or `unauthorized` |
| `booking` | logged in | risk, 3 reasons, flag |
| `date` | logged in | count, expected cancellations, the list |
| `deploy` | admin | loads a new bundle from `bundles/<name>` (a name, never a path); a bad one is refused and the old one stays |

Errors: `bad_request` (not JSON, unknown cmd), `unauthorized`, `invalid_field`, `no_model`,
`too_large` (a line over 8 KB). A client that is silent for 10 seconds is disconnected, and at
most 20 clients are served at once (`busy` for the 21st).

## The certificate

TLS needs a certificate. For a school project we make our own ("self-signed") with one
`openssl` command (`server/make_cert.py`). The reception computer gets a copy of `cert.pem` and
trusts only that one, so nobody can pretend to be the server.

## Never trust the network

`check_booking()` refuses unknown fields. That matters: if someone sends
`reservation_status`, the leak would come back through the server. Every number has a range
(`lead_time` 0-800, `adults` 0-60...), every text is 1-40 characters, the date must be real.

## Passwords: bcrypt

We never store a password, only `bcrypt(password + random salt)`. bcrypt is slow **on
purpose** (about 0.2 s), so guessing millions of passwords is impossible. After **5** wrong
tries the account is locked for **15 minutes**.

## The bundle: npz + json + sha256

Machine A writes three files: `model.npz` (weights), `encoder.json` (lists, mean, std,
threshold) and `bundle.sha256`. Machine B recomputes the hash and refuses the bundle if one
byte changed. We do not use pickle: loading a pickle can run any code.

## SQL with parameters

    con.execute("SELECT * FROM bookings WHERE arrival = ?", (day,))

Never build SQL with f-strings: `day = "x' OR '1'='1"` would read every booking (SQL injection).

The expected number of cancellations for a day is one query - the sum of the risks:

    SELECT COUNT(*), SUM(cancel_prob) FROM bookings WHERE arrival = ?

Five bookings with risks 0.998, 0.656, 0.269, 0.210, 0.197 -> about **2.3** cancellations.

## Speed

One booking: checking + encoder + model + reasons + saving = about **16 ms**. SQLite in WAL
mode is important: with the default mode one save took 100 ms on our test disk.

## The layers and the patterns

```
views/        Tkinter only - never sockets or SQL
controllers/  TrainController (machine A), ReservationsController (the reception)
server/       BookingController (the protocol), Auth, BookingServer (TLS socket)
data_access/  the only place with SQL
ml/           LeakCheck, TimeSplit, Encoder, the models, Trainer, Bundle, Explainer - no tkinter, socket or sqlite3
```

`tests/test_layers.py` checks that `ml/` imports none of tkinter, socket and sqlite3.

| Pattern | Where | Why |
|---|---|---|
| Strategy | `Model` (ABC): `LogisticGD`, `MLP` | the trainer, the bundle and the server use any model the same way |
| Observer | `Callback`: `EarlyStopping`, `HistoryLogger`, `QueueCallback` | after every epoch each one does its job; the training loop does not know them |
| Repository | `UserRepository`, `BookingRepository`, `RunRepository` | all the SQL in one file - change the database, change one file |
| MVC | views / controllers / ml + server | the windows only draw; a test can drive a controller without a window |

## Common mistakes

- Reading until the newline with no limit - one client can fill the memory.
- One thread for all clients - one slow client blocks the whole hotel.
- The TLS handshake inside `accept()` (a wrapped listening socket): one client that connects and
  says nothing blocks everybody. The handshake belongs in the client's own thread, with the timeout
  (`welcome()`; `test_a_silent_client_does_not_block_the_others`).
- Storing passwords with sha256: it is fast, so guessing is fast. bcrypt is slow on purpose.
- Printing the error details of the server to the client - it helps attackers.

Lessons: [`31_tcp_framing`](../../lessons/31_tcp_framing/LESSON.md) ·
[`32_threads_locks`](../../lessons/32_threads_locks/LESSON.md) ·
[`33_databases`](../../lessons/33_databases/LESSON.md)
