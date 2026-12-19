# 06 · Monte Carlo tournaments

## The question

Before the 2022 World Cup: what is the chance that Argentina wins it? There is no formula - 8
groups, then 4 knockout rounds, and every match is random. But we can **play the tournament many
times** with the model's probabilities and count. That is Monte Carlo.

## One run

1. **Group stage.** In every group of 4, every pair plays once (6 matches). Every match: take the
   model's (home, draw, away) for a neutral ground and pick one outcome with a random number.
   3 points a win, 1 a draw. The top 2 go on. (We do not simulate goals, so a tie on points is
   decided by drawing lots.)
2. **Knockout.** Winner of group A against second of group B, winner of B against second of A,
   and so on. Every match: pick the outcome; **a draw goes to penalties = 50/50**.
3. Repeat the knockout until one team is left. That team gets +1.

After 10,000 runs, a team's chance = its wins / 10,000.

## Picking an outcome with one random number

```
p = [0.45, 0.25, 0.30]     cumulative: [0.45, 0.70, 1.00]
r = 0.62  →  0.45 ≤ r < 0.70  →  draw
```

`np.searchsorted` finds the place. The cumulative numbers of each pair are kept in a **cache** - a
World Cup has only a few hundred different pairs, but 10,000 runs play 640,000 matches.

## The Template Method pattern

Both stages do the same three things: make the fixtures, play them, decide who goes on. Only the
first and the last differ:

```python
class Stage(ABC):
    def play(self, teams, sim, rng):              # the template - the same for all stages
        results = [(h, a, sim.play(h, a, rng, self.knockout)) for h, a in self.fixtures(teams)]
        return self.advance(teams, results, rng)

    @abstractmethod
    def fixtures(self, teams): ...                # GroupStage: all pairs; KnockoutStage: 1-2, 3-4...

    @abstractmethod
    def advance(self, teams, results, rng): ...   # GroupStage: points; KnockoutStage: winners
```

A new format (a league, a round of 32) is a new subclass; `play` stays the same.

## How sure is 24%?

Every run is a coin with probability p. After n runs the standard error is

```
√(p (1 − p) / n) = √(0.24 × 0.76 / 10,000) ≈ 0.0043
```

So "24.0%" means about 23.1%-24.9% (two standard errors). 10,000 runs are enough for one decimal
place; 1,000 runs would give ±2.7 points.

## World Cup 2022, with the ratings from the day before it

`evaluate.py` cuts the data at 20 November 2022, trains, and plays the real groups 10,000 times:

| Team | Chance |
|---|---|
| Brazil | 25.9% |
| **Argentina** | **24.0%** |
| Netherlands | 9.8% |
| Spain | 8.4% |
| France | 5.1% |

Argentina won the real tournament. Was the model "right"? One tournament cannot tell - a team with
24% wins about one World Cup in four. A probability is checked over **many** events
([chapter 04](04_scoring_probabilities.md)), not one.

The run takes **2.3 seconds** (the target was under 10). The server allows up to 50,000 runs - more
would let one user keep the server busy.

## What the simulation leaves out

- Our knockout pairs follow a simple pattern, not FIFA's real bracket.
- Ratings do not change during the simulated tournament (a team on a winning streak is not
  "hot").
- Goals are not simulated, so goal difference never breaks a tie.
- Every match is treated as neutral - even for the host. Qatar played at home in 2022.

Each of these is a good idea for future work.

## Check yourself

1. p = [0.5, 0.2, 0.3] and r = 0.69. Which outcome?
2. Why must the result of a knockout draw be 50/50 and not "the stronger team"?
3. How many runs do you need for ±0.5 points (two standard errors) on a 24% chance?
