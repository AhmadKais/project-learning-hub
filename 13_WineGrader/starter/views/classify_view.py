"""Grade one wine and show why: the five most similar wines, feature by feature."""
import tkinter as tk
from tkinter import ttk

from controllers.app_controller import EXAMPLE_RED
from ml.errors import WineGraderError
from views import style
from views.widgets import LABELS, Table, WineForm

COLOURS = {"low": style.BAD, "medium": "#b9770e", "high": style.GOOD}


class ClassifyView(ttk.Frame):
    def __init__(self, parent, controller, status):
        super().__init__(parent, padding=10)
        self.controller, self.status = controller, status
        left = ttk.Frame(self)
        left.pack(side="left", fill="y")
        self.form = WineForm(left)
        self.form.pack()
        self.form.fill(EXAMPLE_RED)
        ttk.Button(left, text="Grade this wine", style="Accent.TButton", command=self.grade).pack(fill="x", pady=(8, 2))
        ttk.Button(left, text="Example: a red wine", command=lambda: self.form.fill(EXAMPLE_RED)).pack(fill="x")
        right = ttk.Frame(self, padding=(14, 0, 0, 0))
        right.pack(side="left", fill="both", expand=True)
        self.answer = tk.Label(right, text="-", font="Big", fg=style.MUTED)
        self.answer.pack(anchor="w")
        self.why = ttk.Label(right, text="Fill the lab results and press Grade.", font="Large")
        self.why.pack(anchor="w", pady=(0, 8))
        self.table = Table(right, ["feature", "this wine", "1", "2", "3", "4", "5"],
                           [150, 80, 70, 70, 70, 70, 70], height=15)
        self.table.pack(fill="both", expand=True)

    def grade(self):
        try:
            reply = self.controller.grade(self.form.texts())
        except WineGraderError as e:
            self.answer.config(text="-", fg=style.MUTED)
            self.why.config(text="Fix the box named below and grade again.")
            self.table.show([])
            self.status(str(e), error=True)
            return
        self.show(reply)
        self.status(f"graded by model {reply['model_version']}")

    def show(self, reply):
        raise NotImplementedError("stage 7b")
