# %% [markdown]
# # 01 · The messages and the words
#
# **Read first:** `01_theory/01_data_and_split.md` and `02_text_to_tokens.md`
#
# 1. load the 5,574 SMS and remove the duplicates
# 2. how is spam different from ham? length, capitals, digits
# 3. the words that appear most in spam and in ham

# %%
import re
from collections import Counter
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

FILE = Path("../solution/data/SMSSpamCollection")
texts, labels, seen = [], [], set()
for line in FILE.read_text(encoding="utf-8").splitlines():
    label, _, text = line.partition("\t")
    if text in seen:
        continue
    seen.add(text)
    texts.append(text)
    labels.append(1 if label == "spam" else 0)
y = np.array(labels)
print(f"{len(seen)} unique messages, {y.sum()} spam ({y.mean():.1%})")
print("spam:", texts[np.where(y == 1)[0][0]])
print("ham: ", texts[np.where(y == 0)[0][0]])

# %% [markdown]
# ## 1. "Always ham" is right 87% of the time
#
# So accuracy is a bad measure here. We will use precision and recall.

# %%
print(f"accuracy of 'always ham': {1 - y.mean():.1%}")

# %% [markdown]
# ## 2. Length, capitals and digits

# %%
length = np.array([len(t) for t in texts])
caps = np.array([sum(c.isupper() for c in t) / max(sum(c.isalpha() for c in t), 1) for t in texts])
digits = np.array([sum(c.isdigit() for c in t) / len(t) for t in texts])
fig, axes = plt.subplots(1, 3, figsize=(12, 3))
for ax, values, name in zip(axes, [length, caps, digits], ["characters", "capital ratio", "digit ratio"]):
    ax.hist(values[y == 0], bins=40, alpha=0.6, density=True, label="ham")
    ax.hist(values[y == 1], bins=40, alpha=0.6, density=True, label="spam")
    ax.set_title(name)
axes[0].legend()
plt.show()
for name, v in [("characters", length), ("capital ratio", caps), ("digit ratio", digits)]:
    print(f"{name:14s} spam {v[y == 1].mean():7.2f}   ham {v[y == 0].mean():7.2f}")

# %% [markdown]
# Spam is longer (about 140 characters - the SMS limit is 160: the sender uses all of it) and
# has many more digits (phone numbers, prize codes).
#
# ## 3. The top words
#
# Lowercase, words of 3+ letters, without stopwords.

# %%
STOP = set(Path("../solution/data/stopwords.txt").read_text().split())


def words(text):
    return [w for w in re.findall(r"[a-z0-9']+", text.lower()) if len(w) >= 3 and w not in STOP]


spam_words = Counter(w for t, l in zip(texts, y) if l == 1 for w in set(words(t)))
ham_words = Counter(w for t, l in zip(texts, y) if l == 0 for w in set(words(t)))
print("in the most spam:", [w for w, _ in spam_words.most_common(15)])
print("in the most ham: ", [w for w, _ in ham_words.most_common(15)])

# %% [markdown]
# ## 4. Which words are spam words?
#
# Share of spam among the messages that contain the word (only words in 20+ messages).

# %%
rows = []
for w in set(spam_words) | set(ham_words):
    n = spam_words[w] + ham_words[w]
    if n >= 20:
        rows.append((spam_words[w] / n, n, w))
rows.sort(reverse=True)
for share, n, w in rows[:12]:
    print(f"{w:10s} {share:5.0%} spam  ({n} messages)")
print("...")
for share, n, w in rows[-5:]:
    print(f"{w:10s} {share:5.0%} spam  ({n} messages)")

# %% [markdown]
# **Try:** find "free" in the list. Is it always spam? Print 5 ham messages with "free" in them.
