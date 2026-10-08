# lawcheck: M008 measurement report, one flat function per statistic of one aligned movement
"""How far `canonical.db`'s derived tonal layers agree with the DCML experts' labels, per movement.

Three measurements over one aligned (score, ours) pair. Each reads only the score measures
`dcml_align` PLACED on our axis, each occurrence at its own placed start, so our extra material and
the repeats our MIDI does not play are never scored.

  * CHORDS, duration-weighted. Each chord label holds until the next chord label (a bare phrase
    mark does not end it); a label still in force at a bar line carries into the next measure in
    score order. Every `tHarmony` span overlapping a placed stretch contributes its overlap. A
    stretch no span covers is WITHHELD, counted, never scored as wrong: `interpret_harmony`
    withholds on purpose. Root, bass, triad family (the seventh dropped) and full quality are
    scored separately, and root agreement again per confidence band of our span.
  * KEYS, duration-weighted over the same stretches: our `tKeyArea` at each stretch's start
    against the label's local key, classed same / parallel / relative / fifth-related / other / none.
  * CADENCES: each DCML cadence takes the nearest unclaimed one of ours within half a bar; ours
    count only inside placed measures. Our `Phrygian` is DCML's `HC` (the standard files it there),
    `deceptive` its `DC`, `plagal` its `PC`. DCML's `EC` (evaded) has no counterpart in our
    vocabulary and can only be missed.

Weights are whole notes as floats; the report sums them across movements.
"""
from __future__ import annotations

from collections import Counter
from fractions import Fraction

from dcml_align import Alignment
from dcml_key_spell import Key, global_key, pc_up
from dcml_movement_read import DcmlLabel, DcmlMovement
from dcml_ours_read import OurMovement, OurSpan, key_at

# Triad family: the quality with any seventh dropped. Augmented sixths are their own family.
_DCML_TRIAD: dict[str, str] = {
    "M": "M", "m": "m", "o": "o", "+": "+", "Mm7": "M", "MM7": "M", "mm7": "m", "mM7": "m",
    "o7": "o", "%7": "o", "+7": "+", "+M7": "+", "It": "aug6", "Ger": "aug6", "Fr": "aug6"}
_OUR_QUALITY: dict[str, tuple[str, str]] = {          # ours -> (DCML chord_type, triad family)
    "major": ("M", "M"), "minor": ("m", "m"), "diminished": ("o", "o"), "dom7": ("Mm7", "M"),
    "major7": ("MM7", "M"), "minor7": ("mm7", "m"), "halfdim7": ("%7", "o"), "dim7": ("o7", "o"),
    # the identifier's augmented template, and the qualities only an expert names (R4)
    "augmented": ("+", "+"), "minmaj7": ("mM7", "m"), "augmaj7": ("+M7", "+"),
    "italian6": ("It", "aug6")}
OUR_CADENCE: dict[str, str] = {
    "PAC": "PAC", "IAC": "IAC", "HC": "HC", "Phrygian": "HC", "deceptive": "DC", "evaded": "EC", "plagal": "PC",
    "unknown": "?"}
CONFIDENCE_BANDS: tuple[tuple[str, float], ...] = (
    ("<0.5", 0.5), ("0.5-0.75", 0.75), ("0.75-1", 1.0), ("=1", float("inf")))
_RELATIVE_SEMITONES = 3                     # a minor key's tonic sits 3 below its relative major
_FIFTH_SEMITONES = (5, 7)

Stretch = tuple[Fraction, Fraction, DcmlLabel]          # (lo, hi) whole notes from the bar line


def measure_stretches(dcml: DcmlMovement) -> dict[int, list[Stretch]]:
    """Each measure's chord-label stretches, measure-relative, the label in force carried over."""
    chorded: dict[int, list[DcmlLabel]] = {}
    for label in dcml.labels:
        if label.root_pc is not None:
            chorded.setdefault(label.at.mc, []).append(label)
    out: dict[int, list[Stretch]] = {}
    carry: DcmlLabel | None = None
    for mc in sorted(dcml.measures):
        points = [(label.at.onset, label) for label in
                  sorted(chorded.get(mc, []), key=lambda label: label.at.onset)]
        if carry is not None and (not points or points[0][0] > 0):
            points.insert(0, (Fraction(0), carry))
        ends = [t for t, _l in points[1:]] + [dcml.measures[mc].act_dur]
        out[mc] = [(t, end, label) for (t, label), end in zip(points, ends) if end > t]
        carry = points[-1][1] if points else carry
    return out


def placed_stretches(dcml: DcmlMovement, al: Alignment) -> list[Stretch]:
    """Every placed occurrence's stretches, on OUR axis."""
    by_mc = measure_stretches(dcml)
    return [(p.our_start + lo, p.our_start + hi, label)
            for p in al.placements for lo, hi, label in by_mc[p.mc]]


def chord_tally(dcml: DcmlMovement, al: Alignment, ours: OurMovement) -> Counter[str]:
    tally: Counter[str] = Counter()
    for lo, hi, label in placed_stretches(dcml, al):
        assert label.chord_type in _DCML_TRIAD, (
            f"{dcml.name}: DCML chord type {label.chord_type!r} is not in the triad table; add it")
        tally["total"] += float(hi - lo)
        for span in ours.spans:
            overlap = min(hi, span.hi) - max(lo, span.lo)
            if overlap > 0:
                _score_span(tally, label, span, float(overlap))
    return tally


def _score_span(tally: Counter[str], label: DcmlLabel, span: OurSpan, w: float) -> None:
    assert span.quality in _OUR_QUALITY, f"tHarmony quality {span.quality!r} has no DCML mapping"
    full, triad = _OUR_QUALITY[span.quality]
    root = span.root_pc == label.root_pc
    band = next(name for name, edge in CONFIDENCE_BANDS if span.confidence < edge)
    tally["covered"] += w
    tally["root"] += w * root
    tally["bass"] += w * (span.bass_pc == label.bass_pc)
    tally["root+triad"] += w * (root and triad == _DCML_TRIAD[label.chord_type])
    tally["root+quality"] += w * (root and full == label.chord_type)
    tally[f"covered{band}"] += w
    tally[f"root{band}"] += w * root


def key_tally(dcml: DcmlMovement, al: Alignment, ours: OurMovement) -> Counter[str]:
    """Labelled time by key class; `home_*` / `away_*` split it by whether the EXPERTS' local key
    is the movement's global key, so a detector that never modulates shows as `away_same` 0."""
    tally: Counter[str] = Counter()
    home = global_key(dcml.global_key)
    for lo, hi, label in placed_stretches(dcml, al):
        span, kind = float(hi - lo), _key_class(label.key, key_at(ours, lo))
        side = "home" if label.key == home else "away"
        tally["total"] += span
        tally[kind] += span
        tally[side + "_total"] += span
        tally[side + "_same"] += span * (kind == "same")
    return tally


def _key_class(theirs: Key, mine: Key | None) -> str:
    if mine is None:
        return "none"
    if mine == theirs:
        return "same"
    if mine[0] == theirs[0]:
        return "parallel"
    major, minor = (mine, theirs) if theirs[1] else (theirs, mine)
    if major[1] != minor[1] and pc_up(minor[0], major[0]) == _RELATIVE_SEMITONES:
        return "relative"
    if pc_up(theirs[0], mine[0]) in _FIFTH_SEMITONES:
        return "fifth"
    return "other"


def cadence_pairs(dcml: DcmlMovement, al: Alignment,
                  ours: OurMovement) -> tuple[list[tuple[str, str]], list[str], list[str]]:
    """(matched (DCML type, our type) pairs, missed DCML types, unmatched our types)."""
    windows = [(p.our_start, p.our_start + dcml.measures[p.mc].act_dur) for p in al.placements]
    theirs = sorted(((p.our_start + label.at.onset, label.cadence, dcml.measures[p.mc].bar_len)
                     for p in al.placements for label in dcml.labels
                     if label.cadence and label.at.mc == p.mc), key=lambda c: c[0])
    mine = [(t, OUR_CADENCE[kind]) for t, kind in ours.cadences
            if any(lo <= t < hi for lo, hi in windows)]
    claimed: set[int] = set()
    matched: list[tuple[str, str]] = []
    missed: list[str] = []
    for t, kind, bar_len in theirs:
        near = [(abs(m - t), i) for i, (m, _k) in enumerate(mine)
                if i not in claimed and abs(m - t) <= bar_len / 2]
        if not near:
            missed.append(kind)
            continue
        index = min(near)[1]
        claimed.add(index)
        matched.append((kind, mine[index][1]))
    return matched, missed, [k for i, (_t, k) in enumerate(mine) if i not in claimed]
