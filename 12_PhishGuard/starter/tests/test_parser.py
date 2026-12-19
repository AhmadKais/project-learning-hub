from urllib.parse import urlsplit

import pandas as pd

import pytest

import config
from phishguard.ml.parser import UrlParser, is_ip, registrable_domain
from phishguard.models import PhishGuardError

P = UrlParser()


def test_host_is_after_the_at_sign():
    parts = P.parse("http://www.paypal.com@evil.ru/login")
    assert parts.host == "evil.ru" and parts.userinfo == "www.paypal.com"


def test_percent_40_is_an_at_sign():
    assert P.parse("http://paypal.com%40evil.ru/").host == "evil.ru"


def test_brand_as_subdomain():
    parts = P.parse("http://paypal.com.evil.ru/")
    assert parts.host == "paypal.com.evil.ru" and registrable_domain(parts.host) == "evil.ru"


def test_ip_port_path_query():
    parts = P.parse("http://192.168.0.5:8080/login/index.php?id=7#top")
    assert is_ip(parts.host) and parts.port == "8080"
    assert parts.path == "/login/index.php" and parts.query == "id=7" and parts.fragment == "top"


def test_no_scheme_and_two_part_suffix():
    parts = P.parse("www.bbc.co.uk/news")
    assert parts.scheme == "" and registrable_domain(parts.host) == "bbc.co.uk"


def test_punycode_host_is_kept():
    assert P.parse("https://xn--pypal-4ve.com/").subdomains[0] == "xn--pypal-4ve"


def test_bad_input():
    with pytest.raises(PhishGuardError):
        P.parse("")
    with pytest.raises(PhishGuardError):
        P.parse("http://a.com/" + "a" * 3000)
    with pytest.raises(PhishGuardError):
        P.parse("http:///path-only")
    with pytest.raises(PhishGuardError, match="space"):
        P.parse("not a url at all")


def test_same_host_as_urllib_on_real_urls():
    urls = [u.strip() for u in pd.read_csv(config.DATA_CSV)["URL"].head(500) if "://" in u]
    for u in urls:
        assert P.parse(u).host == (urlsplit(u).hostname or "").strip("."), u
