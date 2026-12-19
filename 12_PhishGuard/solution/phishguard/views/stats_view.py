"""Screen 3: the model in use, scans per day, and the features behind the wrong verdicts."""
from tkinter import ttk

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from phishguard.views import style


class StatsView(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, padding=10)
        ttk.Button(self, text="Refresh", style="Accent.TButton", command=controller.load_stats).pack(anchor="w")
        self.model = ttk.Label(self, text="", justify="left", font="Large")
        self.model.pack(anchor="w", pady=6)
        self.fig = Figure(figsize=(8, 2.8), dpi=85)
        self.ax = self.fig.add_subplot(111)
        self.canvas = FigureCanvasTkAgg(self.fig, master=self)
        self.canvas.get_tk_widget().pack(fill="x")
        ttk.Label(self, text="Features behind the verdicts marked wrong:", font="Bold",
                  foreground=style.MAIN).pack(anchor="w", pady=(10, 4))
        self.wrong = ttk.Treeview(self, columns=["feature", "times", "avg_contribution"],
                                  show="headings", height=5)
        for name in ["feature", "times", "avg_contribution"]:
            self.wrong.heading(name, text=name)
        self.wrong.pack(fill="x")

    def show(self, stats):
        m = stats["model"]
        val = m.get("val") or {}
        self.model.config(text=f"Model {m['version']}  (trained {m['trained_at']})   threshold "
                               f"{m['threshold']}\nValidation: precision {val.get('precision', 0):.3f}"
                               f"   recall {val.get('recall', 0):.3f}   F1 {val.get('f1', 0):.3f}")
        if m["version"] is None:
            self.model.config(text="No model on the server yet - deploy one")
        days = list(reversed(stats["daily"]))[-14:]
        self.ax.clear()
        x = range(len(days))
        self.ax.bar(x, [d["scans"] for d in days], 0.5, label="scans", color="#a9bccf")
        self.ax.bar(x, [d["flagged"] for d in days], 0.5, label="suspicious", color=style.BAD)
        self.ax.set_xlim(-1, max(len(days), 7))
        self.ax.set_xticks(list(x), [d["day"][5:] for d in days])
        self.ax.legend()
        self.fig.tight_layout()
        self.canvas.draw()
        self.wrong.delete(*self.wrong.get_children())
        for r in stats["wrong_features"]:
            self.wrong.insert("", "end", values=[r["feature_name"], r["times"], r["avg_contribution"]])
