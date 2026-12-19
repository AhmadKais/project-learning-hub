"""The solutions. Try first - then compare."""
import math


def ex01_outcome(home_goals, away_goals):
    if home_goals > away_goals:
        return 0
    return 1 if home_goals == away_goals else 2


def ex02_unify(names, renames):
    return [renames.get(n, n) for n in names]


def ex03_split_by_year(years, first, train_end, val_end):
    train = [i for i, y in enumerate(years) if first <= y <= train_end]
    val = [i for i, y in enumerate(years) if train_end < y <= val_end]
    test = [i for i, y in enumerate(years) if y > val_end]
    return train, val, test


def ex04_expected(d):
    return round(1 / (1 + 10 ** (-d / 400)), 4)


def ex05_elo_update(r_home, r_away, home_goals, away_goals, k, h, neutral):
    d = r_home - r_away + (0 if neutral else h)
    e = 1 / (1 + 10 ** (-d / 400))
    s = 1.0 if home_goals > away_goals else 0.5 if home_goals == away_goals else 0.0
    change = k * (s - e)
    return round(r_home + change, 3), round(r_away - change, 3)


def ex06_run_elo(matches, k, h, start=1500):
    ratings = {}
    for home, away, hg, ag, neutral in matches:
        rh, ra = ratings.get(home, start), ratings.get(away, start)
        d = rh - ra + (0 if neutral else h)
        e = 1 / (1 + 10 ** (-d / 400))
        s = 1.0 if hg > ag else 0.5 if hg == ag else 0.0
        ratings[home], ratings[away] = rh + k * (s - e), ra - k * (s - e)
    return {t: round(r, 3) for t, r in ratings.items()}


def ex07_softmax(scores):
    top = max(scores)
    exps = [math.exp(s - top) for s in scores]
    return [round(e / sum(exps), 4) for e in exps]


def ex08_cross_entropy(p, y):
    return round(-math.log(p[y]), 4)


def ex09_softmax_grad(p, y):
    return [round(pc - (1 if c == y else 0), 4) for c, pc in enumerate(p)]


def ex10_log_loss(probs, ys):
    return round(sum(-math.log(p[y]) for p, y in zip(probs, ys)) / len(ys), 4)


def ex11_brier(probs, ys):
    total = sum(sum((pc - (1 if c == y else 0)) ** 2 for c, pc in enumerate(p)) for p, y in zip(probs, ys))
    return round(total / len(ys), 4)


def ex12_calibration(p_home, home_won, bins):
    rows = []
    for i in range(bins):
        low, high = i / bins, (i + 1) / bins
        inside = [j for j, p in enumerate(p_home) if low <= p and (p < high or i == bins - 1)]
        if inside:
            rows.append((len(inside), round(sum(p_home[j] for j in inside) / len(inside), 3),
                         round(sum(home_won[j] for j in inside) / len(inside), 3)))
    return rows


def ex13_group_table(results):
    points = {}
    for home, away, hg, ag in results:
        points.setdefault(home, 0)
        points.setdefault(away, 0)
        if hg > ag:
            points[home] += 3
        elif hg < ag:
            points[away] += 3
        else:
            points[home] += 1
            points[away] += 1
    return sorted(points, key=lambda t: (-points[t], t))


def ex14_pick_outcome(p, r):
    total = 0
    for c, pc in enumerate(p):
        total += pc
        if r < total:
            return c
    return len(p) - 1
