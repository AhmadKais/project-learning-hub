# Stage 3 - The 18 features and the scaler

Build guide for this stage: [`04_build/stage_3.md`](../04_build/stage_3.md)

Run the tests of this stage from your project folder:

```bash
python -m pytest -v tests/test_features.py
```

Try every function yourself first. Open the solution only after you tried and ran the test.

## 3.1 `entropy` in `phishguard/ml/features.py`

-sum of p * log2(p) over the different characters, p = count / length. Empty text -> 0.

<details><summary>Solution</summary>

```python
def entropy(s):
    if not s:
        return 0.0
    counts = Counter(s)
    return sum(-c / len(s) * math.log2(c / len(s)) for c in counts.values())
```

</details>

## 3.2 `NumSubdomains.compute` in `phishguard/ml/features.py`

How many labels the host has BEFORE the registrable domain (0 for an IP).

<details><summary>Solution</summary>

```python
def compute(self, parts, url):
    if is_ip(parts.host):
        return 0
    return len(parts.subdomains) - len(registrable_domain(parts.host).split("."))
```

</details>

## 3.3 `HasAtSign.compute` in `phishguard/ml/features.py`

True when there is a userinfo part or an "@" anywhere in the URL.

<details><summary>Solution</summary>

```python
def compute(self, parts, url):
    return parts.userinfo != "" or "@" in url
```

</details>

## 3.4 `HasSuspiciousWord.compute` in `phishguard/ml/features_text.py`

How many of the LURE_WORDS appear in the lowercase URL.

<details><summary>Solution</summary>

```python
def compute(self, parts, url):
    low = url.lower()
    return sum(w in low for w in LURE_WORDS)
```

</details>

## 3.5 `BrandInPathNotHost.compute` in `phishguard/ml/features_text.py`

True when a BRANDS name appears in the subdomains, path or query, but not in the registrable domain itself (paypal in evil.ru/paypal/).

<details><summary>Solution</summary>

```python
def compute(self, parts, url):
    site = registrable_domain(parts.host)
    rest = (parts.host[:-len(site)] + parts.path + parts.query).lower()
    return any(b in rest and b not in site for b in BRANDS)
```

</details>

## 3.6 `TldIsRare.compute` in `phishguard/ml/features_text.py`

True when the last label of the host is not in COMMON_TLDS (and is not a number of an IP).

<details><summary>Solution</summary>

```python
def compute(self, parts, url):
    return parts.subdomains[-1] not in COMMON_TLDS and not parts.subdomains[-1].isdigit()
```

</details>

## 3.7 `CharEntropy.compute` in `phishguard/ml/features_text.py`

The entropy of the host.

<details><summary>Solution</summary>

```python
def compute(self, parts, url):
    return entropy(parts.host)
```

</details>

## 3.8 `LongestToken.compute` in `phishguard/ml/features_text.py`

The length of the longest run of letters and digits (use the TOKEN regex) in the lowercase URL.

<details><summary>Solution</summary>

```python
def compute(self, parts, url):
    return max((len(t) for t in TOKEN.findall(url.lower())), default=0)
```

</details>

## 3.9 `FeatureExtractor.extract` in `phishguard/ml/extractor.py`

Parse the URL and run the 18 features in the FEATURES order. Return (parts, list of 18 floats).

<details><summary>Solution</summary>

```python
def extract(self, url):
    parts = self.parser.parse(url)
    return parts, [f.value(parts, url) for f in FEATURES]
```

</details>

## 3.10 `Scaler.fit` in `phishguard/ml/scaler.py`

The mean and the std of every column of the TRAIN matrix. A std of 0 becomes 1.

<details><summary>Solution</summary>

```python
def fit(self, X):
    self.mean = X.mean(axis=0)
    self.std = X.std(axis=0)
    self.std[self.std == 0] = 1.0  # a feature that never changes: do not divide by 0
    return self
```

</details>

## 3.11 `Scaler.transform` in `phishguard/ml/scaler.py`

(X - mean) / std.

<details><summary>Solution</summary>

```python
def transform(self, X):
    return (np.asarray(X, dtype=float) - self.mean) / self.std
```

</details>

[<- stage 2](stage_2.md) · [all stages](README.md) · [stage 4 ->](stage_4.md)
