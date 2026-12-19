"""Groups of 4 (one per line), the number of runs, and every team's chance to win it all."""
from tkinter import ttk
import tkinter as tk

from controllers.match_client import ServerError
from views.widgets import Table


class TournamentTab(ttk.Frame):
    def __init__(self, parent, controller, status, sample_path):
        super().__init__(parent, padding=12)
        self.controller, self.status, self.sample_path = controller, status, sample_path
        left = ttk.Frame(self)
        left.pack(side="left", fill="y")
        ttk.Label(left, text="groups - one line each, 4 teams split by commas").pack(anchor="w")
        self.text = tk.Text(left, width=52, height=18, font="TkDefaultFont")
        self.text.pack(pady=4)
        row = ttk.Frame(left)
        row.pack(fill="x")
        ttk.Button(row, text="World Cup 2022 groups", command=self.sample).pack(side="left")
        ttk.Label(row, text="runs:").pack(side="left", padx=(12, 2))
        self.runs = ttk.Entry(row, width=8)
        self.runs.insert(0, "10000")
        self.runs.pack(side="left")
        self.button = ttk.Button(row, text="Simulate", style="Accent.TButton", command=self.simulate)
        self.button.pack(side="left", padx=8)
        self.table = Table(self, ["team", "chance to win"], [160, 120], height=20)
        self.table.pack(side="left", fill="both", expand=True, padx=10)

    def sample(self):
        self.text.delete("1.0", "end")
        self.text.insert("1.0", self.controller.sample_groups(self.sample_path))

    def simulate(self):
        self.status("simulating...")
        self.update_idletasks()
        try:
            reply = self.controller.simulate(self.text.get("1.0", "end"), self.runs.get())
        except ServerError as e:
            self.table.show([])
            return self.status(self.controller.message(e), error=True)
        self.table.show([(t, f"{c:.1%}") for t, c in reply["chances"]])
        self.status(f"{self.runs.get()} tournaments in {reply['seconds']} s - with today's ratings")
