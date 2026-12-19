"""Tab 3: the two models side by side - mean ± std on 5 folds, curves, confusion matrices."""
from tkinter import ttk

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

METRICS = ["precision", "recall", "f1", "auc"]


class CompareTab(ttk.Frame):
    def __init__(self, parent, presenter):
        super().__init__(parent, padding=10)
        ttk.Button(self, text="Show comparison", style="Accent.TButton", command=presenter.on_compare).pack(anchor="w")
        self.table = ttk.Treeview(self, columns=["model"] + METRICS, show="headings", height=2)
        for c in ["model"] + METRICS:
            self.table.heading(c, text=c)
            self.table.column(c, width=120)
        self.table.pack(fill="x", pady=8)
        self.fig = Figure(figsize=(9, 3.4), dpi=85)
        self.canvas = FigureCanvasTkAgg(self.fig, master=self)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

    def show(self, metrics):
        self.table.delete(*self.table.get_children())
        for name, cv in metrics["cv"].items():
            self.table.insert("", "end", values=[name] + [f"{cv[m][0]:.3f} ± {cv[m][1]:.3f}"
                                                          for m in METRICS])
        self.fig.clear()
        pr, roc = self.fig.add_subplot(131), self.fig.add_subplot(132)
        for name in metrics["pr_curve"]:
            pts = metrics["pr_curve"][name]
            pr.plot([r for _, _, r in pts], [p for _, p, _ in pts], label=name)
            pts = metrics["roc_curve"][name]
            roc.plot([a for a, _ in pts], [b for _, b in pts], label=name)
        pr.set_title("precision-recall")
        pr.set_xlabel("recall")
        roc.set_title("ROC")
        roc.set_xlabel("false alarm rate")
        pr.legend(fontsize=8)
        cm = self.fig.add_subplot(133)
        main = list(metrics["validation"])[0]
        m = metrics["validation"][main]["confusion"]
        cm.imshow(m, cmap="Purples")
        cm.grid(False)
        for i in range(2):
            for j in range(2):
                cm.text(j, i, m[i][j], ha="center", va="center", fontsize=12,
                        color="white" if m[i][j] > max(max(m)) / 2 else "black")
        cm.set_xticks([0, 1], ["ham", "spam"])
        cm.set_yticks([0, 1], ["ham", "spam"])
        cm.set_title(f"{main} (validation)")
        self.fig.tight_layout()
        self.canvas.draw()
