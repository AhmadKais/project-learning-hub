"""The training station window (machine A): log in, then People | Train | Eigenfaces."""
import tkinter as tk
from tkinter import ttk

from views import style
from views.eigenfaces_view import EigenfacesView
from views.people_view import PeopleView
from views.train_view import TrainView
from views.widgets import LoginBox


class TrainerApp(tk.Tk):
    def __init__(self, controller, cfg):
        super().__init__()
        self.controller, self.cfg = controller, cfg
        self.title("FaceID - training station")
        self.geometry("1040x720")
        style.apply(self, "FaceID", "training station - machine A")
        self.status = style.status_bar(self, "only an admin can log in here")
        self.login = LoginBox(self, "Admin log in", self.try_login)
        self.login.pack(expand=True)

    def try_login(self, values):
        if not self.controller.login(values["name"], values["password"]):
            return "wrong name or password, or not an admin"
        self.login.destroy()
        tabs = ttk.Notebook(self)
        tabs.pack(fill="both", expand=True)
        self.people = PeopleView(tabs, self.controller)
        self.faces = EigenfacesView(tabs, self.controller)
        self.train = TrainView(tabs, self.controller, self.cfg, self.after_training)
        tabs.add(self.people, text="People")
        tabs.add(self.train, text="Train")
        tabs.add(self.faces, text="Eigenfaces")
        self.status.config(text=f"logged in as {values['name']}")
        return None

    def after_training(self):
        self.people.refresh()
        self.faces.refresh()
