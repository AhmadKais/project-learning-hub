"""The training station: train in a thread, send epochs to the window through a queue, deploy."""
import queue
import threading

from controllers.credit_client import CreditClient
from data_access.repositories import RunRepository
from ml.bundle import save_bundle
from ml.callbacks import Callback, HistoryLogger
from ml.metrics import report, roc_curve
from ml.pipeline import Data, train_both
from ml.threshold import ThresholdPicker


class LiveChart(Callback):
    """Puts every epoch on a queue; the window reads it with after() - Tk is not thread safe."""

    def __init__(self, q, model):
        self.q, self.model = q, model

    def on_epoch_end(self, epoch, logs, model):
        self.q.put(("epoch", self.model, epoch, logs))


class TrainController:
    def __init__(self, cfg, db, make_client=CreditClient):
        self.cfg, self.make_client = cfg, make_client
        self.runs = RunRepository(db)
        self.q = queue.Queue()
        self.data = None
        self.last = None

    def start(self, settings):
        threading.Thread(target=self.train, args=(settings,), daemon=True).start()

    def train(self, settings):
        raise NotImplementedError("stage 7")

    def chart_data(self):
        """The ROC points of both models and the cost of every threshold - on the validation customers."""
        Z, y = self.last["Z"][self.data.val], self.data.y[self.data.val]
        probs = {m: self.last[m].predict_proba(Z) for m in ("logistic", "network")}
        cost = ThresholdPicker(self.cfg.CALL_COST, self.cfg.MISS_COST).table(y, probs[self.last["main"]])
        return {"roc": {m: roc_curve(y, p) for m, p in probs.items()}, "cost": cost,
                "main": self.last["main"], "threshold": self.last["threshold"]}

    def deploy(self, host, username, password):
        client = self.make_client(host or self.cfg.HOST, self.cfg.PORT, self.cfg.CERT)
        if client.login(username, password) != "manager":
            raise PermissionError("a manager account is needed to deploy")
        version = client.deploy(self.cfg.BUNDLE_DIR)["model_version"]
        client.close()
        return version
