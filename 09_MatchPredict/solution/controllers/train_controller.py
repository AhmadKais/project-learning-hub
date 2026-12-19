"""The training station: train in a thread, send epochs to the window through a queue, deploy."""
import queue
import threading

from controllers.match_client import MatchClient
from data_access.repositories import RatingRepository, RunRepository
from ml.bundle import save_bundle
from ml.callbacks import Callback, HistoryLogger
from ml.evaluator import log_loss
from ml.pipeline import Data, importance_of, train_model


class LiveChart(Callback):
    """Puts every epoch on a queue; the window reads it with after() - Tk is not thread safe."""

    def __init__(self, q):
        self.q = q

    def on_epoch_end(self, epoch, logs, model):
        self.q.put(("epoch", epoch, logs["train_loss"], logs["val_loss"]))


class TrainController:
    def __init__(self, cfg, db, make_client=MatchClient):
        self.cfg, self.make_client = cfg, make_client
        self.runs, self.ratings = RunRepository(db), RatingRepository(db)
        self.q = queue.Queue()
        self.data = None

    def start(self, k, h, importance, lr):
        threading.Thread(target=self.train, args=(k, h, importance, lr), daemon=True).start()

    def train(self, k, h, importance, lr):
        try:
            if self.data is None:
                self.data = Data(self.cfg)
            run_id = self.runs.start(k, h, importance, lr)
            log = HistoryLogger(lambda row: self.runs.add_epoch(run_id, row))
            history = []
            rater, model, d = train_model(self.data, k, h, importance_of(importance, self.cfg), lr, self.cfg,
                                          [log, LiveChart(self.q)], history)
            va = self.data.val
            val = log_loss(model.predict_proba(d[va]), self.data.y[va])
            self.runs.finish(run_id, val)
            self.ratings.replace_all([r for r in history if r[1] >= "1990"])
            save_bundle(self.cfg.BUNDLE_DIR, rater, model.net, self.cfg, self.data.continents, {"val_logloss": val})
            self.q.put(("done", val, model.stopper.best_epoch, rater.top(10)))
        except Exception as e:          # the window must hear about any failure
            self.q.put(("error", str(e)))

    def history(self, teams):
        return {t: self.ratings.history(t) for t in teams}

    def deploy(self, host, username, password):
        client = self.make_client(host or self.cfg.HOST, self.cfg.PORT, self.cfg.CERT)
        if client.login(username, password) != "admin":
            raise PermissionError("an admin account is needed to deploy")
        version = client.deploy(self.cfg.BUNDLE_DIR)["model_version"]
        client.close()
        return version
