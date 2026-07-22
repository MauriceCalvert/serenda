"""Title -> occasion(s) (spec S2 movement-count + S3 occasion). Logic over
``occasion_data`` tables.

``occasions_in`` scans a *filename* for occasion keywords in order of appearance,
deduplicated -- the title-count split oracle (operator ruling 2026-07-22):
``Prelude and Fugue`` -> ``[prelude, fugue]`` (2 movements); ``1.Allegro`` ->
``[allegro]`` (1). A file with no keyword yields ``[]``; the caller then falls back
to ``occasion_from_catalogue_title`` (work-level, catches hymn-named chorales), and
only if *that* is empty is the piece flagged for review -- never mislabelled (spec S3).
"""
from __future__ import annotations

import re

from tools.bach_clean.occasion_data import (
    CAT_TITLE_MAP, CONTAINER_MAP, EXTRA, TITLE_MAP)

# container words scanned as a fallback (leading \b, longest-first).
_CKEYS: tuple[str, ...] = tuple(sorted(CONTAINER_MAP, key=len, reverse=True))
_CSCAN: "re.Pattern[str]" = re.compile("|".join(rf"\b{k}" for k in _CKEYS), re.IGNORECASE)

# longest-first so "fughetta" wins over "fugue", "arioso" over "aria" at a shared start.
_KEYS: tuple[str, ...] = tuple(sorted(TITLE_MAP, key=len, reverse=True))
# leading \b blocks substring hits (``aria`` inside ``Variation``); no trailing \b so
# plurals/inflections still catch (``Fugues``, ``Preludio``).
_SCAN: re.Pattern[str] = re.compile("|".join(rf"\b{k}" for k in _KEYS), re.IGNORECASE)


def occasions_in(title: str) -> list[str]:
    """Occasion stems in order of first appearance in ``title`` (deduped)."""
    assert isinstance(title, str), f"title must be str, got {type(title)!r}"
    seen: dict[str, None] = {}
    for m in _SCAN.finditer(title):
        seen.setdefault(TITLE_MAP[m.group(0).lower()], None)
    return list(seen)


def container_occasion(title: str) -> str | None:
    """Container occasion (suite/partite/sonata/concerto) for a filename that carries
    no movement-title keyword -- an un-splittable multi-movement work kept whole
    (operator ruling 2026-07-22). ``None`` if the filename names no container."""
    assert isinstance(title, str), f"title must be str, got {type(title)!r}"
    m = _CSCAN.search(title)
    return CONTAINER_MAP[m.group(0).lower()] if m else None


def occasion_from_catalogue_title(cat_title: str) -> str | None:
    """Work-level occasion from a catalogue Title prefix (``chorale setting ...`` ->
    ``chorale``), or ``None`` if none matches. Fallback for filenames with no genre
    word (hymn-named chorale settings). Case-insensitive prefix match."""
    assert isinstance(cat_title, str), f"cat_title must be str, got {type(cat_title)!r}"
    low = cat_title.strip().lower()
    for prefix, occ in CAT_TITLE_MAP.items():
        if low.startswith(prefix):
            return occ
    return None


def resolve(basename: str, cat_title: str) -> list[str]:
    """Ordered movement occasions for a file, by priority (spec S3):
    1. filename movement keywords (the split oracle) -- e.g. ``[prelude, fugue]``;
    2. else a container word kept whole -- e.g. ``[suite]``;
    3. else a catalogue-Title fallback -- e.g. ``[chorale]``.
    ``[]`` means flag for review (never mislabel). ``cat_title`` may be ``''``."""
    # Scan the MOVEMENT SEGMENT (after the last " - "), not the whole filename: a file
    # already split per movement keeps the WORK title, so "Prelude and Fugue ... -
    # 2.Fugue" must read as [fugue], not [prelude, fugue]. An un-split whole-P&F file's
    # segment still carries the full "Prelude and Fugue", so it still splits into 2.
    seg = basename.rsplit(" - ", 1)[-1] if " - " in basename else basename
    # movement keywords, segment first then catalogue Title (title-less bwvNNNN.mid
    # files take their occasion from the catalogue, e.g. "... Invention No. 1").
    for text in (seg, cat_title):
        occs = occasions_in(text)
        if occs:
            return occs
    for text in (seg, cat_title):
        container = container_occasion(text)
        if container is not None:
            return [container]
    fallback = occasion_from_catalogue_title(cat_title)
    return [fallback] if fallback is not None else []


def known_set(genre_stems: frozenset[str]) -> frozenset[str]:
    """The clean-corpus occasion vocabulary: ``data/genres`` stems UNION this module's
    analysis-corpus ``EXTRA`` (spec S3, operator ruling 2026-07-22)."""
    return genre_stems | EXTRA
