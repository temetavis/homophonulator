"""Command line interface for homophonulator."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import List, Optional, Sequence

from . import __version__
from .homophones import HomophoneSet
from .transform import Homophonulator, TransformStats


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="homophonulator",
        description="Rewrite text by swapping every word for a homophone.",
    )
    parser.add_argument(
        "paths",
        nargs="*",
        metavar="FILE",
        help="files to read; use '-' or no argument for standard input",
    )
    parser.add_argument(
        "-o",
        "--output",
        metavar="FILE",
        help="write the result to FILE instead of standard output",
    )
    parser.add_argument(
        "--seed",
        type=int,
        help="seed the random choices for reproducible output",
    )
    parser.add_argument(
        "--rate",
        type=float,
        default=1.0,
        metavar="FRACTION",
        help="fraction of eligible words to swap, between 0 and 1 (default: 1.0)",
    )
    parser.add_argument(
        "--dialect",
        action="store_true",
        help="also use pairs that only sound alike in some dialects "
        "(ant/aunt, marry/merry)",
    )
    parser.add_argument(
        "--groups",
        action="store_true",
        help="print the homophone groups and exit without transforming anything",
    )
    parser.add_argument(
        "--stats",
        action="store_true",
        help="report token and swap counts on standard error",
    )
    parser.add_argument(
        "--version", action="version", version=f"%(prog)s {__version__}"
    )
    return parser


def _read(path: str) -> str:
    if path == "-":
        if hasattr(sys.stdin, "reconfigure"):
            sys.stdin.reconfigure(encoding="utf-8")
        return sys.stdin.read()
    return Path(path).read_text(encoding="utf-8")


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if not 0.0 <= args.rate <= 1.0:
        parser.error(f"argument --rate: must be between 0 and 1, got {args.rate}")

    homophones = HomophoneSet.from_data(include_dialect=args.dialect)

    if args.groups:
        lines = [", ".join(group) for group in homophones.groups]
        sys.stdout.write("\n".join(lines) + "\n")
        return 0

    homophonulator = Homophonulator(
        homophones=homophones, seed=args.seed, rate=args.rate
    )
    stats = TransformStats()
    chunks: List[str] = []
    try:
        for path in args.paths or ["-"]:
            text, chunk_stats = homophonulator.transform_with_stats(_read(path))
            chunks.append(text)
            stats = stats + chunk_stats
    except (OSError, UnicodeDecodeError) as error:
        print(f"homophonulator: {error}", file=sys.stderr)
        return 1

    result = "".join(chunks)
    if args.output:
        try:
            Path(args.output).write_text(result, encoding="utf-8")
        except OSError as error:
            print(f"homophonulator: {error}", file=sys.stderr)
            return 1
    else:
        sys.stdout.write(result)

    if args.stats:
        print(
            f"homophonulator: replaced {stats.replaced} of {stats.tokens} words "
            f"({stats.eligible} had homophones)",
            file=sys.stderr,
        )
    return 0
