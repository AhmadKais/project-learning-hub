"""Send a new wine with its tasting score. It waits for the admin before anything learns from it."""
from tkinter import ttk

from ml.errors import WineGraderError
from views.widgets import WineForm


class AddWineView(ttk.Frame):
    def __init__(self, parent, controller, status):
        super().__init__(parent, padding=10)
        self.controller, self.status = controller, status
        self.form = WineForm(self, "The new wine")
        self.form.grid(row=0, column=0, sticky="n")
        side = ttk.Frame(self, padding=(16, 4))
        side.grid(row=0, column=1, sticky="n")
        ttk.Label(side, text="tasting score (0-10):").grid(row=0, column=0, sticky="w")
        self.quality = ttk.Entry(side, width=6)
        self.quality.grid(row=0, column=1, sticky="w", padx=6)
        ttk.Button(side, text="Send for approval", style="Accent.TButton", command=self.send).grid(
            row=1, columnspan=2, sticky="we", pady=10)
        self.note = ttk.Label(side, text="A new wine is used for learning only after the admin approves it.",
                              wraplength=280)
        self.note.grid(row=2, columnspan=2, sticky="w")

    def send(self):
        try:
            reply = self.controller.add_wine(self.form.texts(), self.quality.get())
        except WineGraderError as e:
            self.status(str(e), error=True)
            return
        warn = " - most similar wines have another grade, the admin will check it" if reply["flagged"] else ""
        self.status(f"sent, waiting for approval (#{reply['pending_id']}){warn}")
