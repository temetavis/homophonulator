"""Replace English words with their homophones."""

from .homophones import HomophoneSet, build_index, load_groups
from .transform import Homophonulator, TransformStats, match_case, transform

__version__ = "0.1.0"

__all__ = [
    "HomophoneSet",
    "Homophonulator",
    "TransformStats",
    "__version__",
    "build_index",
    "load_groups",
    "match_case",
    "transform",
]
