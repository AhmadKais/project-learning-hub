"""Run all 18 features. The order of FEATURES is the contract with the server."""
import numpy as np

from phishguard.ml import features as s
from phishguard.ml import features_text as t
from phishguard.ml.parser import UrlParser

FEATURES = [s.UrlLength(), s.HostLength(), s.PathDepth(), s.NumSubdomains(), s.HasIpHost(),
            s.HasAtSign(), s.UsesHttps(), s.HasPort(), s.IsPunycode(),
            t.NumDots(), t.NumHyphens(), t.DigitsRatio(), t.HasSuspiciousWord(),
            t.BrandInPathNotHost(), t.TldIsRare(),
            t.CharEntropy(), t.LongestToken(), t.VowelRatio()]
FEATURE_NAMES = [f.name for f in FEATURES]
TEXTS = {f.name: f.text for f in FEATURES}


class FeatureExtractor:
    def __init__(self, parser=None):
        self.parser = parser or UrlParser()

    def extract(self, url):
        parts = self.parser.parse(url)
        return parts, [f.value(parts, url) for f in FEATURES]

    def matrix(self, urls):
        return np.array([self.extract(u)[1] for u in urls])
