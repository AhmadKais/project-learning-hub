# 07 · The server, the database and security

## Words you need

| Word | Meaning |
|---|---|
| TLS | encryption between the app and the server; the app checks the server's certificate |
| JSON line | one JSON object and "\n" - the line end is the message end |
| access key / admin key | the app's secret / the secret that can also deploy a model |
| sha256 | a fingerprint of the model files - one changed byte changes it completely |
| feature contract | the names and ORDER of the 18 features, checked when a model is loaded |

## Rule number one: never visit the URL

No `requests`, no `urlopen`, no DNS. Visiting would show the attacker the user's IP, confirm
the link works, and could run code. `test_never_visits_the_scanned_url` searches the code.

## The protocol

```
-> {"cmd": "scan", "key": "...", "url": "http://www.paypal.com@192.168.4.7/verify-account/login.php"}
<- {"status": "ok", "verdict": "suspicious", "probability": 1.0, "threshold": 0.67,
    "host": "192.168.4.7", "scan_id": 7, "reasons": [...], "sentence": "Suspicious because ..."}
```

| cmd | what |
|---|---|
| scan | parse, features, model, save, answer |
| history | the last scans |
| feedback | "scan 7 was correct / wrong" |
| stats | the model, scans per day, the features behind the wrong verdicts |
| delete_history | privacy: delete all scans |
| deploy | a new bundle - admin key only |

## Attacks and defences

| Attack | Defence | Test |
|---|---|---|
| a 100,000-character URL | 2,048 max before any work; 64 KB per request | test_bad_input, test_errors_close_the_connection |
| ReDoS | split, not regex; one simple class | test_redos_input_is_fast |
| SQL injection in the URL | `?` parameters | test_sql_injection_is_only_text |
| a link the user clicks by mistake | the URL is shown as plain text | (the views use Label, never a link) |
| someone listening | TLS, the client checks the certificate | test_scan_feedback_history_stats |
| a wrong key / no key | `hmac.compare_digest` | test_errors_close_the_connection |
| a changed model file | sha256 in meta.json | test_changed_weight_is_refused |
| features in another order | the contract check | test_swapped_feature_order_is_refused |
| a pickle with code | JSON only | test_ml_and_data_have_no_gui_and_no_pickle |
| too many clients | 20 slots, 30 s timeout | - |

## The database

`scans` keeps the threshold next to the probability, so an old verdict can be explained even
after the threshold changed. `features_log` keeps the value AND the contribution of all 18
features of every scan - so this query finds what caused the wrong verdicts:

```sql
SELECT f.feature_name, COUNT(*) AS times, ROUND(AVG(f.contribution), 3) AS avg_contribution
FROM features_log f JOIN scans s ON s.id = f.scan_id
WHERE s.user_feedback = 'wrong' GROUP BY f.feature_name
ORDER BY ABS(AVG(f.contribution)) DESC LIMIT 5;
```

`training_runs`, `run_metrics` and `dataset_urls` live in the training database on machine A.

## Common mistakes

- Showing the URL in a clickable widget.
- `PRAGMA foreign_keys` forgotten - then ON DELETE CASCADE silently does nothing.
- Loading a model without checking the feature order: everything runs, every answer is wrong.
