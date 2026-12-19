# 00 · The project in one page

## The question

A new booking arrives at a hotel. **Will the guest cancel it?**

If the hotel knows that, it can:

- sell a few more rooms than it has (overbooking), because some guests will not come,
- ask for a deposit from risky bookings,
- send a reminder a month before arrival.

HotelCancel answers with a number between 0 and 1: the **risk** (probability) that the booking
will be cancelled, plus the three main **reasons**.

## The data

| | |
|---|---|
| Source | Hotel Booking Demand, Antonio, Almeida & Nunes, *Data in Brief* 2019, licence CC BY 4.0 |
| Rows | 119,390 bookings of two hotels in Portugal (a city hotel and a resort) |
| Years | arrivals from July 2015 to August 2017 |
| Answer column | `is_canceled` (1 = cancelled) - 37.0% of all bookings |
| Other columns | 31: days booked ahead, nights, guests, meal, country, channel, deposit, price... |

## What you build

```mermaid
flowchart LR
    A[CSV 119,390 bookings] --> B[Leak check: remove columns written after booking]
    B --> C[Split by time: 2015-16 / Jan-Mar 2017 / Apr-Aug 2017]
    C --> D[Encoder: log, one-hot, scaling]
    D --> E[Logistic regression and a small network, from scratch]
    E --> F[Threshold chosen by money cost]
    F --> G[Checked bundle: model + encoder + sha256]
    G --> H[TLS server on machine B]
    H --> I[Reception app: risk, reasons, forecast per day]
```

## The two machines

(Two parts of the system. On one computer they are simply separate programs.)

- **Machine A - training station.** Loads the data, runs the leak check, trains, draws the
  curves live, chooses the threshold and exports a bundle.
- **Machine B - server.** Loads the bundle (only if its sha256 is right), answers the reception
  app over TLS, saves every scored booking in SQLite.
- **Reception computer.** A Tkinter app: log in, type a booking, see the risk and the reasons;
  pick a date and see all its bookings and the expected number of cancellations.

## The goals from your proposal

| Goal | Target | What the finished solution got |
|---|---|---|
| AUC on Apr-Aug 2017 (time split) | at least 0.85 | logistic 0.862, network 0.872 |
| Accuracy better than the simple rule | +15 points | rule 59.5% -> network 77.9% (+18.4) |
| No column above 98% in the leak check | after removal | only `reservation_status` (100%) - removed |
| Gradient check | relative gap < 1e-5 | passes for both models |
| Answer time | < 100 ms | about 16 ms (median, local network) |

## The chapters

| # | Chapter | You need it for |
|---|---|---|
| 01 | [Data leakage](01_leakage.md) | stage 1 |
| 02 | [Testing on the future](02_time_split.md) | stage 2 |
| 03 | [Turning bookings into numbers](03_features.md) | stage 2 |
| 04 | [Logistic regression by hand](04_logistic.md) | stage 3 |
| 05 | [A small neural network](05_network.md) | stage 4 |
| 06 | [AUC, F1 and a threshold that costs money](06_metrics_threshold.md) | stage 5 |
| 07 | [The server: TLS, bcrypt, sha256, SQL](07_server_security.md) | stages 6a, 6b |
