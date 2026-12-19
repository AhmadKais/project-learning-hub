"""Machine A: the training station window. Three tabs."""
import tkinter as tk
from tkinter import ttk

from views import style
from views.train_tab import COLORS, TrainTab
from views.widgets import Chart, Table


class Station(tk.Tk):
    def __init__(self, controller):
        super().__init__()
        self.controller = controller
        self.title("CreditDefault - training station")
        self.geometry("1120x740")
        style.apply(self, "CreditDefault", "training station - machine A")
        self.bar = style.status_bar(self, "Choose the settings and press Train both")
        self.tabs = ttk.Notebook(self)
        self.tabs.pack(fill="both", expand=True)
        self.train = TrainTab(self.tabs, controller, self.status, self.after_training)
        self.tabs.add(self.train, text="Train")
        roc_tab = ttk.Frame(self.tabs, padding=10)
        self.chart = Chart(roc_tab, (10, 4.5))
        self.chart.pack(fill="both", expand=True)
        self.chart.fig.clear()
        self.roc_ax, self.cost_ax = self.chart.fig.add_subplot(1, 2, 1), self.chart.fig.add_subplot(1, 2, 2)
        self.tabs.add(roc_tab, text="ROC and threshold")
        runs_tab = ttk.Frame(self.tabs, padding=10)
        self.runs = Table(runs_tab, ["run", "model", "settings", "val AUC", "threshold", "when"],
                          [50, 80, 470, 80, 80, 150], height=22)
        self.runs.pack(fill="both", expand=True)
        self.tabs.add(runs_tab, text="Runs")
        self.show_runs()

    def status(self, text, error=False):
        self.bar.config(text=text, fg=style.BAD if error else style.TEXT)

    def after_training(self):
        self.show_runs()
        self.show_roc()

    def show_roc(self):
        data, cfg = self.controller.chart_data(), self.controller.cfg
        self.roc_ax.clear()
        self.roc_ax.plot([0, 1], [0, 1], "--", color=style.MUTED)
        for model, (fpr, tpr) in data["roc"].items():
            self.roc_ax.plot(fpr, tpr, color=COLORS[model], label=model)
        self.roc_ax.set(xlabel="payers we call", ylabel="defaulters we find", title="ROC (validation)")
        self.roc_ax.legend()
        self.cost_ax.clear()
        self.cost_ax.plot([t for t, _ in data["cost"]], [c for _, c in data["cost"]], color=COLORS[data["main"]])
        self.cost_ax.axvline(data["threshold"], color=style.MUTED, linestyle="--")
        self.cost_ax.set(xlabel="threshold", ylabel="cost", title=f"cost of the {data['main']} "
                         f"(call {cfg.CALL_COST}, missed default {cfg.MISS_COST})")
        self.chart.draw()

    def show_runs(self):
        self.runs.show([(r["id"], r["model"], r["settings"], f"{r['val_auc']:.4f}" if r["val_auc"] else "-",
                         f"{r['threshold']:.2f}" if r["threshold"] else "-", r["created_at"])
                        for r in self.controller.runs.all()])
