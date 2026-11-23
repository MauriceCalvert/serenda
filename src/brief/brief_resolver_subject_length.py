"""Seed-draw the imitative subject's length in bars from the genre's mined subject lengths.

L029 governs `subject_length_bars`: a subject's length is a musical decision the corpus makes, not a constant. A genre
that names a mine (`subject_length_source: <slice>`, read from `data/mined/<slice>/subject_length.yaml`) has the SEED
pick the length from Bach's measured shares; a genre that names none keeps its declared `subject_length_bars`, and a
brief that states `subject_length_bars` itself pins it. The automatic prize planner ranks the admitted lengths on
the same salted stream. `ResolvedBrief.subject_length_bars` carries the actual chosen frame.
"""
from __future__ import annotations

import random
from collections.abc import Iterator
from fractions import Fraction
from pathlib import Path

import yaml

from common.constants import SEED_SUBJECT_LENGTH_SALT
from common.constants import MINED_DIR
from brief.brief_slice import slice_name

_MINED: Path = MINED_DIR
_TABLE: str = "subject_length.yaml"


def resolve_subject_length(*, merged: dict, brief: dict, seed: int, declared: int) -> int:
    """The subject length in bars: the brief's own value when it states one, else a seeded draw from the genre's
    mined lengths when the genre names a `subject_length_source`, else the genre's *declared* length.

    `declared` is what the Form's `resolve_knobs` returned. Two of the five Forms read the brief through `merged`
    (imitative, periodic), so for them `declared` IS the brief's value and stating it pins it. The other three --
    device_schedule, prelude_arch, solo_line -- have no subject at all and return an INERT length nothing reads,
    so a brief that states a different one was silently dropped (#0478, the "input that looks accepted and does
    nothing" failure). It is refused here instead of in each of those three models, because this is the seam that
    knows both what the brief asked for and what the Form answered. Restating the inert value is not a
    contradiction and still round-trips, which every `.brief` written by a compose of such a genre does."""
    if "subject_length_bars" in brief:
        stated: object = brief["subject_length_bars"]
        assert stated == declared, (
            f"the brief states subject_length_bars {stated!r} and this Form resolved {declared}: its "
            f"`resolve_knobs` does not read the brief, because the Form states no subject at all (a "
            f"device_schedule, prelude_arch or solo_line piece spins a mined one-bar cell -- there is nothing "
            f"for a subject length to size). A stated value is pinned or refused, never silently dropped "
            f"(#0478, L021): drop the key, or compose this brief under an imitative Form")
        return declared
    shares = subject_length_shares(merged=merged)
    return draw_subject_length(seed=seed, shares=shares) if shares else declared


def subject_length_shares(*, merged: dict) -> dict[int, int]:
    """The authored mine's weights, or an empty mapping for a fixed length."""
    source = slice_name(merged=merged, key="subject_length_source")
    return mined_bar_shares(path=_MINED / source / _TABLE) if source else {}


def draw_subject_length(*, seed: int, shares: dict[int, int]) -> int:
    """Draw once from the supplied lengths on the brief's subject-length stream."""
    return next(subject_length_order(seed=seed, shares=shares))


def subject_length_order(*, seed: int, shares: dict[int, int]) -> Iterator[int]:
    """Seeded weighted order without replacement; the first draw is unchanged."""
    rng = random.Random(seed + SEED_SUBJECT_LENGTH_SALT)
    remaining = sorted(shares)
    while remaining:
        chosen = rng.choices(remaining, weights=[shares[bars] for bars in remaining])[0]
        remaining.remove(chosen)
        yield chosen


def is_long_subject(*, merged: dict) -> bool:
    """Whether this brief's subject is LONGER than every subject its genre draws for itself: its stated
    `subject_length_bars` past the longest length of the genre's mined population (`subject_length_source`).

    The device grammar the development walks was mined on those subjects (the invention's: one and two bars,
    #0495), so a longer one -- an imported song phrase -- composes at its floor, where every key area holds one
    statement and one episode. Two rules read this one predicate (long_subject_invention_form.md S7): such a
    subject owes no voice exchange (`brief_resolver`, operator 2026-10-05: *"exchange is not mandatory if it
    lengthens the piece a lot"*) and walks a development of one key (`ImitativeModel.journey_labels`, his
    "shorter journey"). `merged` is the genre file with the brief overlaid, so it carries the brief's pin, or the
    genre's declared length when the brief pins none -- and the draw that then follows never leaves the
    population. A genre that names no source draws no length and has no long subject.

    The comparison is in WHOLE NOTES: the mine's `bars` are 4/4 FRAME bars (one whole note each), while the
    brief's length is in bars of its own metre -- 8 bars of 3/4 are 6 whole notes, 4 bars of 6/8 are 3."""
    source: str = slice_name(merged=merged, key="subject_length_source")
    if not source:
        return False
    stated: object = merged.get("subject_length_bars")
    assert isinstance(stated, int) and not isinstance(stated, bool) and stated > 0, (
        f"subject_length_bars {stated!r} must be a positive whole bar count: the genre names the mined "
        f"subject population {source!r}, so its length is read against that population's longest")
    metre: object = merged.get("metre")
    assert (isinstance(metre, (list, tuple)) and len(metre) == 2
            and all(isinstance(n, int) and not isinstance(n, bool) and n > 0 for n in metre)), (
        f"metre {metre!r} must be [numerator, denominator], two positive whole numbers: a subject's length in "
        f"bars is read in whole notes against the mined population {source!r}")
    whole_notes: Fraction = stated * Fraction(metre[0], metre[1])
    return whole_notes > max(mined_bar_shares(path=_MINED / source / _TABLE))


def mined_bar_shares(*, path: Path) -> dict[int, int]:
    """The mined count of subjects per length in bars, refused unless every key is a positive bar count and every
    count positive."""
    assert path.is_file(), (
        f"missing {path}: the genre names this slice as its subject_length_source; measure the slice's subject "
        f"lengths (see the file's provenance in a sibling slice) or remove the key"
    )
    doc: object = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert isinstance(doc, dict) and isinstance(doc.get("bars"), dict) and doc["bars"], (
        f"{path} must be a mapping with a non-empty `bars:` mapping of length-in-bars -> subject count"
    )
    shares: dict[int, int] = {}
    for bars, count in doc["bars"].items():
        assert isinstance(bars, int) and not isinstance(bars, bool) and bars > 0, (
            f"{path}: `bars` key {bars!r} must be a positive integer bar count")
        assert isinstance(count, int) and not isinstance(count, bool) and count > 0, (
            f"{path}: `bars[{bars}]` = {count!r} must be a positive integer subject count")
        shares[bars] = count
    return shares
