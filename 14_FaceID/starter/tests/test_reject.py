import numpy as np

from ml.evaluator import accuracy, per_person, rejection_rates
from ml.reject import RejectRule, choose_t_face, choose_t_prob

NAMES = ["dana", "omer", "lin"]


def test_not_a_face_is_asked_first():
    rule = RejectRule(t_face=0.01, t_prob=0.5)
    assert rule.decide(0.05, np.array([0.9, 0.05, 0.05]), NAMES)[0] == "not_a_face"


def test_unknown_when_not_sure():
    rule = RejectRule(t_face=0.01, t_prob=0.5)
    assert rule.decide(0.001, np.array([0.4, 0.35, 0.25]), NAMES) == ("unknown", 0.4)


def test_the_name_when_sure():
    rule = RejectRule(t_face=0.01, t_prob=0.5)
    assert rule.decide(0.001, np.array([0.1, 0.8, 0.1]), NAMES) == ("omer", 0.8)


def test_choose_t_prob_keeps_the_known_and_rejects_the_most():
    known = [0.9, 0.8, 0.7, 0.6, 0.3]
    strangers = [0.2, 0.25, 0.5, 0.65]
    t = choose_t_prob(known, strangers, min_accepted=0.8)
    accepted, rejected = rejection_rates(known, strangers, t)
    assert t == 0.6 and accepted == 0.8 and rejected == 0.75


def test_choose_t_face_is_twice_the_worst_real_face():
    assert choose_t_face([0.001, 0.004, 0.002]) == 0.008


def test_accuracy_and_per_person():
    assert accuracy([0, 1, 1, 2], [0, 1, 0, 2]) == 0.75
    assert per_person(NAMES, [0, 1, 1, 2], [0, 1, 0, 2]) == {"dana": 1.0, "omer": 0.5, "lin": 1.0}
