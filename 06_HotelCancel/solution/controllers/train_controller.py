"""Training station: runs the training in a thread and keeps the results."""
import queue
import threading

import config
from data_access.repositories import RunRepository
from ml.callbacks import Callback
from ml.compare import random_vs_time
from ml.dataset import load_bookings
from ml.leak_check import LeakCheck
from ml.pipeline import train_run
from ml.time_split import TimeSplit


class QueueCallback(Callback):
    """Sends every epoch to the screen through a queue (tkinter is not thread safe)."""

    def __init__(self, q):
        self.q = q

    def on_epoch_end(self, trainer, epoch, logs):
        self.q.put(("epoch", epoch, logs))


class TrainController:
    def __init__(self, con, csv_path=config.DATA_CSV):
        self.runs = RunRepository(con)
        self.csv_path = csv_path
        self.q = queue.Queue()
        self.bundle = None
        self.result = None

    def leak_check(self):
        df, y = load_bookings(self.csv_path)
        train_idx = TimeSplit().indexes(df)[0]
        return LeakCheck().scores(df.iloc[train_idx], y[train_idx])[:10]

    def compare(self):
        def work():
            try:
                self.q.put(("compare", random_vs_time(self.csv_path)))
            except Exception as e:
                self.q.put(("error", str(e)))
        threading.Thread(target=work, daemon=True).start()

    def start(self, kind, hidden, lr, epochs, room_price, compensation):
        def work():
            try:
                self.bundle, self.result = train_run(
                    self.csv_path, kind, hidden, lr, epochs=epochs, room_price=room_price,
                    compensation=compensation, callbacks=[QueueCallback(self.q)])
                self.q.put(("done", self.result))
            except Exception as e:
                self.q.put(("error", str(e)))
        threading.Thread(target=work, daemon=True).start()

    def export(self):
        if self.bundle is None:
            return None
        config.BUNDLES.mkdir(exist_ok=True)
        n = len([p for p in config.BUNDLES.iterdir() if p.is_dir()]) + 1
        folder = config.BUNDLES / f"v{n}"
        self.bundle.save(folder)
        r = self.result
        self.runs.add(r["kind"], r["test"]["auc"], r["threshold"], str(folder), r["history"])
        return folder
