import time

import numpy as np
import pytest

from ml.simulator import GroupStage, KnockoutStage, TournamentSimulator, check_groups

GROUPS = [["A", "B", "C", "D"], ["E", "F", "G", "H"]]


def even(h, a):
    return [0.4, 0.2, 0.4]


def test_sim_sum():
    chances = TournamentSimulator(even, GROUPS).run(2000, seed=1)
    assert sum(chances.values()) == pytest.approx(1) and len(chances) == 8


def test_equal_teams_have_equal_chances():
    chances = TournamentSimulator(even, GROUPS).run(8000, seed=2)
    assert all(abs(c - 1 / 8) < 0.03 for c in chances.values())


def test_strong_team_wins_most():
    strong = lambda h, a: [0.9, 0.05, 0.05] if h == "A" else [0.05, 0.05, 0.9] if a == "A" else [0.4, 0.2, 0.4]
    chances = TournamentSimulator(strong, GROUPS).run(2000)
    assert next(iter(chances)) == "A" and chances["A"] > 0.6


def test_group_points_and_cross_order():
    stage = GroupStage(GROUPS)
    assert len(stage.fixtures(None)) == 12
    results = [(h, a, 0 if h in ("A", "E") else 2 if a in ("A", "E") else 1) for h, a in stage.fixtures(None)]
    order = stage.advance(None, results, np.random.default_rng(0))
    assert order[0] == "A" and order[2] == "E" and len(order) == 4


def test_knockout_draw_is_half_half():
    sim = TournamentSimulator(lambda h, a: [0, 1, 0], GROUPS)
    rng = np.random.default_rng(0)
    wins = sum(sim.play("A", "B", rng, knockout=True) == 0 for _ in range(4000))
    assert abs(wins / 4000 - 0.5) < 0.03
    assert KnockoutStage().advance(None, [("A", "B", 0), ("C", "D", 2)], rng) == ["A", "D"]


def test_bad_groups():
    for groups in [[["A", "B", "C", "D"]], [["A", "B", "C"], ["D", "E", "F"]],
                   [["A", "B", "C", "D"], ["A", "E", "F", "G"]],
                   "groups", [["A", "B", "C", "D"], ["E", "F", "G", 5]]]:
        with pytest.raises(ValueError):
            check_groups(groups)


def test_ten_thousand_runs_are_fast():
    groups = [[f"T{g}{i}" for i in range(4)] for g in range(8)]
    start = time.time()
    TournamentSimulator(lambda h, a: [0.45, 0.25, 0.3], groups).run(10_000)
    assert time.time() - start < 10
