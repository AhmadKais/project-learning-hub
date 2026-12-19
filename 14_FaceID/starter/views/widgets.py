"""Small pieces both windows use: numpy picture -> Tk picture, and a login box."""
import base64
import tkinter as tk
from tkinter import ttk

import cv2
import numpy as np

from views import style


def to_photo(img, zoom=1):
    """A grey (h x w) or colour (h x w x 3, BGR) uint8 array as a Tk PhotoImage (through PNG)."""
    png = cv2.imencode(".png", np.asarray(img, np.uint8))[1].tobytes()
    photo = tk.PhotoImage(data=base64.b64encode(png))
    return photo.zoom(zoom) if zoom > 1 else photo


class LoginBox(ttk.Frame):
    """Name, password (and a server when `host` is given). on_login(values) returns an error text or None."""

    def __init__(self, master, title, on_login, host=None):
        super().__init__(master, padding=30)
        ttk.Label(self, text=title, font="Title").grid(columnspan=2, pady=(0, 14))
        self.fields = {}
        rows = [("server", host)] if host is not None else []
        for row, (label, value) in enumerate(rows + [("name", ""), ("password", "")], start=1):
            ttk.Label(self, text=label).grid(row=row, column=0, sticky="e", padx=6, pady=4)
            entry = ttk.Entry(self, width=26, show="*" if label == "password" else "")
            entry.insert(0, value)
            entry.grid(row=row, column=1, pady=4)
            self.fields[label] = entry
        self.message = ttk.Label(self, foreground=style.BAD)
        self.message.grid(row=9, columnspan=2, pady=6)
        ttk.Button(self, text="Log in", style="Accent.TButton", command=self.submit).grid(row=10, columnspan=2)
        self.on_login = on_login
        self.fields["password"].bind("<Return>", lambda e: self.submit())

    def submit(self):
        problem = self.on_login({k: e.get() for k, e in self.fields.items()})
        if problem:
            self.message.config(text=problem)
