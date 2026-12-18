# 01 · Data leakage - the column that knows the future

## Words you need

| Word | Meaning |
|---|---|
| feature | one column the model may use, like `lead_time` |
| label / answer | what we predict: `is_canceled` |
| leakage | a feature that secretly contains the answer |
| "at prediction time" | the moment the booking arrives - only what is known then may be used |

## The story

A student trains a model and gets **99.4% accuracy**. Everybody is happy. Then the hotel uses it
on new bookings, and it is useless. What happened?

The data has a column `reservation_status` with three values: `Canceled`, `Check-Out`, `No-Show`.
It is written **when the booking ends**. When a new booking arrives, nobody knows it yet.
The model simply learned "status Canceled = cancelled". That is not learning, that is copying.

> **Leakage** = a feature that contains the answer but is not available at the moment you
> predict.

## How to find it: one column alone

For every column ask: how well does this column **alone** guess the answer?

1. For every value of the column, find the cancel rate in the training data.
2. Guess "cancelled" when the rate is 0.5 or more.
3. Count how often the guess is right.

For numbers with many values (like `lead_time`) first cut them into 20 groups.

Real result on the 2015-2016 bookings (your `LeakCheck.scores`):

| Column | Accuracy alone |
|---|---|
| `reservation_status` | **1.000** - the answer itself |
| `deposit_type` | 0.769 |
| `reservation_status_date` | 0.755 |
| `previous_cancellations` | 0.710 |
| `country` | 0.695 |
| `lead_time` | 0.685 |

Only one column passes 0.98. But the test is not enough - you must also **think**.

## The quiet leaks

Some columns do not look perfect, but they are still written after the booking:

| Column | Why it is a leak |
|---|---|
| `reservation_status_date` | the date the status was written |
| `assigned_room_type` | the room given **at arrival** |
| `booking_changes` | counts changes made **after** booking |
| `required_car_parking_spaces` | filled at arrival: when it is above 0, **0.0%** of the bookings were cancelled |

The last one is a good lesson: a guest who cancelled never arrived, so never asked for parking.
All five are in `AFTER_BOOKING` and `drop_leaks()` removes them.

## The proof that it matters

The same logistic regression, the same test months:

| Features | Accuracy | AUC |
|---|---|---|
| without the leak (honest) | 76.3% | 0.862 |
| with `reservation_status` | 99.4% | 0.996 |

A result above 95% on a problem like this is a **warning**, not a success.

## In real life

The same mistake happens everywhere. A hospital model "predicted" a disease from a column
"was treated with drug X" - the drug is only given after the diagnosis. A bank model "predicted"
unpaid loans from "number of reminder letters" - letters are sent only after a missed payment.

## Common mistakes

- Trusting a very high score instead of being suspicious of it.
- Removing the leak from training but still accepting it in the server (your `check_booking`
  refuses `reservation_status` for this reason).
- Checking only with the automatic test and not asking "when is this column written?".

## Check yourself

1. Is `lead_time` known when the booking is made? (yes - the booking date and arrival date are known)
2. Is `adr` (price per night) known? (yes, the price is agreed when booking)
3. A friend adds a column "number of emails the guest sent before arrival". Leak? (yes - it
   is collected after booking, and cancelled guests send fewer)

Lesson: [`lessons/05_cross_validation_leakage`](../../lessons/05_cross_validation_leakage/LESSON.md)
