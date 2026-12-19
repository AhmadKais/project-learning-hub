"""Tab 2: all bookings of one arrival day and the expected cancellations."""
import tkinter as tk
from tkinter import filedialog, ttk

from views import style

COLUMNS = ["ref", "nights", "segment", "deposit", "cancel_prob"]


class DateTab(ttk.Frame):
    def __init__(self, parent, on_load, on_export):
        super().__init__(parent, padding=8)
        self.on_load = on_load
        self.on_export = on_export
        self.rows = []
        top = ttk.Frame(self)
        top.pack(fill="x")
        ttk.Label(top, text="arrival day").pack(side="left")
        self.day = tk.StringVar(value="2017-07-15")
        ttk.Entry(top, textvariable=self.day, width=12).pack(side="left", padx=4)
        ttk.Button(top, text="Show", style="Accent.TButton",
                   command=lambda: self.on_load(self.day.get())).pack(side="left")
        ttk.Button(top, text="Export CSV", command=self.export).pack(side="right")
        self.summary = ttk.Label(self, text="", font="Title", foreground=style.MAIN)
        self.summary.pack(pady=8)
        self.table = ttk.Treeview(self, columns=COLUMNS, show="headings", height=15)
        for c in COLUMNS:
            self.table.heading(c, text=c)
            self.table.column(c, width=110)
        self.table.pack(fill="both", expand=True)

    def show(self, reply):
        self.rows = reply["bookings"]
        self.table.delete(*self.table.get_children())
        self.table.tag_configure("odd", background="#f3f1ea")
        for i, r in enumerate(self.rows):
            self.table.insert("", "end", values=[r[c] for c in COLUMNS], tags=("odd",) if i % 2 else ())
        self.summary.config(text=f"{reply['day']}: {reply['count']} bookings, "
                                 f"about {reply['expected']} expected to cancel")

    def export(self):
        path = filedialog.asksaveasfilename(defaultextension=".csv")
        if path:
            self.on_export(self.rows, path)
