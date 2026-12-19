"""One photo in, one answer out - the same steps on both machines (Facade)."""
import numpy as np

from ml.cropper import FaceCropper, ImageError, NoFace, normalise


class Identifier:
    def __init__(self, bundle, cropper=None):
        self.bundle = bundle
        self.cropper = cropper or FaceCropper()

    def identify(self, x):
        """x = one normalised face (4096 values 0..1)."""
        b = self.bundle
        X = x.reshape(1, -1)
        error = float(b.pca.recon_error(X)[0])
        p = b.model.predict_proba(b.pca.coefficients(X))[0]
        result, confidence = b.rule.decide(error, p, b.names)
        rebuilt = b.pca.reconstruct(b.pca.project(X))[0]
        return {"result": result, "confidence": round(confidence, 4), "recon_error": round(error, 5),
                "t_face": b.rule.t_face, "t_prob": b.rule.t_prob,
                "recon": (np.clip(rebuilt, 0, 1) * 255).round().astype(np.uint8).reshape(64, 64)}

    def identify_gray(self, gray):
        try:
            return self.identify(normalise(self.cropper.cut(gray)))
        except NoFace as e:
            return {"result": "not_a_face", "confidence": 0.0, "reason": str(e)}

    def identify_jpeg(self, data):
        """Raises ImageError for a file that is not a JPEG of at most 2 MB."""
        return self.identify_gray(self.cropper.decode(data))


__all__ = ["Identifier", "ImageError"]
