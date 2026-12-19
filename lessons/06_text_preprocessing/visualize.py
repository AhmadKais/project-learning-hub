"""Lesson 06 - text preprocessing: Laith's SMS pipeline and Liraz's URL, shown step by step."""
import csv
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "_viz"))
import numpy as np
from common import *  # noqa: F401,F403

L = Lesson(__file__)

try:
    from nltk.corpus import stopwords
    STOP = set(stopwords.words("english"))
except LookupError:                       # first run: python -c "import nltk; nltk.download('stopwords')"
    import nltk
    nltk.download("stopwords", quiet=True)
    from nltk.corpus import stopwords
    STOP = set(stopwords.words("english"))
from nltk.stem.snowball import SnowballStemmer

STEM = SnowballStemmer("english").stem
SOLUTION = Path(__file__).resolve().parents[2] / "10_SpamClassifier" / "solution"
sys.path.insert(0, str(SOLUTION))
from model.email_parser import parse  # noqa: E402
from model.tokenizer import REPEAT, WORD, Tokenizer, load_stopwords  # noqa: E402

TOK = Tokenizer(load_stopwords(SOLUTION / "data" / "stopwords.txt"))


def laith(text):
    """What Laith's parse + Tokenizer.words make of a text."""
    return TOK.words(parse(text).text)
WORD_RE = re.compile(r"[a-z']+")


def chips(ax, tokens, y0=0.78, x0=0.02, width=0.96, status=None, fontsize=13):
    """Draw tokens as coloured chips, wrapping lines. status[i] in {keep, new, drop, changed}."""
    colors = {"keep": (BLUE, LIGHT_BLUE), "new": (GREEN, "#d5ecd5"), "drop": (RED, "#f8d6d6"),
              "changed": (YELLOW, "#fbecc4")}
    x, y = x0, y0
    for i, t in enumerate(tokens):
        st = status[i] if status else "keep"
        w = 0.014 * len(t) + 0.03
        if x + w > x0 + width:
            x, y = x0, y - 0.13
        ec, fc = colors[st]
        box(ax, x, y, w, 0.09, t, color=ec, fill=fc, fontsize=fontsize, radius=0.015, lw=1.5)
        if st == "drop":
            ax.plot([x + 0.005, x + w - 0.005], [y + 0.045, y + 0.045], color=RED, lw=2)
        x += w + 0.012


# ---------------------------------------------------------------- 2. Spam pipeline animation
sms = "WINNER!! You have won a FREE prize. Click http://win-now.com to claim it now"


def spam_steps():
    """The steps of Laith's real code (10_SpamClassifier/solution): parse() and Tokenizer."""
    tok = TOK
    m = parse(sms)
    steps = [("0. the raw message", [sms], ["keep"])]
    steps.append((f"1. MEASURE first: caps_ratio = {m.caps_ratio:.2f}, links = {m.urls}", [sms], ["keep"]))
    steps.append(("2. links -> URLTOKEN, money -> MONEYTOKEN, long numbers -> PHONETOKEN", [" ".join(m.text.split())],
                  ["changed"]))
    low = REPEAT.sub(r"\1\1", m.text.lower())
    steps.append(("3. lower-case (and 'freeeee' -> 'free')", [" ".join(low.split())], ["changed"]))
    words = [w.strip("'") for w in WORD.findall(low)]
    steps.append(("4. words = runs of  [a-z0-9']+", words, ["keep"] * len(words)))
    kept = tok.words(m.text)
    st = ["keep" if w in kept else "drop" for w in words]
    steps.append(("5. drop stop-words and words shorter than 3 letters", words, st))
    pairs = tok.tokens(m.text)[len(kept):]
    steps.append(("6. add the pairs of neighbours (joined with _)", kept + pairs,
                  ["keep"] * len(kept) + ["new"] * len(pairs)))
    return steps


def play(steps, name, title):
    fig, ax = plt.subplots(figsize=(14, 5.6))
    frames = [i for i in range(len(steps)) for _ in range(3)]

    def upd(k):
        blank(ax)
        cap, toks, status = steps[frames[k]]
        ax.text(0.02, 0.95, title, fontsize=15, weight="bold")
        ax.text(0.02, 0.88, cap, fontsize=13, color=INK2)
        if len(toks) == 1 and len(toks[0]) > 30:           # still a sentence: show as one block
            ec = {"keep": BLUE, "changed": YELLOW}[status[0]]
            ax.text(0.02, 0.7, toks[0], fontsize=14, family="monospace", va="top", wrap=True,
                    bbox=dict(boxstyle="round", fc=PAPER, ec=ec, lw=2))
        else:
            chips(ax, toks, y0=0.7, status=status)
        for j, (word, col) in enumerate([("kept", BLUE), ("changed", YELLOW), ("removed", RED), ("added", GREEN)]):
            ax.text(0.62 + j * 0.095, 0.03, "■ " + word, fontsize=12, color=col, weight="bold")
    L.animate(fig, upd, len(frames), name, fps=2)


if L.wanted("spam_pipeline"):
    play(spam_steps(), "spam_pipeline", "SpamClassifier: an SMS becomes a list of tokens")

# ---------------------------------------------------------------- 3. three ways to cut SMS words
if L.wanted("tokenizers"):
    words = ["FREE!!", "don't", "£500", "Txt:", "freeeee", "www.win.com", "08712300220", "U.K."]
    fig, ax = plt.subplots(figsize=(14, 5.4))
    blank(ax)
    cols = [(0.02, "input", INK), (0.2, "text.split()", RED), (0.43, r"re.findall(r'\w+')", RED),
            (0.72, "Laith: parse + Tokenizer.words", GREEN)]
    for x, name, col in cols:
        ax.text(x, 0.94, name, weight="bold", fontsize=13, color=col, family="monospace")
    for i, w in enumerate(words):
        y = 0.83 - i * 0.105
        ax.text(0.02, y, w, fontsize=14, family="monospace")
        ax.text(0.2, y, str(w.split()), fontsize=13, family="monospace", color=RED)
        ax.text(0.43, y, str(re.findall(r"\w+", w)), fontsize=13, family="monospace", color=RED)
        ax.text(0.72, y, str(laith(w)), fontsize=13, family="monospace", color=GREEN)
    caption(fig, "[] = nothing kept: a stop-word (don't) or too short (u, k).  Prices, links and long numbers become "
                 "one shared token.")
    L.save(fig, "tokenizers")

# ---------------------------------------------------------------- 4. Zipf: a few words are everywhere
if L.wanted("zipf"):
    with open(data("sms_spam.csv"), encoding="utf-8") as f:
        texts = [r["text"].lower() for r in csv.DictReader(f)]
    cnt = Counter(w for t in texts for w in WORD_RE.findall(t))
    ranked = cnt.most_common()
    freq = np.array([c for _, c in ranked])
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(14, 5), gridspec_kw={"width_ratios": [1.2, 1]})
    r = np.arange(1, len(freq) + 1)
    is_stop = np.array([w in STOP for w, _ in ranked])
    a1.loglog(r, freq, "-", color=BLUE, lw=3, label="all words")
    a1.loglog(r[is_stop], freq[is_stop], "o", color=ORANGE, ms=5, label=f"the {is_stop.sum()} stop-words")
    a1.set_xlabel("rank of the word (1 = most common)")
    a1.set_ylabel("how many times it appears")
    a1.set_title(f"Zipf's law: {len(freq):,} different words in 5,574 SMS")
    a1.legend()
    top = ranked[:15]
    a2.barh(range(15)[::-1], [c for _, c in top], color=[ORANGE if w in STOP else BLUE for w, _ in top])
    a2.set_yticks(range(15)[::-1], [w for w, _ in top])
    a2.set_title("the 15 most common words")
    a2.set_xlabel("count")
    once = (freq == 1).sum()
    caption(fig, f"A handful of stop-words are everywhere and say nothing about spam;  "
                 f"{once:,} words ({once / len(freq):.0%}) appear only once.")
    L.save(fig, "zipf")

# ================================================================ expanded lesson: more pictures
# ---------------------------------------------------------------- 5. the regex scanning a sentence, token by token
if L.wanted("regex_scan"):
    sentence = "don't miss it: free entry at www.win.com"
    rows = [(r"\w+", RED, "re.findall(r'\\w+')"), (r"[a-z0-9']+", GREEN, "Laith's [a-z0-9']+")]
    found = [[(m.start(), m.end()) for m in re.finditer(p, sentence)] for p, _, _ in rows]
    n_steps = max(len(f) for f in found)
    fig, ax = plt.subplots(figsize=(14, 5))
    cw = 0.95 / len(sentence)

    def upd(k):
        blank(ax)
        for r_i, ((pat, col, name), spans) in enumerate(zip(rows, found)):
            y = 0.62 - r_i * 0.45
            ax.text(0.02, y + 0.2, name, fontsize=13, weight="bold", color=col, family="monospace")
            for i, ch in enumerate(sentence):
                ax.text(0.025 + i * cw, y, ch, fontsize=17, family="monospace", ha="center", va="center")
            shown = spans[: k + 1]
            for s, e in shown:
                ax.add_patch(plt.Rectangle((0.025 + (s - 0.5) * cw, y - 0.07), (e - s) * cw, 0.14, color=col,
                                           alpha=0.25))
            toks = [sentence[s:e] for s, e in shown]
            ax.text(0.02, y - 0.16, "tokens: " + ", ".join(toks), fontsize=12, color=col, family="monospace")
        ax.set_title("The pattern slides along the text and cuts out every piece that matches", fontsize=14)
    frames = [k for k in range(n_steps) for _ in range(2)] + [n_steps - 1] * 4
    L.animate(fig, lambda i: upd(frames[i]), len(frames), "regex_scan", fps=2)

# ---------------------------------------------------------------- 6. stemming: word families collapse to one key
if L.wanted("stem_families"):
    families = [["win", "wins", "winning", "winner", "won"],
                ["claim", "claims", "claimed", "claiming", "claimant"],
                ["call", "calls", "called", "calling", "caller"],
                ["text", "texts", "texting", "texted", "txt"]]
    fig, ax = plt.subplots(figsize=(14, 5.6))
    blank(ax)
    for f_i, fam in enumerate(families):
        x0 = 0.01 + f_i * 0.25
        stems = [STEM(w) for w in fam]
        main = Counter(stems).most_common(1)[0][0]
        ax.text(x0 + 0.115, 0.95, f"family {f_i + 1}", ha="center", fontsize=12, color=INK2)
        for j, (w, st) in enumerate(zip(fam, stems)):
            y = 0.8 - j * 0.16
            box(ax, x0, y, 0.12, 0.1, w, color=INK2, fontsize=11.5, radius=0.01, lw=1.2)
            ax.text(x0 + 0.128, y + 0.05, "→", fontsize=14, va="center")
            same = st == main
            box(ax, x0 + 0.15, y, 0.08, 0.1, st, color=SERIES[f_i] if same else MUTED,
                fill=LIGHT_BLUE if same else PAPER, fontsize=12, weight="bold", radius=0.01)
    caption(fig, "Real Snowball stems of SMS words. Most forms collapse; won, winner and the slang txt stay apart - "
                 "one reason Laith does not stem.")
    L.save(fig, "stem_families")

# ---------------------------------------------------------------- 7. top words before and after removing stop-words (real SMS)
if L.wanted("stopwords_before_after"):
    with open(data("sms_spam.csv"), encoding="utf-8") as f:
        sms = list(csv.DictReader(f))
    fig, axes = plt.subplots(1, 2, figsize=(14, 6))
    for ax, drop in [(axes[0], False), (axes[1], True)]:
        cs = Counter(w for r in sms if r["label"] == "spam" for w in WORD_RE.findall(r["text"].lower())
                     if not drop or (w not in STOP and len(w) >= 3))
        top = cs.most_common(15)
        ax.barh(range(15)[::-1], [c for _, c in top], color=ORANGE)
        ax.set_yticks(range(15)[::-1], [w for w, _ in top])
        ax.set_xlabel("count in the 747 spam SMS")
        ax.set_title("the 15 commonest words in SPAM" + (" - after dropping\nstop-words and words < 3 letters"
                                                          if drop else "\n(raw)"), fontsize=13)
    caption(fig, "Left: 'to, you, a, the' say nothing. Right: 'call, free, txt, claim, prize' - now the spam signal is loud.")
    L.save(fig, "stopwords_before_after")

# ---------------------------------------------------------------- 8. why bigrams: a pair says more than its words
def in_messages(tokens):
    """How many spam and ham SMS contain each token (Laith's real tokens)."""
    with open(data("sms_spam.csv"), encoding="utf-8") as f:
        rows = [(r["label"], set(TOK.tokens(parse(r["text"]).text))) for r in csv.DictReader(f)]
    return [(sum(t in s for lab, s in rows if lab == "spam"), sum(t in s for lab, s in rows if lab == "ham"))
            for t in tokens]


if L.wanted("bigrams"):
    tokens = ["call", "call_later", "please_call", "free", "free_entry"]
    counts = in_messages(tokens)
    fig, ax = plt.subplots(figsize=(13, 5))
    y = np.arange(len(tokens))[::-1]
    ax.barh(y + 0.2, [c[0] for c in counts], 0.4, color=ORANGE, label="spam SMS (747)")
    ax.barh(y - 0.2, [c[1] for c in counts], 0.4, color=BLUE, label="ham SMS (4,827)")
    for yy, (sp, hm) in zip(y, counts):
        ax.text(sp + 4, yy + 0.2, str(sp), va="center", fontsize=12)
        ax.text(hm + 4, yy - 0.2, str(hm), va="center", fontsize=12)
    ax.set_yticks(y, tokens, family="monospace", fontsize=13)
    ax.set_xlabel("number of messages that contain the token")
    ax.set_title("One word is a weak hint; the pair next to it often decides", fontsize=14)
    ax.legend(loc="lower right")
    caption(fig, "Counted on all 5,574 SMS with Laith's parse + Tokenizer.tokens (pairs joined with _).")
    L.save(fig, "bigrams")

# ---------------------------------------------------------------- 9. Liraz: a URL becomes parts, then words
if L.wanted("url_pipeline"):
    sys.path.insert(0, str(SOLUTION.parents[1] / "12_PhishGuard" / "solution"))
    from phishguard.ml.features import LURE_WORDS
    from phishguard.ml.parser import UrlParser, registrable_domain
    url = "http://paypal.com.secure-login.xyz/verify?id=88213"
    p = UrlParser().parse(url)
    fig, ax = plt.subplots(figsize=(14, 5.6))
    blank(ax)
    ax.text(0.02, 0.93, url, fontsize=16, family="monospace", weight="bold")
    parts = [("scheme", p.scheme), ("host", p.host), ("path", p.path), ("query", p.query)]
    for i, (name, val) in enumerate(parts):
        x = 0.02 + i * 0.245
        ax.text(x, 0.78, name, fontsize=12, color=INK2)
        box(ax, x, 0.62, 0.23, 0.12, val, color=BLUE, fill=LIGHT_BLUE, fontsize=12, radius=0.01)
    site = registrable_domain(p.host)
    ax.text(0.02, 0.5, f"1. UrlParser.parse (plain split):  the site is  {site}  - not paypal.com", fontsize=13,
            color=RED, weight="bold")
    words = re.findall(r"[a-z0-9]+", url.lower())
    ax.text(0.02, 0.36, "2. words  [a-z0-9]+  of the lower-cased address:", fontsize=13)
    chips(ax, words, y0=0.2, status=["new" if w in LURE_WORDS else "keep" for w in words])
    ax.text(0.02, 0.06, f"green = lure words (has_suspicious_word = {sum(w in url.lower() for w in LURE_WORDS)});  "
                        f"longest word = {max(len(w) for w in words)} letters (longest_token_length)",
            fontsize=12, color=INK2)
    L.save(fig, "url_pipeline")
