"""Seed-draw the imitative subject's length in bars from the genre's mined subject lengths.

L029 governs `subject_length_bars`: a subject's length is a musical decision the corpus makes, not a constant. A genre
that names a mine (`subject_length_source: <slice>`, read from `data/mined/<slice>/subject_length.yaml`) has the SEED
pick the length from Bach's measured shares; a genre that names none keeps its declared `subject_length_bars`, and a
brief that states `subject_length_bars` itself pins it. Drawn ONCE here on its own salted stream (A005) and carried
on `ResolvedBrief.subject_length_bars`, so the library frame the subject is drawn from follows the draw.
"""
from __future__ import annotations

import random
from pathlib import Path

import yaml

from common.constants import SEED_SUBJECT_LENGTH_SALT
from common.constants_root import _ROOT
from brief.brief_slice import slice_name

_MINED: Path = _ROOT / "data" / "mined"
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
    source: str = slice_name(merged=merged, key="subject_length_source")
    if not source:
        return declared
    shares: dict[int, int] = mined_bar_shares(path=_MINED / source / _TABLE)
    lengths: list[int] = sorted(shares)
    return random.Random(seed + SEED_SUBJECT_LENGTH_SALT).choices(
        lengths, weights=[shares[n] for n in lengths])[0]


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
