"""The top 10% of the customers by risk. Mark a customer as contacted, so nobody calls twice."""
from tkinter import filedialog, ttk

from controllers.credit_client import ServerError
from views.widgets import Table


class RiskTab(ttk.Frame):
    def __init__(self, parent, controller, status):
        super().__init__(parent, padding=10)
        self.controller, self.status = controller, status
        bar = ttk.Frame(self)
        bar.pack(fill="x", pady=(0, 6))
        ttk.Button(bar, text="Refresh", command=self.refresh).pack(side="left")
        ttk.Button(bar, text="I called this customer", command=self.mark).pack(side="left", padx=6)
        ttk.Button(bar, text="Export to CSV", command=self.export).pack(side="left")
        self.info = ttk.Label(bar, text="")
        self.info.pack(side="right")
        self.table = Table(self, ["customer", "risk", "reason 1", "reason 2", "reason 3", "called by", "when"],
                           [80, 60, 190, 190, 190, 80, 130], height=22)
        self.table.pack(fill="both", expand=True)

    def refresh(self):
        try:
            reply = self.controller.risk_list()
        except ServerError as e:
            return self.status(self.controller.message(e), error=True)
        self.table.show([(r["customer_ref"], f"{r['risk']:.0%}", *(r["reasons"] + ["", "", ""])[:3],
                          r["contacted_by"] or "", r["contacted_at"] or "") for r in reply["rows"]])
        self.info.config(text=f"{len(reply['rows'])} of {reply['customers']} customers, the riskiest first")

    def mark(self):
        chosen = self.table.tree.selection()
        if not chosen:
            return self.status("choose a customer in the list first", error=True)
        ref = self.table.tree.item(chosen[0])["values"][0]
        try:
            marked = self.controller.contacted(ref)
        except ServerError as e:
            return self.status(self.controller.message(e), error=True)
        self.status(f"{ref} marked as called" if marked else f"{ref} was already called by someone else")
        self.refresh()

    def export(self, path=None):
        path = path or filedialog.asksaveasfilename(defaultextension=".csv", initialfile="risk_list.csv")
        if not path:
            return
        try:
            n = self.controller.export(path)
        except (ServerError, OSError) as e:
            return self.status(f"export failed: {e}", error=True)
        self.status(f"{n} customers written to {path} - the server wrote this export in its log")
