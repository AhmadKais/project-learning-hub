"""One photo in, one answer out - the same steps on both machines (Facade)."""
import numpy as np

from ml.cropper import FaceCropper, ImageError, NoFace, normalise


class Identifier:
    def __init__(self, bundle, cropper=None):
        self.bundle = bundle
        self.cropper = cropper or FaceCropper()

    def identify(self, x):
        """x = one normalised face (4096 values 0..1)."""
        raise NotImplementedError("stage 5")

    def identify_gray(self, gray):
        try:
            return self.identify(normalise(self.cropper.cut(gray)))
        except NoFace as e:
            return {"result": "not_a_face", "confidence": 0.0, "reason": str(e)}

    def identify_jpeg(self, data):
        """Raises ImageError for a file that is not a JPEG of at most 2 MB."""
        return self.identify_gray(self.cropper.decode(data))


__all__ = ["Identifier", "ImageError"]
