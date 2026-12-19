"""The People tab: who the system knows, with consent - add and delete."""
import tkinter as tk
from tkinter import filedialog, messagebox, ttk


class PeopleView(ttk.Frame):
    def __init__(self, master, controller):
        super().__init__(master, padding=10)
        self.controller = controller
        cols = ("name", "source", "photos", "consent", "accuracy")
        self.table = ttk.Treeview(self, columns=cols, show="headings", height=16)
        for c, w in zip(cols, (140, 100, 70, 120, 140)):
            self.table.heading(c, text="validation accuracy" if c == "accuracy" else c)
            self.table.column(c, width=w)
        self.table.pack(fill="both", expand=True)
        add = ttk.LabelFrame(self, text="Add a person (10 photos, signed consent only)", padding=8)
        add.pack(fill="x", pady=8)
        ttk.Label(add, text="name").pack(side="left")
        self.name = ttk.Entry(add, width=16)
        self.name.pack(side="left", padx=6)
        self.consent = tk.BooleanVar()
        ttk.Checkbutton(add, text="the consent form is signed", variable=self.consent,
                        command=self.update_buttons).pack(side="left", padx=6)
        self.files_button = ttk.Button(add, text="Choose 10 photos...", command=self.add_files)
        self.files_button.pack(side="left", padx=4)
        self.camera_button = ttk.Button(add, text="Take 10 photos", command=self.add_camera)
        self.camera_button.pack(side="left", padx=4)
        ttk.Button(self, text="Delete the selected person", command=self.delete).pack(anchor="w")
        self.update_buttons()
        self.refresh()

    def update_buttons(self):
        state = "normal" if self.consent.get() else "disabled"  # no photos without consent
        self.files_button.config(state=state)
        self.camera_button.config(state=state)

    def refresh(self):
        self.table.delete(*self.table.get_children())
        self.table.tag_configure("odd", background="#eef5f7")
        for i, r in enumerate(self.controller.people_rows()):
            acc = "-" if r["accuracy"] is None else f"{r['accuracy']:.0%}"
            self.table.insert("", "end", values=(r["name"], r["source"], r["photos"], r["consent_date"] or "-", acc),
                              tags=("odd",) if i % 2 else ())

    def add(self, get_faces):
        try:
            self.controller.add_person(self.name.get(), self.consent.get(), get_faces())
        except Exception as e:
            return messagebox.showerror("FaceID", str(e))
        self.refresh()
        messagebox.showinfo("FaceID", "Added. Train again so the model knows the new person.")

    def add_files(self):
        paths = filedialog.askopenfilenames(filetypes=[("JPEG", "*.jpg *.jpeg")])
        if paths:
            self.add(lambda: self.controller.faces_from_files(paths))

    def add_camera(self):
        self.add(self.controller.faces_from_camera)

    def delete(self):
        chosen = self.table.selection()
        if not chosen:
            return
        name, source = self.table.item(chosen[0])["values"][:2]
        if source == "olivetti":
            return messagebox.showinfo("FaceID", "The Olivetti people are part of the dataset.")
        if messagebox.askyesno("FaceID", f"Delete {name} and all the photos?"):
            self.controller.delete_person(name)
            self.refresh()
