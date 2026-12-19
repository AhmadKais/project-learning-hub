"""Reception computer: login, then the booking tab and the date tab."""
import tkinter as tk
from tkinter import messagebox, ttk

from controllers.reservations_controller import ServerError
from views import style
from views.booking_tab import BookingTab
from views.date_tab import DateTab
from views.login_view import LoginView


class ReservationsApp(tk.Tk):
    def __init__(self, controller):
        super().__init__()
        self.controller = controller
        self.title("HotelCancel - reception")
        self.geometry("1000x680")
        style.apply(self, "HotelCancel", "reception - which bookings may cancel?")
        self.status = style.status_bar(self)
        self.login_view = LoginView(self, self.login)
        self.login_view.pack(expand=True)
        self.protocol("WM_DELETE_WINDOW", self.quit_app)

    def call(self, fn, *args):
        try:
            return fn(*args)
        except (ServerError, OSError) as e:
            messagebox.showerror("Server", str(e))
            return None

    def login(self, name, password):
        try:
            self.controller.login(name, password)
        except (ServerError, OSError) as e:
            self.login_view.show_error(str(e))
            return
        self.login_view.destroy()
        tabs = ttk.Notebook(self)
        tabs.pack(fill="both", expand=True)
        self.booking_tab = BookingTab(tabs, self.score)
        self.date_tab = DateTab(tabs, self.load_day, self.export)
        tabs.add(self.booking_tab, text="Booking")
        tabs.add(self.date_tab, text="Arrival day")
        self.status.config(text=f"logged in: {name}")

    def score(self, booking):
        try:
            reply = self.controller.score(booking)
        except (ServerError, OSError) as e:
            self.booking_tab.show_error(str(e))
            return
        self.booking_tab.show(reply)

    def load_day(self, day):
        reply = self.call(self.controller.day, day)
        if reply:
            self.date_tab.show(reply)

    def export(self, rows, path):
        try:
            self.controller.export_csv(rows, path)
        except OSError as e:            # for example: the file is open in Excel
            messagebox.showerror("Export", str(e))
            return
        self.status.config(text=f"saved {len(rows)} bookings to {path}")

    def quit_app(self):
        self.controller.close()
        self.destroy()
