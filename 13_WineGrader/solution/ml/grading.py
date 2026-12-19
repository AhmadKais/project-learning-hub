"""The facade the server calls: 12 raw lab values in, the grade with its explanation out."""
import math

import numpy as np

from ml.errors import WineGraderError
from ml.knn import KNNClassifier
from ml.loader import to_grade


def check_wine(values, cfg):
    if not isinstance(values, list) or len(values) != len(cfg.FEATURES):
        raise WineGraderError(f"a wine is {len(cfg.FEATURES)} numbers")
    wine = []
    for name, v in zip(cfg.FEATURES, values):
        if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v):
            raise WineGraderError(f"{name} is not a number")
        low, high = cfg.RANGES[name]
        if not low <= v <= high:
            raise WineGraderError(f"{name} must be between {low} and {high}")
        wine.append(float(v))
    if wine[-1] not in (0.0, 1.0):
        raise WineGraderError("is_red must be 0 (white) or 1 (red)")
    return np.array(wine)


class GradingService:
    def __init__(self, bundle, cfg):
        self.bundle, self.cfg = bundle, cfg
        m = bundle.model
        self.model = KNNClassifier(m["k"], m["p"], m["alpha"], m["weights"], cfg.SERVER_INDEX, cfg.LEAF_SIZE)
        self.model.fit(bundle.X, bundle.y)
        self.version = m["model_version"]

    def explain(self, values):
        return self.model.explain(self.bundle.scaler.transform(check_wine(values, self.cfg)))

    def grade(self, values):
        pred = self.explain(values)
        neighbours = []
        for row, label, dist in pred.neighbours[:5]:
            raw = self.bundle.scaler.inverse(self.bundle.X[row])
            neighbours.append([int(self.bundle.ids[row]), self.cfg.GRADES[label], round(dist, 3),
                               [round(float(v), 4) for v in raw]])
        return {"grade": self.cfg.GRADES[pred.grade], "confidence": round(pred.confidence, 3),
                "neighbours": neighbours, "model_version": self.version}

    def audit(self, values, quality):
        """A new wine is suspicious when most of its 5 nearest wines have another grade."""
        grade = to_grade(quality)
        near = [label for _, label, _ in self.explain(values).neighbours[:5]]
        return sum(label != grade for label in near) >= 3

    def info(self):
        m, meta = self.bundle.model, self.bundle.meta
        return {"model_version": self.version, "k": m["k"], "p": m["p"], "alpha": m["alpha"],
                "scaling": m["scaling"], "weights": m["weights"], "features": m["features"],
                "wines": int(len(self.bundle.y)), "created": meta.get("created"),
                "results": meta.get("results", {})}
