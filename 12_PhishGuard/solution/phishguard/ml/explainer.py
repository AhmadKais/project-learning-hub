"""Why this verdict: the 3 features that pushed the risk the most."""
import numpy as np

from phishguard.ml.extractor import FEATURE_NAMES, TEXTS


def reason_text(name, value, contribution):
    """value is the SCALED value: > 0 means more than an average URL, < 0 less."""
    pretty = name.replace("_", " ")
    if contribution > 0 and value > 0:
        return TEXTS[name]  # the normal case: "the address uses an IP number..."
    level = "higher" if value > 0 else "lower"
    effect = "raises" if contribution > 0 else "lowers"
    return f"{pretty} is {level} than usual ({effect} the risk)"


class Explainer:
    def __init__(self, model):
        self.model = model

    def explain(self, scaled_row, k=3):
        contrib = self.model.contributions(scaled_row)
        reasons = []
        for j in np.argsort(-np.abs(contrib))[:k]:
            name = FEATURE_NAMES[j]
            reasons.append({"feature": name, "contribution": round(float(contrib[j]), 3),
                            "text": reason_text(name, scaled_row[j], contrib[j])})
        return reasons


def sentence(verdict, reasons):
    raising = [r["text"] for r in reasons if r["contribution"] > 0]
    if verdict == "safe":
        if raising:
            return "Looks legitimate, but note: " + raising[0] + "."
        return "Nothing in the address looks suspicious."
    return "Suspicious because " + "; ".join(raising[:2]) + "."
