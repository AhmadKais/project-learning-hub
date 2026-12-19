"""Choose two teams and the ground, see three probabilities and the ratings behind them."""
import tkinter as tk
from tkinter import ttk

from controllers.match_client import ServerError
from views import style
from views.widgets import Chart


class PredictTab(ttk.Frame):
    def __init__(self, parent, controller, status):
        super().__init__(parent, padding=12)
        self.controller, self.status = controller, status
        form = ttk.Frame(self)
        form.pack(fill="x")
        self.home, self.away = tk.StringVar(), tk.StringVar()
        for col, (label, var) in enumerate([("home team", self.home), ("away team", self.away)]):
            ttk.Label(form, text=label).grid(row=0, column=2 * col, padx=4)
            box = ttk.Combobox(form, textvariable=var, values=controller.teams, width=22)
            box.grid(row=0, column=2 * col + 1, padx=4)
        self.neutral = tk.BooleanVar(value=False)
        ttk.Checkbutton(form, text="neutral ground", variable=self.neutral).grid(row=0, column=4, padx=8)
        ttk.Button(form, text="Predict", style="Accent.TButton", command=self.predict).grid(row=0, column=5, padx=4)
        self.home.set("Israel")
        self.away.set("Norway")
        self.words = ttk.Label(self, text="", font="Title")
        self.words.pack(pady=10)
        self.chart = Chart(self, (7, 3))
        self.chart.pack(fill="both", expand=True)

    def predict(self):
        try:
            p = self.controller.predict(self.home.get(), self.away.get(), self.neutral.get())
        except ServerError as e:
            self.words.config(text="")
            self.chart.ax.clear()
            self.chart.ax.set_axis_off()
            self.chart.draw()
            return self.status(self.controller.message(e), error=True)
        home, away = self.home.get(), self.away.get()
        self.words.config(text=f"{home} {p['elo'][home]}  -  {away} {p['elo'][away]}   (Elo ratings)")
        ax = self.chart.ax
        ax.clear()
        ax.set_axis_on()
        labels = [f"{home} wins", "draw", f"{away} wins"]
        values = [p["home_win"], p["draw"], p["away_win"]]
        bars = ax.barh(labels[::-1], values[::-1], color=[style.CHART[1], "#9aa5b1", style.CHART[2]])
        for bar, v in zip(bars, values[::-1]):
            ax.text(v + 0.01, bar.get_y() + bar.get_height() / 2, f"{v:.0%}", va="center")
        ax.set_xlim(0, 1)
        ax.set_title(f"model {p['model_version']}", fontsize=9)
        self.chart.draw()
        self.status("prediction saved in your history")
