"""Solutions. Look here only after you tried and ran the tests."""
import math


def ex01_flatten(image):
    return [p for row in image for p in row]


def ex02_split_counts(photos_per_person, sizes):
    return {"train": sizes[0], "val": sizes[1], "test": photos_per_person - sizes[0] - sizes[1]}


def ex03_mean_face(photos):
    return [round(sum(col) / len(photos), 3) for col in zip(*photos)]


def ex04_dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def ex05_power_step(G, v):
    w = [ex04_dot(row, v) for row in G]
    size = math.sqrt(ex04_dot(w, w))
    return [round(x / size, 4) for x in w]


def ex06_rayleigh(G, v):
    return round(ex04_dot(v, [ex04_dot(row, v) for row in G]), 4)


def ex07_deflate(G, lam, v):
    return [[round(G[i][j] - lam * v[i] * v[j], 4) for j in range(len(v))] for i in range(len(v))]


def ex08_project(x, mean, face):
    return round(ex04_dot([a - m for a, m in zip(x, mean)], face), 4)


def ex09_recon_error(x, rebuilt):
    return round(sum((a - b) ** 2 for a, b in zip(x, rebuilt)) / len(x), 4)


def ex10_softmax(scores):
    top = max(scores)
    e = [math.exp(s - top) for s in scores]
    return [round(x / sum(e), 4) for x in e]


def ex11_cross_entropy(probs, right):
    return round(-math.log(probs[right]), 4)


def ex12_score_gradient(probs, right):
    return [round(p - (1 if i == right else 0), 4) for i, p in enumerate(probs)]


def ex13_decide(error, probs, names, t_face, t_prob):
    if error > t_face:
        return "not_a_face"
    best = max(range(len(probs)), key=lambda i: probs[i])
    return names[best] if probs[best] >= t_prob else "unknown"


def ex14_rates(p_known, p_strangers, t):
    accepted = sum(p >= t for p in p_known) / len(p_known)
    rejected = sum(p < t for p in p_strangers) / len(p_strangers)
    return round(accepted, 3), round(rejected, 3)
