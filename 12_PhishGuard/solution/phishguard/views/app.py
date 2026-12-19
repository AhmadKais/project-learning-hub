"""The main window: the access key on top, three screens below."""
import tkinter as tk
from tkinter import messagebox, ttk

from phishguard.views import style
from phishguard.views.history_view import HistoryView
from phishguard.views.scan_view import ScanView
from phishguard.views.stats_view import StatsView


class App(tk.Tk):
    def __init__(self, controller):
        super().__init__()
        self.title("PhishGuard")
        self.geometry("1040x700")
        style.apply(self, "PhishGuard", "is this link a phishing page? check before you click")
        self.c = controller
        controller.view = self
        top = ttk.Frame(self, padding=(10, 8))
        top.pack(fill="x")
        ttk.Label(top, text="access key").pack(side="left")
        self.key = tk.StringVar()
        ttk.Entry(top, textvariable=self.key, show="*", width=22).pack(side="left", padx=4)
        ttk.Button(top, text="Connect", style="Accent.TButton",
                   command=lambda: controller.connect(self.key.get())).pack(side="left")
        self.status = style.status_bar(self, "not connected")
        self.tabs = ttk.Notebook(self)
        self.tabs.pack(fill="both", expand=True)
        self.scan_view = ScanView(self.tabs, controller)
        self.history_view = HistoryView(self.tabs, controller)
        self.stats_view = StatsView(self.tabs, controller)
        self.tabs.add(self.scan_view, text="Scan")
        self.tabs.add(self.history_view, text="History")
        self.tabs.add(self.stats_view, text="Statistics")
        self.tabs.bind("<<NotebookTabChanged>>", self.tab_changed)

    def tab_changed(self, event):
        index = self.tabs.index("current")
        if self.c.client.key and index == 1:
            self.c.load_history()
        elif self.c.client.key and index == 2:
            self.c.load_stats()

    def show_connected(self, model):
        text = f"connected (TLS) · model {model['version']} · threshold {model['threshold']}"
        if model["version"] is None:
            text = "connected (TLS) · no model on the server yet - deploy one"
        self.status.config(text=text)

    def show_result(self, reply):
        self.scan_view.show(reply)

    def clear_result(self):
        self.scan_view.clear()

    def show_history(self, rows):
        self.history_view.show(rows)

    def show_stats(self, stats):
        self.stats_view.show(stats)

    def show_message(self, text):
        self.status.config(text=text)

    def show_error(self, text):
        messagebox.showerror("PhishGuard", text)
