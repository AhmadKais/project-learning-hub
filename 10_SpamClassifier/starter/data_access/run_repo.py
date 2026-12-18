"""All SQL for training_runs, metrics and vocabulary_stats (machine A)."""
from datetime import datetime

import numpy as np

from data_access.db import LOCK


class RunRepository:
    def __init__(self, con):
        self.con = con

    def add(self, bundle, info, notes=""):
        with LOCK, self.con:
            cur = self.con.execute(
                "INSERT INTO training_runs (started_at, model_version, n_samples, n_feedback,"
                " threshold, notes) VALUES (?, ?, ?, ?, ?, ?)",
                (datetime.now().isoformat(timespec="seconds"), bundle.version, info["n_samples"],
                 info["n_feedback"], bundle.threshold["threshold"], notes))
            run_id = cur.lastrowid
            rows = []
            for model, values in bundle.metrics.get("cv", {}).items():
                rows += [(run_id, model, m, v[0], v[1]) for m, v in values.items()]
            self.con.executemany("INSERT INTO metrics (training_run_id, model_name, metric_name,"
                                 " mean_value, std_value) VALUES (?, ?, ?, ?, ?)", rows)
            self.con.executemany(
                "INSERT INTO vocabulary_stats (training_run_id, token, log_odds, count_spam,"
                " count_ham) VALUES (?, ?, ?, ?, ?)", self.top_tokens(run_id, bundle))
        return run_id

    def top_tokens(self, run_id, bundle, k=50):
        nb = bundle.models["naive_bayes"]
        names = bundle.features.feature_names()
        w = nb.weights()
        order = list(np.argsort(-w)[:k]) + list(np.argsort(w)[:k])
        counts = getattr(nb, "doc_counts", np.zeros((2, len(w))))
        return [(run_id, names[j], float(w[j]), int(counts[1][j]), int(counts[0][j])) for j in order]

    def last_metrics(self):
        rows = self.con.execute(
            "SELECT model_name, metric_name, mean_value, std_value FROM metrics"
            " WHERE training_run_id = (SELECT MAX(id) FROM training_runs)"
            " ORDER BY model_name, metric_name")
        return [dict(r) for r in rows]
