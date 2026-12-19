"""The Train tab: settings, live curves, the result, and deploy to machine B."""
import queue
from tkinter import messagebox, ttk

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from views import style


class TrainView(ttk.Frame):
    def __init__(self, master, controller, cfg, on_done):
        super().__init__(master, padding=10)
        self.controller, self.cfg, self.on_done = controller, cfg, on_done
        left = ttk.Frame(self)
        left.pack(side="left", fill="y", padx=(0, 10))
        self.fields = {}
        for label, value in (("k (components)", cfg.K), ("learning rate", cfg.LR), ("L2 (lam)", cfg.LAM)):
            ttk.Label(left, text=label).pack(anchor="w")
            self.fields[label] = ttk.Entry(left, width=12)
            self.fields[label].insert(0, str(value))
            self.fields[label].pack(anchor="w", pady=(0, 6))
        ttk.Label(left, text=f"patience {cfg.PATIENCE} · batch {cfg.BATCH}").pack(anchor="w")
        self.button = ttk.Button(left, text="Train", style="Accent.TButton", command=self.train)
        self.button.pack(anchor="w", pady=8)
        self.result = ttk.Label(left, text="", justify="left")
        self.result.pack(anchor="w", pady=8)
        box = ttk.LabelFrame(left, text="Deploy to the server", padding=6)
        box.pack(anchor="w", fill="x", pady=8)
        self.deploy_fields = {}
        for label, value in (("server", cfg.HOST), ("admin", "admin"), ("password", "")):
            ttk.Label(box, text=label).pack(anchor="w")
            self.deploy_fields[label] = ttk.Entry(box, width=18, show="*" if label == "password" else "")
            self.deploy_fields[label].insert(0, value)
            self.deploy_fields[label].pack(anchor="w")
        ttk.Button(box, text="Deploy", style="Accent.TButton", command=self.deploy).pack(anchor="w", pady=6)
        self.fig = Figure(figsize=(6.6, 4.4), dpi=90)
        self.loss_ax, self.acc_ax = self.fig.add_subplot(211), self.fig.add_subplot(212)
        self.canvas = FigureCanvasTkAgg(self.fig, master=self)
        self.canvas.get_tk_widget().pack(side="left", fill="both", expand=True)
        self.history = []
        self.after(200, self.poll)

    def train(self):
        try:
            k = int(self.fields["k (components)"].get())
            lr, lam = float(self.fields["learning rate"].get()), float(self.fields["L2 (lam)"].get())
        except ValueError:
            return messagebox.showerror("FaceID", "k must be a whole number, lr and lam numbers")
        self.history = []
        self.button.config(state="disabled")
        self.result.config(text="training...")
        self.controller.start_training(k, lr, lam)

    def draw(self):
        self.loss_ax.clear()
        self.acc_ax.clear()
        epochs = [h["epoch"] for h in self.history]
        self.loss_ax.plot(epochs, [h["train_loss"] for h in self.history], label="train loss")
        self.loss_ax.plot(epochs, [h["val_loss"] for h in self.history], label="validation loss")
        self.loss_ax.legend(fontsize=8)
        self.acc_ax.plot(epochs, [h["val_acc"] for h in self.history], color=style.CHART[2])
        self.acc_ax.set_ylabel("val accuracy")
        self.acc_ax.set_xlabel("epoch")
        self.canvas.draw_idle()

    def poll(self):
        try:
            while True:
                item = self.controller.q.get_nowait()
                if item[0] == "epoch":
                    self.history.append(item[1])
                elif item[0] == "done":
                    self.finished(item[1], item[2])
                else:
                    self.button.config(state="normal")
                    messagebox.showerror("FaceID", item[1])
        except queue.Empty:
            pass
        if self.history:
            self.draw()
        self.after(300, self.poll)

    def finished(self, meta, s):
        self.button.config(state="normal")
        best = "  ".join(f"k={r['k']}: {r['best_val_acc']:.3f}" for r in self.controller.compare_k())
        self.result.config(text=f"{meta['people']} people, {len(self.history)} epochs (best {meta['best_epoch']})\n"
                                f"validation accuracy {meta['val_acc']:.3f}\n"
                                f"strangers rejected {s['strangers_rejected']:.0%}, known accepted "
                                f"{s['known_accepted']:.0%}\nbest so far: {best}")
        self.on_done()

    def deploy(self):
        f = {k: e.get() for k, e in self.deploy_fields.items()}
        try:
            version = self.controller.deploy(f["server"], f["admin"], f["password"])
        except Exception as e:
            return messagebox.showerror("FaceID", f"deploy failed: {e}")
        messagebox.showinfo("FaceID", f"the server now uses {version}")
