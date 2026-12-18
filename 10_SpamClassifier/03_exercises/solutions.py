"""Solutions. Look here only after you tried and ran the tests."""
import math
import random
import re


def ex01_remove_duplicates(lines):
    texts, labels = [], []
    for line in lines:
        label, _, text = line.partition("\t")
        if text and text not in texts:
            texts.append(text)
            labels.append(label)
    return texts, labels


def ex02_stratified_split(labels, share, seed):
    rng = random.Random(seed)
    first, second = [], []
    for c in sorted(set(labels)):
        rows = [i for i, l in enumerate(labels) if l == c]
        rng.shuffle(rows)
        cut = int(share * len(rows))
        first += rows[:cut]
        second += rows[cut:]
    return sorted(first), sorted(second)


def ex03_caps_ratio(text):
    letters = [c for c in text if c.isalpha()]
    if not letters:
        return 0.0
    return round(sum(c.isupper() for c in letters) / len(letters), 2)


def ex04_replace_urls(text):
    return re.sub(r"https?://\S+|www\.\S+", "URLTOKEN", text)


def ex05_tokens(text, stopwords):
    return [w for w in re.findall(r"[a-z0-9']+", text.lower()) if len(w) >= 3 and w not in stopwords]


def ex06_bigrams(words):
    return [a + "_" + b for a, b in zip(words, words[1:])]


def ex07_idf(docs):
    n = len(docs)
    df = {}
    for d in docs:
        for w in set(d):
            df[w] = df.get(w, 0) + 1
    return {w: round(math.log(n / (1 + c)) + 1, 3) for w, c in df.items()}


def ex08_l2_normalise(vector):
    length = math.sqrt(sum(v * v for v in vector))
    if length == 0:
        return list(vector)
    return [round(v / length, 3) for v in vector]


def ex09_laplace(counts, alpha):
    total = sum(counts.values()) + alpha * len(counts)
    return {w: round((c + alpha) / total, 3) for w, c in counts.items()}


def ex10_nb_spam_probability(words, p_spam_words, p_ham_words, prior_spam):
    spam = math.log(prior_spam) + sum(math.log(p_spam_words[w]) for w in words)
    ham = math.log(1 - prior_spam) + sum(math.log(p_ham_words[w]) for w in words)
    return round(1 / (1 + math.exp(-(spam - ham))), 3)


def ex11_logreg_step(x, y, w, b, lr):
    z = sum(wi * xi for wi, xi in zip(w, x)) + b
    p = 1 / (1 + math.exp(-z))
    new_w = [round(wi - lr * (p - y) * xi, 4) for wi, xi in zip(w, x)]
    return new_w, round(b - lr * (p - y), 4)


def ex12_precision_recall(y, pred):
    tp = sum(1 for a, b in zip(y, pred) if a == 1 and b == 1)
    fp = sum(1 for a, b in zip(y, pred) if a == 0 and b == 1)
    fn = sum(1 for a, b in zip(y, pred) if a == 1 and b == 0)
    precision = tp / (tp + fp) if tp + fp else 1.0
    return round(precision, 3), round(tp / (tp + fn) if tp + fn else 0.0, 3)


def ex13_choose_threshold(y, p, floor):
    best = None
    for k in range(50, 100):
        t = k / 100
        precision, recall = ex12_precision_recall(y, [1 if q >= t else 0 for q in p])
        if precision >= floor and (best is None or recall > best[1]):
            best = (t, recall)
    return best[0] if best else None


def ex14_mean_std(scores):
    mean = sum(scores) / len(scores)
    std = math.sqrt(sum((s - mean) ** 2 for s in scores) / len(scores))
    return round(mean, 3), round(std, 3)
