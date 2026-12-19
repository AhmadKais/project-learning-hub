"""Lesson 07 - bag of words and TF-IDF (Laith's formula), step by step on three tiny SMS and on the real SMS."""
import csv
import math
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "_viz"))
import numpy as np
from common import *  # noqa: F401,F403

L = Lesson(__file__)

docs = {"SMS 1": "free free prize call", "SMS 2": "call later sorry", "SMS 3": "free lunch call"}
terms = ["free", "prize", "call", "later", "sorry", "lunch"]
names = list(docs)
C = np.array([[d.split().count(t) for t in terms] for d in docs.values()], float)
TF = C / C.sum(1, keepdims=True)               # Laith: count / tokens in the message
N = len(docs)
df = (C > 0).sum(0)
idf = np.log(N / (1 + df)) + 1                 # Laith's IDF
T = TF * idf
U = T / np.linalg.norm(T, axis=1, keepdims=True)

SOLUTION = Path(__file__).resolve().parents[2] / "10_SpamClassifier" / "solution"
sys.path.insert(0, str(SOLUTION))
from model.email_parser import parse  # noqa: E402
from model.tokenizer import Tokenizer, load_stopwords  # noqa: E402

TOK = Tokenizer(load_stopwords(SOLUTION / "data" / "stopwords.txt"))


def sms_tokens():
    """Every SMS as Laith's tokens, and its label."""
    with open(data("sms_spam.csv"), encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    return [TOK.tokens(parse(r["text"]).text) for r in rows], np.array([r["label"] == "spam" for r in rows])


def heat(ax, M, rows, cols, title, fmt="{:.0f}", cmap="Blues", highlight_cols=None, vmax=None):
    ax.clear()
    ax.imshow(M, cmap=cmap, vmin=0, vmax=vmax or max(M.max(), 1e-9), aspect="auto")
    ax.grid(False)
    for i in range(M.shape[0]):
        for j in range(M.shape[1]):
            v = M[i, j]
            ax.text(j, i, fmt.format(v), ha="center", va="center", fontsize=13,
                    color="white" if v > (vmax or M.max()) * 0.6 else INK)
    ax.set_xticks(range(len(cols)), cols)
    ax.set_yticks(range(len(rows)), rows)
    ax.set_title(title)
    if highlight_cols is not None:
        for j in highlight_cols:
            ax.add_patch(plt.Rectangle((j - 0.5, -0.5), 1, M.shape[0], fill=False, ec=ORANGE, lw=3))


# ---------------------------------------------------------------- 1. bag of words
if L.wanted("bag_of_words"):
    fig, (a0, a1) = plt.subplots(1, 2, figsize=(14, 4), gridspec_kw={"width_ratios": [0.8, 1.2]})
    blank(a0)
    for i, (n, d) in enumerate(docs.items()):
        a0.text(0.02, 0.8 - i * 0.3, f"{n}:  “{d}”", fontsize=14, family="monospace")
    a0.set_title("three tiny SMS (already cleaned)")
    heat(a1, C, names, terms, "bag of words: count every term")
    caption(fig, "Each SMS becomes a row of numbers.  The order of the words is forgotten — hence 'bag'.")
    L.save(fig, "bag_of_words")

# ---------------------------------------------------------------- 2. TF-IDF, step by step
if L.wanted("tfidf_build"):
    fig = plt.figure(figsize=(14, 6.2))
    gs = fig.add_gridspec(2, 1, height_ratios=[3, 1.2])
    ax, axi = fig.add_subplot(gs[0]), fig.add_subplot(gs[1])
    steps = [
        ("1. count the tokens in each SMS", C, "{:.0f}", None),
        ("2. tf = count ÷ tokens in the SMS", TF, "{:.2f}", None),
        ("3. df = in how many SMS is each token?", TF, "{:.2f}", "df"),
        ("4. idf = ln(N / (1 + df)) + 1   — rare tokens get MORE weight", TF, "{:.2f}", "idf"),
        ("5. tf × idf   — 'prize' and 'call' are once each in SMS 1, but prize is rare", T, "{:.2f}", "idf"),
        ("6. divide each row by its length (L2) — every SMS now has length 1", U, "{:.2f}", "idf"),
    ]
    frames = [i for i in range(len(steps)) for _ in range(3)]

    def upd(k):
        title, M, fmt, extra = steps[frames[k]]
        heat(ax, M, names, terms, title, fmt=fmt, cmap="Oranges" if M is T or M is U else "Blues")
        axi.clear()
        axi.axis("off")
        if extra:
            row = df if extra == "df" else idf
            label = "df" if extra == "df" else "idf"
            axi.set_xlim(-0.5, len(terms) - 0.5)
            axi.set_ylim(0, 1)
            for j, v in enumerate(row):
                axi.text(j, 0.5, f"{label} = {v:.0f}" if extra == "df" else f"{label} = {v:.3f}",
                         ha="center", va="center", fontsize=13,
                         bbox=dict(boxstyle="round", fc=LIGHT_ORANGE if extra == "idf" else LIGHT_BLUE, ec="none"))
    L.animate(fig, upd, len(frames), "tfidf_build", fps=1)
    fig = plt.figure(figsize=(14, 6.2))
    gs = fig.add_gridspec(2, 1, height_ratios=[3, 1.2])
    ax, axi = fig.add_subplot(gs[0]), fig.add_subplot(gs[1])
    upd(len(frames) - 1)
    L.save(fig, "tfidf_final")

# ---------------------------------------------------------------- 3. the IDF curve, real SMS
if L.wanted("idf_curve") or L.wanted("tf_idf_map"):
    all_docs, labels = sms_tokens()
    Nr = len(all_docs)
    DF = Counter(t for d in all_docs for t in set(d))
if L.wanted("idf_curve"):
    d = np.arange(1, Nr + 1)
    fig, ax = plt.subplots(figsize=(12, 5))
    ax.semilogx(d, np.log(Nr / (1 + d)) + 1, color=ORANGE, lw=3, label="Laith:  ln(N / (1 + df)) + 1")
    ax.semilogx(d, np.log((1 + Nr) / (1 + d)) + 1, color=MUTED, ls="--", label="scikit-learn:  ln((1+N)/(1+df)) + 1")
    for word in ["ringtone", "prize", "free", "call"]:
        v = math.log(Nr / (1 + DF[word])) + 1
        ax.plot(DF[word], v, "o", color=INK, ms=8)
        ax.annotate(f"{word}  (df={DF[word]}, idf={v:.2f})", (DF[word], v), xytext=(10, 8), textcoords="offset points",
                    fontsize=12)
    ax.set_xlabel(f"df = number of SMS containing the token (log scale)   N = {Nr:,} SMS")
    ax.set_ylabel("idf weight")
    ax.set_title("Rare tokens get a big weight; a token in almost every SMS gets about 1")
    ax.legend()
    L.save(fig, "idf_curve")

# ================================================================ expanded lesson: more pictures
# ---------------------------------------------------------------- 5. TF x IDF as a map: one real spam SMS
if L.wanted("tf_idf_map"):
    msg = "Win a £1000 cash prize or a prize worth £5000"
    toks = TOK.words(parse(msg).text)
    fig, ax = plt.subplots(figsize=(11, 6.5))
    tf = np.linspace(0, 0.5, 200)
    idfv = np.linspace(1, 9, 200)
    TT, II = np.meshgrid(tf, idfv)
    cs = ax.contourf(TT, II, TT * II, levels=14, cmap="Oranges")
    fig.colorbar(cs, ax=ax, label="TF × IDF  (the weight)")
    placed = []
    for w, c in Counter(toks).items():
        x, y = c / len(toks), math.log(Nr / (1 + DF[w])) + 1
        ax.plot(x, y, "o", color=INK, ms=9)
        low = any(px == x and abs(py - y) < 0.3 for px, py in placed)
        placed.append((x, y))
        ax.annotate(f"{w}: {c}× here, in {DF[w]} SMS", (x, y), xytext=(10, -16 if low else 4),
                    textcoords="offset points", fontsize=12)
    ax.set_xlabel(f"TF: share of THIS message ({len(toks)} words)")
    ax.set_ylabel("IDF: how rare in the OTHER messages")
    ax.set_title("A real spam SMS: a word weighs a lot only when frequent here AND rare elsewhere")
    caption(fig, msg)
    L.save(fig, "tf_idf_map")

# ---------------------------------------------------------------- 6. L2 normalisation: three SMS, one circle
if L.wanted("l2_arrows"):
    fig, ax = plt.subplots(figsize=(7.5, 7.5))
    i_free, i_prize = idf[terms.index("free")], idf[terms.index("prize")]
    arrows = [(np.array([0.5 * i_free, 0.5 * i_prize]), BLUE, "'free prize'"),
              (np.array([2 / 3 * i_free, 1 / 3 * i_prize]), RED, "'free free prize'"),
              (np.array([0.0, i_prize]), AQUA, "'prize'")]
    steps = np.linspace(0, 1, 12)

    def upd(k):
        t = steps[min(k, len(steps) - 1)]
        ax.clear()
        th = np.linspace(0, np.pi / 2, 100)
        ax.plot(np.cos(th), np.sin(th), color=MUTED, ls="--")
        ax.text(0.05, 1.03, "length 1", color=MUTED, fontsize=11)
        for v, col, name in arrows:
            w = v * ((1 - t) + t / np.linalg.norm(v))
            ax.annotate("", w, (0, 0), arrowprops=dict(arrowstyle="-|>", color=col, lw=3, mutation_scale=20))
            ax.text(w[0] + 0.03, w[1] + 0.02, f"{name}\nlength {np.linalg.norm(w):.2f}", color=col, fontsize=11)
        ax.set_xlim(0, 1.6)
        ax.set_ylim(0, 1.6)
        ax.set_aspect("equal")
        ax.set_xlabel("weight of 'free'")
        ax.set_ylabel("weight of 'prize'")
        ax.set_title("dividing by the length: every arrow ends on the circle" if t > 0 else
                     "before: three rows of different lengths")
    frames = [0] * 4 + list(range(len(steps))) + [len(steps) - 1] * 5
    L.animate(fig, lambda i: upd(frames[i]), len(frames), "l2_arrows", fps=3)

# ---------------------------------------------------------------- 7. the set() bug: DF counts documents, not occurrences
if L.wanted("df_bug"):
    docs_b = [["free"] * 500 + ["win"], ["meeting", "tomorrow"], ["free", "lunch"], ["call", "me"]]
    good = Counter(t for d in docs_b for t in set(d))
    bad = Counter(t for d in docs_b for t in d)
    fig, axes = plt.subplots(1, 2, figsize=(13, 4.2))
    for ax, cnt, title, col in [(axes[0], bad, "WITHOUT set():  df['free'] = 501", RED),
                                (axes[1], good, "WITH set():  df['free'] = 2   (2 of 4 documents)", GREEN)]:
        ws = ["free", "win", "meeting", "lunch"]
        ax.bar(ws, [cnt[w] for w in ws], color=col)
        ax.set_yscale("log")
        ax.set_ylabel("DF (log scale)")
        ax.set_title(title, fontsize=13)
    caption(fig, "4 messages; one spam e-mail shouts 'free' 500 times. DF must count DOCUMENTS - otherwise 'free' "
                 "looks like the commonest word in the world.")
    L.save(fig, "df_bug")

# ---------------------------------------------------------------- 8. real SMS: the words with the highest TF-IDF in spam vs ham
if L.wanted("spam_ham_words"):
    toks, lab = sms_tokens()
    Ns = len(toks)
    dfs = Counter(t for d in toks for t in set(d))
    idfs = {t: math.log(Ns / (1 + c)) + 1 for t, c in dfs.items()}
    score = {0: Counter(), 1: Counter()}
    for d, y in zip(toks, lab):
        words = [t for t in d if "_" not in t]
        if not words:
            continue
        vec = {t: (c / len(d)) * idfs[t] for t, c in Counter(d).items()}
        norm = math.sqrt(sum(v * v for v in vec.values()))
        for t in set(words):
            score[int(y)][t] += vec[t] / norm
    fig, axes = plt.subplots(1, 2, figsize=(14, 5.6))
    for ax, y, col, name in [(axes[0], 0, BLUE, "ham"), (axes[1], 1, ORANGE, "spam")]:
        n = (lab == y).sum()
        top = [(t, sc / n) for t, sc in score[y].most_common(12)]
        ax.barh(range(12)[::-1], [sc for _, sc in top], color=col)
        ax.set_yticks(range(12)[::-1], [t for t, _ in top])
        ax.set_xlabel("average TF-IDF weight per message")
        ax.set_title(f"the 12 heaviest words in {name} ({n:,} SMS)")
    caption(fig, "Laith's real tokens and formula (count ÷ length, ln(N / (1 + df)) + 1, L2); single words shown. "
                 "Each class has its own 'fingerprint'.")
    L.save(fig, "spam_ham_words")
