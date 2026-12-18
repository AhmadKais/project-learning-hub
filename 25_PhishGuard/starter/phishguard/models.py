"""The domain objects: the parts of a URL and the result of one scan."""
from dataclasses import dataclass, field


class PhishGuardError(Exception):
    """An error with a message the user can read."""


@dataclass(frozen=True)
class UrlParts:
    scheme: str
    userinfo: str
    host: str
    port: str
    path: str
    query: str
    fragment: str
    subdomains: list = field(default_factory=list)


@dataclass(frozen=True)
class ScanResult:
    url: str
    host: str
    verdict: str          # "safe" or "suspicious"
    probability: float
    threshold: float
    model_version: str
    reasons: list         # the top 3: {"feature", "text", "contribution"}
    raw_values: dict      # feature name -> value before scaling
    contributions: dict   # feature name -> weight * scaled value
    elapsed_ms: float

    def __post_init__(self):
        if self.verdict not in ("safe", "suspicious"):
            raise ValueError("verdict must be safe or suspicious")
        if not 0 <= self.probability <= 1:
            raise ValueError("probability must be between 0 and 1")
