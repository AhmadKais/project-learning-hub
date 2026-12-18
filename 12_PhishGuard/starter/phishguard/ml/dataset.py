"""Load the URLs, clean them, and split them by DOMAIN so no site is in train and test."""
import numpy as np
import pandas as pd

from phishguard.ml.parser import UrlParser, registrable_domain
from phishguard.models import PhishGuardError


def load_urls(path):
    """Return a table with url, label (1 = phishing), domain. Duplicates and broken rows removed."""
    raise NotImplementedError("stage 2")


def domain_split(df, seed=42, parts=(0.70, 0.15)):
    """Shuffle the DOMAINS, not the rows. Every domain goes with all its URLs to one part."""
    raise NotImplementedError("stage 2")


def shared_domains(df, a, b):
    """The domains that are in part a AND in part b - must be empty."""
    raise NotImplementedError("stage 2")
