"""Replace words with their homophones."""

from __future__ import annotations

import random
import re
from dataclasses import dataclass
from typing import Optional, Tuple

from .homophones import HomophoneSet

TOKEN_RE = re.compile(r"[^\W\d_]+(?:['\u2019][^\W\d_]+)*")


@dataclass(frozen=True)
class TransformStats:
    """Counts describing one pass over a text."""

    tokens: int = 0
    eligible: int = 0
    replaced: int = 0

    def __add__(self, other: "TransformStats") -> "TransformStats":
        return TransformStats(
            tokens=self.tokens + other.tokens,
            eligible=self.eligible + other.eligible,
            replaced=self.replaced + other.replaced,
        )


def match_case(source: str, target: str) -> str:
    """Apply the capitalisation pattern of ``source`` to ``target``."""
    if len(source) > 1 and source.isupper():
        return target.upper()
    if source[:1].isupper():
        return target[:1].upper() + target[1:]
    return target


class Homophonulator:
    """Rewrites every word that has a homophone into one of its homophones."""

    def __init__(
        self,
        homophones: Optional[HomophoneSet] = None,
        seed: Optional[int] = None,
        rate: float = 1.0,
    ):
        if not 0.0 <= rate <= 1.0:
            raise ValueError(f"rate must be between 0 and 1, got {rate!r}")
        self.homophones = (
            homophones if homophones is not None else HomophoneSet.from_data()
        )
        self.rate = rate
        self._random = random.Random(seed)

    def alternatives(self, word: str) -> tuple:
        return self.homophones.alternatives(word)

    def transform(self, text: str) -> str:
        return self.transform_with_stats(text)[0]

    def transform_with_stats(self, text: str) -> Tuple[str, TransformStats]:
        stats = TransformStats()

        def substitute(match: "re.Match[str]") -> str:
            nonlocal stats
            token = match.group(0)
            stats = stats + TransformStats(tokens=1)
            alternatives = self.homophones.alternatives(token.replace("\u2019", "'"))
            if not alternatives:
                return token
            stats = stats + TransformStats(eligible=1)
            if self.rate < 1.0 and self._random.random() >= self.rate:
                return token
            replacement = self._random.choice(alternatives)
            stats = stats + TransformStats(replaced=1)
            return match_case(token, replacement)

        return TOKEN_RE.sub(substitute, text), stats


def transform(text: str, seed: Optional[int] = None, rate: float = 1.0) -> str:
    """Convenience wrapper around :class:`Homophonulator`."""
    return Homophonulator(seed=seed, rate=rate).transform(text)
