"""Fuzzy matching of place names and addresses against a local list.

Local lists (spreadsheets, notes, saved posts) rarely match Google's
canonical names exactly: punctuation, "&" vs "and", branch suffixes and
typos all get in the way. This module normalises both sides and scores
candidates with RapidFuzz so a human only has to review the borderline
cases.
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass
from typing import Iterable, Optional, Sequence

from rapidfuzz import fuzz

DEFAULT_THRESHOLD = 85.0

_STOPWORDS = {"the", "ltd", "limited", "restaurant", "cafe", "café", "bar", "kitchen"}
_PUNCT_RE = re.compile(r"[^\w\s]", flags=re.UNICODE)
_SPACE_RE = re.compile(r"\s+")


def normalise(text: str) -> str:
    """Normalise a name/address for comparison.

    Lowercases, strips accents, expands ``&`` to ``and``, removes
    punctuation and common generic words, and collapses whitespace.
    """
    if not text:
        return ""
    text = unicodedata.normalize("NFKD", text)
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    text = text.lower().replace("&", " and ")
    text = _PUNCT_RE.sub(" ", text)
    tokens = [t for t in _SPACE_RE.split(text.strip()) if t and t not in _STOPWORDS]
    return " ".join(tokens)


@dataclass(frozen=True)
class MatchResult:
    """Outcome of matching one query against a list of candidates."""

    query: str
    candidate: Optional[str]
    score: float
    matched: bool


def similarity(a: str, b: str) -> float:
    """Return a 0-100 similarity score between two strings (normalised)."""
    na, nb = normalise(a), normalise(b)
    if not na or not nb:
        return 0.0
    return float(fuzz.token_sort_ratio(na, nb))


def best_match(
    query: str,
    candidates: Sequence[str],
    threshold: float = DEFAULT_THRESHOLD,
) -> MatchResult:
    """Find the best candidate for ``query`` and whether it clears ``threshold``."""
    best: Optional[str] = None
    best_score = 0.0
    for cand in candidates:
        score = similarity(query, cand)
        if score > best_score:
            best, best_score = cand, score
    return MatchResult(
        query=query,
        candidate=best,
        score=round(best_score, 1),
        matched=best is not None and best_score >= threshold,
    )


def match_all(
    queries: Iterable[str],
    candidates: Sequence[str],
    threshold: float = DEFAULT_THRESHOLD,
) -> list[MatchResult]:
    """Match every query against the candidate list."""
    return [best_match(q, candidates, threshold=threshold) for q in queries]


def dedupe(names: Iterable[str], threshold: float = 92.0) -> list[str]:
    """Remove near-duplicate names, keeping the first occurrence.

    Two names count as duplicates when their normalised similarity is at
    or above ``threshold``.
    """
    kept: list[str] = []
    for name in names:
        if not any(similarity(name, existing) >= threshold for existing in kept):
            kept.append(name)
    return kept
