"""Two questions in a fixed order: is it a face at all? do I know this person?"""
import numpy as np


def choose_t_face(val_errors, factor=2.0):
    """The face threshold: `factor` times the largest error of a real validation face."""
    return float(np.max(val_errors) * factor)


def choose_t_prob(p_known, p_strangers, min_accepted=0.9):
    """The threshold that rejects the most strangers while keeping min_accepted of the known."""
    p_known, p_strangers = np.asarray(p_known), np.asarray(p_strangers)
    best_t, best_rejected = 0.0, -1.0
    for t in np.unique(np.concatenate([p_known, p_strangers])):
        if (p_known >= t).mean() < min_accepted:
            continue
        rejected = (p_strangers < t).mean()
        if rejected > best_rejected:
            best_t, best_rejected = float(t), rejected
    return best_t


class RejectRule:
    def __init__(self, t_face, t_prob):
        self.t_face = t_face
        self.t_prob = t_prob

    def decide(self, recon_error, p, names):
        """p = the softmax probabilities of one photo. Returns (result, confidence)."""
        best = int(np.argmax(p))
        confidence = float(p[best])
        if recon_error > self.t_face:
            return "not_a_face", confidence
        if confidence < self.t_prob:
            return "unknown", confidence
        return names[best], confidence
