"""Machine A: the training station window. Three tabs."""
import tkinter as tk
from tkinter import ttk

from views import style
from views.train_tab import TrainTab
from views.widgets import Chart, Table

TEAMS = "Spain, Argentina, France, Brazil, Germany, Israel"


class Station(tk.Tk):
    def __init__(self, controller):
        super().__init__()
        self.controller = controller
        self.title("MatchPredict - training station")
        self.geometry("1080x720")
        style.apply(self, "MatchPredict", "training station - machine A")
        self.bar = style.status_bar(self, "Choose K and H and press Train")
        self.tabs = ttk.Notebook(self)
        self.tabs.pack(fill="both", expand=True)
        self.train = TrainTab(self.tabs, controller, self.status, self.show_runs)
        self.tabs.add(self.train, text="Train")
        self.tabs.add(self.ratings_tab(), text="Ratings over time")
        self.tabs.add(self.runs_tab(), text="Runs")
        self.show_runs()

    def status(self, text, error=False):
        self.bar.config(text=text, fg=style.BAD if error else style.TEXT)

    def ratings_tab(self):
        tab = ttk.Frame(self.tabs, padding=10)
        row = ttk.Frame(tab)
        row.pack(fill="x")
        ttk.Label(row, text="teams:").pack(side="left")
        self.teams = ttk.Entry(row, width=70)
        self.teams.insert(0, TEAMS)
        self.teams.pack(side="left", padx=6)
        ttk.Button(row, text="Show", style="Accent.TButton", command=self.show_ratings).pack(side="left")
        self.chart = Chart(tab, (9, 4.5))
        self.chart.pack(fill="both", expand=True, pady=6)
        return tab

    def runs_tab(self):
        tab = ttk.Frame(self.tabs, padding=10)
        self.runs = Table(tab, ["run", "K", "H", "K kind", "lr", "val log loss", "when"],
                          [50, 60, 60, 120, 60, 100, 150], height=20)
        self.runs.pack(fill="both", expand=True)
        return tab

    def show_ratings(self):
        teams = [t.strip() for t in self.teams.get().split(",") if t.strip()]
        history = self.controller.history(teams)
        missing = [t for t, rows in history.items() if not rows]
        ax = self.chart.ax
        ax.clear()
        for team, rows in history.items():
            if rows:
                ax.plot([int(r["date"][:4]) + int(r["date"][5:7]) / 12 for r in rows],
                        [r["rating"] for r in rows], label=team, linewidth=1.4)
        ax.set_ylabel("Elo rating")
        if len(missing) < len(teams):
            ax.legend(fontsize=8, ncol=3)
        self.chart.draw()
        if missing:
            self.status("no ratings for: " + ", ".join(missing) + " (train first, or check the name)", error=True)

    def show_runs(self):
        self.runs.show([(r["id"], r["k"], r["h"], r["importance"], r["lr"],
                         f"{r['val_logloss']:.4f}" if r["val_logloss"] else "-", r["created_at"])
                        for r in self.controller.runs.all()])
