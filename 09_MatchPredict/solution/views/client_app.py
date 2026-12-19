"""The journalist's application: log in, then four tabs. The notice at the bottom never goes away."""
import tkinter as tk
from tkinter import ttk

from controllers.match_client import ServerError
from views import style
from views.predict_tab import PredictTab
from views.tournament_tab import TournamentTab
from views.widgets import Table

NOTICE = "Predictions are for learning and journalism only - not for betting."


class ClientApp(tk.Tk):
    def __init__(self, controller, sample_path):
        super().__init__()
        self.controller, self.sample_path = controller, sample_path
        self.title("MatchPredict")
        self.geometry("1040x700")
        style.apply(self, "MatchPredict", "World Cup and friendlies - who will win?")
        tk.Label(self, text=NOTICE, bg="#fff3cd", fg="#7a5d00", anchor="w", padx=10, pady=3).pack(side="bottom",
                                                                                                fill="x")
        self.bar = style.status_bar(self)
        self.tabs = None
        self.show_login()
        self.protocol("WM_DELETE_WINDOW", self.quit_app)

    def show_login(self):
        self.login = ttk.Frame(self, padding=40)
        self.login.pack(expand=True)
        ttk.Label(self.login, text="Log in", font="Title").grid(columnspan=2, pady=10)
        self.entries = []
        for i, (label, show) in enumerate([("server", ""), ("user name", ""), ("password", "*")]):
            ttk.Label(self.login, text=label + ":").grid(row=i + 1, column=0, sticky="e")
            e = ttk.Entry(self.login, width=28, show=show)
            e.grid(row=i + 1, column=1, pady=3)
            self.entries.append(e)
        self.entries[0].insert(0, self.controller.cfg.HOST)
        ttk.Button(self.login, text="Log in", style="Accent.TButton", command=self.connect).grid(
            row=4, columnspan=2, pady=10)
        self.entries[2].bind("<Return>", lambda e: self.connect())

    def status(self, text, error=False):
        self.bar.config(text=text, fg=style.BAD if error else style.TEXT)
        if error and self.tabs is not None and self.controller.client is None:     # logged out
            self.tabs.destroy()
            self.tabs = None
            self.show_login()

    def connect(self):
        try:
            role = self.controller.login(*(e.get() for e in self.entries))
        except ServerError as e:
            return self.status(self.controller.message(e), error=True)
        self.login.destroy()
        self.tabs = tabs = ttk.Notebook(self)
        tabs.pack(fill="both", expand=True)
        self.ratings = Table(tabs, ["#", "team", "rating"], [50, 200, 100], height=22)
        self.history = Table(tabs, ["#", "match", "home", "draw", "away", "result", "when"],
                             [50, 240, 70, 70, 70, 70, 150], height=22)
        for view, name in [(PredictTab(tabs, self.controller, self.status), "Predict a match"),
                           (TournamentTab(tabs, self.controller, self.status, self.sample_path), "Tournament"),
                           (self.ratings, "Ratings"), (self.history, "My predictions")]:
            tabs.add(view, text=name)
        tabs.bind("<<NotebookTabChanged>>", lambda e: self.refresh(tabs.index("current")))
        model = self.controller.model()
        self.status(f"logged in as {role} - model {model['model_version']}, K {model['k']}, H {model['h']}, "
                    f"{model['teams']} teams")

    def refresh(self, tab):
        try:
            if tab == 2:
                self.ratings.show([(i + 1, t, r) for i, (t, r) in enumerate(self.controller.ratings())])
            elif tab == 3:
                self.history.show([(r["id"], r["match"], f"{r['p_home']:.0%}", f"{r['p_draw']:.0%}",
                                    f"{r['p_away']:.0%}", r["result"] or "-", r["at"])
                                   for r in self.controller.history()])
        except ServerError as e:
            self.status(self.controller.message(e), error=True)

    def quit_app(self):
        self.controller.close()
        self.destroy()
