"""Exercises - write each function, then run: pytest test_exercises.py -k ex01 -v"""
import math
import random
import re


def ex01_remove_duplicates(lines):
    """Lines 'label<TAB>text'. Keep the first copy of every text.
    ['ham\\thi', 'spam\\tWIN', 'ham\\thi'] -> (['hi', 'WIN'], ['ham', 'spam'])"""
    raise NotImplementedError


def ex02_stratified_split(labels, share, seed):
    """Split the row numbers so each part has the same share of every label. Shuffle each label's
    rows with random.Random(seed), the first `share` of them go to part 1. Return 2 sorted lists."""
    raise NotImplementedError


def ex03_caps_ratio(text):
    """Capital letters / all letters, rounded to 2 digits (0.0 when there are no letters)."""
    raise NotImplementedError


def ex04_replace_urls(text):
    """Every http://..., https://... or www.... becomes URLTOKEN."""
    raise NotImplementedError


def ex05_tokens(text, stopwords):
    """Lowercase words (letters, digits, ') of 3+ characters that are not stopwords."""
    raise NotImplementedError


def ex06_bigrams(words):
    """['click', 'here', 'now'] -> ['click_here', 'here_now']"""
    raise NotImplementedError


def ex07_idf(docs):
    """docs = list of token lists. idf = log(N / (1 + df)) + 1, rounded to 3 digits. Return a dict."""
    raise NotImplementedError


def ex08_l2_normalise(vector):
    """Divide by the length sqrt(sum of squares), round to 3 digits. A zero vector stays as it is."""
    raise NotImplementedError


def ex09_laplace(counts, alpha):
    """counts = {word: count} of one class. P(word) = (count + alpha) / (total + alpha * words).
    Round to 3 digits."""
    raise NotImplementedError


def ex10_nb_spam_probability(words, p_spam_words, p_ham_words, prior_spam):
    """Add logs: log prior + sum of log P(word | class) for spam and for ham.
    Return sigmoid(spam - ham) rounded to 3 digits."""
    raise NotImplementedError


def ex11_logreg_step(x, y, w, b, lr):
    """One gradient step for ONE message: p = sigmoid(w.x + b), w -= lr*(p-y)*x, b -= lr*(p-y).
    Return (new_w rounded to 4 digits, new_b rounded to 4 digits)."""
    raise NotImplementedError


def ex12_precision_recall(y, pred):
    """(precision, recall) for class 1, rounded to 3 digits. Nothing predicted 1 -> precision 1.0."""
    raise NotImplementedError


def ex13_choose_threshold(y, p, floor):
    """Try t = 0.50, 0.51 ... 0.99. Among the t with precision >= floor return the one with the
    highest recall (the first on a tie). None if no t reaches the floor."""
    raise NotImplementedError


def ex14_mean_std(scores):
    """The mean and the std (divide by n) of the 5 fold scores, both rounded to 3 digits."""
    raise NotImplementedError
