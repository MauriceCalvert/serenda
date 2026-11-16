"""How Bach APPROACHES a key-area arrival (docs/Tier3_Design/harmonic_journey_spine.md S6.4, S9): is the chord just
before the new area's first chord the incoming key's APPLIED dominant?

An ARRIVAL is a chord whose `tHarmony.local_key` differs from the chord before it (`local_key` is the key area of the
chord's bar, `interpret_tonal._harmonise`). Its approach is the chord before it, in the outgoing key:
- `dominant_root`: that chord's root is the incoming tonic's dominant;
- `applied`: it is, AND it carries a pitch class foreign to the outgoing key's natural scale (a raised third, a
  seventh) -- an applied dominant, the chord the planner adds for a stated arrival. C major before an F area is the
  dominant's root but no applied dominant: it is C's own tonic, an oblique pivot.
Pure: the tool reads the rows, this counts them.
"""
from __future__ import annotations

from collections.abc import Sequence

from analysis.harmony.journey_mine import parse_key
from theory.chord_spelling import quality_pcs
from theory.harmony_scale import MAJOR_SCALE_ST, MINOR_SCALE_ST

_FIFTH: int = 7                  # semitones from a tonic to its dominant
_PCS: int = 12


def _scale(key: str) -> frozenset[int]:
    tonic, mode = parse_key(key=key)
    return frozenset((tonic + s) % _PCS for s in (MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST))  # lawcheck: L028 pitch-class fold


def arrival_counts(chords: Sequence[tuple[str, int, str]]) -> tuple[int, int, int]:
    """(arrivals, dominant_root, applied) over one movement's chords, each (local_key, root_pc, quality) in onset
    order (module docstring)."""
    arrivals = dominant_root = applied = 0
    for (out_key, root, quality), (in_key, _r, _q) in zip(chords, chords[1:]):
        if in_key == out_key:
            continue
        arrivals += 1
        if root != (parse_key(key=in_key)[0] + _FIFTH) % _PCS:  # lawcheck: L028 pitch-class fold
            continue
        dominant_root += 1
        applied += int(not quality_pcs(root_pc=root, quality=quality) <= _scale(out_key))
    return arrivals, dominant_root, applied
