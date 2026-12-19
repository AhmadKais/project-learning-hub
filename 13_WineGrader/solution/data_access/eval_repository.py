"""The SQL of the experiments: folds, evaluations, weights, confusion matrices, predictions."""
import time

GRADES = ["low", "medium", "high"]


class EvaluationRepository:
    def __init__(self, db):
        self.db = db

    def save_folds(self, ids, tests, seed):
        rows = [(int(ids[i]), seed, f) for f, te in enumerate(tests) for i in te]
        self.db.write("DELETE FROM folds WHERE split_seed = ?", (seed,))
        self.db.write_many("INSERT INTO folds (wine_id, split_seed, outer_fold) VALUES (?, ?, ?)", rows)

    def add(self, run, classifier, fold, result, settings=None, index_type=None, calcs=0.0):
        s = settings or {}
        eval_id = self.db.write(
            "INSERT INTO evaluations (ran_at, run, classifier, k, p, alpha, scaling, index_type, outer_fold, "
            "accuracy, macro_f1, recall_high, median_predict_ms, avg_distance_calcs) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (time.strftime("%Y-%m-%d %H:%M:%S"), run, classifier, s.get("k"), s.get("p"), s.get("alpha"),
             s.get("scaling"), index_type, fold, result["accuracy"], result["macro_f1"],
             result["recall_high"], result.get("ms", 0.0), calcs))
        cells = [(eval_id, GRADES[t], GRADES[p], n) for t, row in enumerate(result["confusion"])
                 for p, n in enumerate(row) if n > 0]
        self.db.write_many("INSERT INTO confusion VALUES (?, ?, ?, ?)", cells)
        return eval_id

    def add_weights(self, eval_id, features, weights, rnd):
        self.db.write_many("INSERT INTO learned_weights VALUES (?, ?, ?, ?)",
                           [(eval_id, f, float(w), rnd) for f, w in zip(features, weights)])

    def add_predictions(self, eval_id, wine_ids, preds):
        self.db.write_many("INSERT INTO predictions VALUES (?, ?, ?)",
                           [(eval_id, int(w), GRADES[int(p)]) for w, p in zip(wine_ids, preds)])

    def runs(self, run):
        return [r["id"] for r in self.db.read("SELECT id FROM evaluations WHERE run = ? ORDER BY id DESC LIMIT 5",
                                              (run,))]

    def weight_stability(self, eval_ids):
        marks = ", ".join("?" * len(eval_ids))
        return self.db.read(f"SELECT feature, ROUND(AVG(weight), 2) AS mean_w, ROUND(MIN(weight), 2) AS min_w, "
                            f"ROUND(MAX(weight), 2) AS max_w FROM learned_weights WHERE eval_id IN ({marks}) "
                            "GROUP BY feature ORDER BY mean_w DESC", eval_ids)

    def by_type(self, eval_ids):
        marks = ", ".join("?" * len(eval_ids))
        return self.db.read("SELECT w.is_red, COUNT(*) AS n, "
                            "ROUND(AVG(CASE WHEN pr.pred_grade = w.grade THEN 1.0 ELSE 0 END), 3) AS acc "
                            f"FROM predictions pr JOIN wines w ON w.id = pr.wine_id WHERE pr.eval_id IN ({marks}) "
                            "GROUP BY w.is_red", eval_ids)

    def table(self):
        return self.db.read("SELECT run, ROUND(AVG(macro_f1), 4) AS mean_f1, ROUND(AVG(recall_high), 4) AS "
                            "mean_recall_high, ROUND(AVG(accuracy), 4) AS mean_acc, COUNT(*) AS folds "
                            "FROM evaluations GROUP BY run ORDER BY mean_f1 DESC")
