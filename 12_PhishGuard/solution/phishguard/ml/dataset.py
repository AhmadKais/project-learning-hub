"""Load the URLs, clean them, and split them by DOMAIN so no site is in train and test."""
import numpy as np
import pandas as pd

from phishguard.ml.parser import UrlParser, registrable_domain
from phishguard.models import PhishGuardError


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


def domain_split(df, seed=42, parts=(0.70, 0.15)):
    """Shuffle the DOMAINS, not the rows. Every domain goes with all its URLs to one part."""
    domains = np.random.default_rng(seed).permutation(sorted(df["domain"].unique()))
    a, b = int(parts[0] * len(domains)), int((parts[0] + parts[1]) * len(domains))
    where = {d: "train" for d in domains[:a]}
    where.update({d: "val" for d in domains[a:b]})
    where.update({d: "test" for d in domains[b:]})
    split = df["domain"].map(where)
    return [np.where(split == name)[0] for name in ("train", "val", "test")]


def shared_domains(df, a, b):
    """The domains that are in part a AND in part b - must be empty."""
    return set(df["domain"].iloc[a]) & set(df["domain"].iloc[b])
