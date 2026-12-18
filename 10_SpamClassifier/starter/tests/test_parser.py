from model.email_parser import parse
from model.hand_features import HAND_NAMES, hand_vector


def test_caps_measured_before_lowercase():
    m = parse("WIN now!!!")
    assert m.caps_ratio == 0.5 and "WIN" in m.text
    assert m.raw.count("!") == 3


def test_html_tags_counted_and_removed():
    m = parse("<b>free</b> offer")
    assert m.html_tags == 2 and "<b>" not in m.text


def test_url_becomes_token():
    m = parse("visit http://x.ru/a now")
    assert m.urls == 1 and "URLTOKEN" in m.text and "x.ru" not in m.text


def test_money_and_phone_tokens():
    m = parse("Win £1000 call 09061701461")
    assert "MONEYTOKEN" in m.text and "PHONETOKEN" in m.text


def test_email_headers():
    m = parse("From: a@b.com\nSubject: Cheap pills\n\nBuy now")
    assert m.subject == "Cheap pills"
    assert "Cheap pills" in m.text and "From" not in m.text


def test_seven_hand_features():
    v = hand_vector(parse("FREE prize!! claim now"))
    assert len(v) == len(HAND_NAMES) == 7
    assert v[HAND_NAMES.index("trigger_word_count")] == 3
