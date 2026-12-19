# Lesson 35 — Elo ratings: one number per team, learned one match at a time

> **For:** Dani (MatchPredict stage 2) &nbsp;·&nbsp; **Time:** 2 × 45 min
> **Before:** Lesson 00 (powers, logs), Lesson 12 (the sigmoid and log-loss) &nbsp;·&nbsp; **After this:** the Elo chapter of the book

**In one sentence:** every team has a rating; the gap between two ratings gives the expected result; after the match each
rating moves by K × (what happened − what was expected) — and that small rule is exactly one step of gradient descent on
the log-loss of Lesson 12.

## 🗺️ The map of this lesson

```mermaid
flowchart LR
    A["1 · The gap → the<br/>expected score"] --> B["2 · The update:<br/>K × (S − E)"]
    B --> C["3 · Home advantage<br/>and time order"]
    C --> D["4 · Choosing K"]
    D --> E["5 · Elo is gradient<br/>descent"]
    E --> F["6 · From one number<br/>to three probabilities"]
```

## The story

> Israel plays Norway at home. Who will win? A fan says "Norway, they have Haaland". A table of last year's results says
> almost nothing — the two teams never met. Dani needs **one number per team** that says how strong it is **today**, made
> from every international match since 1872: 50,093 of them. The number must go up after a surprise win, down after a
> shameful loss, and hardly move when the favourite beats a weak team as expected. That is the **Elo rating**, invented in
> the 1960s for chess, and today used for football, video games and dating apps.

### 🌍 Real world

* **Chess**: the FIDE rating of every player is an Elo rating. A grandmaster is about 2500; Magnus Carlsen reached 2882.
* **Online games** (chess.com, League of Legends, Counter-Strike) match you with players of a similar rating so games are
  close — "matchmaking rating" is Elo or a close relative.
* **eloratings.net** keeps World Football Elo Ratings for national teams — the same idea as Dani's project.
* Some dating apps were reported to rank profiles with an Elo-like score.

## Words you need

| word | meaning |
|---|---|
| **rating R** | one number per team; everyone starts at 1500 |
| **gap d** | home rating − away rating (+ the home bonus H, unless the ground is neutral) |
| **expected score E** | what the home team "should" get: 1 for a win, ½ for a draw, 0 for a loss, on average |
| **actual score S** | what it got: 1, 0.5 or 0 |
| **K** | how big one update is (Dani: 40) |
| **H** | the home advantage, in rating points (Dani: 100) |
| **zero-sum** | what one team gains, the other loses — the total never changes |
| **log-loss** | the penalty for a probability that turned out wrong (Lesson 12) |

---

## 1. The gap gives the expected score

![the expected score](figs/expected_curve.png)

```
E = 1 / (1 + 10^(−d / 400))
```

It is the sigmoid of Lesson 12 in a different unit: instead of e^(−z) it uses 10^(−d/400). The numbers to remember:

| d | E | in words |
|---|---|---|
| 0 | 0.50 | equal teams |
| +100 | 0.64 | the home bonus alone |
| +200 | 0.76 | about 3 to 1 |
| +400 | 0.91 | 10 to 1 — the meaning of "400" |

### ✍️ By hand

Israel 1699, Norway 1905, in Israel: d = 1699 − 1905 + 100 = **−106**.
10^(106/400) = 10^0.265 = 1.841 → E = 1 / (1 + 1.841) = **0.352**. Israel "should" get about a third of a point.

## 2. The update: K × (what happened − what was expected)

![one match, three updates](figs/one_update.png)

```
change = K × (S − E)
R_home = R_home + change
R_away = R_away − change
```

With K = 40 and E = 0.352:

| result | S | change for Israel |
|---|---|---|
| Israel wins | 1 | 40 × (1 − 0.352) = **+25.9** |
| draw | 0.5 | 40 × (0.5 − 0.352) = **+5.9** |
| Norway wins | 0 | 40 × (0 − 0.352) = **−14.1** |

A surprise moves the ratings a lot; the expected result moves them a little. Even a draw is good news for the underdog.
And whatever Israel gains, Norway loses — the total stays the same (`test_elo_zero_sum`).

```python
def update(self, match):
    d = self.diff(match.home, match.away, match.neutral)
    change = self.k_of(match) * (score(match) - expected(d))
    self.ratings[match.home] = self.rating(match.home) + change
    self.ratings[match.away] = self.rating(match.away) - change
    return d                                  # the gap from BEFORE the result
```

## 3. Home advantage, and the order of time

**H = 100**: before the match the home team is treated as 100 points stronger. On a neutral ground (`neutral = True`, most
World Cup matches) the bonus is 0. Dani's grid tried H ∈ {0, 50, 100, 150}; the worst of all 40 settings (0.9087) had no home
bonus at all (H = 0).

**Time order is the whole point.** `EloRater.run` goes through the matches in date order, and `update` returns the gap
**from before the match**. So the gap used to predict match i was made only from matches before i — the model never sees
the future (`test_no_future`). Shuffling the matches would be a leak (Lesson 05): the rating would already "know" the result.

![ratings over time](figs/ratings_time.png)

## 4. Choosing K

![the choice of K](figs/k_effect.png)

K is a trade-off:

* **small K** (10): smooth, but slow — a team that really got better needs years to be noticed;
* **big K** (120): fast, but nervous — one lucky win sends the rating up 40 points.

Dani tried K ∈ {20, 30, 40, 60, 80} with every H, and also "K by importance" (World Cup × 1.5, friendlies × 0.5). The rule:
the lowest **log-loss on the validation years** (2016–2019). The winner: **K = 40, H = 100, the same K for every match**
(0.8905). K by importance was close (0.8925) but not better — a fair result to report in the book, not hide.

## 5. Elo is gradient descent

Lesson 12's log-loss for one match, with E as the predicted probability:

```
loss = −[ S · ln E + (1 − S) · ln(1 − E) ]
```

Its slope with respect to the home team's rating (the chain rule, as in Lesson 12) is:

```
∂loss / ∂R_home = −(S − E) · ln(10) / 400
```

One gradient-descent step `R = R − lr × slope` is therefore `R = R + lr · ln(10)/400 · (S − E)`. With
**lr = 400 · K / ln(10)** that is exactly `R + K · (S − E)`. **The Elo update is one step of gradient descent on the
log-loss, one match at a time** — online learning, decades before the words "machine learning" were popular. Dani's
`test_elo_update_is_a_gradient_step` checks it numerically.

## 6. From one number to three probabilities

![three outcomes](figs/three_outcomes.png)

E is one number: "Israel's expected score is 0.352". But a draw is a real result in football, and the app must show three
probabilities. Dani tried three models on the same gap d:

| model | test log-loss | test accuracy |
|---|---|---|
| frequencies (always the same 3 numbers) | 1.0507 | 47.7 % |
| Elo + a fixed draw share | 0.8939 | 60.4 % |
| **Elo + softmax** (Lesson 20) on d/400 and abs(d)/400 | **0.8726** | 60.4 % |

The softmax gets two inputs: the gap, and its **size** — close games end in a draw more often, whichever side is stronger.
That is why the draw curve peaks at d ≈ 0. For Israel–Norway in Israel the app says **home 0.246, draw 0.274, away 0.480**.

## 🧪 Worked example: two matches, and the same step as gradient descent

```python
import math

def expected(d):
    return 1 / (1 + 10 ** (-d / 400))

ratings = {"Israel": 1699, "Norway": 1905}
K, H = 40, 100

def play(home, away, s, neutral=False):
    d = ratings[home] - ratings[away] + (0 if neutral else H)
    e = expected(d)
    change = K * (s - e)
    ratings[home] += change
    ratings[away] -= change
    print(f"{home} v {away}: d = {d:.0f}, E = {e:.3f}, S = {s} -> change {change:+.1f}")

play("Israel", "Norway", 1)        # a surprise home win
play("Norway", "Israel", 1)        # the return match in Norway
print({t: round(r, 1) for t, r in ratings.items()}, "sum:", round(sum(ratings.values()), 1))

d, s = -106, 1                      # the same first match, as gradient descent
e = expected(d)
grad = -(s - e) * math.log(10) / 400            # d(loss)/d(rating of Israel)
lr = K * 400 / math.log(10)
print(f"gradient step: {-lr * grad:+.1f}")
# Israel v Norway: d = -106, E = 0.352, S = 1 -> change +25.9
# Norway v Israel: d = 254, E = 0.812, S = 1 -> change +7.5
# {'Israel': 1717.4, 'Norway': 1886.6} sum: 3604.0
# gradient step: +25.9
```

## 7. Common mistakes

| student says | the truth |
|---|---|
| "I'll compute the ratings once from all the matches, then split train/test" | The ratings would contain the test results. Run in time order; use the gap from before each match. |
| "E = 0.35 means a 35 % chance that Israel wins" | E is the expected **score**; draws count ½. The chance of a win is lower (0.246). |
| "A bigger K learns faster, so it's better" | Faster and noisier. Choose K on validation. |
| "A new team starts at 1500, so it's average" | It's unknown, not average. Its first matches move it a lot — say so in the book. |
| "K by importance must be better, it's smarter" | Dani measured it: 0.8925 vs 0.8905. Report what was measured. |

## 📝 Summary

> * **E = 1 / (1 + 10^(−d/400))**, d = R_home − R_away + H. 400 points = 10 to 1.
> * **Update**: change = K × (S − E); the home team gets +change, the away team −change (zero-sum).
> * Run the matches **in time order**; the gap used for a prediction comes from before the match.
> * **K** trades speed for noise; Dani's validation chose K = 40, H = 100.
> * Elo's update is **one gradient-descent step on the log-loss** with lr = 400·K / ln 10.
> * A softmax on [d/400, |d|/400] turns the gap into home / draw / away (test log-loss 0.8726).

## 8. Activities

1. **The class league (15 min).** Every student starts at 1500. Play rock-paper-scissors (best of 3) in random pairs; update
   with K = 40 on the board after each game. After 4 rounds, does the board order match who is good at the game?
2. **Predict, then run (10 min).** Before running `python visualize.py --only k_effect`, sketch what Israel's line looks
   like with K = 10 and K = 120. Then try K = 400.
3. **Break it on purpose (10 min, Dani).** In a copy of the notebook, shuffle the matches before `run` and measure the test
   log-loss. Why does it look *better*? (Lesson 05.)

## 9. Do it yourself

<details><summary>1. 🟢 Two teams of 1500 meet on a neutral ground. What is E? What does the winner gain with K = 40?</summary>

d = 0 → E = 0.5. The winner gains 40 × (1 − 0.5) = **20**, the loser loses 20.
</details>

<details><summary>2. 🟡 Spain (2166) plays Israel (1699) in Spain. What is E, and what does Spain gain if it wins?</summary>

d = 2166 − 1699 + 100 = 567 → 10^(−567/400) = 10^(−1.42) = 0.038 → E = 1/1.038 = **0.963**. A win gives 40 × 0.037 =
**+1.5**. An expected win is worth almost nothing.
</details>

<details><summary>3. 🟡 Why does the sum of all the ratings never change?</summary>

Every update adds `change` to one team and subtracts the same `change` from the other. Only a new team joining (at 1500)
changes the total.
</details>

<details><summary>4. 🔴 Dani's validation years are 2016–2019, the test years 2020 on. The Elo ratings are computed over all the matches, including the test years. Is that a leak?</summary>

No, because of the time order: the gap for a 2021 match is computed **before** that match, from earlier matches only. Each
match's result enters the ratings only after its own prediction was recorded. What *would* leak is choosing K or H by the
test log-loss — Dani chose them on validation, and opened the test years once.
</details>

<details><summary>🎓 For the defence: why 10 and 400, and not e and 1?</summary>

Only the unit changes. 1 / (1 + 10^(−d/400)) = 1 / (1 + e^(−d · ln10 / 400)) — the sigmoid of z = d · ln(10)/400 ≈ d / 174.
Arpad Elo chose the scale so that 400 points means 10 to 1, which is easy to say. Any scale works if K is scaled with it.
</details>

## 10. In your project

| Project | Where |
|---|---|
| [MatchPredict](../../09_MatchPredict/START_HERE.md) | `ml/elo.py` → `expected` (you, stage 2), `EloRater.update` (you, stage 2), `logistic_loss` (you, stage 2) · theory [`02_elo`](../../09_MatchPredict/01_theory/02_elo.md) |

**you** = you write it in that stage of `04_build/` · **given** = it comes ready-made in `starter/`, and you
must still be able to explain it. To see it working, follow your project's `07_guide/run_it.md`.

## 🎬 Watch & explore

* *The Elo rating system* (Numberphile / chess channels) — [search on YouTube](https://www.youtube.com/results?search_query=elo+rating+system+explained)
* World Football Elo Ratings — [eloratings.net](https://www.eloratings.net/)
