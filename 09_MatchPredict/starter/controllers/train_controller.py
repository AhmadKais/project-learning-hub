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
        raise NotImplementedError("stage 7")

    def history(self, teams):
        return {t: self.ratings.history(t) for t in teams}

    def deploy(self, host, username, password):
        client = self.make_client(host or self.cfg.HOST, self.cfg.PORT, self.cfg.CERT)
        if client.login(username, password) != "admin":
            raise PermissionError("an admin account is needed to deploy")
        version = client.deploy(self.cfg.BUNDLE_DIR)["model_version"]
        client.close()
        return version
