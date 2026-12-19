"""Machine A: the training station screen."""
import queue
import tkinter as tk
from tkinter import messagebox, ttk

from views import style
from views.widgets import LiveChart, labeled_combo, labeled_entry


class TrainView(tk.Tk):
    def __init__(self, controller):
        super().__init__()
        self.controller = controller
        self.title("HotelCancel - training station")
        self.geometry("1120x720")
        style.apply(self, "HotelCancel", "training station - machine A")
        self.status = style.status_bar(self, "ready")
        left = ttk.LabelFrame(self, text="Settings", padding=8)
        left.pack(side="left", fill="y", padx=10, pady=10)
        self.kind = labeled_combo(left, 0, "model", ["mlp", "logistic"])
        self.hidden = labeled_entry(left, 1, "hidden neurons", 32)
        self.lr = labeled_entry(left, 2, "learning rate", 0.02)
        self.epochs = labeled_entry(left, 3, "max epochs", 40)
        self.room = labeled_entry(left, 4, "empty room (€)", 100)
        self.comp = labeled_entry(left, 5, "guest without room (€)", 300)
        ttk.Button(left, text="Leak check", command=self.leak_check).grid(row=6, columnspan=2,
                                                                          sticky="we", pady=2)
        ttk.Button(left, text="Random vs time split", command=self.compare).grid(
            row=7, columnspan=2, sticky="we", pady=2)
        self.train_btn = ttk.Button(left, text="Train", style="Accent.TButton", command=self.train)
        self.train_btn.grid(row=8, columnspan=2, sticky="we", pady=2)
        ttk.Button(left, text="Export bundle", command=self.export).grid(row=9, columnspan=2,
                                                                         sticky="we", pady=2)
        right = ttk.Frame(self)
        right.pack(side="left", fill="both", expand=True, padx=(0, 10), pady=10)
        self.chart = LiveChart(right)
        self.chart.pack(fill="both", expand=True)
        self.log = tk.Text(right, height=12, width=80)
        self.log.pack(fill="both", pady=(8, 0))

    def write(self, text):
        self.log.insert("end", text + "\n")
        self.log.see("end")

    def leak_check(self):
        self.write("leak check (accuracy of one column alone, train years):")
        for col, score in self.controller.leak_check():
            mark = "  <-- leak!" if score > 0.98 else ""
            self.write(f"  {col:32s} {score:.3f}{mark}")

    def compare(self):
        self.write("training the same logistic model on two splits...")
        self.status.config(text="comparing splits...")
        self.controller.compare()
        self.after(200, self.poll)

    def train(self):
        try:
            args = (self.kind.get(), int(self.hidden.get()), float(self.lr.get()),
                    int(self.epochs.get()), float(self.room.get()), float(self.comp.get()))
        except ValueError:
            messagebox.showerror("Settings", "please write numbers only")
            return
        self.chart.clear()
        self.train_btn.state(["disabled"])
        self.status.config(text="training...")
        self.controller.start(*args)
        self.after(200, self.poll)

    def poll(self):
        try:
            while True:
                item = self.controller.q.get_nowait()
                if item[0] == "epoch":
                    _, epoch, logs = item
                    self.chart.add(epoch, logs)
                    self.write(f"epoch {epoch:2d}  train {logs['train_loss']:.4f}  "
                               f"val {logs['val_loss']:.4f}  auc {logs['val_auc']:.3f}")
                elif item[0] == "compare":
                    for name, m in item[1].items():
                        self.write(f"  {name:6s} split: acc {m['acc']:.3f}  auc {m['auc']:.3f}")
                    self.write("  the random split looks better, but only the time split is honest")
                    self.status.config(text="ready")
                    return
                else:
                    self.finished(item)
                    return
        except queue.Empty:
            pass
        self.after(200, self.poll)

    def finished(self, item):
        self.train_btn.state(["!disabled"])
        if item[0] == "error":
            self.status.config(text="error: " + item[1])
            return
        r = item[1]
        t, rule = r["test"], r["rule"]
        self.write(f"test (Apr-Aug 2017): acc {t['acc']:.3f}  auc {t['auc']:.3f}  f1 {t['f1']:.3f}")
        self.write(f"simple rule: acc {rule['acc']:.3f}   nobody cancels: acc {r['nobody']:.3f}")
        self.write(f"threshold by cost: {r['threshold']}")
        for hotel, h in r["by_hotel"].items():
            self.write(f"  {hotel:12s} {h['n']:6,} bookings  auc {h['auc']:.3f}  "
                       f"cancel rate {h['rate']:.1%}")
        self.status.config(text=f"done - best epoch {r['best_epoch']}, threshold {r['threshold']}")

    def export(self):
        folder = self.controller.export()
        if folder is None:
            messagebox.showinfo("Export", "train a model first")
        else:
            self.write(f"saved {folder} - copy it to machine B (scp -r {folder} ...)")
