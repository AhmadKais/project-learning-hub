"""Choose the threshold by money, not by 0.5: every call costs, every default we missed costs more."""
import numpy as np

from ml.metrics import confusion


class ThresholdPicker:
    def __init__(self, call_cost, miss_cost, grid=None):
        self.call_cost, self.miss_cost = call_cost, miss_cost
        self.grid = np.round(np.arange(0.01, 1.0, 0.01), 2) if grid is None else grid

    def cost(self, y, p, t):
        """Everyone with p >= t gets a call; every defaulter without a call is a loss."""
        tp, fp, fn, _ = confusion(y, p, t)
        return (tp + fp) * self.call_cost + fn * self.miss_cost

    def table(self, y, p):
        return [(float(t), self.cost(y, p, t)) for t in self.grid]

    def pick(self, y, p):
        """The cheapest threshold; on a tie, the higher one (fewer calls)."""
        rows = self.table(y, p)
        best = min(c for _, c in rows)
        return max(t for t, c in rows if c == best)


def call_everyone_cost(y, call_cost):
    return len(y) * call_cost


def call_nobody_cost(y, miss_cost):
    return int(np.sum(y)) * miss_cost
