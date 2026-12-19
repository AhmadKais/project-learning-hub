"""Two questions in a fixed order: is it a face at all? do I know this person?"""
import numpy as np


def choose_t_face(val_errors, factor=2.0):
    """The face threshold: `factor` times the largest error of a real validation face."""
    raise NotImplementedError("stage 4")


def choose_t_prob(p_known, p_strangers, min_accepted=0.9):
    """The threshold that rejects the most strangers while keeping min_accepted of the known."""
    raise NotImplementedError("stage 4")


class RejectRule:
    def __init__(self, t_face, t_prob):
        self.t_face = t_face
        self.t_prob = t_prob

    def decide(self, recon_error, p, names):
        """p = the softmax probabilities of one photo. Returns (result, confidence)."""
        raise NotImplementedError("stage 4")
