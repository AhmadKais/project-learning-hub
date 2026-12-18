# 03 · Turning bookings into numbers

## Words you need

| Word | Meaning |
|---|---|
| numeric feature | a number with an order: nights, price |
| categorical feature | a word from a list: country, meal |
| one-hot | one 0/1 column for every word in the list |
| scaling | making every column about the same size (mean 0, spread 1) |

A model only understands numbers. A booking has numbers (`lead_time = 210`) and words
(`country = PRT`). The `Encoder` turns one booking into **98 numbers**.

## 1. Skewed numbers: take the log

`lead_time` goes from 0 to 737 days. Most bookings are under 100, a few are huge. A few giant
values would push the weights around, so we use `log(1 + x)`:

| lead_time | log(1 + x) |
|---|---|
| 0 | 0.00 |
| 9 | 2.30 |
| 99 | 4.61 |
| 737 | 6.60 |

The order stays the same, but the giants come closer. The "+1" keeps `log(0)` away.

## 2. Words: one-hot

`deposit_type` has 3 values. It becomes 3 columns of 0/1:

| deposit_type | =No Deposit | =Non Refund | =Refundable |
|---|---|---|---|
| Non Refund | 0 | 1 | 0 |
| No Deposit | 1 | 0 | 0 |

Never use 1, 2, 3 for words - the model would think "Refundable" is 3 times "No Deposit".

## 3. Rare values: "other"

`country` has 170+ values; many appear only a few times. A country with fewer than **500**
bookings in **train** becomes `other`. 17 countries + `other` are left. Same for `agent`.
A new country that the server has never seen also becomes `other` - no crash.

## 4. Scaling

After log and one-hot, every column is scaled with the **train** mean and std:

    x_scaled = (x - mean_train) / std_train

Now every column is around 0 with spread 1, so one learning rate fits all weights.
A column with std 0 (always the same value) gets std 1, to avoid dividing by zero.

## 5. Fit on train, transform everything

```mermaid
flowchart LR
    TR[train bookings] -->|fit: learn lists, mean, std| E[Encoder]
    E -->|transform| A[train matrix]
    E -->|transform| B[validation matrix]
    E -->|transform| C[test matrix]
    E -->|saved in the bundle| S[server: same numbers for every new booking]
```

The server must turn a booking into numbers **exactly** like training did. That is why the
encoder (lists, means, stds) is saved in the bundle with the model.

## What goes in

| Kind | Columns |
|---|---|
| numbers (log) | lead_time, weekend nights, week nights, adults, children, babies, repeated guest, previous cancellations, previous bookings kept, waiting days, price (adr), special requests |
| one-hot | hotel, meal, country, market segment, distribution channel, reserved room, deposit, customer type, arrival month, agent |

12 numbers + 86 one-hot columns = **98 features**.

## In real life

Shops turn "country of the buyer" into one-hot columns exactly like this, and banks take the
log of salaries and loan sizes for the same reason as our `lead_time`.

## Common mistakes

- Giving categories numbers 1, 2, 3 - the model reads them as sizes.
- Forgetting the unknown value: a country the server never saw must become "other", not crash.
- Scaling with the mean of the test set, or re-fitting the encoder in the server.

## Check yourself

1. Why fit the mean on train only? (the test must stay unseen - even its mean)
2. What happens to `country = "ISL"` (Iceland, 5 bookings)? (it becomes `other`)

Lesson: [`lessons/02_feature_scaling`](../../lessons/02_feature_scaling/LESSON.md)
