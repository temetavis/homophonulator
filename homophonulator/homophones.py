"""Homophone groups and the word -> alternatives index."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, Iterable, List, Mapping, Optional, Sequence, Tuple

DATA_PATH = Path(__file__).with_name("data") / "homophones.json"


def load_data(path: Optional[Path] = None) -> dict:
    """Return the parsed homophone data file."""
    return json.loads((path or DATA_PATH).read_text(encoding="utf-8"))


def load_groups(
    include_dialect: bool = False, path: Optional[Path] = None
) -> List[Tuple[str, ...]]:
    """Return homophone groups, each a tuple of two or more spellings."""
    data = load_data(path)
    groups = [tuple(group) for group in data["groups"]]
    if include_dialect:
        groups.extend(tuple(group) for group in data.get("dialect_groups", []))
    return groups


def build_index(groups: Iterable[Sequence[str]]) -> Dict[str, Tuple[str, ...]]:
    """Map each word to every other spelling that shares a group with it."""
    collected: Dict[str, set] = {}
    for group in groups:
        members = {word.lower() for word in group}
        for word in members:
            collected.setdefault(word, set()).update(members - {word})
    return {word: tuple(sorted(others)) for word, others in sorted(collected.items())}


class HomophoneSet:
    """A read-only view of the homophone groups and their lookup index."""

    def __init__(self, groups: Iterable[Sequence[str]]):
        self._groups: Tuple[Tuple[str, ...], ...] = tuple(
            tuple(sorted({word.lower() for word in group})) for group in groups
        )
        self._index: Mapping[str, Tuple[str, ...]] = build_index(self._groups)
        self._index = {word: others for word, others in self._index.items() if others}

    @classmethod
    def from_data(
        cls, include_dialect: bool = False, path: Optional[Path] = None
    ) -> "HomophoneSet":
        return cls(load_groups(include_dialect=include_dialect, path=path))

    @property
    def groups(self) -> Tuple[Tuple[str, ...], ...]:
        return self._groups

    def alternatives(self, word: str) -> Tuple[str, ...]:
        """Return the homophones of ``word``, never including ``word`` itself."""
        return self._index.get(word.lower(), ())

    def __contains__(self, word: object) -> bool:
        return isinstance(word, str) and word.lower() in self._index

    def __len__(self) -> int:
        return len(self._index)
