"""The entry station (the operator): log in to the server, take or load a photo, see the answer."""
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, ttk

import cv2
import numpy as np

from views import style
from views.widgets import LoginBox, to_photo

WORDS = {"unknown": ("Unknown person", "#b26a00"), "not_a_face": ("Not a face", style.BAD)}


class CameraApp(tk.Tk):
    def __init__(self, controller, cfg):
        super().__init__()
        self.controller, self.cfg = controller, cfg
        self.title("FaceID - entry station")
        self.geometry("920x620")
        style.apply(self, "FaceID", "entry station - who is at the door?")
        self.login = LoginBox(self, "Operator log in", self.try_login, host=cfg.HOST)
        self.login.pack(expand=True)
        self.protocol("WM_DELETE_WINDOW", self.quit_app)

    def try_login(self, values):
        try:
            role, model = self.controller.connect(values["server"], values["name"], values["password"])
        except Exception as e:
            return f"could not log in: {e}"
        self.login.destroy()
        self.build(values["server"], model)
        return None

    def build(self, host, model):
        text = f"connected to {host} (TLS) · model {model['version']} · k={model['k']} · {model['people']} people"
        style.status_bar(self, text)
        left = ttk.LabelFrame(self, text="Camera", padding=8)
        left.pack(side="left", fill="both", padx=10, pady=10)
        self.preview = ttk.Label(left, text="no camera - use Load file", width=40, anchor="center")
        self.preview.pack(pady=6)
        buttons = ttk.Frame(left)
        buttons.pack()
        ttk.Button(buttons, text="Take photo", style="Accent.TButton", command=self.take).pack(side="left", padx=4)
        ttk.Button(buttons, text="Load file...", command=self.load).pack(side="left", padx=4)
        right = ttk.LabelFrame(self, text="Result", padding=10)
        right.pack(side="left", fill="both", expand=True, padx=10, pady=10)
        self.answer = ttk.Label(right, text="-", font="Big", foreground=style.MUTED)
        self.answer.pack(anchor="w")
        self.bar = ttk.Progressbar(right, length=280, maximum=1.0)
        self.bar.pack(anchor="w", pady=4)
        self.details = ttk.Label(right, text="", justify="left", foreground=style.MUTED, font="Large")
        self.details.pack(anchor="w", pady=4)
        ttk.Label(right, text="How the model sees the face (rebuilt from k numbers):").pack(anchor="w", pady=(12, 2))
        self.recon = ttk.Label(right)
        self.recon.pack(anchor="w")
        if self.controller.open_camera():
            self.live()

    def live(self):
        frame = self.controller.frame()
        if frame is not None:
            self.show_sent(frame)
        self.after(100, self.live)

    def show_sent(self, image):
        h, w = image.shape[:2]
        scale = 260 / max(h, w)
        small = cv2.resize(image, (int(w * scale), int(h * scale)))
        self.preview_photo = to_photo(small)
        self.preview.config(image=self.preview_photo, text="")

    def take(self):
        frame = self.controller.frame()
        if frame is None:
            return self.show_error("no camera - use Load file")
        self.run(lambda: self.controller.identify_frame(frame))

    def load(self):
        path = filedialog.askopenfilename(filetypes=[("JPEG", "*.jpg *.jpeg")], initialdir=self.cfg.SAMPLES)
        if not path:
            return
        image = cv2.imdecode(np.frombuffer(Path(path).read_bytes(), np.uint8), cv2.IMREAD_COLOR)
        if image is not None:
            self.show_sent(image)
        self.run(lambda: self.controller.identify_file(path))

    def run(self, ask):
        try:
            self.show(ask())
        except Exception as e:
            self.show_error(str(e))

    def show(self, a):
        text, colour = WORDS.get(a["result"], (a["result"], style.GOOD))
        self.answer.config(text=text, foreground=colour)
        self.bar["value"] = a["confidence"]
        if "reason" in a:
            self.details.config(text=a["reason"])
        else:
            self.details.config(text=f"confidence {a['confidence']:.2f} (needs {a['t_prob']:.2f})\n"
                                     f"reconstruction error {a['recon_error']:.4f} (a face is under "
                                     f"{a['t_face']:.4f})")
        if "recon" in a:
            self.recon_photo = to_photo(a["recon"], zoom=3)
            self.recon.config(image=self.recon_photo)
        else:
            self.recon.config(image="")

    def show_error(self, text):
        self.answer.config(text="Error", foreground=style.BAD)
        self.details.config(text=text)

    def quit_app(self):
        self.controller.close()
        self.destroy()
