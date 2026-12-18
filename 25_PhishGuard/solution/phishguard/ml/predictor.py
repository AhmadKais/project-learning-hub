"""One call for the whole pipeline (Facade): a URL in, a ScanResult out."""
import time

from phishguard.ml.explainer import Explainer
from phishguard.ml.extractor import FEATURE_NAMES, FeatureExtractor
from phishguard.models import ScanResult


class Predictor:
    def __init__(self, bundle, extractor=None):
        self.bundle = bundle
        self.extractor = extractor or FeatureExtractor()
        self.explainer = Explainer(bundle.model)

    def scan(self, url):
        start = time.perf_counter()
        parts, raw = self.extractor.extract(url)  # raises PhishGuardError for a bad address
        x = self.bundle.scaler.transform([raw])[0]
        p = float(self.bundle.model.predict_proba(x[None, :])[0])
        t = self.bundle.threshold
        contrib = self.bundle.model.contributions(x)
        return ScanResult(
            url=url, host=parts.host, verdict="suspicious" if p >= t else "safe",
            probability=round(p, 4), threshold=t, model_version=self.bundle.meta["version"],
            reasons=self.explainer.explain(x), raw_values=dict(zip(FEATURE_NAMES, raw)),
            contributions={n: round(float(c), 4) for n, c in zip(FEATURE_NAMES, contrib)},
            elapsed_ms=round((time.perf_counter() - start) * 1000, 2))
