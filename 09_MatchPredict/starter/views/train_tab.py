"""The Train tab: settings, the live loss curve, today's top 10, and deploy."""
import tkinter as tk
from tkinter import ttk

from controllers.match_client import ServerError
from views.widgets import Chart, Table


class TrainTab(ttk.Frame):
    def __init__(self, parent, controller, status, on_done):
        super().__init__(parent, padding=10)
        self.controller, self.status, self.on_done = controller, status, on_done
        self.rows = []
        form = ttk.LabelFrame(self, text="Settings", padding=8)
        form.pack(side="left", fill="y")
        self.k, self.h = tk.StringVar(value="40"), tk.StringVar(value="100")
        self.lr, self.imp = tk.StringVar(value="1.0"), tk.StringVar(value="same K")
        for i, (label, var, values) in enumerate([("K", self.k, ["20", "30", "40", "60", "80"]),
                                                  ("H (home)", self.h, ["0", "50", "100", "150"]),
                                                  ("learning rate", self.lr, ["0.1", "0.3", "1.0"]),
                                                  ("K kind", self.imp, ["same K", "K by importance"])]):
            ttk.Label(form, text=label).grid(row=i, column=0, sticky="w", pady=3)
            ttk.Combobox(form, textvariable=var, values=values, width=16).grid(row=i, column=1, pady=3)
        self.button = ttk.Button(form, text="Train", style="Accent.TButton", command=self.train)
        self.button.grid(row=4, columnspan=2, pady=8)
        self.top = Table(form, ["team", "rating"], [120, 70], height=10)
        self.top.grid(row=5, columnspan=2, pady=4)
        box = ttk.LabelFrame(form, text="Deploy to machine B", padding=6)
        box.grid(row=6, columnspan=2, sticky="we", pady=6)
        self.host, self.user = ttk.Entry(box, width=18), ttk.Entry(box, width=18)
        self.password = ttk.Entry(box, width=18, show="*")
        self.host.insert(0, controller.cfg.HOST)
        for i, (label, entry) in enumerate([("server", self.host), ("admin", self.user), ("password", self.password)]):
            ttk.Label(box, text=label).grid(row=i, column=0, sticky="w")
            entry.grid(row=i, column=1, pady=1)
        ttk.Button(box, text="Deploy", style="Accent.TButton", command=self.deploy).grid(row=3, columnspan=2,
                                                                                       pady=4)
        self.curve = Chart(self, (6.5, 4.5))
        self.curve.pack(side="left", fill="both", expand=True, padx=10)
        self.after(100, self.poll)

    def train(self):
        try:
            k, h, lr = float(self.k.get()), float(self.h.get()), float(self.lr.get())
        except ValueError:
            return self.status("K, H and the learning rate must be numbers", error=True)
        if k <= 0 or h < 0 or lr <= 0:
            return self.status("K and lr must be above 0, H 0 or more", error=True)
        self.rows = []
        self.button.state(["disabled"])
        self.status("training... (Elo over all the matches, then the softmax)")
        self.controller.start(k, h, self.imp.get(), lr)

    def poll(self):
        """The training thread talks to us only through the queue."""
        while not self.controller.q.empty():
            msg = self.controller.q.get()
            if msg[0] == "epoch":
                self.rows.append(msg[1:])
                continue
            self.button.state(["!disabled"])
            if msg[0] == "done":
                self.top.show([(t, round(r)) for t, r in msg[3]])
                self.status(f"done - validation log loss {msg[1]:.4f}, best epoch {msg[2]}. Bundle saved.")
                self.on_done()
            else:
                self.status("training failed: " + msg[1], error=True)
        if self.rows:
            ax = self.curve.ax
            ax.clear()
            ax.plot([r[0] for r in self.rows], [r[1] for r in self.rows], label="train")
            ax.plot([r[0] for r in self.rows], [r[2] for r in self.rows], label="validation")
            ax.set(xlabel="epoch", ylabel="log loss")
            ax.legend()
            self.curve.draw()
        self.after(200, self.poll)

    def deploy(self):
        try:
            version = self.controller.deploy(self.host.get(), self.user.get(), self.password.get())
            self.status(f"the server now runs {version}")
        except (ServerError, PermissionError, OSError) as e:
            self.status(f"deploy failed: {e}", error=True)
