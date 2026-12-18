# 07 · The server, the database and security

## Words you need

| Word | Meaning |
|---|---|
| TLS | encryption of the connection; the server proves who it is with a certificate |
| JSON line | one JSON object and "\n" - the end of the line is the end of the message |
| access key | a secret the app sends with every request; the admin key can also deploy |
| hmac.compare_digest | compares secrets in constant time (no timing attack) |
| rate limit | at most 120 requests a minute from one connection |
| MVP | Model-View-Presenter: the view only shows, the presenter decides |

## The protocol

```
-> {"cmd": "classify", "key": "dana-key-123", "text": "WINNER!! Claim your prize..."}
<- {"status": "ok", "verdict": "spam", "probability": 0.9998, "threshold": 0.56,
    "model": "naive_bayes", "model_version": "2026-12-18-2110", "scan_id": 5,
    "top_reasons": [{"token": "claim", "weight": 2.17}, ...], "alert": false}
```

| cmd | key | what |
|---|---|---|
| classify | client | check a message, save the scan |
| feedback | client | "scan 5 is really ham" |
| history | client | the last scans, filter by verdict |
| model_info | client | version, threshold, CV results, alert |
| feedback_export | admin | the feedback not used yet (for retraining) |
| deploy | admin | a new bundle; checked before it replaces the old one |

Any error -> `{"status": "error", "error": "bad_key", ...}` and the server closes the
connection.

## The limits

| Attack | Defence |
|---|---|
| listening on the network | TLS (`ssl`, self-signed certificate made with openssl) |
| no key / a wrong key | `bad_key`, compared with `hmac.compare_digest` |
| a 2 GB line | `readline(1 MB + 1)` -> `too_large` |
| a 1 MB text | `max_text` 100,000 characters |
| 10,000 requests | 120 a minute per connection -> `rate_limit` |
| 1,000 connections | a semaphore of 20 -> `busy` |
| a client that never sends | 30 s timeout |
| a changed bundle | sha256 checksum over all the files -> `bad_bundle`, the old bundle stays |
| a pickle with code inside | the bundle is JSON only - nothing in it can run |
| SQL injection | `?` parameters only |

## Swapping the bundle safely

Many client threads use the model at the same time. `ModelHolder.swap()` builds the new
filter first and then replaces it under a lock, so a request sees the old bundle or the new
one - never half of each.

## The database

`scans` keeps only the first 500 characters (privacy). `feedback` points to a scan
(`FOREIGN KEY`, `PRAGMA foreign_keys = ON`). `training_runs`, `metrics` (mean, std) and
`vocabulary_stats` (the top 50 spam and ham words of every run) are on machine A.

## The alert

If the users marked more than 5% of last week's verdicts as wrong, `classify` and `model_info`
return `"alert": true` and the app says "time to retrain".

## MVP

The view (Tkinter) has no logic: it calls `presenter.on_check(text)` and the presenter calls
back `view.show_verdict(reply)`. So `test_presenter.py` tests all the logic with a fake view -
no window opens.

## Common mistakes

- `key == secret` instead of `hmac.compare_digest`.
- Reading `recv(1024)` and hoping the whole JSON is there - read a line.
- `pickle.load` on a file that came over the network.
