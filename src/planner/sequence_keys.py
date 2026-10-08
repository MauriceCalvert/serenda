"""A sequence link's KEY and HARMONY (docs/Tier3_Design/toccata.md S6q.2): the key a degree of the home key
tonicises, and the two slots a link bar sounds -- the dominant seventh of x, then x.

- **The key:** `key_planner.degree_key`'s, the mode of the degree's diatonic triad; MINOR where that triad is
  diminished (910/2 b61: ii of F# minor sounds as G# minor). Named on the home key's side (sharps in a sharp key, as
  the journey resolver names its keys), so a sharp home's links spell with sharps.
- **The slots:** `[bar, half)` V7 of x (function D, numeral `V7`, the chord's pcs outside x's natural scale read as
  RAISED naturals: a minor x's leading tone), `[half, bar)` x's triad (function T, numeral `I` or `i`). They REPLACE
  the grid's own slots over the link bars after the grid is planned (the precedent: the sweep's held groups, S6d.2 M4).
"""
from __future__ import annotations

from fractions import Fraction

from common.constants import PITCH_CLASS_NAMES, PITCH_CLASS_NAMES_FLAT
from common.domain import HarmonicGrid, HarmonicSlot
from common.domain_sequence import SequenceRow
from planner.key_journey_resolver import SHARP_KEYS
from planner.key_planner import degree_key
from planner.sequence_path import link_degrees
from theory.grid_harmony import natural_scale_pcs, triad_pcs
from theory.harmony_scale import parse_key

_PCS: int = 12
_FIFTH: int = 7
_DOM7: tuple[int, ...] = (0, 4, 7, 10)
_MINOR: str = "m"


def link_key(*, home: str, degree: int) -> str:
    """The key the link on *degree* of *home* tonicises (module docstring)."""
    pc: int = natural_scale_pcs(key=home)[degree - 1]
    found: str | None = degree_key(key=home, degree=degree)
    minor: bool = found is None or found.endswith(_MINOR)
    names = PITCH_CLASS_NAMES if home in SHARP_KEYS else PITCH_CLASS_NAMES_FLAT
    return names[pc] + (_MINOR if minor else "")


def link_keys(*, row: SequenceRow, links: int, home: str) -> tuple[str, ...]:
    """Every link's key along the row's path (`sequence_path.link_degrees`): read alike by the grid and the plan."""
    return tuple(link_key(home=home, degree=d) for d in link_degrees(row, links=links, home=home))


def _raised(pcs: frozenset[int], *, key: str) -> frozenset[int]:
    """The chord pcs outside *key*'s natural scale, each as the natural a semitone below it (#0360)."""
    scale: tuple[int, ...] = natural_scale_pcs(key=key)
    out = frozenset((pc - 1) % _PCS for pc in pcs if pc not in scale)  # lawcheck: L028 pitch-class fold
    assert out <= set(scale), f"{key}: chord pcs {sorted(pcs)} hold a tone that is no raised natural of the key"
    return out


def link_slots(*, start: Fraction, bar: Fraction, key: str) -> tuple[HarmonicSlot, HarmonicSlot]:
    """The link bar's two slots (module docstring)."""
    root, mode = parse_key(key)
    dom: int = (root + _FIFTH) % _PCS  # lawcheck: L028 pitch-class fold
    v7 = frozenset((dom + i) % _PCS for i in _DOM7)  # lawcheck: L028 pitch-class fold
    half: Fraction = start + bar / 2
    return (HarmonicSlot(start=start, end=half, local_key=key, function="D", numeral="V7", root_pc=dom, chord_pcs=v7,
                         raised_natural_pcs=_raised(v7, key=key), is_dominant_prep=False),
            HarmonicSlot(start=half, end=start + bar, local_key=key, function="T",
                         numeral="i" if mode == "minor" else "I", root_pc=root,
                         chord_pcs=triad_pcs(key=key, root_degree=1), raised_natural_pcs=frozenset(),
                         is_dominant_prep=False))


def author_links(*, grid: HarmonicGrid, start_bar: int, keys: tuple[str, ...], bar: Fraction) -> HarmonicGrid:
    """*grid* with the link bars from *start_bar* re-slotted as their keys say (module docstring)."""
    lo, hi = (start_bar - 1) * bar, (start_bar - 1 + len(keys)) * bar
    kept = [s for s in grid.slots if not lo <= s.start < hi]
    assert all(s.end <= lo or s.start >= hi for s in kept), (
        f"the grid's slots straddle the sequence's bars {start_bar}-{start_bar + len(keys) - 1}")
    links = [s for i, key in enumerate(keys) for s in link_slots(start=lo + i * bar, bar=bar, key=key)]
    return HarmonicGrid(slots=tuple(sorted(kept + links, key=lambda s: s.start)))
