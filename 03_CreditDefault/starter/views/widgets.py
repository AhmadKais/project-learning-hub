"""Pieces both windows use: a table, and a chart inside Tk."""
from tkinter import ttk

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure


class Table(ttk.Frame):
    def __init__(self, parent, columns, widths=None, height=12):
        super().__init__(parent)
        self.tree = ttk.Treeview(self, columns=columns, show="headings", height=height)
        for i, c in enumerate(columns):
            self.tree.heading(c, text=c)
            self.tree.column(c, width=(widths or [100] * len(columns))[i], anchor="center")
        bar = ttk.Scrollbar(self, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=bar.set)
        self.tree.pack(side="left", fill="both", expand=True)
        bar.pack(side="right", fill="y")

    def show(self, rows):
        self.tree.delete(*self.tree.get_children())
        self.tree.tag_configure("odd", background="#f1f4f9")
        for i, r in enumerate(rows):
            self.tree.insert("", "end", values=r, tags=("odd",) if i % 2 else ())


class Chart(ttk.Frame):
    def __init__(self, parent, size=(6, 3.5)):
        super().__init__(parent)
        self.fig = Figure(figsize=size)
        self.ax = self.fig.add_subplot()
        self.canvas = FigureCanvasTkAgg(self.fig, master=self)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

    def draw(self):
        self.fig.tight_layout()
        self.canvas.draw_idle()
