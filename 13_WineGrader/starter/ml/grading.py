"""The facade the server calls: 12 raw lab values in, the grade with its explanation out."""
import math

import numpy as np

from ml.errors import WineGraderError
from ml.knn import KNNClassifier
from ml.loader import to_grade


def check_wine(values, cfg):
    raise NotImplementedError("stage 7a")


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
        raise NotImplementedError("stage 7a")

    def audit(self, values, quality):
        """A new wine is suspicious when most of its 5 nearest wines have another grade."""
        raise NotImplementedError("stage 7a")

    def info(self):
        m, meta = self.bundle.model, self.bundle.meta
        return {"model_version": self.version, "k": m["k"], "p": m["p"], "alpha": m["alpha"],
                "scaling": m["scaling"], "weights": m["weights"], "features": m["features"],
                "wines": int(len(self.bundle.y)), "created": meta.get("created"),
                "results": meta.get("results", {})}
