"""The solutions. Try first - then compare."""
import math


def ex01_default_rate(ys):
    return round(sum(ys) / len(ys), 3)


def ex02_clean_education(code):
    return code if code in (1, 2, 3) else 0


def ex03_rate_by_group(values, ys):
    groups = {}
    for v, y in zip(values, ys):
        groups.setdefault(v, []).append(y)
    return {v: (len(g), round(sum(g) / len(g), 3)) for v, g in groups.items()}


def ex04_signed_log(x):
    sign = 1 if x > 0 else -1 if x < 0 else 0
    return round(sign * math.log(1 + abs(x)), 3)


def ex05_one_hot(code, codes):
    return [1 if code == c else 0 for c in codes]


def ex06_trend(pays):
    trend = pays[0] - sum(pays[1:]) / len(pays[1:])
    return round(trend, 3), sum(1 for p in pays if p > 0)


def ex07_sigmoid(z):
    z = max(-30, min(30, z))
    return round(1 / (1 + math.exp(-z)), 4)


def ex08_logistic_step(x, w, b, y, lr):
    z = sum(xi * wi for xi, wi in zip(x, w)) + b
    e = 1 / (1 + math.exp(-z)) - y
    return [round(wi - lr * e * xi, 4) for xi, wi in zip(x, w)], round(b - lr * e, 4)


def ex09_auc(ys, ps):
    pos = [p for p, y in zip(ps, ys) if y == 1]
    neg = [p for p, y in zip(ps, ys) if y == 0]
    if not pos or not neg:
        return 0.5
    wins = 0.0
    for a in pos:
        for b in neg:
            wins += 1 if a > b else 0.5 if a == b else 0
    return round(wins / (len(pos) * len(neg)), 4)


def ex10_precision_recall(ys, ps, t):
    tp = sum(1 for y, p in zip(ys, ps) if p >= t and y == 1)
    fp = sum(1 for y, p in zip(ys, ps) if p >= t and y == 0)
    fn = sum(1 for y, p in zip(ys, ps) if p < t and y == 1)
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    return round(precision, 3), round(recall, 3)


def ex11_cost(ys, ps, t, call, miss):
    calls = sum(1 for p in ps if p >= t)
    missed = sum(1 for y, p in zip(ys, ps) if p < t and y == 1)
    return calls * call + missed * miss


def ex12_pick_threshold(ys, ps, grid, call, miss):
    best = None
    for t in grid:
        c = ex11_cost(ys, ps, t, call, miss)
        if best is None or c <= best[1]:
            best = (t, c)
    return best[0]


def ex13_fpr_fnr(ys, ps, t):
    fp = sum(1 for y, p in zip(ys, ps) if p >= t and y == 0)
    tn = sum(1 for y, p in zip(ys, ps) if p < t and y == 0)
    fn = sum(1 for y, p in zip(ys, ps) if p < t and y == 1)
    tp = sum(1 for y, p in zip(ys, ps) if p >= t and y == 1)
    fpr = fp / (fp + tn) if fp + tn else 0.0
    fnr = fn / (fn + tp) if fn + tp else 0.0
    return round(fpr, 3), round(fnr, 3)


def ex14_top_reasons(names, weights, values, k):
    parts = [(w * x, n) for n, w, x in zip(names, weights, values) if w * x > 0]
    parts.sort(key=lambda t: -t[0])
    return [n for _, n in parts[:k]]
