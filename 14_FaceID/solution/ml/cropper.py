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
        if len(data) > self.max_bytes:
            raise ImageError("the image is bigger than 2 MB")
        if not data.startswith(b"\xff\xd8\xff"):
            raise ImageError("only JPEG images are accepted")
        gray = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_GRAYSCALE)
        if gray is None:
            raise ImageError("the JPEG could not be read")
        return gray

    def find_face(self, gray):
        """The biggest face as (x, y, w, h), or None."""
        found = self.detector.detectMultiScale(gray, 1.1, 5, minSize=(40, 40))
        if len(found) == 0:
            return None
        return max(found, key=lambda f: f[2] * f[3])

    def is_small_face(self, gray):
        """A small, already cut face: the detector needs a border around it and a bigger size."""
        big = cv2.copyMakeBorder(gray, 16, 16, 16, 16, cv2.BORDER_REPLICATE)
        return self.find_face(cv2.resize(big, None, fx=3, fy=3)) is not None

    def cut(self, gray):
        """The 64 x 64 grey face. Every picture must contain a face - the first line of defence."""
        h, w = gray.shape
        if max(h, w) <= 2 * self.size:
            gray = cv2.resize(gray, (self.size, self.size), interpolation=cv2.INTER_AREA)
            if not self.is_small_face(gray):
                raise NoFace("no face was found - please take the photo again")
        else:
            box = self.find_face(gray)
            if box is None:
                raise NoFace("no face was found - please take the photo again")
            x, y, bw, bh = box
            m = int(0.15 * bw)  # a little hair and chin, like the training photos
            gray = gray[max(0, y - m):y + bh + m, max(0, x - m):x + bw + m]
        return cv2.resize(gray, (self.size, self.size), interpolation=cv2.INTER_AREA)

    def from_jpeg(self, data):
        return normalise(self.cut(self.decode(data)))


def normalise(gray64):
    """Histogram equalisation, then values 0..1 in one row of 4096."""
    return cv2.equalizeHist(gray64.astype(np.uint8)).ravel() / 255.0


def to_jpeg(x, size=64):
    """A row of 4096 values 0..1 back to JPEG bytes."""
    img = (np.clip(x, 0, 1) * 255).round().astype(np.uint8).reshape(size, size)
    return cv2.imencode(".jpg", img)[1].tobytes()
