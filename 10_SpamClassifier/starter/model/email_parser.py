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
    raise NotImplementedError("stage 2")


def parse(raw):
    raise NotImplementedError("stage 2")
