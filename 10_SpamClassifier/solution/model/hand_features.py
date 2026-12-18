"""Seven features that do not come from counting words (Template Method)."""
import math
import re

LURE = {"free", "win", "winner", "won", "prize", "cash", "urgent", "claim", "offer", "award"}


class Feature:
    name = ""

    def value(self, msg):
        return float(self.compute(msg))

    def compute(self, msg):
        raise NotImplementedError


class CapsRatio(Feature):
    name = "caps_ratio"

    def compute(self, msg):
        return msg.caps_ratio


class ExclamationCount(Feature):
    name = "exclamation_count"

    def compute(self, msg):
        return msg.raw.count("!")


class MessageLength(Feature):
    name = "message_length"

    def compute(self, msg):
        return math.log1p(len(msg.raw))


class DigitRatio(Feature):
    name = "digit_ratio"

    def compute(self, msg):
        return sum(c.isdigit() for c in msg.raw) / max(len(msg.raw), 1)


class UrlCount(Feature):
    name = "url_count"

    def compute(self, msg):
        return msg.urls


class TriggerWordCount(Feature):
    name = "trigger_word_count"

    def compute(self, msg):
        return sum(w in LURE for w in re.findall(r"[a-z]+", msg.raw.lower()))


class UniqueWordRatio(Feature):
    name = "unique_word_ratio"

    def compute(self, msg):
        words = re.findall(r"[a-z']+", msg.raw.lower())
        return len(set(words)) / len(words) if words else 0.0


HAND_FEATURES = [CapsRatio(), ExclamationCount(), MessageLength(), DigitRatio(), UrlCount(),
                 TriggerWordCount(), UniqueWordRatio()]
HAND_NAMES = [f.name for f in HAND_FEATURES]


def hand_vector(msg):
    return [f.value(msg) for f in HAND_FEATURES]
