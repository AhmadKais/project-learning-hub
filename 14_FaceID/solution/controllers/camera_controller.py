"""The entry station: log in to the server, send a photo, keep the answer."""
from pathlib import Path

import cv2

from controllers.id_client import IdClient


class CameraController:
    def __init__(self, cfg, make_client=IdClient):
        self.cfg = cfg
        self.make_client = make_client
        self.client = None
        self.camera = None

    def connect(self, host, name, password):
        self.client = self.make_client(host, self.cfg.PORT, self.cfg.CERT)
        role = self.client.login(name, password)
        return role, self.client.model()

    def identify_file(self, path):
        if Path(path).suffix.lower() not in (".jpg", ".jpeg"):
            raise ValueError("only JPEG files (.jpg) can be sent")
        return self.client.identify(Path(path).read_bytes())

    def open_camera(self):
        self.camera = cv2.VideoCapture(0)
        if not self.camera.isOpened():
            self.camera = None
        return self.camera is not None

    def frame(self):
        if self.camera is None:
            return None
        ok, frame = self.camera.read()
        return frame if ok else None

    def identify_frame(self, frame):
        return self.client.identify(cv2.imencode(".jpg", frame)[1].tobytes())

    def close(self):
        if self.camera is not None:
            self.camera.release()
        if self.client is not None:
            self.client.close()
