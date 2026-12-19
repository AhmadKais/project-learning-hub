"""The look of all the windows in one place: colours, fonts, the ttk theme and the charts."""
import tkinter as tk
from tkinter import font, ttk

import matplotlib

# a bank: dark blue, white cards, red = call the customer, green = no call needed
MAIN, DARK, LIGHT = "#1f4e8c", "#163a69", "#e3eaf5"
BG, CARD, TEXT, MUTED, LINE = "#f3f5f9", "#ffffff", "#1f2933", "#6b7280", "#cfd7e3"
GOOD, BAD = "#1e8449", "#b03a2e"
CHART = ["#1f4e8c", "#d35400", "#1e8449", "#8e44ad"]


def fonts(root):
    base = font.nametofont("TkDefaultFont")
    base.configure(size=10)
    font.nametofont("TkTextFont").configure(size=10)
    font.nametofont("TkFixedFont").configure(size=10)
    family = base.actual("family")
    root.fonts = [font.Font(root, name=name, family=family, size=size, weight=weight)   # kept, or Tk forgets them
                  for name, size, weight in [("Title", 15, "bold"), ("Big", 26, "bold"), ("Bold", 10, "bold"),
                                             ("Large", 12, "normal")]]


def theme(root):
    s = ttk.Style(root)
    s.theme_use("clam")
    s.configure(".", background=BG, foreground=TEXT, bordercolor=LINE, lightcolor=BG, darkcolor=LINE,
                troughcolor=LIGHT, focuscolor=MAIN, selectbackground=MAIN)
    s.configure("TLabelframe", background=BG, bordercolor=LINE)
    s.configure("TLabelframe.Label", background=BG, foreground=MAIN, font="Bold")
    s.configure("TButton", padding=(10, 4), background="#e4e8ef")
    s.map("TButton", background=[("disabled", "#eef0f3"), ("active", "#d3dae5")])
    s.configure("Accent.TButton", background=MAIN, foreground="white", bordercolor=DARK)
    s.map("Accent.TButton", background=[("disabled", "#a3a9b3"), ("active", DARK)])
    s.configure("TNotebook", background=BG, borderwidth=0, tabmargins=(10, 8, 10, 0))
    s.configure("TNotebook.Tab", padding=(16, 6), background=LIGHT, foreground=MUTED)
    s.map("TNotebook.Tab", background=[("selected", BG)], foreground=[("selected", MAIN)])
    s.configure("Treeview", rowheight=24, background=CARD, fieldbackground=CARD)
    s.map("Treeview", background=[("selected", MAIN)], foreground=[("selected", "white")])
    s.configure("Treeview.Heading", background=MAIN, foreground="white", font="Bold", relief="flat")
    s.map("Treeview.Heading", background=[("active", DARK)])
    s.configure("TEntry", padding=4)
    s.configure("TCombobox", padding=3)
    s.map("TCombobox", fieldbackground=[("readonly", CARD)], selectbackground=[("readonly", CARD)],
          selectforeground=[("readonly", TEXT)])
    s.configure("TProgressbar", background=MAIN, troughcolor=LIGHT, bordercolor=LINE)


def plain_tk(root):
    """Plain tk widgets (Entry, Text, Label...) do not use the ttk theme - give them the same colours."""
    for key, value in [("*Label.background", BG), ("*Frame.background", BG), ("*Entry.relief", "flat"),
                       ("*Entry.highlightThickness", 1), ("*Entry.highlightBackground", LINE),
                       ("*Entry.highlightColor", MAIN), ("*Text.relief", "flat"), ("*Text.highlightThickness", 1),
                       ("*Text.highlightBackground", LINE), ("*Text.padX", 6), ("*Text.padY", 4),
                       ("*Listbox.relief", "flat"), ("*Listbox.highlightThickness", 1)]:
        root.option_add(key, value)


def charts():
    matplotlib.rcParams.update({
        "axes.prop_cycle": matplotlib.cycler(color=CHART), "axes.spines.top": False,
        "axes.spines.right": False, "axes.edgecolor": "#9aa5b1", "axes.grid": True, "grid.color": "#e6eaf0",
        "axes.titlesize": 10, "axes.titleweight": "bold", "axes.labelcolor": TEXT, "font.size": 9,
        "legend.frameon": False, "figure.facecolor": CARD, "axes.axisbelow": True})


def apply(root, title, subtitle=""):
    """Call once, right after the window is made: theme, fonts and the coloured header on top."""
    root.configure(bg=BG)
    fonts(root)
    theme(root)
    plain_tk(root)
    charts()
    bar = tk.Frame(root, bg=MAIN, padx=14, pady=8)
    bar.pack(side="top", fill="x")
    tk.Label(bar, text=title, font="Title", bg=MAIN, fg="white").pack(side="left")
    tk.Label(bar, text=subtitle, bg=MAIN, fg=LIGHT).pack(side="left", padx=12, pady=(4, 0))


def status_bar(root, text=""):
    bar = tk.Label(root, text=text, anchor="w", padx=10, pady=4, bg=LIGHT, fg=TEXT)
    bar.pack(side="bottom", fill="x")
    return bar
