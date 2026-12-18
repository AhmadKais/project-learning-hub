"""One call to check a message (Facade): parse, features, model, threshold, reasons."""
import time
from dataclasses import dataclass

from model.email_parser import parse
from model.explainer import Explainer, sentence


@dataclass(frozen=True)
class Verdict:
    verdict: str
    probability: float
    threshold: float
    model: str
    model_version: str
    top_reasons: list
    explanation: str
    elapsed_ms: float


class SpamFilter:
    def __init__(self, bundle):
        self.bundle = bundle
        self.model = bundle.models[bundle.main]
        self.explainer = Explainer(bundle.features, self.model)

    def check(self, text):
        raise NotImplementedError("stage 6")
