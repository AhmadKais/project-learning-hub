# Stage 2 - The URLs and a split by domain

Build guide for this stage: [`04_build/stage_2.md`](../04_build/stage_2.md)

Run the tests of this stage from your project folder:

```bash
python -m pytest -v tests/test_dataset.py
```

Try every function yourself first. Open the solution only after you tried and ran the test.

## 2.1 `load_urls` in `phishguard/ml/dataset.py`

Read the CSV with pandas. url = the URL column without spaces at the ends, label = 1 when Label is "bad". Find the registrable domain of every URL (a URL the parser refuses gets None and the row is dropped). Remove duplicate URLs. Return a table with url, label, domain.

<details><summary>Solution</summary>

```python
def load_urls(path):
    """Return a table with url, label (1 = phishing), domain. Duplicates and broken rows removed."""
    df = pd.read_csv(path)
    df["url"] = df["URL"].astype(str).str.strip()
    df["label"] = (df["Label"] == "bad").astype(int)
    parser = UrlParser()
    domains = []
    for url in df["url"]:
        try:
            domains.append(registrable_domain(parser.parse(url).host))
        except PhishGuardError:
            domains.append(None)
    df["domain"] = domains
    df = df.dropna(subset=["domain"])
    df = df.drop_duplicates(subset="url").reset_index(drop=True)
    return df[["url", "label", "domain"]]
```

</details>

## 2.2 `domain_split` in `phishguard/ml/dataset.py`

Shuffle the DOMAINS (sorted first, then np.random.default_rng(seed).permutation), not the rows. The first 70% of the domains go to train, the next 15% to validation, the rest to test - each domain with ALL its URLs. Return three arrays of row numbers.

<details><summary>Solution</summary>

```python
def domain_split(df, seed=42, parts=(0.70, 0.15)):
    """Shuffle the DOMAINS, not the rows. Every domain goes with all its URLs to one part."""
    domains = np.random.default_rng(seed).permutation(sorted(df["domain"].unique()))
    a, b = int(parts[0] * len(domains)), int((parts[0] + parts[1]) * len(domains))
    where = {d: "train" for d in domains[:a]}
    where.update({d: "val" for d in domains[a:b]})
    where.update({d: "test" for d in domains[b:]})
    split = df["domain"].map(where)
    return [np.where(split == name)[0] for name in ("train", "val", "test")]
```

</details>

## 2.3 `shared_domains` in `phishguard/ml/dataset.py`

The set of domains that appear in part a and in part b. Must be empty.

<details><summary>Solution</summary>

```python
def shared_domains(df, a, b):
    """The domains that are in part a AND in part b - must be empty."""
    return set(df["domain"].iloc[a]) & set(df["domain"].iloc[b])
```

</details>

[<- stage 1](stage_1.md) · [all stages](README.md) · [stage 3 ->](stage_3.md)
