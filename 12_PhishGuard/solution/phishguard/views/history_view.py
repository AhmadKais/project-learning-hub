"""Screen 2: the scans saved on the server, feedback, delete and export."""
from tkinter import filedialog, messagebox, ttk

COLUMNS = [("id", 50), ("scanned_at", 150), ("verdict", 90), ("probability", 80),
           ("user_feedback", 100), ("url", 520)]


class HistoryView(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, padding=10)
        self.c = controller
        self.rows = []
        top = ttk.Frame(self)
        top.pack(fill="x")
        ttk.Button(top, text="Refresh", style="Accent.TButton", command=self.c.load_history).pack(side="left")
        ttk.Button(top, text="Export CSV...", command=self.export).pack(side="left", padx=6)
        ttk.Button(top, text="Delete history", command=self.delete).pack(side="left")
        self.table = ttk.Treeview(self, columns=[c for c, _ in COLUMNS], show="headings", height=18)
        for name, width in COLUMNS:
            self.table.heading(name, text=name)
            self.table.column(name, width=width)
        self.table.pack(fill="both", expand=True, pady=8)

    def show(self, rows):
        self.rows = rows
        self.table.delete(*self.table.get_children())
        self.table.tag_configure("odd", background="#f1f3f6")
        self.table.tag_configure("bad", foreground="#c0392b")
        for i, r in enumerate(rows):
            tags = ("odd",) * (i % 2) + ("bad",) * (r["verdict"] == "suspicious")
            self.table.insert("", "end", tags=tags, values=[r["id"], r["scanned_at"], r["verdict"],
                                                            f"{r['probability']:.2f}", r["user_feedback"] or "",
                                                            r["url"]])

    def export(self):
        if not messagebox.askokcancel("Export", "The addresses may contain private data "
                                      "(names, tokens). Keep the file safe. Continue?"):
            return
        path = filedialog.asksaveasfilename(defaultextension=".csv")
        if path:
            try:
                n = self.c.export_csv(path, self.rows)
            except OSError as e:
                return messagebox.showerror("Export", f"cannot write the file: {e}")
            messagebox.showinfo("Export", f"{n} scans written")

    def delete(self):
        if messagebox.askyesno("Delete", "Delete all the scans on the server?"):
            self.c.delete_history()
