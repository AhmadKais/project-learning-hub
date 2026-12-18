"""Why this verdict: the five features that pushed the most."""
import numpy as np


class Explainer:
    def __init__(self, features, model):
        self.features = features
        self.model = model
        self.names = features.feature_names()

    def top_reasons(self, msg, k=5):
        raise NotImplementedError("stage 6")


def sentence(verdict, reasons):
    words = [r["token"] for r in reasons if (r["weight"] > 0) == (verdict == "spam")][:3]
    if not words:
        return ""
    kind = "spam" if verdict == "spam" else "legitimate"
    return f"Marked as {kind} mainly because of: " + ", ".join(words)
