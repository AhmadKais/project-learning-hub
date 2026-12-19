"""The Train tab: settings, live loss and AUC of both models, the result, and deploy."""
import tkinter as tk
from tkinter import ttk

from controllers.credit_client import ServerError
from views import style
from views.widgets import Chart

COLORS = {"logistic": style.CHART[0], "network": style.CHART[1]}


class TrainTab(ttk.Frame):
    def __init__(self, parent, controller, status, on_done):
        super().__init__(parent, padding=10)
        self.controller, self.status, self.on_done = controller, status, on_done
        self.rows = {"logistic": [], "network": []}
        form = ttk.LabelFrame(self, text="Settings", padding=8)
        form.pack(side="left", fill="y")
        cfg = controller.cfg
        self.trend, self.sensitive = tk.BooleanVar(value=cfg.TREND), tk.BooleanVar(value=cfg.USE_SENSITIVE)
        ttk.Checkbutton(form, text="trend features", variable=self.trend).grid(row=0, columnspan=2, sticky="w")
        ttk.Checkbutton(form, text="use sex, age, marriage", variable=self.sensitive).grid(row=1, columnspan=2,
                                                                                         sticky="w")
        self.vars = {}
        for i, (key, label, value, values) in enumerate([
                ("lr", "logistic lr", cfg.LR, cfg.LRS), ("lam", "logistic lambda", cfg.LAMBDA, cfg.LAMBDAS),
                ("hidden", "hidden neurons", cfg.HIDDEN_SIZE, cfg.HIDDEN), ("net_lr", "network lr", cfg.NET_LR,
                                                                            cfg.NET_LRS)]):
            ttk.Label(form, text=label).grid(row=i + 2, column=0, sticky="w", pady=3)
            self.vars[key] = tk.StringVar(value=str(value))
            ttk.Combobox(form, textvariable=self.vars[key], values=values, width=8).grid(row=i + 2, column=1)
        self.button = ttk.Button(form, text="Train both", style="Accent.TButton", command=self.train)
        self.button.grid(row=6, columnspan=2, pady=8)
        self.result = ttk.Label(form, text="", justify="left")
        self.result.grid(row=7, columnspan=2, sticky="w")
        box = ttk.LabelFrame(form, text="Deploy to machine B", padding=6)
        box.grid(row=8, columnspan=2, sticky="we", pady=6)
        self.host, self.user = ttk.Entry(box, width=16), ttk.Entry(box, width=16)
        self.password = ttk.Entry(box, width=16, show="*")
        self.host.insert(0, cfg.HOST)
        rows = [("server", self.host), ("manager", self.user), ("password", self.password)]
        for i, (label, entry) in enumerate(rows):
            ttk.Label(box, text=label).grid(row=i, column=0, sticky="w")
            entry.grid(row=i, column=1, pady=1)
        ttk.Button(box, text="Deploy", style="Accent.TButton", command=self.deploy).grid(row=3, columnspan=2,
                                                                                       pady=4)
        self.chart = Chart(self, (7, 4.6))
        self.chart.pack(side="left", fill="both", expand=True, padx=10)
        self.chart.fig.clear()          # two charts instead of one: the loss above, the AUC below
        self.loss_ax, self.auc_ax = self.chart.fig.add_subplot(2, 1, 1), self.chart.fig.add_subplot(2, 1, 2)
        self.after(100, self.poll)

    def settings(self):
        s = {"trend": self.trend.get(), "sensitive": self.sensitive.get()}
        for key, var in self.vars.items():
            s[key] = int(var.get()) if key == "hidden" else float(var.get())
        if s["lr"] <= 0 or s["net_lr"] <= 0 or s["lam"] < 0 or not 1 <= s["hidden"] <= 256:
            raise ValueError
        return s

    def train(self):
        try:
            settings = self.settings()
        except ValueError:
            return self.status("the rates must be above 0, lambda 0 or more, hidden 1..256", error=True)
        self.rows = {"logistic": [], "network": []}
        self.button.state(["disabled"])
        self.status("training the logistic regression, then the network...")
        self.controller.start(settings)

    def draw(self):
        for ax, key in ((self.loss_ax, "loss"), (self.auc_ax, "auc")):
            ax.clear()
            for model, rows in self.rows.items():
                if rows:
                    ax.plot([r[0] for r in rows], [r[1]["val_" + key] for r in rows], color=COLORS[model],
                            label=f"{model} validation")
                    ax.plot([r[0] for r in rows], [r[1]["train_" + key] for r in rows], color=COLORS[model],
                            linestyle=":", label=f"{model} train")
            ax.set_ylabel(key)
        self.auc_ax.set_xlabel("epoch")
        self.loss_ax.legend(fontsize=7)
        self.chart.draw()

    def poll(self):
        """The training thread talks to us only through the queue."""
        changed = False
        while not self.controller.q.empty():
            msg = self.controller.q.get()
            if msg[0] == "epoch":
                self.rows[msg[1]].append((msg[2], msg[3]))
                changed = True
                continue
            self.button.state(["!disabled"])
            if msg[0] == "done":
                val, main, t, r = msg[1:]
                self.result.config(text=f"validation AUC\n  logistic {val['logistic']:.4f}\n  network  "
                                        f"{val['network']:.4f}\nmain model: {main}\nthreshold {t:.2f}\n"
                                        f"precision {r['precision']:.1%}\nrecall {r['recall']:.1%}")
                self.status("done - the bundle is saved in bundles/current")
                self.on_done()
            else:
                self.status("training failed: " + msg[1], error=True)
        if changed:
            self.draw()
        self.after(300, self.poll)

    def deploy(self):
        try:
            version = self.controller.deploy(self.host.get(), self.user.get(), self.password.get())
            self.status(f"the server now runs {version}")
        except (ServerError, PermissionError, OSError) as e:
            self.status(f"deploy failed: {e}", error=True)
