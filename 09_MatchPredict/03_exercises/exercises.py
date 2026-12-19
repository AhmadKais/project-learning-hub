"""Exercises - write each function, then run: pytest test_exercises.py -k ex01 -v"""
import math


def ex01_outcome(home_goals, away_goals):
    """0 if the home team scored more, 1 for a draw, 2 if the away team scored more."""
    raise NotImplementedError


def ex02_unify(names, renames):
    """Every name through the renames dict (a name not in it stays).  ["Yugoslavia", "Spain"] -> ["Serbia", "Spain"]"""
    raise NotImplementedError


def ex03_split_by_year(years, first, train_end, val_end):
    """Three lists of positions: train = first..train_end, validation = (train_end, val_end], test = after val_end. Years before first are in none."""
    raise NotImplementedError


def ex04_expected(d):
    """1 / (1 + 10 ** (-d / 400)), rounded to 4 digits."""
    raise NotImplementedError


def ex05_elo_update(r_home, r_away, home_goals, away_goals, k, h, neutral):
    """One Elo update. d = r_home - r_away + h (0 if neutral); S = 1 / 0.5 / 0. Return the two new ratings rounded to 3."""
    raise NotImplementedError


def ex06_run_elo(matches, k, h, start=1500):
    """matches = [(home, away, home_goals, away_goals, neutral)] in order; every team starts at start. Return {team: rating rounded to 3}."""
    raise NotImplementedError


def ex07_softmax(scores):
    """e^s / sum of e^s for every score - subtract the biggest score first. Rounded to 4."""
    raise NotImplementedError


def ex08_cross_entropy(p, y):
    """-ln p[y], rounded to 4."""
    raise NotImplementedError


def ex09_softmax_grad(p, y):
    """p - onehot(y), every number rounded to 4.  [0.5, 0.3, 0.2], 0 -> [-0.5, 0.3, 0.2]"""
    raise NotImplementedError


def ex10_log_loss(probs, ys):
    """The mean of -ln p[y] over all the matches, rounded to 4."""
    raise NotImplementedError


def ex11_brier(probs, ys):
    """The mean over matches of sum over classes of (p - onehot) ** 2, rounded to 4."""
    raise NotImplementedError


def ex12_calibration(p_home, home_won, bins):
    """Cut p_home into `bins` equal bins (the last bin includes 1.0). For every bin with matches: (count, mean p rounded to 3, share of home wins rounded to 3)."""
    raise NotImplementedError


def ex13_group_table(results):
    """results = [(home, away, home_goals, away_goals)]. 3 points a win, 1 a draw. Teams by points, the most first; equal points -> by name."""
    raise NotImplementedError


def ex14_pick_outcome(p, r):
    """p = [p_home, p_draw, p_away], r in [0, 1). The first class whose running sum is bigger than r.  [0.45, 0.25, 0.3], 0.62 -> 1"""
    raise NotImplementedError
