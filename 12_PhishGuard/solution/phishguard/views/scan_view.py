"""Screen 1: scan one address. The address is shown as TEXT only - never as a link."""
import tkinter as tk
from tkinter import ttk

from phishguard.views import style


class ScanView(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, padding=10)
        self.c = controller
        top = ttk.Frame(self)
        top.pack(fill="x")
        ttk.Label(top, text="Address to check:").pack(side="left")
        self.url = tk.StringVar()
        entry = ttk.Entry(top, textvariable=self.url, width=70)
        entry.pack(side="left", padx=6)
        entry.bind("<Return>", lambda e: self.c.scan(self.url.get()))
        ttk.Button(top, text="Scan", style="Accent.TButton", command=lambda: self.c.scan(self.url.get())).pack(
            side="left")
        self.verdict = ttk.Label(self, text="", font="Big")
        self.verdict.pack(pady=(18, 4))
        self.bar = ttk.Progressbar(self, length=420, maximum=100)
        self.bar.pack()
        self.numbers = ttk.Label(self, text="")
        self.numbers.pack(pady=4)
        self.host = ttk.Label(self, text="", font="Large")
        self.host.pack(pady=4)
        box = ttk.LabelFrame(self, text="Why (the 3 features that pushed the most)", padding=8)
        box.pack(fill="x", pady=8)
        self.reasons = [ttk.Label(box, text="", font="TkFixedFont") for _ in range(3)]
        for r in self.reasons:
            r.pack(anchor="w")
        self.sentence = ttk.Label(self, text="", wraplength=620)
        self.sentence.pack(pady=4)
        buttons = ttk.Frame(self)
        buttons.pack(pady=6)
        ttk.Button(buttons, text="The verdict is correct",
                   command=lambda: self.c.feedback("correct")).pack(side="left", padx=4)
        ttk.Button(buttons, text="The verdict is wrong",
                   command=lambda: self.c.feedback("wrong")).pack(side="left", padx=4)

    def clear(self):
        self.verdict.config(text="")
        self.bar["value"] = 0
        for label in [self.numbers, self.host, self.sentence, *self.reasons]:
            label.config(text="")

    def show(self, r):
        bad = r["verdict"] == "suspicious"
        self.verdict.config(text="SUSPICIOUS" if bad else "looks legitimate",
                            foreground=style.BAD if bad else style.GOOD)
        self.bar["value"] = r["probability"] * 100
        self.numbers.config(text=f"risk {r['probability']:.0%}   ·   threshold {r['threshold']:.2f}"
                                 f"   ·   model {r['model_version']}   ·   {r['elapsed_ms']} ms")
        self.host.config(text=f"real site: {r['host']}")
        for label, reason in zip(self.reasons, r["reasons"]):
            sign = "+" if reason["contribution"] > 0 else "-"
            label.config(text=f"{sign} {reason['text']:62.62s} {reason['contribution']:+.2f}")
        self.sentence.config(text=r["sentence"])
