"""Identity for the non-BWV catalogues -- Wq, H, F, BWV Anh (operator ruling D1).

`bach_catalogue.yaml` holds BWV only, so these works are identified from the filename and
carry `catalog_row` NULL: the filename is their whole provenance, and saying so is
honest where inventing a catalogue row would not be. Identifying them at all is what
keeps "JSB only" a QUERY over `tWork.catalog` rather than a deletion -- the SPEC
section 4 lesson that cost 223 pieces.

Pure string work: this module returns catalogue keys, never SourceName rows, so it
stays free of the assembly in source_names (no import cycle).
"""
from __future__ import annotations

import re

# The lookbehind is a letters-only guard, NOT \b: these sigla sit against an underscore
# in the corpus ('keyboard_F.12', 'Probestucke_Wq.63'), and '_' is a word character, so
# \b would not fire there -- silently leaving the whole foreign population unidentified.
# The dot before the digits is what keeps 'in F-' and 'No.6 in F' (KEYS) out of the F
# catalogue.
_FOREIGN = (
    ("BWV Anh", re.compile(r"BWV\s?(?:Anh|App)\.?\s?(\d+)", re.IGNORECASE)),
    ("Wq", re.compile(r"(?<![A-Za-z])Wq\.?\s?(\d+)", re.IGNORECASE)),
    ("H", re.compile(r"(?<![A-Za-z])H\.\s?(\d+)")),
    ("F", re.compile(r"(?<![A-Za-z])F\.\s?(\d+)")),
)
# TIGHT, exactly as the BWV range is: 'Anh.113-32' is a range, while 'H.75 - 1.Allegro'
# is a catalogue token followed by the movement separator. Allowing spaces around the
# hyphen let the separator swallow the work's own number.
_FOREIGN_RANGE = re.compile(
    r"(?<![A-Za-z])(?:Anh|App|Wq|H|F)\.?\s?\d+-\d+", re.IGNORECASE)
_SUB_NUMBER = re.compile(r"\bNos?\.?\s?(\d+)", re.IGNORECASE)
_PARENS = re.compile(r"\([^)]*\)")


def foreign_key(stem: str) -> tuple[str, str] | None:
    """The last foreign-catalogue token outside parentheses and ranges.

    'Last wins' for the same reason it does for BWV: a collection names itself first
    ('18 Probestucke_Wq.63'), the individual work last ('H.75'). A range names no
    single work and is stripped before the search.
    """
    cleaned = _FOREIGN_RANGE.sub(" ", _PARENS.sub(" ", stem))
    best: tuple[int, str, str] | None = None
    for catalog, pattern in _FOREIGN:
        for found in pattern.finditer(cleaned):
            if best is None or found.start() >= best[0]:
                best = (found.start(), catalog, found.group(1))
    return None if best is None else (best[1], best[2])


def foreign_number(*, number: str, tail: str, has_ordinal: bool) -> str:
    """The work key, absorbing a trailing 'No.N' only when no ordinal was claimed.

    Measured: the twelve W.F. Bach polonaises share 'F.12' and differ only by
    'Polonaise No.10' in the tail -- without absorption they would all claim ordinal 1
    of one work and MERGE into a single movement. Where a head ordinal exists
    ('- 1.Allegro di molto' under H.75) the No. is the work's position in its
    collection, and absorbing it would split one work into several.
    """
    if has_ordinal:
        return number
    sub = _SUB_NUMBER.search(tail)
    return number if sub is None else f"{number} No.{sub.group(1)}"
