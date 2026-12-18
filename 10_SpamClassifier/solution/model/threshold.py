"""Choose the threshold: the best recall that still keeps precision above the floor."""
import numpy as np

from model.metrics import precision_recall


class ThresholdSelector:
    def __init__(self, floor=0.98):
        self.floor = floor

    def choose(self, y, p):
        """Use the VALIDATION part only. Returns a dict that goes into threshold.json."""
        best = None
        for t in np.round(np.arange(0.50, 1.00, 0.01), 2):
            precision, recall = precision_recall(y, p, t)
            if precision >= self.floor and (best is None or recall > best[2]):
                best = (float(t), precision, recall)
        rule = f"highest recall subject to precision >= {self.floor}"
        if best is None:  # the floor cannot be reached: take the most precise threshold
            rule = "floor not reached - highest precision"
            best = max(((float(t), *precision_recall(y, p, t))
                        for t in np.round(np.arange(0.50, 1.00, 0.01), 2)),
                       key=lambda r: (r[1], r[2]))
        return {"threshold": best[0], "precision_at_threshold": best[1],
                "recall_at_threshold": best[2], "rule": rule, "chosen_on": "validation split only"}
