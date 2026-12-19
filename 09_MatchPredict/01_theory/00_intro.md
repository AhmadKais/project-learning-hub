# 00 · The idea of MatchPredict

## The question

Israel plays Norway at home. What are the chances of a home win, a draw, an away win?

A good answer is **three probabilities**, not one guess: 25% / 27% / 48%. A sports journalist can
write "Norway is the favourite, but one game in four Israel wins". To give that answer the
program has to know how strong every national team is **today**, and turn a difference in
strength into three probabilities.

## Two models, one after the other

```
all matches since 1872, in date order
        │
        ▼
   Elo ratings  ── every team has a number; after each match it moves ──►  d = R_home − R_away + H
        │
        ▼
   softmax regression  ── trained with gradient descent ──►  p(home), p(draw), p(away)
        │
        ▼
   Monte Carlo  ── play a whole World Cup 10,000 times ──►  every team's chance to win it
```

1. **Elo** ([chapter 02](02_elo.md)) gives every team a rating. A win against a strong team
   raises it more than a win against a weak one. The update is, in fact, one step of gradient
   descent.
2. **Softmax regression** ([chapter 03](03_softmax_gd.md)) takes the gap `d` and learns how often
   such a gap ends in a home win, a draw or an away win. Elo alone has no idea about draws.
3. **Monte Carlo** ([chapter 06](06_monte_carlo.md)) uses those probabilities to play a whole
   tournament many times.

## Why this is hard

Football is very random. Even the best model is wrong about 40% of the time: in the test years
(2020 on) our model is right **60.4%** of the time. That is not a failure - always saying "home
win" is right only 47.7%. The real score of a probability model is **log loss**
([chapter 04](04_scoring_probabilities.md)), and there the model goes from 1.051 (knowing
nothing) to **0.873**.

The second hard thing is **time**. A match must be predicted only from matches **before** it. If
a rating that already "saw" the result goes into the feature, the model looks wonderful and is
useless ([chapter 01](01_data_and_time.md)).

## The system

```
 machine A - training station          machine B - server              journalist's computer
 ┌───────────────────────────┐        ┌────────────────────────┐       ┌──────────────────────┐
 │ Elo + softmax, curves     │ bundle │ TLS socket server      │  TLS  │ Tkinter app          │
 │ SQLite: runs, ratings     │──────► │ login, predict,        │ ◄────►│ predict, tournament, │
 │ exports JSON + sha256     │        │ simulate, ratings      │       │ ratings, history     │
 └───────────────────────────┘        │ SQLite: users, preds   │       └──────────────────────┘
                                      └────────────────────────┘
```

The three boxes are three programs. One computer is enough: run each in its own terminal (the
steps: [`07_guide/run_it.md`](../07_guide/run_it.md)); a second computer is optional.

[Chapter 07](07_system_security.md) explains the bundle, the protocol, the login and the
security.

## The chapters

| # | Chapter | Before stage |
|---|---|---|
| 01 | [The data and the arrow of time](01_data_and_time.md) | 1 |
| 02 | [Elo ratings](02_elo.md) | 2 |
| 03 | [Softmax and gradient descent](03_softmax_gd.md) | 3 |
| 04 | [Scoring probabilities](04_scoring_probabilities.md) | 4 |
| 05 | [Tuning K and H](05_tuning.md) | 4 |
| 06 | [Monte Carlo tournaments](06_monte_carlo.md) | 5 |
| 07 | [Two machines and security](07_system_security.md) | 6a, 6b, 7 |
