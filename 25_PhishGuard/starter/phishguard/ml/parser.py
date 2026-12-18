"""Split a URL into its parts like a browser does (RFC 3986). No regex, only split."""
from urllib.parse import unquote

from phishguard.models import PhishGuardError, UrlParts

# second-level names that are sold like top-level ones: bbc.co.uk -> registrable = bbc.co.uk
TWO_PART = {"co.uk", "org.uk", "ac.uk", "gov.uk", "com.au", "net.au", "org.au", "co.in", "ac.in",
            "co.jp", "ne.jp", "com.br", "com.cn", "co.za", "co.il", "org.il", "ac.il", "com.mx",
            "com.tr", "co.nz", "com.ar", "com.co", "co.kr", "com.sg", "com.my", "com.ng"}


def split_once(text, sep, from_right=False):
    """'a@b@c' with '@' -> ('a', 'b@c'); from_right -> ('a@b', 'c'). No sep -> ('', text)."""
    raise NotImplementedError("stage 1")


def is_ip(host):
    raise NotImplementedError("stage 1")


class UrlParser:
    def __init__(self, max_length=2048):
        self.max_length = max_length

    def parse(self, url):
        raise NotImplementedError("stage 1")


def registrable_domain(host):
    """paypal.com.evil.ru -> evil.ru,  www.bbc.co.uk -> bbc.co.uk,  an IP stays as it is."""
    raise NotImplementedError("stage 1")
