"""Tab 1: type a booking and get its risk and three reasons."""
import tkinter as tk
from tkinter import ttk

from views.widgets import labeled_combo, labeled_entry

# the fields the reception fills every time
MAIN_CHOICES = {
    "hotel": ["City Hotel", "Resort Hotel"],
    "market_segment": ["Online TA", "Offline TA/TO", "Groups", "Direct", "Corporate"],
    "deposit_type": ["No Deposit", "Non Refund", "Refundable"],
}
MAIN_NUMBERS = {"lead_time": 30, "stays_in_weekend_nights": 1, "stays_in_week_nights": 2,
                "adults": 2, "children": 0, "adr": 100.0, "total_of_special_requests": 0}
# the rest have normal values and are hidden under "More details"
MORE_CHOICES = {
    "distribution_channel": ["TA/TO", "Direct", "Corporate", "GDS"],
    "customer_type": ["Transient", "Transient-Party", "Contract", "Group"],
    "meal": ["BB", "HB", "FB", "SC"],
    "reserved_room_type": ["A", "B", "C", "D", "E", "F", "G", "H", "L"],
}
MORE_NUMBERS = {"babies": 0, "is_repeated_guest": 0, "previous_cancellations": 0,
                "previous_bookings_not_canceled": 0, "days_in_waiting_list": 0, "agent": 9}
NUMBERS = list(MAIN_NUMBERS) + list(MORE_NUMBERS)


def add_fields(frame, choices, numbers, start):
    fields, row = {}, start
    for name, values in choices.items():
        fields[name] = labeled_combo(frame, row, name.replace("_", " "), values)
        row += 1
    for name, value in numbers.items():
        fields[name] = labeled_entry(frame, row, name.replace("_", " "), value)
        row += 1
    return fields, row


class BookingTab(ttk.Frame):
    def __init__(self, parent, on_score):
        super().__init__(parent, padding=8)
        self.on_score = on_score
        form = ttk.LabelFrame(self, text="Booking")
        form.pack(side="left", fill="y")
        self.vars = {"ref": labeled_entry(form, 0, "booking ref", "B-1001"),
                     "arrival_date": labeled_entry(form, 1, "arrival (YYYY-MM-DD)", "2017-07-15"),
                     "country": labeled_entry(form, 2, "country (3 letters)", "PRT")}
        fields, row = add_fields(form, MAIN_CHOICES, MAIN_NUMBERS, 3)
        self.vars.update(fields)
        self.more = ttk.Frame(form)
        fields, _ = add_fields(self.more, MORE_CHOICES, MORE_NUMBERS, 0)
        self.vars.update(fields)
        ttk.Button(form, text="Compute risk", command=self.submit).grid(row=row, columnspan=2,
                                                                        pady=6)
        self.more_btn = ttk.Button(form, text="More details ▾", command=self.toggle)
        self.more_btn.grid(row=row + 1, columnspan=2, pady=2)
        self.more_row = row + 2
        result = ttk.LabelFrame(self, text="Result")
        result.pack(side="left", fill="both", expand=True, padx=8)
        self.risk = ttk.Label(result, text="risk: -", font=("", 18, "bold"))
        self.risk.pack(pady=10)
        self.bar = ttk.Progressbar(result, length=250, maximum=100)
        self.bar.pack()
        ttk.Label(result, text="Why? (+ raises the risk, - lowers it)").pack(pady=(14, 2))
        self.reasons = tk.Listbox(result, height=4, width=40)
        self.reasons.pack()
        self.advice = ttk.Label(result, text="")
        self.advice.pack(pady=8)

    def toggle(self):
        if self.more.winfo_ismapped():
            self.more.grid_remove()
            self.more_btn.config(text="More details ▾")
        else:
            self.more.grid(row=self.more_row, columnspan=2)
            self.more_btn.config(text="Less details ▴")

    def booking(self):
        b = {k: v.get() for k, v in self.vars.items()}
        for name in NUMBERS:
            b[name] = float(b[name]) if name == "adr" else int(b[name])
        return b

    def submit(self):
        try:
            b = self.booking()
        except ValueError:
            self.risk.config(text="numbers only, please")
            return
        self.on_score(b)

    def show(self, reply):
        p = reply["cancel_prob"]
        color = "red" if reply["flag"] else ("orange" if p >= 0.5 else "green")
        self.risk.config(text=f"risk: {p:.2f}", foreground=color)
        self.bar["value"] = p * 100
        self.reasons.delete(0, "end")
        for r in reply["reasons"]:
            self.reasons.insert("end", r)
        self.advice.config(text="send a reminder or ask for a deposit" if reply["flag"] else "")

    def show_error(self, text):
        self.risk.config(text=text, foreground="red")
