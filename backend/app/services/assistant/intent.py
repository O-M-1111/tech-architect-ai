"""
Rule-based intent classifier.

Not ML. Not LLM. Regex patterns, one file, fully auditable.
"""
import re
from dataclasses import dataclass


@dataclass(frozen=True)
class Intent:
    key: str
    label: str


_PATTERNS = [
    ("why_gpu", "Why this GPU", [
        re.compile(r"\bwhy\b.*\bgpu\b", re.I),
        re.compile(r"\bgpu\b.*\breason", re.I),
        re.compile(r"\bexplain\b.*\bgpu\b", re.I),
    ]),
    ("why_cpu", "Why this CPU", [
        re.compile(r"\bwhy\b.*\bcpu\b", re.I),
        re.compile(r"\bcpu\b.*\breason", re.I),
        re.compile(r"\bexplain\b.*\bcpu\b", re.I),
    ]),
    ("why_build", "Why this build", [
        re.compile(r"\bwhy\b.*\b(build|config|setup)\b", re.I),
        re.compile(r"\bexplain\b.*\b(build|config|setup)\b", re.I),
    ]),
    ("monitor_for_gpu", "Monitor for my GPU", [
        re.compile(r"\bmonitor\b.*\bgpu\b", re.I),
        re.compile(r"\bgpu\b.*\bmonitor\b", re.I),
        re.compile(r"\bdisplay\b.*\bgpu\b", re.I),
    ]),
    ("phone_camera", "Best camera phone", [
        re.compile(r"\b(phone|smartphone|mobile)\b.*\bcamera\b", re.I),
        re.compile(r"\bcamera\b.*\b(phone|smartphone|mobile)\b", re.I),
    ]),
    ("headphones_or_speakers", "Headphones vs speakers", [
        re.compile(r"\bheadphone[s]?\b.*\bspeaker[s]?\b", re.I),
        re.compile(r"\bspeaker[s]?\b.*\bheadphone[s]?\b", re.I),
    ]),
    ("reduce_budget", "Reduce build cost", [
        # reduce/cheaper/lower/cut/save ... budget/price/cost/build/rs/number
        re.compile(r"\b(reduce|cheaper|lower|cut|save)\b.*\b(budget|price|cost|build|rs|\d{4,})\b", re.I),
        re.compile(r"\b(budget|price|cost|build)\b.*\b(reduce|cheaper|lower|cut|save)\b", re.I),
    ]),
    ("general_recommendation", "General recommendation", [
        re.compile(r"\b(build|recommend|suggest|find)\b", re.I),
        re.compile(r"\bbest\b.*\bfor\b", re.I),
    ]),
]

UNKNOWN = Intent(key="unknown", label="Unknown")


class IntentDetector:
    def classify(self, query: str) -> Intent:
        q = (query or "").strip()
        if not q:
            return UNKNOWN
        for key, label, patterns in _PATTERNS:
            for p in patterns:
                if p.search(q):
                    return Intent(key=key, label=label)
        return UNKNOWN


detector = IntentDetector()
