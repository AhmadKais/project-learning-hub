"""Tab 1: check a message, see the verdict and why, mark it wrong; the history below."""
import tkinter as tk
from tkinter import filedialog, ttk

from view import style


class CheckTab(ttk.Frame):
    def __init__(self, parent, presenter):
        super().__init__(parent, padding=10)
        self.p = presenter
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)
        left = ttk.LabelFrame(self, text="Message", padding=6)
        left.grid(row=0, column=0, sticky="nsew")
        self.text = tk.Text(left, width=50, height=12, wrap="word", font="TkDefaultFont")
        self.text.pack(fill="both", expand=True, padx=4, pady=4)
        ttk.Button(left, text="Check", style="Accent.TButton",
                   command=lambda: self.p.on_check(self.text.get("1.0", "end"))).pack(side="left", padx=4, pady=4)
        ttk.Button(left, text="Load file...", command=self.load_file).pack(side="left")
        right = ttk.LabelFrame(self, text="Verdict", padding=6)
        right.grid(row=0, column=1, sticky="nsew", padx=8)
        self.verdict = ttk.Label(right, text="-", font="Big", foreground=style.MUTED)
        self.verdict.pack(pady=6)
        self.bar = ttk.Progressbar(right, length=260, maximum=100)
        self.bar.pack()
        self.details = ttk.Label(right, text="")
        self.details.pack(pady=4)
        ttk.Label(right, text="The words that decided (+ spam, - legitimate):").pack()
        self.reasons = tk.Listbox(right, height=5, width=36, font="TkFixedFont")
        self.reasons.pack(pady=2)
        self.sentence = ttk.Label(right, text="", wraplength=280)
        self.sentence.pack(pady=4)
        ttk.Button(right, text="The verdict is wrong", command=self.p.on_feedback).pack(pady=4)
        bottom = ttk.LabelFrame(self, text="History", padding=6)
        bottom.grid(row=1, column=0, columnspan=2, sticky="nsew", pady=8)
        self.only = tk.StringVar(value="all")
        box = ttk.Combobox(bottom, textvariable=self.only, values=["all", "spam", "ham"],
                           width=6, state="readonly")
        box.pack(anchor="w", padx=4, pady=2)
        box.bind("<<ComboboxSelected>>", lambda e: self.p.on_history(
            None if self.only.get() == "all" else self.only.get()))
        cols = ["id", "time", "verdict", "probability", "message"]
        self.table = ttk.Treeview(bottom, columns=cols, show="headings", height=7)
        for c, w in zip(cols, [40, 140, 70, 80, 420]):
            self.table.heading(c, text=c)
            self.table.column(c, width=w)
        self.table.pack(fill="both", expand=True)

    def load_file(self):
        path = filedialog.askopenfilename(filetypes=[("text", "*.txt *.eml"), ("all", "*")])
        if path:
            with open(path, encoding="utf-8", errors="replace") as f:
                self.text.delete("1.0", "end")
                self.text.insert("1.0", f.read())

    def show_verdict(self, r):
        spam = r["verdict"] == "spam"
        self.verdict.config(text="SPAM" if spam else "legitimate",
                            foreground=style.BAD if spam else style.GOOD)
        self.bar["value"] = r["probability"] * 100
        self.details.config(text=f"P(spam) {r['probability']:.2f} · threshold {r['threshold']}"
                                 f" · {r['model']} · {r['elapsed_ms']} ms")
        self.reasons.delete(0, "end")
        for reason in r["top_reasons"]:
            self.reasons.insert("end", f"{reason['token']:22s} {reason['weight']:+.2f}")
        self.sentence.config(text=r["explanation"])

    def show_history(self, rows):
        self.table.delete(*self.table.get_children())
        self.table.tag_configure("odd", background="#f1f2f9")
        for i, r in enumerate(rows):
            self.table.insert("", "end", tags=("odd",) if i % 2 else (),
                              values=[r["id"], r["scanned_at"], r["verdict"], f"{r['probability']:.2f}",
                                      r["body_excerpt"][:70].replace("\n", " ")])
