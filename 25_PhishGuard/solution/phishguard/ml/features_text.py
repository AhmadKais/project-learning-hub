"""The lexical and statistical features (the other 9 of the 18)."""
import re

from phishguard.ml.features import BRANDS, COMMON_TLDS, LURE_WORDS, VOWELS, Feature, entropy
from phishguard.ml.parser import registrable_domain

TOKEN = re.compile(r"[a-z0-9]+")  # one simple class, no nested quantifiers - no ReDoS


class NumDots(Feature):
    name, text = "num_dots", "the address has many dots"

    def compute(self, parts, url):
        return url.count(".")


class NumHyphens(Feature):
    name, text = "num_hyphens", "the address has many hyphens"

    def compute(self, parts, url):
        return url.count("-")


class DigitsRatio(Feature):
    name, text = "num_digits_ratio", "the address is full of digits"

    def compute(self, parts, url):
        return sum(c.isdigit() for c in url) / len(url)


class HasSuspiciousWord(Feature):
    name, text = "has_suspicious_word", "the address contains a lure word (login, verify...)"

    def compute(self, parts, url):
        low = url.lower()
        return sum(w in low for w in LURE_WORDS)


class BrandInPathNotHost(Feature):
    name, text = "brand_in_path_not_host", "a famous brand name is in the address but it is not the site"

    def compute(self, parts, url):
        site = registrable_domain(parts.host)
        rest = (parts.host[:-len(site)] + parts.path + parts.query).lower()
        return any(b in rest and b not in site for b in BRANDS)


class TldIsRare(Feature):
    name, text = "tld_is_rare", "the site ends with an unusual ending"

    def compute(self, parts, url):
        return parts.subdomains[-1] not in COMMON_TLDS and not parts.subdomains[-1].isdigit()


class CharEntropy(Feature):
    name, text = "char_entropy", "the site name looks random"

    def compute(self, parts, url):
        return entropy(parts.host)


class LongestToken(Feature):
    name, text = "longest_token_length", "the address has a very long random-looking word"

    def compute(self, parts, url):
        return max((len(t) for t in TOKEN.findall(url.lower())), default=0)


class VowelRatio(Feature):
    name, text = "vowel_ratio", "the site name has few vowels"

    def compute(self, parts, url):
        letters = [c for c in parts.host if c.isalpha()]
        return sum(c in VOWELS for c in letters) / len(letters) if letters else 0.0
