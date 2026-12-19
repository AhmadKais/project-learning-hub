"""Pieces the screens share: the 12-box wine form and a simple table."""
from tkinter import ttk

LABELS = ["fixed acidity (g/L)", "volatile acidity (g/L)", "citric acid (g/L)", "residual sugar (g/L)",
          "chlorides (g/L)", "free SO2 (mg/L)", "total SO2 (mg/L)", "density (g/cm3)", "pH",
          "sulphates (g/L)", "alcohol (%)", "red? 1 = red, 0 = white"]


class WineForm(ttk.LabelFrame):
    def __init__(self, parent, title="The lab results"):
        super().__init__(parent, text=title, padding=8)
        self.entries = []
        for i, label in enumerate(LABELS):
            ttk.Label(self, text=label).grid(row=i, column=0, sticky="w", pady=1)
            e = ttk.Entry(self, width=12)
            e.grid(row=i, column=1, padx=6, pady=1)
            self.entries.append(e)

    def texts(self):
        return [e.get() for e in self.entries]

    def fill(self, values):
        for e, v in zip(self.entries, values):
            e.delete(0, "end")
            e.insert(0, str(v))


class Table(ttk.Frame):
    def __init__(self, parent, columns, widths=None, height=12):
        super().__init__(parent)
        self.tree = ttk.Treeview(self, columns=columns, show="headings", height=height)
        for i, c in enumerate(columns):
            self.tree.heading(c, text=c)
            self.tree.column(c, width=(widths or [90] * len(columns))[i], anchor="center")
        bar = ttk.Scrollbar(self, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=bar.set)
        self.tree.pack(side="left", fill="both", expand=True)
        bar.pack(side="right", fill="y")

    def show(self, rows):
        self.tree.delete(*self.tree.get_children())
        self.tree.tag_configure("odd", background="#f7f1ee")
        for i, r in enumerate(rows):
            self.tree.insert("", "end", values=r, tags=("odd",) if i % 2 else ())
