"""My last gradings, as the server remembers them."""
from tkinter import ttk

from ml.errors import WineGraderError
from views.widgets import Table


class HistoryView(ttk.Frame):
    def __init__(self, parent, controller, status):
        super().__init__(parent, padding=10)
        self.controller, self.status = controller, status
        ttk.Button(self, text="Refresh", command=self.refresh).pack(anchor="e")
        self.table = Table(self, ["when", "grade", "sure", "alcohol", "volatile acidity", "red", "model"],
                           [140, 70, 60, 70, 110, 50, 70], height=18)
        self.table.pack(fill="both", expand=True, pady=6)

    def refresh(self):
        try:
            rows = self.controller.history()
        except WineGraderError as e:
            self.status(str(e), error=True)
            return
        self.table.show([[r["at"], r["grade"], f"{r['confidence']:.0%}", r["wine"][10], r["wine"][1],
                          "yes" if r["wine"][11] else "no", r["model_version"]] for r in rows])
        self.status(f"{len(rows)} gradings")
