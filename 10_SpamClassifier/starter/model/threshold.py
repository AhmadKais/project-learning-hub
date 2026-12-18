"""Choose the threshold: the best recall that still keeps precision above the floor."""
import numpy as np

from model.metrics import precision_recall


class ThresholdSelector:
    def __init__(self, floor=0.98):
        self.floor = floor

    def choose(self, y, p):
        """Use the VALIDATION part only. Returns a dict that goes into threshold.json."""
        raise NotImplementedError("stage 6")
