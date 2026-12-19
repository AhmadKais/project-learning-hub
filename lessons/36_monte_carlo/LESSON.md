# Lesson 36 — Monte Carlo: play the tournament 10,000 times and count

> **For:** Dani (MatchPredict stage 5) &nbsp;·&nbsp; **Time:** 1 × 45 min + 1 × 45 min lab
> **Before:** Lesson 35 (Elo and the three probabilities), Lesson 00 (probability, spread) &nbsp;·&nbsp; **After this:** the Monte Carlo chapter of the book

**In one sentence:** when a question has too many possible paths to compute exactly — "who wins the World Cup?" — draw
one random path using the model's probabilities, repeat it thousands of times, and count; the error shrinks like
1 / √(number of runs), so you can say how many runs are enough.

## 🗺️ The map of this lesson

```mermaid
flowchart LR
    A["1 · Darts and π:<br/>the idea"] --> B["2 · Draw one result<br/>from 3 probabilities"]
    B --> C["3 · One whole<br/>tournament"]
    C --> D["4 · Repeat and count"]
    D --> E["5 · How many runs?<br/>√n"]
    E --> F["6 · What the answer<br/>means"]
```

## The story

> The day before the World Cup 2022, a friend asks Dani: "What's Brazil's chance to win it?" The model knows any **one**
> match: Brazil v Serbia → home 0.707, draw 0.193, away 0.100. But the title needs 3 group matches, then 4 knockout
> matches against opponents that depend on **who won the other matches**. Only the 48 group matches already have
> 3⁴⁸ ≈ 8 × 10²² possible combinations of results — more than the grains of sand on Earth. Nobody can add them up. But
> a computer can **play** the whole tournament with dice in a fraction of a millisecond, then play it again, 10,000 times,
> and count how often Brazil lifts the cup.

### 🌍 Real world

* **The name**: Monte Carlo is the casino city of Monaco. Scientists building the first computers in the 1940s used
  random sampling for problems too big to solve exactly, and named the method after the casino.
* **Weather forecasts** run the same model 50 times with slightly different starting data; "70 % chance of rain" means
  35 of the 50 runs had rain.
* **Banks and insurers** simulate thousands of possible years to see how often they would lose money.
* **Sports sites** publish "chance to win the league" tables made exactly like Dani's.

## Words you need

| word | meaning |
|---|---|
| **simulation** | playing out a process with random numbers instead of the real world |
| **run** | one complete simulated tournament |
| **random number generator (RNG)** | a function that gives numbers between 0 and 1 that look random |
| **seed** | the starting point of the RNG: the same seed gives the same "random" numbers, so results can be repeated |
| **cumulative probabilities** | running totals: (0.707, 0.193, 0.100) → (0.707, 0.900, 1.000) |
| **estimate** | the count ÷ the number of runs — close to the true chance, not equal to it |
| **standard error** | how far the estimate typically is from the true chance: √(p(1 − p) / n) |

---

## 1. The idea: darts and π

![darts for pi](figs/pi_darts.gif)

Throw darts at random into a 2 × 2 square with a circle of radius 1 inside. The circle's area is π, the square's 4, so the
share of darts inside is about π / 4. Count, multiply by 4: an estimate of π — from nothing but random numbers. With 10
darts it is poor; with 2,000 it is close. Every Monte Carlo method is this: **a hard number = the share of random tries
that land somewhere**, plus an honest statement of how close it is.

## 2. Drawing one result from three probabilities

![drawing an outcome](figs/draw_outcome.png)

Lay the three probabilities side by side on a line from 0 to 1. Pick a random number u between 0 and 1: where it falls is
the result. Over many draws, Brazil wins 70.7 % of them — exactly what the model said.

```python
edges = np.cumsum(sim.predict(home, away))          # (0.707, 0.900, 1.000)
outcome = int(np.searchsorted(edges, rng.random() * edges[-1]))    # 0 home, 1 draw, 2 away
if knockout and outcome == 1:
    outcome = 0 if rng.random() < 0.5 else 2        # a knockout draw goes to penalties: 50 / 50
```

That is Dani's `TournamentSimulator.play`. Two simplifications, to write in the book: penalties are a coin toss, and a tie
in the group table is decided by a **draw of lots**, because the model predicts results, not goals.

## 3. One whole tournament

```mermaid
flowchart LR
    G["GroupStage<br/>8 groups × 6 matches<br/>3 points a win, 1 a draw"] -->|top 2 of each,<br/>A1 v B2, B1 v A2 …| R16["KnockoutStage<br/>16 → 8"]
    R16 --> QF["KnockoutStage<br/>8 → 4"]
    QF --> SF["KnockoutStage<br/>4 → 2"]
    SF --> F["KnockoutStage<br/>2 → 1: the champion"]
```

Every stage does the same three things: make the fixtures, play them, say who goes on. Only the first and the last differ
between a group stage and a knockout stage. That is the **Template Method** pattern: `Stage.play` is written once, and each
subclass fills in `fixtures` and `advance`.

```python
class Stage(ABC):
    def play(self, teams, sim, rng):
        results = [(h, a, sim.play(h, a, rng, self.knockout)) for h, a in self.fixtures(teams)]
        return self.advance(teams, results, rng)
```

A new kind of stage would be a new `Stage` subclass, not a change to the loop. `check_groups` refuses anything that isn't 2, 4, 8 or 16 groups of 4 different teams.

## 4. Repeat and count

```python
def run(self, runs, seed=0):
    rng = np.random.default_rng(seed)
    wins = {t: 0 for g in self.groups for t in g}
    for _ in range(runs):
        teams = GroupStage(self.groups).play(None, self, rng)
        while len(teams) > 1:
            teams = KnockoutStage().play(teams, self, rng)
        wins[teams[0]] += 1
    return {t: w / runs for t, w in sorted(wins.items(), key=lambda kv: -kv[1])}
```

The model is asked about each pair **once**: the answer is kept in `self.cache`, because the same pair meets in thousands of
runs. 10,000 World Cups take Dani's code about 2.3 seconds.

![chances to win](figs/chances.png)

With the ratings from the day before the World Cup 2022: **Brazil 25.9 %, Argentina 24.0 %**, the Netherlands 9.8 %, Spain
8.4 % … *(The picture uses the report's rounded softmax weights, so its numbers can differ by a few tenths of a percent.)*

## 5. How many runs are enough? The √n rule

![the estimate settling](figs/convergence.png)

Each run is a coin toss with chance p ("Brazil wins it"). After n runs the share has a typical error of:

```
standard error = √( p · (1 − p) / n )
```

For p = 0.259: n = 100 → ±0.044; n = 1,000 → ±0.014; n = 10,000 → **±0.0044**. Measured with Dani's code, ten different
seeds each: the spread of Brazil's estimate was 0.039, 0.014 and 0.0053 — the formula works. "± 2 standard errors" covers
the true value about 95 % of the time, so Brazil's 25.9 % really means **25.0 % to 26.8 %**.

**The price of precision**: 10 times more accurate needs **100 times** more runs (the square root). 10,000 runs (±0.9 points)
is plenty to compare teams; 50,000 (the server's limit, `MAX_SIM_RUNS`) gives ±0.4 points and takes about 11 seconds.

**The seed.** `run(runs, seed)` with the same seed gives exactly the same answer — so the book's numbers can be checked and
the tests don't flicker. Different seeds give different answers within the error above; that is not a bug.

## 6. What the answer means — and doesn't

Argentina won the 2022 World Cup; the model gave it 24.0 %. Was the model wrong? **One event cannot tell.** Something
with a 24 % chance happens about once in four tries. A good model is one whose 24 %s come true about 24 % of the time
over **many** predictions — that is calibration (Lesson 14, Dani's stage 4), measured on thousands of matches, not on one
final. Also be honest about what the simulation inherits: if the match probabilities are wrong, 10,000 runs of a wrong
model give a very precise wrong answer. Monte Carlo removes the counting problem, not the modelling problem.

## 🧪 Worked example: a small knockout you can also solve exactly

```python
import random

rating = {"A": 2100, "B": 1900, "C": 2000, "D": 1800}

def p_win(x, y):                       # neutral ground, no draws (a knockout)
    return 1 / (1 + 10 ** ((rating[y] - rating[x]) / 400))

exact = p_win("A", "B") * (p_win("C", "D") * p_win("A", "C") + p_win("D", "C") * p_win("A", "D"))
print(f"exact: {exact:.4f}")

def play(x, y):
    return x if random.random() < p_win(x, y) else y

random.seed(42)
for runs in (100, 1_000, 10_000, 100_000):
    titles = sum(play(play("A", "B"), play("C", "D")) == "A" for _ in range(runs))
    se = (exact * (1 - exact) / runs) ** 0.5
    print(f"{runs:>7} runs: {titles / runs:.4f}   (expected error about ±{2 * se:.4f})")
# exact: 0.5244
#     100 runs: 0.4400   (expected error about ±0.0999)
#    1000 runs: 0.5200   (expected error about ±0.0316)
#   10000 runs: 0.5156   (expected error about ±0.0100)
#  100000 runs: 0.5242   (expected error about ±0.0032)
```

With 4 teams the exact answer is one line. With 32 it is impossible — but the simulation code would hardly change. That is
also how to **test** a simulator: on a small case with a known answer (Dani's `test_equal_teams_have_equal_chances`: 8
equal teams must each win about 1/8).

## 7. Common mistakes

| student says | the truth |
|---|---|
| "The simulation says 25.9 %, so that's the chance" | It's an estimate: 25.9 % ± 0.9. Give the error bar. |
| "Different seeds gave different numbers, there's a bug" | Expected, within √(p(1−p)/n). Fix the seed to repeat a result. |
| "A million runs makes the prediction accurate" | It makes the **counting** accurate. The model's errors stay. |
| "Argentina won, so the model was wrong" | One event can't judge a probability. Check calibration over many matches. |
| "I'll call the model inside the loop for every match" | Same pair, same answer: cache it. |

## 📝 Summary

> * **Monte Carlo**: play the random process many times; the share of runs where something happens estimates its chance.
> * One match: lay the probabilities on [0, 1], draw u, see where it falls (`cumsum` + `searchsorted`).
> * One tournament: group stage, then knockouts until one team is left (Template Method: `fixtures` + `advance`).
> * **Error = √(p(1 − p) / n)**: 10,000 runs → ±0.4 points (one standard error); 10× more precise costs 100× more runs.
> * A fixed **seed** makes results repeatable. The simulation is only as good as the match model.

## 8. Activities

1. **Dice tournament (15 min).** Four "teams" in the class, each with a card of ratings. Use a phone's random number (or two
   dice) to play semi-finals and a final. Each pair of students plays 10 tournaments; put all the counts on the board. Does
   the class total get close to the exact answer from the worked example?
2. **Darts (5 min).** `python visualize.py --only pi_darts` — then change the number of darts to 100,000. How many correct
   digits of π? (√n says: about 2–3.)
3. **Your own error bars (15 min, Dani).** Add "± 2 standard errors" to the simulation window and to the book's table.

## 9. Do it yourself

<details><summary>1. 🟢 In 1,000 runs Spain won 84 times. What is the estimate, and roughly how precise?</summary>

84 / 1,000 = 8.4 %. Standard error = √(0.084 × 0.916 / 1,000) = 0.0088 → 8.4 % ± 1.8 points (2 standard errors).
</details>

<details><summary>2. 🟡 How many runs to know a 25 % chance to ±0.5 points (2 standard errors)?</summary>

2 × √(0.25 × 0.75 / n) = 0.005 → √(0.1875 / n) = 0.0025 → n = 0.1875 / 0.00000625 = **30,000**.
</details>

<details><summary>3. 🟡 Why is a knockout draw decided by a coin toss instead of by the model's probabilities?</summary>

The model predicts the result after 90 minutes; it knows nothing about penalties. A coin toss is the honest, simple choice
— and the book should say so. (A better model of penalties would be a project of its own.)
</details>

<details><summary>4. 🔴 Dani's test allows each of 8 equal teams to be within 0.03 of 1/8 after 8,000 runs. Is 0.03 too strict, too loose, or right?</summary>

Standard error = √(0.125 × 0.875 / 8,000) = 0.0037. 0.03 is about 8 standard errors, so an honest simulator practically
never fails it (no flickering test), but a simulator that always favours the first team in a group would fail clearly.
Loose enough to be stable, tight enough to catch a real bug.
</details>

## 10. In your project

| Project | Where |
|---|---|
| [MatchPredict](../../09_MatchPredict/START_HERE.md) | `ml/simulator.py` → `GroupStage.advance` (you, stage 5), `KnockoutStage.advance` (you, stage 5), `TournamentSimulator.run` (you, stage 5) · theory [`06_monte_carlo`](../../09_MatchPredict/01_theory/06_monte_carlo.md) |

**you** = you write it in that stage of `04_build/` · **given** = it comes ready-made in `starter/`, and you
must still be able to explain it. To see it working, follow your project's `07_guide/run_it.md`.

## 🎬 Watch & explore

* *Monte Carlo simulation explained* — [search on YouTube](https://www.youtube.com/results?search_query=monte+carlo+simulation+explained+pi)
* *Estimating π with random numbers* — [search on YouTube](https://www.youtube.com/results?search_query=estimate+pi+monte+carlo)
