# %% [markdown]
# # 01 · Reading URLs and computing features
#
# **Read first:** `01_theory/01_url_parsing.md` and `03_features.md`

# %%
import sys

sys.path.insert(0, "../solution")
from urllib.parse import urlsplit

from phishguard.ml.extractor import FEATURE_NAMES, FeatureExtractor
from phishguard.ml.parser import UrlParser, registrable_domain

parser = UrlParser()
for url in ["http://www.paypal.com@evil.ru/login", "http://paypal.com%40evil.ru/",
            "http://paypal.com.evil.ru/signin", "https://www.bbc.co.uk/news",
            "http://192.168.0.5:8080/bank/verify.php?id=7"]:
    parts = parser.parse(url)
    print(f"{url:48s} host={parts.host:22s} domain={registrable_domain(parts.host)}")

# %% [markdown]
# ## Our parser against Python's own urllib
#
# The first two lines are the trick: a human reads "paypal", the browser goes to evil.ru.

# %%
for url in ["http://www.paypal.com@evil.ru/login", "https://www.bbc.co.uk/news"]:
    print(url, "->", parser.parse(url).host, "| urllib:", urlsplit(url).hostname)

# %% [markdown]
# ## The 18 features of one phishing and one real URL

# %%
ex = FeatureExtractor()
bad = "http://www.paypal.com@192.168.4.7/verify-account/login.php"
good = "https://en.wikipedia.org/wiki/Phishing"
vb, vg = ex.extract(bad)[1], ex.extract(good)[1]
for name, a, b in zip(FEATURE_NAMES, vb, vg):
    print(f"{name:24s} {a:8.2f} {b:8.2f}")

# %% [markdown]
# ## Entropy: how random does a host look?

# %%
from phishguard.ml.features import entropy

for host in ["aaaa", "abab", "google.com", "paypal.com", "x7k2q9vz.biz", "a1b2c3d4e5.tk"]:
    print(f"{host:14s} {entropy(host):.3f}")

# %% [markdown]
# **Try:** write 5 URLs of your own (real sites you use, and a made-up phishing one) and
# compare their features.
