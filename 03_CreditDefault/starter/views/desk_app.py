"""The agent's application: log in, then the risk list and the customer screen."""
import tkinter as tk
from tkinter import ttk

from controllers.credit_client import ServerError
from views import style
from views.customer_tab import CustomerTab
from views.risk_tab import RiskTab


class DeskApp(tk.Tk):
    def __init__(self, controller):
        super().__init__()
        self.controller = controller
        self.title("CreditDefault - agent desk")
        self.geometry("1080x680")
        style.apply(self, "CreditDefault", "agent desk - who should we call this month?")
        self.bar = style.status_bar(self)
        self.tabs = None
        self.show_login()
        self.protocol("WM_DELETE_WINDOW", self.quit_app)

    def show_login(self):
        self.login = ttk.Frame(self, padding=40)
        self.login.pack(expand=True)
        ttk.Label(self.login, text="Log in", font="Title").grid(columnspan=2, pady=10)
        self.entries = []
        for i, (label, show) in enumerate([("server", ""), ("user name", ""), ("password", "*")]):
            ttk.Label(self.login, text=label + ":").grid(row=i + 1, column=0, sticky="e")
            e = ttk.Entry(self.login, width=28, show=show)
            e.grid(row=i + 1, column=1, pady=3)
            self.entries.append(e)
        self.entries[0].insert(0, self.controller.cfg.HOST)
        ttk.Button(self.login, text="Log in", style="Accent.TButton", command=self.connect).grid(
            row=4, columnspan=2, pady=10)
        self.entries[2].bind("<Return>", lambda e: self.connect())

    def status(self, text, error=False):
        self.bar.config(text=text, fg=style.BAD if error else style.TEXT)
        if error and self.tabs is not None and self.controller.client is None:     # logged out
            self.tabs.destroy()
            self.tabs = None
            self.show_login()

    def connect(self):
        try:
            role = self.controller.login(*(e.get() for e in self.entries))
        except ServerError as e:
            return self.status(self.controller.message(e), error=True)
        self.login.destroy()
        self.tabs = ttk.Notebook(self)
        self.tabs.pack(fill="both", expand=True)
        self.risk_tab = RiskTab(self.tabs, self.controller, self.status)
        self.customer_tab = CustomerTab(self.tabs, self.controller, self.status)
        self.tabs.add(self.risk_tab, text="Risk list")
        self.tabs.add(self.customer_tab, text="Score a customer")
        self.risk_tab.refresh()
        try:
            m = self.controller.model()
            self.status(f"logged in as {role} - model {m['model_version']} ({m['main']}), "
                        f"threshold {m['threshold']:.2f}")
        except ServerError as e:
            self.status(self.controller.message(e), error=True)

    def quit_app(self):
        self.controller.close()
        self.destroy()
