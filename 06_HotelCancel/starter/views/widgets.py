"""Small widgets shared by the screens."""
import tkinter as tk
from tkinter import ttk

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from views import style


class LiveChart(ttk.Frame):
    """Loss and validation AUC, redrawn after every epoch."""

    def __init__(self, parent):
        super().__init__(parent)
        self.fig = Figure(figsize=(6, 3.2), dpi=90)
        self.ax1 = self.fig.add_subplot(121)
        self.ax2 = self.fig.add_subplot(122)
        self.canvas = FigureCanvasTkAgg(self.fig, master=self)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)
        self.clear()

    def clear(self):
        self.history = []
        self.draw()

    def add(self, epoch, logs):
        self.history.append(dict(logs, epoch=epoch))
        self.draw()

    def draw(self):
        e = [h["epoch"] for h in self.history]
        self.ax1.clear()
        self.ax1.plot(e, [h["train_loss"] for h in self.history], label="train")
        self.ax1.plot(e, [h["val_loss"] for h in self.history], label="validation")
        self.ax1.set_title("loss")
        self.ax1.legend(fontsize=8)
        self.ax2.clear()
        self.ax2.plot(e, [h["val_auc"] for h in self.history], color=style.CHART[2])
        self.ax2.set_title("validation AUC")
        self.fig.tight_layout()
        self.canvas.draw()


def labeled_entry(parent, row, text, value=""):
    ttk.Label(parent, text=text).grid(row=row, column=0, sticky="w", padx=4, pady=2)
    var = tk.StringVar(value=str(value))
    ttk.Entry(parent, textvariable=var, width=18).grid(row=row, column=1, padx=4, pady=2)
    return var


def labeled_combo(parent, row, text, values):
    ttk.Label(parent, text=text).grid(row=row, column=0, sticky="w", padx=4, pady=2)
    var = tk.StringVar(value=values[0])
    ttk.Combobox(parent, textvariable=var, values=values, width=16,
                 state="readonly").grid(row=row, column=1, padx=4, pady=2)
    return var
