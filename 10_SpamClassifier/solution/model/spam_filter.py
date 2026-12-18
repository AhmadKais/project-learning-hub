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
        start = time.perf_counter()
        msg = parse(text)
        p = float(self.model.predict_proba(self.bundle.features.transform([msg]))[0])
        t = self.bundle.threshold["threshold"]
        verdict = "spam" if p >= t else "ham"
        reasons = self.explainer.top_reasons(msg)
        ms = (time.perf_counter() - start) * 1000
        return Verdict(verdict, round(p, 4), t, self.model.name, self.bundle.version, reasons,
                       sentence(verdict, reasons), round(ms, 1))
