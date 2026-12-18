# %% [markdown]
# # 02 · TF-IDF by hand, then on the real messages
#
# **Read first:** `01_theory/03_tfidf.md`

# %%
import math
from collections import Counter

import numpy as np

docs = [["win", "free", "prize"], ["free", "lunch", "today"], ["call", "win", "cash"],
        ["lunch", "today", "meet"]]
N = len(docs)
df = Counter(w for d in docs for w in set(d))
idf = {w: math.log(N / (1 + c)) + 1 for w, c in df.items()}
for w in sorted(idf, key=idf.get):
    print(f"{w:6s} df={df[w]}  idf={idf[w]:.3f}")

# %% [markdown]
# ## One new message

# %%
msg = ["free", "prize", "prize", "lunch"]
vec = {w: msg.count(w) / len(msg) * idf[w] for w in set(msg)}
length = math.sqrt(sum(v * v for v in vec.values()))
for w, v in vec.items():
    print(f"{w:6s} tf*idf={v:.3f}   after L2: {v / length:.3f}")
print("length before:", round(length, 3))

# %% [markdown]
# "prize" is twice in the message and rare in the training messages, so it gets the
# biggest number.
#
# ## The same on the real messages - with the project's own code

# %%
import sys

sys.path.insert(0, "../solution")
import config
from model.data import load_messages, stratified_split
from model.email_parser import parse
from model.features import FeatureEngineer
from model.tokenizer import Tokenizer, load_stopwords

texts, y = load_messages(config.CFG["data"]["messages"])
train, val, test = stratified_split(y, 42)
tok = Tokenizer(load_stopwords(config.CFG["data"]["stopwords"]))
fe = FeatureEngineer(tok, vocab_size=2000).fit([parse(texts[i]) for i in train])
X = fe.transform([parse(texts[i]) for i in train])
print("matrix:", X.shape, f"- only {X.nnz / (X.shape[0] * X.shape[1]):.2%} of the numbers are not 0")

# %% [markdown]
# ## The rarest and the most common tokens of the vocabulary

# %%
names = fe.feature_names()
order = np.argsort(fe.idf)
print("most common:", [names[j] for j in order[:10]])
print("rarest:     ", [names[j] for j in order[-10:]])

# %% [markdown]
# ## One message as numbers

# %%
m = parse("WINNER!! Claim your FREE prize now, call 09061701461")
x = fe.transform([m]).toarray()[0]
for j in np.argsort(-x)[:12]:
    if x[j] > 0:
        print(f"{names[j]:22s} {x[j]:.3f}")

# %% [markdown]
# **Try:** change `vocab_size` to 500 and to 10,000. How many columns? How many non-zero?
