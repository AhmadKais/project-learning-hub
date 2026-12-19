"""The training station (machine A): people, a training run in a thread, eigenfaces, deploy."""
import queue
import threading
import time
from pathlib import Path

import cv2

from controllers.id_client import IdClient
from controllers.training import run_training, validation_by_person
from data_access.people_store import PeopleStore
from data_access.repositories import PeopleRepository, RunRepository, UserRepository
from ml.bundle import Bundle
from ml.callbacks import Callback
from ml.cropper import FaceCropper, ImageError, NoFace
from server.auth import check_password


class LiveChart(Callback):
    """Sends every epoch to the screen through a queue (tkinter is not thread safe)."""

    def __init__(self, q):
        self.q = q

    def on_epoch_end(self, epoch, logs, model):
        self.q.put(("epoch", logs))


class TrainController:
    def __init__(self, cfg, db):
        self.cfg, self.db = cfg, db
        self.people = PeopleRepository(db)
        self.runs = RunRepository(db)
        self.store = PeopleStore(self.people, cfg.CONSENTED)
        self.cropper = FaceCropper(cfg.SIZE, cfg.MAX_IMAGE)
        self.q = queue.Queue()
        self.user = None
        self.accuracy = {}
        self.bundle = Bundle.load(cfg.BUNDLE_DIR) if (cfg.BUNDLE_DIR / "meta.json").exists() else None

    def login(self, name, password):
        user = UserRepository(self.db).get(name)
        if not check_password(user, password) or user["role"] != "admin":
            return False
        self.user = user
        return True

    def people_rows(self):
        return [dict(r, accuracy=self.accuracy.get(r["name"])) for r in self.people.all()]

    def faces_from_files(self, paths):
        faces = []
        for path in paths:
            try:
                faces.append(self.cropper.cut(self.cropper.decode(Path(path).read_bytes())))
            except (ImageError, NoFace) as e:
                raise ValueError(f"{Path(path).name}: {e}")
        return faces

    def faces_from_camera(self, count=10, tries=60):
        camera = cv2.VideoCapture(0)
        if not camera.isOpened():
            raise ValueError("no camera was found")
        faces = []
        try:
            while len(faces) < count and tries > 0:
                ok, frame = camera.read()
                tries -= 1
                if ok:
                    try:
                        faces.append(self.cropper.cut(cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)))
                        time.sleep(0.3)  # a little different each time
                    except NoFace:
                        pass
        finally:
            camera.release()
        if len(faces) < count:
            raise ValueError(f"only {len(faces)} photos had a face - try again in better light")
        return faces

    def add_person(self, name, consent, faces):
        self.store.add(name.strip().lower(), consent, faces)

    def delete_person(self, name):
        self.store.delete(name)

    def start_training(self, k, lr, lam):
        def work():
            try:
                bundle, history, s = run_training(self.cfg, self.db, k, lr, lam, [LiveChart(self.q)],
                                                  self.user["id"] if self.user else None)
                self.bundle = bundle
                self.accuracy = validation_by_person(self.cfg, bundle)
                self.q.put(("done", bundle.meta, s))
            except Exception as e:  # shown on the screen instead of a silent dead thread
                self.q.put(("error", str(e)))
        threading.Thread(target=work, daemon=True).start()

    def compare_k(self):
        return self.runs.compare_k()

    def deploy(self, host, name, password):
        client = IdClient(host, self.cfg.PORT, self.cfg.CERT)
        try:
            client.login(name, password)
            return client.deploy(self.cfg.BUNDLE_DIR)["version"]
        finally:
            client.close()
