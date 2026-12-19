"""Tab 2: retrain with the users' feedback, watch the loss, then deploy to the server."""
import tkinter as tk
from tkinter import ttk

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure


class TrainTab(ttk.Frame):
    def __init__(self, parent, presenter):
        super().__init__(parent, padding=10)
        self.p = presenter
        top = ttk.Frame(self)
        top.pack(fill="x")
        self.train_btn = ttk.Button(top, text="Retrain with feedback", style="Accent.TButton", command=self.start)
        self.train_btn.pack(side="left")
        ttk.Button(top, text="Deploy to the server", command=self.p.on_deploy).pack(side="left", padx=6)
        self.fig = Figure(figsize=(7, 3), dpi=90)
        self.ax = self.fig.add_subplot(111)
        self.canvas = FigureCanvasTkAgg(self.fig, master=self)
        self.canvas.get_tk_widget().pack(fill="both", expand=True, pady=6)
        self.log = tk.Text(self, height=10)
        self.log.pack(fill="both")
        self.history = []

    def write(self, text):
        self.log.insert("end", text + "\n")
        self.log.see("end")

    def start(self):
        self.history = []
        self.log.delete("1.0", "end")
        self.write("getting the feedback from the server and training...")
        self.train_btn.state(["disabled"])
        self.p.on_retrain()
        self.after(200, self.wait)

    def wait(self):
        if self.p.poll():
            self.after(200, self.wait)
        else:
            self.train_btn.state(["!disabled"])

    def show_epoch(self, epoch, logs):
        self.history.append(logs)
        self.ax.clear()
        self.ax.plot([h["train_loss"] for h in self.history], label="train loss")
        self.ax.plot([h["val_loss"] for h in self.history], label="validation loss")
        self.ax.set_xlabel("epoch (logistic regression)")
        self.ax.legend()
        self.canvas.draw()
        self.write(f"epoch {epoch:3d}  train {logs['train_loss']:.4f}  val {logs['val_loss']:.4f}"
                   f"  auc {logs['val_auc']:.3f}")

    def show_done(self, bundle, info, old):
        self.write(f"\nnew version {bundle.version}: {info['n_samples']} training messages,"
                   f" {info['n_feedback']} from feedback")
        for name, cv in bundle.metrics["cv"].items():
            before = old["cv"].get(name, {}).get("f1", [0])[0] if old else 0
            self.write(f"{name:12s} F1 {cv['f1'][0]:.3f} ± {cv['f1'][1]:.3f}   (now on the server:"
                       f" {before:.3f})")
        self.write("press 'Deploy to the server' to use it")
