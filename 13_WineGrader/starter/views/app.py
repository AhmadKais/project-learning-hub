"""The lab application: log in with your access key, then four tabs."""
import tkinter as tk
from tkinter import ttk

from ml.errors import WineGraderError
from views import style
from views.add_wine_view import AddWineView
from views.classify_view import ClassifyView
from views.history_view import HistoryView
from views.model_view import ModelView


class WineApp(tk.Tk):
    def __init__(self, controller):
        super().__init__()
        self.controller = controller
        self.title("WineGrader - lab")
        self.geometry("1040x700")
        style.apply(self, "WineGrader", "lab - grade a wine from its lab results")
        self.bar = style.status_bar(self)      # packed first, so it is never cut off
        self.login = ttk.Frame(self, padding=40)
        self.login.pack(expand=True)
        ttk.Label(self.login, text="Lab log in", font="Title").grid(columnspan=2, pady=10)
        ttk.Label(self.login, text="server:").grid(row=1, column=0, sticky="e")
        self.host = ttk.Entry(self.login, width=30)
        self.host.insert(0, controller.cfg.HOST)
        self.host.grid(row=1, column=1, pady=3)
        ttk.Label(self.login, text="access key:").grid(row=2, column=0, sticky="e")
        self.key = ttk.Entry(self.login, width=30, show="*")
        self.key.grid(row=2, column=1, pady=3)
        ttk.Button(self.login, text="Connect", style="Accent.TButton", command=self.connect).grid(
            row=3, columnspan=2, pady=10)
        self.key.bind("<Return>", lambda e: self.connect())

    def status(self, text, error=False):
        self.bar.config(text=text, fg=style.BAD if error else style.TEXT)

    def connect(self):
        try:
            info = self.controller.connect(self.host.get(), self.key.get())
        except WineGraderError as e:
            self.status(str(e), error=True)
            return
        self.login.destroy()
        tabs = ttk.Notebook(self)
        tabs.pack(fill="both", expand=True)
        self.classify = ClassifyView(tabs, self.controller, self.status)
        self.model = ModelView(tabs, self.controller, self.status)
        self.history = HistoryView(tabs, self.controller, self.status)
        self.add = AddWineView(tabs, self.controller, self.status)
        for view, name in [(self.classify, "Grade a wine"), (self.model, "The model"),
                           (self.history, "History"), (self.add, "Add a wine")]:
            tabs.add(view, text=name)
        self.model.show(info)
        tabs.bind("<<NotebookTabChanged>>", lambda e: self.history.refresh()
                  if tabs.index("current") == 2 else None)
        self.status(f"connected - model {info['model_version']}")
        self.protocol("WM_DELETE_WINDOW", self.quit_app)

    def quit_app(self):
        self.controller.close()
        self.destroy()
