"""Why this verdict: the 3 features that pushed the risk the most."""
import numpy as np

from phishguard.ml.extractor import FEATURE_NAMES, TEXTS


def reason_text(name, value, contribution):
    """value is the SCALED value: > 0 means more than an average URL, < 0 less."""
    raise NotImplementedError("stage 6")


class Explainer:
    def __init__(self, model):
        self.model = model

    def explain(self, scaled_row, k=3):
        raise NotImplementedError("stage 6")


def sentence(verdict, reasons):
    raising = [r["text"] for r in reasons if r["contribution"] > 0]
    if verdict == "safe":
        if raising:
            return "Looks legitimate, but note: " + raising[0] + "."
        return "Nothing in the address looks suspicious."
    return "Suspicious because " + "; ".join(raising[:2]) + "."
