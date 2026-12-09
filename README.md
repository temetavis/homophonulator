# homophonulator

Rewrite English text so that every word that has a homophone is replaced by one.

```console
$ echo "The sea is in the hall." | homophonulator --seed 5
The see is inn the haul.
```

Only words that actually have a homophone are touched, so sentences stay
roughly the same length and keep all of their punctuation, whitespace and
capitalisation. Which homophone is picked is random, and `--seed` makes it
reproducible.

## Install

```console
python -m pip install .
```

Or run it straight from a checkout without installing anything:

```console
python -m homophonulator README.md
```

## Command line

```
homophonulator [FILE ...] [-o FILE] [--seed N] [--rate FRACTION] [--dialect] [--groups] [--stats]
```

| Option | Meaning |
| --- | --- |
| `FILE ...` | Files to read. Use `-` or no argument to read standard input. |
| `-o, --output FILE` | Write the result to `FILE` instead of standard output. |
| `--seed N` | Seed the random choices so the output is reproducible. |
| `--rate FRACTION` | Fraction of eligible words to swap, `0` to `1` (default `1.0`). |
| `--dialect` | Also use pairs that only sound alike in some dialects, such as `ant`/`aunt`. |
| `--groups` | Print the homophone groups and exit. |
| `--stats` | Report how many words were swapped on standard error. |

Examples:

```console
$ homophonulator --seed 11 --stats <<< "The quick brown fox ate eight pears by the sea."
The quick brown fox eight ate pears bye the see.
homophonulator: replaced 4 of 10 words (4 had homophones)

$ homophonulator --rate 0.5 chapter.txt -o mangled.txt
$ homophonulator --groups --dialect | head -3
accept, except
acclamation, acclimation
acts, ax, axe
```

## Library

```python
from homophonulator import Homophonulator
from homophonulator.homophones import HomophoneSet

homophonulator = Homophonulator(seed=0)
homophonulator.transform("There is a hole in my sole.")
# -> "They're is a whole inn my soul."

homophonulator.alternatives("they're")
# -> ('their', 'there')

text, stats = homophonulator.transform_with_stats("The sea is calm.")
# stats.tokens == 4, stats.eligible == 1, stats.replaced == 1

homophones = HomophoneSet.from_data(include_dialect=True)
homophones.alternatives("ant")
# -> ('aunt',)
```

`Homophonulator(rate=0.75)` swaps only about three quarters of the eligible
words, which leaves the text more readable while still misspelling it.

## Tests

```console
python -m unittest discover -s tests -t .
```

## Homophone data

`homophonulator/data/homophones.json` holds 468 groups of homophones taken from
[Wikipedia: Lists of common misspellings/Homophones](https://en.wikipedia.org/wiki/Wikipedia:Lists_of_common_misspellings/Homophones)
(revision 1305770121), plus 13 groups that only sound alike in some dialects.
The Wikipedia list is licensed CC BY-SA 4.0, so that data file stays under the
same licence; the code is separate from it.

The file stores lowercase spellings and is the only thing the tool knows about
homophones. To add a pair, append a group of two or more spellings to `groups`
and re-run the tests:

```json
["cavalry", "Calvary"]
```

Words that belong to several groups (for example `read` in `read`/`red` and
`read`/`reed`) get every spelling from every group as their alternatives.
