"""Type a customer's numbers (or load an example), and see the risk with three reasons."""
import tkinter as tk
from tkinter import ttk

from controllers.credit_client import ServerError
from views import style

MONTHS = ["now", "1 month ago", "2 months ago", "3 months ago", "4 months ago", "5 months ago"]
EXAMPLE = {"LIMIT_BAL": 50000, "SEX": 1, "EDUCATION": 2, "MARRIAGE": 2, "AGE": 31,
           "PAY_0": 2, "PAY_2": 2, "PAY_3": 0, "PAY_4": 0, "PAY_5": 0, "PAY_6": 0,
           "BILL_AMT1": 48200, "BILL_AMT2": 47100, "BILL_AMT3": 45900, "BILL_AMT4": 30500, "BILL_AMT5": 29800,
           "BILL_AMT6": 29100, "PAY_AMT1": 0, "PAY_AMT2": 1000, "PAY_AMT3": 1500, "PAY_AMT4": 1200,
           "PAY_AMT5": 1100, "PAY_AMT6": 1000}


class CustomerTab(ttk.Frame):
    def __init__(self, parent, controller, status):
        super().__init__(parent, padding=10)
        self.controller, self.status = controller, status
        cfg = controller.cfg
        self.entries = {}
        top = ttk.LabelFrame(self, text="The customer", padding=8)
        top.pack(side="left", fill="y")
        for i, (field, label) in enumerate([("customer_ref", "customer (C + number)"), ("LIMIT_BAL", "credit limit"),
                                            ("SEX", "sex (1 male, 2 female)"),
                                            ("EDUCATION", "education (1-3, 0 other)"),
                                            ("MARRIAGE", "marriage (1, 2, 0 other)"), ("AGE", "age")]):
            ttk.Label(top, text=label).grid(row=i, column=0, sticky="w", padx=(0, 6))
            self.entries[field] = tk.Entry(top, width=12)
            self.entries[field].grid(row=i, column=1, columnspan=2, pady=1, sticky="w")
        for col, title in enumerate(["months late (-2..9)", "bill", "paid"]):
            ttk.Label(top, text=title).grid(row=7, column=col + 1)
        for m, when in enumerate(MONTHS):
            ttk.Label(top, text=when).grid(row=8 + m, column=0, sticky="w")
            for col, field in enumerate([cfg.PAY_COLS[m], cfg.BILL_COLS[m], cfg.PAID_COLS[m]]):
                self.entries[field] = tk.Entry(top, width=10)
                self.entries[field].grid(row=8 + m, column=col + 1, padx=2, pady=1)
        row = ttk.Frame(top)
        row.grid(row=15, columnspan=4, pady=8)
        ttk.Button(row, text="Example", command=self.example).pack(side="left")
        ttk.Button(row, text="Score", style="Accent.TButton", command=self.score).pack(side="left", padx=6)
        right = ttk.Frame(self, padding=(20, 0))
        right.pack(side="left", fill="both", expand=True)
        self.risk = ttk.Label(right, text="", font="Big")
        self.risk.pack(anchor="w", pady=(10, 0))
        self.decision = ttk.Label(right, text="", font="Title")
        self.decision.pack(anchor="w")
        self.reasons = ttk.Label(right, text="", font="Large", justify="left")
        self.reasons.pack(anchor="w", pady=12)

    def example(self):
        for field, entry in self.entries.items():
            entry.delete(0, "end")
            entry.insert(0, str(EXAMPLE.get(field, "C00042")))

    def score(self):
        for entry in self.entries.values():
            entry.config(bg="white")
        texts = {f: e.get() for f, e in self.entries.items()}
        try:
            answer = self.controller.score(texts, texts["customer_ref"])
        except ServerError as e:
            for widget in (self.risk, self.decision, self.reasons):
                widget.config(text="")
            if e.field in self.entries:
                self.entries[e.field].config(bg="#f5b7b1")     # the bad box in red
            return self.status(self.controller.message(e), error=True)
        self.risk.config(text=f"risk {answer['risk']:.0%}", foreground=style.BAD if answer["call"] else style.GOOD)
        self.decision.config(text="call this customer" if answer["call"] else "no call needed")
        self.reasons.config(text="Why:\n" + "\n".join(f"  - {r}" for r in answer["reasons"]))
        saved = " and saved to the risk list" if texts["customer_ref"].strip() else ""
        self.status(f"scored with model {answer['model_version']}{saved}")
