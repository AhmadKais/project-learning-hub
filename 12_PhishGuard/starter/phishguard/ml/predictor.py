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
        raise NotImplementedError("stage 6")
