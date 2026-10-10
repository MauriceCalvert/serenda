"""The CLASS of a grip -- the names the grip table counts by and the grip search prices by (G3d,
`docs/Tier3_Design/scarlatti_grips/design.md` S6.2-S6.6). ONE definition (L017) for the miner
(`analysis.keyboard_grips_shape`, which re-exports these) and the surface's grip candidates, so a candidate is priced
under exactly the class it was mined as; it sits in `common/` because the surface may not import `analysis/` (A009).

- **Upper** (the right hand's line is its TOP): a dyad's interval below the line -- `third` (3-4 semitones), `sixth`
  (8-9), `octave` (12), `fifth` (7) -- else `other` (another interval, or three or more notes). Its context is the
  LINE's ROLE in the chord sounding there: `root`, `third`, `fifth`, `seventh`, or `other` (no member).
- **Lower** (the left hand's line is its BOTTOM): the shape of the pitches above the bass -- `octave`, `third`,
  `fifth` (perfect), `sixth`, the close triads `triad_53` (a third and a fifth), `triad_63` (a third and a sixth) and
  `triad_64` (a fourth and a sixth) -- else `other`. Its context is the bass's register BAND, cut where Scarlatti's
  left hand changes shape (bE: octaves below 48, thirds and triads from 55). A tritone above a bass is ambiguous by
  letter (a fourth or a fifth) and is `other`; inside a triad the third decides it (a diminished triad is `triad_53`).
"""
from __future__ import annotations

from bisect import bisect_right
from collections.abc import Mapping

from common.domain_model_parts import PITCH_CLASSES

OTHER: str = "other"
UPPER_INTERVALS: tuple[str, ...] = ("third", "sixth", "octave", "fifth")
ROLES: tuple[str, ...] = ("root", "third", "fifth", "seventh", OTHER)
LOWER_SHAPES: tuple[str, ...] = ("octave", "third", "fifth", "sixth", "triad_53", "triad_63", "triad_64")
BAND_EDGES: tuple[int, ...] = (48, 55, 60)
BANDS: tuple[str, ...] = ("<48", "48-54", "55-59", ">=60")
# A left-hand bar RE-STRIKES (G3d.2 S4.2) when it strikes at least this many grips on one bass pitch: the miner
# counts the row's rate over such bars, the planner flags only such bars (L017).
RESTRIKE_MIN_GRIPS: int = 2

_UPPER_BY_SEMITONES: dict[int, str] = {3: "third", 4: "third", 8: "sixth", 9: "sixth", 12: "octave", 7: "fifth"}
_LOWER_BY_SEMITONES: dict[tuple[int, ...], str] = {
    (12,): "octave", (3,): "third", (4,): "third", (7,): "fifth", (8,): "sixth", (9,): "sixth",
    (3, 6): "triad_53", (3, 7): "triad_53", (4, 7): "triad_53", (4, 8): "triad_53",
    (3, 8): "triad_63", (3, 9): "triad_63", (4, 9): "triad_63",
    (5, 8): "triad_64", (5, 9): "triad_64", (6, 9): "triad_64"}


def upper_interval(*, line: int, pitches: tuple[int, ...]) -> str:
    """An upper grip's class: a dyad's interval below its line (the top), else `other`."""
    if len(pitches) != 2:
        return OTHER
    return _UPPER_BY_SEMITONES.get(line - min(pitches), OTHER)


def lower_shape(pitches: tuple[int, ...]) -> str:
    """A lower grip's shape: its other pitches' intervals above the bass (the bottom)."""
    bass: int = min(pitches)
    return _LOWER_BY_SEMITONES.get(tuple(sorted(p - bass for p in pitches if p != bass)), OTHER)


def lower_class(shape: str) -> str:
    """The class a lower grip keeps chord to chord: its shape, the three close triads one class (W1-02 f's '3+')."""
    return "triad" if shape.startswith("triad") else shape


def chord_role(*, pc: int, reference_pc: int, members: Mapping[int, str]) -> str:
    """The ROLE pitch class *pc* plays in a chord (`ROLES`): its member's role, *members* mapping each member's
    semitones above *reference_pc* to its role, or `OTHER` when *pc* is no member. The ONE role reading (L017): the
    miner calls it with an expert label's members (`analysis.keyboard_grips_shape`, the DCML chord type), the grip
    candidates with the slot chord's (`surface.surface_grip_candidates`, its stacked-third letters)."""
    assert set(members.values()) <= set(ROLES), f"chord roles {sorted(set(members.values()))} outside {ROLES}"
    return members.get((pc - reference_pc) % PITCH_CLASSES, OTHER)  # lawcheck: L028 pitch-class wrap


def band(bass: int) -> str:
    """The register band of a bass pitch (`BAND_EDGES`)."""
    assert len(BANDS) == len(BAND_EDGES) + 1, "one band name per interval between the edges"
    return BANDS[bisect_right(BAND_EDGES, bass)]
