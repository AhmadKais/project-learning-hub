# 05 · Training, callbacks and tuning

## Words you need

| Word | Meaning |
|---|---|
| epoch | one pass over the 240 training photos (in batches of 60) |
| callback | an object the training loop tells after every epoch (Observer) |
| early stopping | stop when the validation loss did not improve for 30 epochs; keep the best weights |
| grid search | try every combination of settings, judge on validation |

## The callbacks of the proposal

| Callback | What it does |
|---|---|
| EarlyStopping | watches the validation loss; patience 30; puts the best weights back at the end |
| HistoryLogger | saves every epoch (train loss, val loss, val accuracy) in the `epochs` table |
| LiveChart | sends every epoch to the training window through a queue - Tkinter is not thread safe |

The loop does not know any of them - it only calls `on_epoch_end` (Open/Closed).

Our final run: the best validation loss at **epoch 34**, stopped at epoch 64, 1.3 seconds.

## The grid (27 settings, 34 seconds, `tune.py`)

| k \ (lr, lam) | best validation accuracy |
|---|---|
| 20 | 0.912 |
| **50** | **0.938** |
| 100 | 0.938 |

Many settings reach 0.938 - that is 75 of 80 photos; one photo more or less is 1.25%. A tie is
broken by the validation cross-entropy (without the L2 part, so settings with different lam are
compared fairly). The winner: **k = 50, lr = 1, lam = 0.01**. With lr = 0.01 the model had not
finished after 500 epochs.

## The learning curves

Train loss falls to 0.5 and validation loss to 0.9 - the gap is the model knowing its 6 photos
per person better than new ones. The L2 penalty keeps it from going further.

## Common mistakes

- Choosing k on the test photos.
- Keeping the LAST weights instead of the best (EarlyStopping restores them).
- Updating a Tkinter widget from the training thread - it may crash at random.
