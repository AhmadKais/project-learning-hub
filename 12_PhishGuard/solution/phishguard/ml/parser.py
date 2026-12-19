"""Split a URL into its parts like a browser does (RFC 3986). No regex, only split."""
from urllib.parse import unquote

from phishguard.models import PhishGuardError, UrlParts

# second-level names that are sold like top-level ones: bbc.co.uk -> registrable = bbc.co.uk
TWO_PART = {"co.uk", "org.uk", "ac.uk", "gov.uk", "com.au", "net.au", "org.au", "co.in", "ac.in",
            "co.jp", "ne.jp", "com.br", "com.cn", "co.za", "co.il", "org.il", "ac.il", "com.mx",
            "com.tr", "co.nz", "com.ar", "com.co", "co.kr", "com.sg", "com.my", "com.ng"}


def split_once(text, sep, from_right=False):
    """'a@b@c' with '@' -> ('a', 'b@c'); from_right -> ('a@b', 'c'). No sep -> ('', text)."""
    if sep not in text:
        return "", text
    if from_right:
        left, right = text.rsplit(sep, 1)
    else:
        left, right = text.split(sep, 1)
    return left, right


def is_ip(host):
    parts = host.split(".")
    return len(parts) == 4 and all(p.isdigit() and int(p) <= 255 for p in parts)


class UrlParser:
    def __init__(self, max_length=2048):
        self.max_length = max_length

    def parse(self, url):
        if not isinstance(url, str) or not url.strip():
            raise PhishGuardError("the address is empty")
        if len(url) > self.max_length:
            raise PhishGuardError(f"the address is longer than {self.max_length} characters")
        url = url.strip()
        scheme, rest = split_once(url, "://")
        rest, fragment = (rest.split("#", 1) + [""])[:2]
        rest, query = (rest.split("?", 1) + [""])[:2]
        authority, path = (rest.split("/", 1) + [""])[:2]
        authority = unquote(authority)  # %40 is @
        userinfo, host = split_once(authority, "@", from_right=True)  # the host is AFTER the last @
        port = ""
        if ":" in host:
            host, port = host.split(":", 1)
        host = host.lower().strip(".")
        if not host:
            raise PhishGuardError("the address has no host")
        if any(c.isspace() for c in host):
            raise PhishGuardError("this is not a web address: the site name has a space")
        return UrlParts(scheme.lower(), userinfo, host, port, "/" + path if path else "", query,
                        fragment, host.split("."))


def registrable_domain(host):
    """paypal.com.evil.ru -> evil.ru,  www.bbc.co.uk -> bbc.co.uk,  an IP stays as it is."""
    if is_ip(host):
        return host
    labels = host.split(".")
    if len(labels) >= 3 and ".".join(labels[-2:]) in TWO_PART:
        return ".".join(labels[-3:])
    return ".".join(labels[-2:])
