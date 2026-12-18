"""Turn clean text into words and pairs of words."""
import re

WORD = re.compile(r"[a-z0-9']+")
REPEAT = re.compile(r"(.)\1{2,}")


def load_stopwords(path):
    with open(path, encoding="utf-8") as f:
        return set(f.read().split())


class Tokenizer:
    def __init__(self, stopwords, min_len=3):
        self.stopwords = stopwords
        self.min_len = min_len

    def words(self, text):
        raise NotImplementedError("stage 2")

    def tokens(self, text, ngram=2):
        raise NotImplementedError("stage 2")
