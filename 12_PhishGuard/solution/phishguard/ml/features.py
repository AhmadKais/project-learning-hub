"""The 18 features. Each one is a small class with compute(parts, url) (Template Method)."""
import math
from collections import Counter

from phishguard.ml.parser import is_ip, registrable_domain

LURE_WORDS = ["login", "signin", "verify", "account", "update", "secure", "bank", "confirm",
              "password", "webscr", "ebayisapi", "billing", "wallet", "suspend"]
BRANDS = ["paypal", "apple", "microsoft", "google", "amazon", "facebook", "netflix", "ebay",
          "bankofamerica", "chase", "wellsfargo", "outlook", "office365", "dropbox", "instagram"]
COMMON_TLDS = {"com", "org", "net", "edu", "gov", "uk", "de", "fr", "it", "es", "nl", "ca", "au",
               "in", "jp", "br", "ru", "pl", "ch", "se", "be", "at", "us", "io", "il"}
VOWELS = set("aeiou")


class Feature:
    name = ""
    text = ""  # the sentence the user sees when this feature raises the risk

    def value(self, parts, url):
        return float(self.compute(parts, url))

    def compute(self, parts, url):
        raise NotImplementedError


def entropy(s):
    if not s:
        return 0.0
    counts = Counter(s)
    return sum(-c / len(s) * math.log2(c / len(s)) for c in counts.values())


class UrlLength(Feature):
    name, text = "url_length", "the address is very long"

    def compute(self, parts, url):
        return len(url)


class HostLength(Feature):
    name, text = "host_length", "the site name is very long"

    def compute(self, parts, url):
        return len(parts.host)


class PathDepth(Feature):
    name, text = "path_depth", "the path has many folders"

    def compute(self, parts, url):
        return len([p for p in parts.path.split("/") if p])


class NumSubdomains(Feature):
    name, text = "num_subdomains", "the site name has many parts before the real domain"

    def compute(self, parts, url):
        if is_ip(parts.host):
            return 0
        return len(parts.subdomains) - len(registrable_domain(parts.host).split("."))


class HasIpHost(Feature):
    name, text = "has_ip_host", "the address uses an IP number instead of a site name"

    def compute(self, parts, url):
        return is_ip(parts.host)


class HasAtSign(Feature):
    name, text = "has_at_sign", 'the address contains "@" - the real site is after it'

    def compute(self, parts, url):
        return parts.userinfo != "" or "@" in url


class UsesHttps(Feature):
    name, text = "uses_https", "the address does not use https"

    def compute(self, parts, url):
        return parts.scheme == "https"


class HasPort(Feature):
    name, text = "has_port", "the address uses an unusual port"

    def compute(self, parts, url):
        return parts.port not in ("", "80", "443")


class IsPunycode(Feature):
    name, text = "is_punycode", "the site name is in Punycode (xn--) and may imitate letters"

    def compute(self, parts, url):
        return any(label.startswith("xn--") for label in parts.subdomains)
