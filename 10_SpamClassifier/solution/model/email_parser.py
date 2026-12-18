"""Split a raw message into subject and body, and measure it before cleaning."""
import re
from dataclasses import dataclass

HEADER = re.compile(r"^[A-Za-z-]+: ")
TAG = re.compile(r"<[^>]{1,200}>")
URL = re.compile(r"https?://\S+|www\.\S+", re.I)
MONEY = re.compile(r"[£$€]\s?\d+(?:[.,]\d+)?|\d+p\b")
PHONE = re.compile(r"\b\d{5,}\b")


@dataclass
class Message:
    subject: str
    text: str          # subject + body, cleaned, ready for the tokenizer
    raw: str           # the body before cleaning (for the hand features)
    caps_ratio: float
    html_tags: int
    urls: int


def split_headers(raw):
    """Email: headers, a blank line, then the body. SMS: only a body."""
    lines = raw.split("\n")
    if not lines or not HEADER.match(lines[0]) or "" not in lines:
        return "", raw
    blank = lines.index("")
    subject = ""
    for line in lines[:blank]:
        if line.lower().startswith("subject:"):
            subject = line[8:].strip()
    return subject, "\n".join(lines[blank + 1:])


def parse(raw):
    subject, body = split_headers(raw.replace("\r\n", "\n"))
    letters = [c for c in body if c.isalpha()]
    caps = sum(c.isupper() for c in letters) / len(letters) if letters else 0.0  # before lower()
    tags = len(TAG.findall(body))
    body = TAG.sub(" ", body)
    urls = len(URL.findall(body))
    text = URL.sub(" URLTOKEN ", subject + " " + body)
    text = MONEY.sub(" MONEYTOKEN ", text)
    text = PHONE.sub(" PHONETOKEN ", text)
    return Message(subject, text, body, caps, tags, urls)
