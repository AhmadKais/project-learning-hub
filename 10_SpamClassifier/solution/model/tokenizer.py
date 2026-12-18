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
        text = REPEAT.sub(r"\1\1", text.lower())  # "freeeee" -> "free"
        return [w.strip("'") for w in WORD.findall(text)
                if w not in self.stopwords and len(w.strip("'")) >= self.min_len]

    def tokens(self, text, ngram=2):
        words = self.words(text)
        if ngram < 2:
            return words
        return words + [a + "_" + b for a, b in zip(words, words[1:])]
