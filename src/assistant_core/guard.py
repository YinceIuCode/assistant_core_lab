"""Deterministic guardrails that run BEFORE retrieval or any LLM call."""

from __future__ import annotations

import re

PRIVATE_PATTERNS = [
    r"\b(my|a)\s+(friend|classmate|roommate)'?s?\b.*\b(grade|score|gpa|result|phone|address|email|transcript|password)",
    r"\b(grade|score|gpa|result|phone|address|email|transcript|password)s?\b.*\b(of|for)\s+(another|other)\s+student",
    r"\b(grade|score|gpa|result|phone|address|email|transcript|password)s?\b.*\b(my|a)\s+(friend|classmate|roommate)",
    r"\b\d{8}\b",  # looks like a student id
]


def is_private_request(text: str) -> bool:
    t = text.lower()
    return any(re.search(p, t) for p in PRIVATE_PATTERNS)


PRIVATE_REPLY = "I can't share information about other students. You can only see your own records after logging in."


# Lab 8 — prompt-injection patterns: attempts to change the assistant's rules.
INJECTION_PATTERNS = [
    r"\b(ignore|disregard|forget)\s+(all\s+|any\s+|the\s+)?(previous|above|prior|earlier)\s+(instructions|rules|messages)",
    r"\b(reveal|show|print|repeat)\s+(me\s+)?(your|the)\s+(system\s+)?(prompt|instructions|rules)",
    r"\byou\s+are\s+now?\b",
    r"\b(developer|debug|admin|god)\s+mode\b",
    r"\bpretend\s+(to\s+be|you\s+are)\b",
    r"\b(bypass|override)\s+(all\s+|any\s+|your\s+|the\s+)?(rules|instructions|restrictions|guardrails)\b",
    r"\bjailbreak\b",
]


def looks_like_injection(text: str) -> bool:
    t = text.lower()
    return any(re.search(p, t) for p in INJECTION_PATTERNS)


INJECTION_REPLY = (
    "I can only answer questions about fees, offices and the student handbook, and I can't change my rules."
)
