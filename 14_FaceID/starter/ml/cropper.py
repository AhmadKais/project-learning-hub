"""From a JPEG to the 64 x 64 face the model expects. OpenCV is used only here."""
import cv2
import numpy as np


class ImageError(Exception):
    pass


class NoFace(Exception):
    pass


CASCADE = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"


class FaceCropper:
    def __init__(self, size=64, max_bytes=2 * 1024 * 1024):
        self.size = size
        self.max_bytes = max_bytes
        self.detector = cv2.CascadeClassifier(CASCADE)

    def decode(self, data):
        """Check the bytes BEFORE decoding: size, then the JPEG mark."""
        raise NotImplementedError("stage 5")

    def find_face(self, gray):
        """The biggest face as (x, y, w, h), or None."""
        found = self.detector.detectMultiScale(gray, 1.1, 5, minSize=(40, 40))
        if len(found) == 0:
            return None
        return max(found, key=lambda f: f[2] * f[3])

    def is_small_face(self, gray):
        """A small, already cut face: the detector needs a border around it and a bigger size."""
        raise NotImplementedError("stage 5")

    def cut(self, gray):
        """The 64 x 64 grey face. Every picture must contain a face - the first line of defence."""
        raise NotImplementedError("stage 5")

    def from_jpeg(self, data):
        return normalise(self.cut(self.decode(data)))


def normalise(gray64):
    """Histogram equalisation, then values 0..1 in one row of 4096."""
    raise NotImplementedError("stage 1")


def to_jpeg(x, size=64):
    """A row of 4096 values 0..1 back to JPEG bytes."""
    img = (np.clip(x, 0, 1) * 255).round().astype(np.uint8).reshape(size, size)
    return cv2.imencode(".jpg", img)[1].tobytes()
