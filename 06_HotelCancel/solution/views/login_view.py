"""Login window of the reception app."""
import tkinter as tk
from tkinter import ttk

from views import style


class LoginView(ttk.Frame):
    def __init__(self, parent, on_login):
        super().__init__(parent, padding=20)
        self.on_login = on_login
        ttk.Label(self, text="Reception log in", font="Title").grid(row=0, columnspan=2, pady=10)
        ttk.Label(self, text="user").grid(row=1, column=0, sticky="w")
        self.name = tk.StringVar()
        ttk.Entry(self, textvariable=self.name).grid(row=1, column=1, pady=3)
        ttk.Label(self, text="password").grid(row=2, column=0, sticky="w")
        self.password = tk.StringVar()
        ttk.Entry(self, textvariable=self.password, show="*").grid(row=2, column=1, pady=3)
        ttk.Button(self, text="Log in", style="Accent.TButton", command=self.submit).grid(row=3, columnspan=2,
                                                                                          pady=8)
        self.message = ttk.Label(self, text="", foreground=style.BAD)
        self.message.grid(row=4, columnspan=2)

    def submit(self):
        self.on_login(self.name.get(), self.password.get())

    def show_error(self, text):
        self.message.config(text=text)
