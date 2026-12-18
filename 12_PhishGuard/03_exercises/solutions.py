"""Solutions. Look here only after you tried and ran the tests."""
import math
from collections import Counter


def ex01_real_host(url):
    rest = url.split("://", 1)[-1]
    authority = rest.split("/", 1)[0]
    return authority.rsplit("@", 1)[-1].split(":", 1)[0].lower()


def ex02_registrable(host):
    labels = host.split(".")
    if ".".join(labels[-2:]) in ("co.uk", "ac.il", "com.au"):
        return ".".join(labels[-3:])
    return ".".join(labels[-2:])


def ex03_is_ip(host):
    parts = host.split(".")
    return len(parts) == 4 and all(p.isdigit() and int(p) <= 255 for p in parts)


def ex04_count_lure_words(url, words):
    low = url.lower()
    return sum(w in low for w in words)


def ex05_entropy(s):
    counts = Counter(s)
    return round(sum(-c / len(s) * math.log2(c / len(s)) for c in counts.values()), 3)


def ex06_split_by_domain(domains, test_share):
    names = sorted(set(domains))
    test_names = set(names[:int(len(names) * test_share)])
    train = [i for i, d in enumerate(domains) if d not in test_names]
    test = [i for i, d in enumerate(domains) if d in test_names]
    return train, test


def ex07_scale(column, mean, std):
    if std == 0:
        std = 1
    return [round((x - mean) / std, 3) for x in column]


def ex08_sigmoid(z):
    return round(1 / (1 + math.exp(-z)), 4)


def ex09_log_loss(y, p):
    return round(-(y * math.log(p) + (1 - y) * math.log(1 - p)), 4)


def ex10_one_step(x, y, w, b, lr):
    p = 1 / (1 + math.exp(-(sum(wi * xi for wi, xi in zip(w, x)) + b)))
    err = p - y
    return [round(wi - lr * err * xi, 4) for wi, xi in zip(w, x)], round(b - lr * err, 4)


def ex11_gini(counts):
    n = sum(counts)
    return round(1 - sum((c / n) ** 2 for c in counts), 3)


def ex12_precision_recall(y, pred):
    tp = sum(a == 1 and b == 1 for a, b in zip(y, pred))
    fp = sum(a == 0 and b == 1 for a, b in zip(y, pred))
    fn = sum(a == 1 and b == 0 for a, b in zip(y, pred))
    return round(tp / (tp + fp) if tp + fp else 1.0, 3), round(tp / (tp + fn) if tp + fn else 0.0, 3)


def ex13_lowest_threshold(y, p, floor):
    for k in range(0, 101):
        t = k / 100
        if ex12_precision_recall(y, [1 if q >= t else 0 for q in p])[0] >= floor:
            return t
    return 1.0


def ex14_top_reasons(names, weights, values, k):
    contrib = [(w * v, n) for n, w, v in zip(names, weights, values)]
    contrib.sort(key=lambda c: -abs(c[0]))
    return [(n, round(c, 2)) for c, n in contrib[:k]]
