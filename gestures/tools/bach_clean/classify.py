"""Instrument classification (spec S1.1) -- pure data + lookup, no code branches.

A piece is kept iff *every* track's instrument is PERIOD and *no* track is a
section PAD. Any GM patch not on the PERIOD whitelist is DELETE by default (the
defensive choice: an unlisted patch -- ``Timpani``, ``Acoustic Bass``, a synth --
is not a period solo voice). PAD is split out from MODERN only so the deletion log
can name *why* (reduction vs. anachronism); both are non-keep.

The tables are data; the operator may veto any row (spec S1.1 / Appendix B).
"""
from __future__ import annotations

# PERIOD -- kept. Piano patches are the neutral GM rendering of Bach keyboard works.
PERIOD: frozenset[str] = frozenset({
    # keyboard
    "Harpsichord", "Church Organ", "Acoustic Grand Piano", "Bright Acoustic Piano",
    "Electric Grand Piano", "Clavinet", "Celesta",
    # strings (Orchestral Harp ~ lute/harp; Pizzicato Strings kept per Appendix B)
    "Violin", "Viola", "Cello", "Contrabass", "Pizzicato Strings", "Orchestral Harp",
    # winds
    "Flute", "Recorder", "Oboe", "English Horn", "Bassoon", "Piccolo",
    # brass (borderline; kept unless vetoed -- Appendix B)
    "Trumpet", "French Horn", "Trombone", "Tuba",
})

# PAD -- section/ensemble reductions, not per-part scoring (spec S1 "Section pads").
PAD: frozenset[str] = frozenset({
    "String Ensemble 1", "String Ensemble 2", "Voice Oohs", "Choir Aahs",
    "Synth Strings 1", "Synth Strings 2", "Orchestra Hit",
})

PERIOD_CAT: str = "period"
PAD_CAT: str = "pad"
MODERN_CAT: str = "modern"


def classify(name: str) -> str:
    """One instrument name -> ``period`` | ``pad`` | ``modern``."""
    assert isinstance(name, str) and name, f"instrument name must be non-empty str, got {name!r}"
    if name in PERIOD:
        return PERIOD_CAT
    if name in PAD:
        return PAD_CAT
    return MODERN_CAT


def piece_kept(names: list[str]) -> bool:
    """A piece survives the instrument filter iff every track is PERIOD."""
    assert names, "piece has no tracks -- caller must filter blanks before classify"
    return all(classify(n) == PERIOD_CAT for n in names)
