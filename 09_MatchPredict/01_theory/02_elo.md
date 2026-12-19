# 02 · Elo ratings

Arpad Elo made this system for chess in the 1960s. Today it rates chess players, football teams
(World Football Elo Ratings), and players in online games. The idea fits in three lines.

## The three lines

```
d = R_home − R_away + H          (H = 0 on a neutral ground)
E = 1 / (1 + 10^(−d / 400))      the expected score of the home team
R_home += K (S − E)              S = 1 win, 0.5 draw, 0 loss
R_away −= K (S − E)
```

- **E** is between 0 and 1. With `d = 0`, E = 0.5. With `d = 400`, E = 10/11 ≈ 0.91: a team 400
  points stronger is expected to take 91% of the points.
- **S − E** is the surprise. A strong team that wins as expected gains little. A weak team that
  wins gains a lot.
- **K** says how big the step is. **H** is the home advantage in rating points.
- What one team gains, the other loses: **the sum of all ratings never changes**
  (`test_elo_zero_sum`).

Every team starts at 1500.

## The example done by hand

K = 40, H = 100, three new teams A, B, C at 1500. This is `test_elo_example`.

| # | Match | d (before) | E | S | change K(S − E) | after |
|---|---|---|---|---|---|---|
| 1 | A - B 2:1 | 1500 − 1500 + 100 = **100** | 0.64006 | 1 | +14.397 | A 1514.397, B 1485.603 |
| 2 | B - C 0:0 | 1485.603 − 1500 + 100 = **85.603** | 0.62076 | 0.5 | −4.830 | B 1480.773, C 1504.830 |
| 3 | C - A 1:3 neutral | 1504.830 − 1514.397 = **−9.567** | 0.48624 | 0 | −19.449 | C 1485.381, A 1533.846 |
| 4 | A - C 0:0 | 1533.846 − 1485.381 + 100 = **148.466** | 0.70154 | 0.5 | −8.062 | A 1525.784, C 1493.442 |
| 5 | B - A 1:0 neutral | 1480.773 − 1525.784 = **−45.013** | 0.43558 | 1 | +22.577 | B 1503.349, A 1503.208 |

Look at match 2: B drew at home. A draw at home is a little **worse** than expected (E = 0.62),
so B loses 4.8 points. Match 5: B beat a stronger A on a neutral ground: +22.6.

Final: A 1503.208, B 1503.349, C 1493.442. The sum is 4500 - nothing was created or lost.

## K and H

- **K too big** (80): the rating jumps after every match. One lucky win and a team looks great.
- **K too small** (20): the rating reacts too slowly. A team that really got better is underrated
  for years.
- **H = 100** means: at home, a team plays as if it were 100 points stronger. With `d = 100`,
  E = 0.64.

They are chosen on the validation years ([chapter 05](05_tuning.md)). Our choice: K = 40, H = 100.

## Elo is gradient descent

This is the surprising part. Write `x = d · ln(10) / 400`. Then `E = 1 / (1 + e^(−x)) = σ(x)` -
the logistic (sigmoid) function. Elo is a logistic model of "home beats away".

The logistic loss of one match, with S as the target:

```
L = −[ S ln E + (1 − S) ln(1 − E) ]
```

Its derivative with respect to the home rating (`dd/dR_home = 1`):

```
dL/dR_home = dL/dx · dx/dd · dd/dR_home = (E − S) · ln(10)/400 · 1
```

One step of **stochastic gradient descent** with learning rate η:

```
R_home ← R_home − η · dL/dR_home = R_home + η · ln(10)/400 · (S − E)
```

That is exactly the Elo update, with `K = η · ln(10) / 400`. K = 40 is η ≈ 6,949. And for the
away team `dd/dR_away = −1`, so it moves the other way.

So Elo is **online learning**: one match is one training example, and the ratings are the
weights. `test_elo_update_is_a_gradient_step` checks the derivative with numbers.

## K by importance

A World Cup match says more about strength than a friendly, where coaches try new players. So
we also try K × importance:

| Kind | × |
|---|---|
| FIFA World Cup | 1.5 |
| continental | 1.25 |
| qualification | 1.0 |
| other | 0.75 |
| Friendly | 0.5 |

We measured it on the validation years. It did **not** win: the best "same K" (0.8905) beat the
best "K by importance" (0.8921). An idea that sounds right can lose to the numbers - and that
is a result for your book, not a failure.

## What Elo cannot do

Elo gives one number E, "expected points". It does not say how much of E is draws. E = 0.5 can
be "50% win, 50% loss" or "100% draws". That is why the next model is needed.

## Check yourself

1. Two teams both at 1600 play on a neutral ground. What is E? And at the home of the first?
2. A team at 1800 loses at home to a team at 1500. With K = 40, H = 100, how many points does it
   lose?
3. Why does the sum of all ratings never change? What would break that?
4. What learning rate η is K = 20?
