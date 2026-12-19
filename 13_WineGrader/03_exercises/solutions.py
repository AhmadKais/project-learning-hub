"""The solutions. Look only after you tried."""
import heapq
import math


def ex01_grade(quality):
    if quality <= 5:
        return "low"
    return "medium" if quality == 6 else "high"


def ex02_find_copies(rows):
    first, dup_of = {}, []
    for i, row in enumerate(rows):
        key = tuple(row)
        dup_of.append(first.get(key, -1))
        first.setdefault(key, i)
    return dup_of


def ex03_zscore(column):
    mean = sum(column) / len(column)
    std = math.sqrt(sum((x - mean) ** 2 for x in column) / len(column)) or 1
    return [round((x - mean) / std, 3) for x in column]


def ex04_minmax(column):
    low, high = min(column), max(column)
    width = (high - low) or 1
    return [round((x - low) / width, 3) for x in column]


def ex05_minkowski(a, b, w, p):
    return round(sum(wi * abs(x - y) ** p for x, y, wi in zip(a, b, w)) ** (1 / p), 4)


def ex06_k_nearest(wines, v, k):
    d = [(sum(abs(x - y) for x, y in zip(wine, v)), i) for i, wine in enumerate(wines)]
    return [i for _, i in sorted(d)[:k]]


def ex07_vote(neighbours, prior, alpha):
    score = {}
    for dist, grade in neighbours:
        score[grade] = score.get(grade, 0) + 1 / (dist + 1e-9) / prior[grade] ** alpha
    best = max(score.values())
    tied = [g for g, s in score.items() if s == best]
    winner = neighbours[0][1] if neighbours[0][1] in tied else tied[0]
    return winner, round(score[winner] / sum(score.values()), 3)


def ex08_f1_scores(true, pred):
    out = {}
    for g in ["low", "medium", "high"]:
        tp = sum(t == g and p == g for t, p in zip(true, pred))
        called, real = sum(p == g for p in pred), sum(t == g for t in true)
        precision = tp / called if called else 0
        recall = tp / real if real else 0
        out[g] = round(2 * precision * recall / (precision + recall), 3) if precision + recall else 0
    out["macro"] = round(sum(out[g] for g in ["low", "medium", "high"]) / 3, 3)
    return out


def ex09_deal_folds(labels, folds):
    fold_of, seen = [], {}
    for g in labels:
        fold_of.append(seen.get(g, 0) % folds)
        seen[g] = seen.get(g, 0) + 1
    return fold_of


def ex10_kd_gap(v, median, axis, w, p):
    return round(w[axis] * abs(v[axis] - median) ** p, 4)


def ex11_keep_k_best(heap, k, dist, row):
    item = (-dist, -row)
    if len(heap) < k:
        heapq.heappush(heap, item)
    elif item > heap[0]:
        heapq.heapreplace(heap, item)
    return sorted((-d, -r) for d, r in heap)


def ex12_update_distance(D, w_old, w_new, diffs, p):
    return [[round(d + (w_new - w_old) * abs(x) ** p, 4) for d, x in zip(row, drow)] for row, drow in zip(D, diffs)]


def ex13_softmax(scores):
    top = max(scores)
    e = [math.exp(s - top) for s in scores]
    return [round(x / sum(e), 3) for x in e]


def ex14_class_weights(labels):
    counts = {g: labels.count(g) for g in sorted(set(labels))}
    return {g: round(len(labels) / (len(counts) * c), 3) for g, c in counts.items()}
