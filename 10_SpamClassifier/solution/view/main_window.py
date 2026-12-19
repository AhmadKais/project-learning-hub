"""The main window: the access key on top, three tabs below. No logic here."""
import tkinter as tk
from tkinter import messagebox, ttk

from view import style
from view.check_tab import CheckTab
from view.compare_tab import CompareTab
from view.train_tab import TrainTab


class MainWindow(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("SpamClassifier")
        self.geometry("1020x820")
        style.apply(self, "SpamClassifier", "is this message spam? and why?")
        self.status = style.status_bar(self, "not connected")
        self.presenter = None

    def build(self, presenter):
        self.presenter = presenter
        top = ttk.Frame(self, padding=(10, 8))
        top.pack(fill="x")
        ttk.Label(top, text="access key").pack(side="left")
        self.key = tk.StringVar()
        ttk.Entry(top, textvariable=self.key, show="*", width=24).pack(side="left", padx=4)
        ttk.Button(top, text="Connect", style="Accent.TButton",
                   command=lambda: presenter.on_connect(self.key.get())).pack(side="left")
        tabs = ttk.Notebook(self)
        tabs.pack(fill="both", expand=True)
        self.check, self.train, self.compare = (CheckTab(tabs, presenter),
                                                TrainTab(tabs, presenter),
                                                CompareTab(tabs, presenter))
        tabs.add(self.check, text="Check a message")
        tabs.add(self.train, text="Retrain")
        tabs.add(self.compare, text="Compare models")

    # the presenter calls only these
    def show_connected(self, info):
        self.status.config(text=f"connected (TLS) · bundle {info['version']} · model {info['main']}"
                                f" · threshold {info['threshold']['threshold']}")

    def show_verdict(self, reply):
        self.check.show_verdict(reply)

    def show_history(self, rows):
        self.check.show_history(rows)

    def show_epoch(self, epoch, logs):
        self.train.show_epoch(epoch, logs)

    def show_training_done(self, bundle, info, old):
        self.train.show_done(bundle, info, old)

    def show_comparison(self, metrics):
        self.compare.show(metrics)

    def show_message(self, text):
        self.status.config(text=text)

    def show_error(self, text):
        messagebox.showerror("SpamClassifier", text)
