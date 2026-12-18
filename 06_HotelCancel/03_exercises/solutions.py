"""Solutions. Look here only after you tried and ran the tests."""
import math

MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August",
          "September", "October", "November", "December"]


def ex01_year_month(year, month_name):
    return year * 100 + MONTHS.index(month_name) + 1


def ex02_cancel_rate(values, answers):
    totals, cancelled = {}, {}
    for v, a in zip(values, answers):
        totals[v] = totals.get(v, 0) + 1
        cancelled[v] = cancelled.get(v, 0) + a
    return {v: cancelled[v] / totals[v] for v in totals}


def ex03_one_column_accuracy(values, answers):
    rate = ex02_cancel_rate(values, answers)
    right = sum((rate[v] >= 0.5) == bool(a) for v, a in zip(values, answers))
    return right / len(values)


def ex04_log1p(numbers):
    return [round(math.log(1 + max(0, x)), 2) for x in numbers]


def ex05_rare_to_other(values, min_count):
    counts = {}
    for v in values:
        counts[v] = counts.get(v, 0) + 1
    return [v if counts[v] >= min_count else "other" for v in values]


def ex06_one_hot(value, categories):
    return [1 if value == c else 0 for c in categories]


def ex07_scale(column, train_mean, train_std):
    std = train_std if train_std != 0 else 1
    return [(x - train_mean) / std for x in column]


def ex08_sigmoid(z):
    z = max(-30, min(30, z))
    return 1 / (1 + math.exp(-z))


def ex09_cross_entropy(y, p):
    p = min(max(p, 1e-12), 1 - 1e-12)
    return -(y * math.log(p) + (1 - y) * math.log(1 - p))


def ex10_logistic_step(w, b, x, y, lr):
    p = ex08_sigmoid(sum(wi * xi for wi, xi in zip(w, x)) + b)
    new_w = [wi - lr * (p - y) * xi for wi, xi in zip(w, x)]
    return new_w, b - lr * (p - y)


def ex11_auc_pairs(answers, risks):
    pos = [r for a, r in zip(answers, risks) if a == 1]
    neg = [r for a, r in zip(answers, risks) if a == 0]
    score = 0
    for p in pos:
        for n in neg:
            score += 1 if p > n else 0.5 if p == n else 0
    return score / (len(pos) * len(neg))


def ex12_threshold_cost(answers, risks, t, room_price, compensation):
    fn = sum(1 for a, r in zip(answers, risks) if a == 1 and r < t)
    fp = sum(1 for a, r in zip(answers, risks) if a == 0 and r >= t)
    return fn * room_price + fp * compensation


def ex13_expected_cancellations(risks):
    return round(sum(risks), 1)


def ex14_relu_backward(error, w2, hidden_before_relu):
    return [error * w * (1 if a > 0 else 0) for w, a in zip(w2, hidden_before_relu)]
