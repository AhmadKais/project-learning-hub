"""All the logic of the app (MVP). The view only shows things and calls these methods."""
import queue
import threading

from model.bundle import BundleError, ModelBundle
from model.callbacks import FunctionCallback
from model.tokenizer import Tokenizer, load_stopwords
from model.training import train_bundle
from presenter.scan_client import ServerError


class Presenter:
    def __init__(self, view, client, cfg, runs=None, trainer=train_bundle):
        self.view = view
        self.client = client
        self.cfg = cfg
        self.runs = runs
        self.trainer = trainer
        self.last = None        # the last verdict
        self.trained = None     # (bundle, info, feedback ids) waiting for deploy
        self.q = queue.Queue()

    def call(self, fn, *args):
        try:
            return fn(*args)
        except (ServerError, OSError) as e:
            self.view.show_error(str(e))
            return None

    def on_connect(self, key):
        self.client.key = key.strip()
        info = self.call(self.client.model_info)
        if info:
            self.view.show_connected(info)
            self.on_history()

    def on_check(self, text):
        if not text.strip():
            self.view.show_error("write or load a message first")
            return
        reply = self.call(self.client.classify, text)
        if reply:
            self.last = reply
            self.view.show_verdict(reply)
            if reply["alert"]:
                self.view.show_message("Many verdicts were marked wrong this week - time to retrain.")
            self.on_history()

    def on_feedback(self):
        if self.last is None:
            self.view.show_error("check a message first - each verdict can be marked once")
            return
        label = "ham" if self.last["verdict"] == "spam" else "spam"
        if self.call(self.client.feedback, self.last["scan_id"], label):
            self.last = None
            self.view.show_message(f"Thank you - saved as {label}. It will be used next training.")

    def on_history(self, verdict=None):
        rows = self.call(self.client.history, 100, verdict)
        if rows is not None:
            self.view.show_history(rows)

    def retrain_now(self, on_epoch=None):
        """Get the feedback from the server, train, and keep the bundle until deploy."""
        rows = self.client.feedback_export(self.client.key)      # the admin key typed in the window
        callbacks = [FunctionCallback(on_epoch)] if on_epoch else []
        bundle, info = self.trainer(self.cfg, [r["text"] for r in rows],
                                    [1 if r["label"] == "spam" else 0 for r in rows], callbacks)
        self.trained = (bundle, info, [r["id"] for r in rows])
        return bundle, info

    def on_retrain(self):
        def work():
            try:
                self.q.put(("done", self.retrain_now(lambda e, logs: self.q.put(("epoch", e, logs)))))
            except Exception as e:  # shown on the screen, the app keeps running
                self.q.put(("error", str(e)))
        threading.Thread(target=work, daemon=True).start()

    def poll(self):
        """Called by the view every 200 ms while training runs. True = still running."""
        while not self.q.empty():
            item = self.q.get()
            if item[0] == "epoch":
                self.view.show_epoch(item[1], item[2])
            elif item[0] == "error":
                self.view.show_error(item[1])
                return False
            else:
                old = self.call(self.client.model_info)
                self.view.show_training_done(item[1][0], item[1][1], old)
                return False
        return True

    def on_deploy(self):
        if self.trained is None:
            self.view.show_error("train first")
            return
        bundle, info, ids = self.trained
        reply = self.call(self.client.deploy, bundle.to_files(), ids, self.client.key)
        if reply:
            if self.runs:
                self.runs.add(bundle, info, "deployed from the app")
            self.view.show_message(f"The server now uses version {reply['version']}.")
            self.trained = None

    def on_compare(self):
        """The metrics of the bundle just trained, or else of the bundle on this machine."""
        if self.trained:
            self.view.show_comparison(self.trained[0].metrics)
            return
        try:
            bundle = ModelBundle.load(self.cfg["paths"]["bundle"],
                                      Tokenizer(load_stopwords(self.cfg["data"]["stopwords"])))
        except BundleError as e:
            self.view.show_error(f"no bundle here: {e}")
            return
        self.view.show_comparison(bundle.metrics)
