# 07 · The server, privacy and security

## Words you need

| Word | Meaning |
|---|---|
| biometric data | a face identifies a person forever - you cannot change it like a password |
| TLS | encryption between the camera app and the server; the app checks the certificate |
| PBKDF2 | a slow password hash with a random salt (standard library) |
| sha256 | a fingerprint of each bundle file - one changed byte changes it |
| spoofing | showing a printed photo or a screen instead of a real face |

## Privacy decisions

| Decision | Where |
|---|---|
| no photo without a signed consent - the buttons are disabled until it is ticked | `PeopleView`, `PeopleStore.add` |
| the database itself refuses a photographed person without a consent date | `CHECK` in `people` |
| delete a person = the row AND the photos | `PeopleStore.delete` |
| the server saves the answer, never the image | `requests` has no image column (`test_the_server_never_saves_an_image`) |
| the faces are downloaded, never put in the repository | `.gitignore`, `download_data.py` |

## The protocol (one JSON line each way, over TLS)

```
-> {"cmd": "login", "name": "ryan", "password": "..."}
<- {"ok": true, "role": "operator"}
-> {"cmd": "identify", "image": "<JPEG in base64>"}
<- {"ok": true, "result": "person_07", "confidence": 0.94, "recon_error": 0.0094,
    "t_face": 0.0494, "t_prob": 0.369, "model_version": "fid-1.0", "recon": "<64x64 bytes>"}
-> {"cmd": "model"}        <- version, k, people, accuracy, answers per day
-> {"cmd": "deploy", "files": {...}}    admin only
```

## Attacks and defences

| Attack | Defence | Test |
|---|---|---|
| a 50 MB "image" | 2 MB checked before decoding; a 3 MB line limit | test_6_a_huge_line_is_refused |
| a file that is not a JPEG | the JPEG mark FF D8 FF, then a real decode | test_5_bad_images |
| listening on the network | TLS | test_3_deploy_then_identify |
| guessing passwords | PBKDF2, 200,000 rounds; the same time for a wrong name | test_passwords |
| an operator deploying a model | admin only | test_1_... |
| a changed model (t_prob = 0 accepts everyone) | sha256 in meta.json; the old model stays | test_2_a_changed_bundle_is_refused |
| a file name like ../../evil.py | only the five bundle names | test_8_only_bundle_files_can_be_sent |
| a pickle with code | npy / npz / json, allow_pickle=False | test_a_pickled_file_is_never_loaded |
| a printed photo | **not solved** - a limitation; liveness check is future work | - |

## The database

Machine A: `users`, `people`, `runs`, `epochs`. Machine B: `users`, `requests`. The proposal's
query compares k between runs:

```sql
SELECT k, MAX(val_acc) AS best_val_acc, COUNT(*) AS runs FROM runs GROUP BY k ORDER BY k;
```

And `results_by_day` counts the "unknown" answers - if the operators see too many, t_prob is
too strict for their camera.

## Common mistakes

- Logging the image "just for debugging".
- `pickle.load` on a file that came over the network.
- Showing the confidence threshold to the user as if it were a fact - it is a choice.
