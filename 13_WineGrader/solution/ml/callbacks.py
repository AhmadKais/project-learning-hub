"""Small observers called at the end of every round / epoch. They log, keep the best, and say when to stop."""
import copy


class Callback:
    stop = False

    def on_end(self, step, logs):
        pass


class HistoryLogger(Callback):
    def __init__(self, save=None):
        self.rows = []
        self.save = save        # e.g. a function that writes the row to the database

    def on_end(self, step, logs):
        row = {"step": step, **{k: v for k, v in logs.items() if k != "state"}}
        self.rows.append(row)
        if self.save:
            self.save(row)


class Checkpoint(Callback):
    def __init__(self, watch, mode="max"):
        self.watch, self.mode = watch, mode
        self.best = None
        self.state = None
        self.best_step = 0

    def better(self, value):
        if self.best is None:
            return True
        return value > self.best if self.mode == "max" else value < self.best

    def on_end(self, step, logs):
        if self.better(logs[self.watch]):
            self.best = logs[self.watch]
            self.state = copy.deepcopy(logs.get("state"))
            self.best_step = step


class EarlyStopping(Callback):
    def __init__(self, watch, mode="max", patience=3, min_delta=0.0):
        self.watch, self.mode = watch, mode
        self.patience, self.min_delta = patience, min_delta
        self.best = None
        self.wait = 0

    def on_end(self, step, logs):
        value = logs[self.watch]
        gain = 0 if self.best is None else (value - self.best if self.mode == "max" else self.best - value)
        if self.best is None or gain > self.min_delta:
            self.best = value
            self.wait = 0
        else:
            self.wait += 1
            self.stop = self.wait >= self.patience
