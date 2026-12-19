# Stage 5 - The tournament simulation (2 weeks)

## Before you start

- Read [`06_monte_carlo.md`](../01_theory/06_monte_carlo.md)
- Run the second part of [`04_tuning_and_tournament.ipynb`](../02_examples/04_tuning_and_tournament.ipynb)
- Exercises `ex13`, `ex14`

## What you write

| File | Functions |
|---|---|
| `ml/simulator.py` | `GroupStage.fixtures`, `GroupStage.advance`, `KnockoutStage.advance`, `check_groups`, `TournamentSimulator.play`, `run` |

Step by step: [`06_solve/stage_5.md`](../06_solve/stage_5.md)

## Check

```bash
python -m pytest -v tests/test_simulator.py
python evaluate.py        # the World Cup 2022 part at the end
```

`test_sim_sum` checks that the chances add up to 1, and `test_ten_thousand_runs_are_fast` that
10,000 runs take under 10 seconds (the solution: 2.3 s). The secret is the cache in `play`.

## For your book

- One run, step by step, and the Template Method pattern (`Stage.play`).
- Picking an outcome with one random number; penalties as 50/50.
- The standard error, and why 10,000 runs.
- World Cup 2022: the table, and why one tournament cannot prove a model right or wrong.
- What the simulation leaves out.

## Done when

- [ ] 33 tests green
- [ ] the World Cup 2022 table in `reports/results.md`
