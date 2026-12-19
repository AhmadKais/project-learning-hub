"""What model the server runs: its settings, its results, and the weight of every feature."""
from tkinter import ttk

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from views import style

from ml.errors import WineGraderError


class ModelView(ttk.Frame):
    def __init__(self, parent, controller, status):
        super().__init__(parent, padding=10)
        self.controller, self.status = controller, status
        top = ttk.Frame(self)
        top.pack(fill="x")
        self.text = ttk.Label(top, text="", justify="left", font="TkFixedFont")
        self.text.pack(side="left")
        ttk.Button(top, text="Refresh", command=self.refresh).pack(side="right")
        self.figure = Figure(figsize=(7, 3.6), dpi=90)
        self.canvas = FigureCanvasTkAgg(self.figure, self)
        self.canvas.get_tk_widget().pack(fill="both", expand=True, pady=8)

    def refresh(self):
        try:
            self.show(self.controller.refresh_model())
        except WineGraderError as e:
            self.status(str(e), error=True)

    def show(self, info):
        r = info.get("results", {})
        lines = [f"model      {info['model_version']}   ({info['created']}, {info['wines']} wines)",
                 f"settings   k = {info['k']}, p = {info['p']}, alpha = {info['alpha']}, {info['scaling']}"]
        if r:
            lines.append(f"nested CV  macro-F1 {r.get('macro_f1', 0):.3f}, "
                         f"recall of high wines {r.get('recall_high', 0):.3f}")
        self.text.config(text="\n".join(lines))
        self.figure.clear()
        ax = self.figure.add_subplot(111)
        ax.barh(info["features"], info["weights"], color=style.MAIN)
        ax.axvline(1, color=style.MUTED, lw=0.8, ls="--")
        ax.set_xlabel("learned weight (1 = like the others, 0 = ignored)")
        ax.invert_yaxis()
        self.figure.tight_layout()
        self.canvas.draw()
