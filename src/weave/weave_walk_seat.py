# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""The walking bass's SEATS and SPELLING (docs/Tier3_Design/fortspinnung/design_fortspinnung.md S8.13.3 W1, S8.13.9 R3).

A bass note is a diatonic POSITION in the station key (``BassNote.pos``) sounded as the natural scale, RAISED where
its slot raises that pitch class (``raised_natural_pcs``, no contextual exception), so the engine's own spelling never
moves it (asserted after every half bar). The SEAT on each half-bar line is the planned chord's ROOT or THIRD, Bach's
mined preferred member first (the idiom's seat table, by the root motion into the seat); a diminished triad seats its
third only. Seats lie in the foundation's compass; SPACING (a fourth or more below the lowest upper note) is a PREFERENCE
since his ruling of 2026-10-07 (S8.13.17, ``weave_walk_half``), the seat's root or third (his Q5) stays hard.
"""
from collections.abc import Sequence
from dataclasses import dataclass
from fractions import Fraction
from functools import cache

from common.domain import Note
from common.ticks import Ticks
from theory.grid_harmony import degree_of_pc
from theory.harmony_scale import MAJOR_SCALE_ST, MINOR_SCALE_ST, diatonic_pos_to_midi, parse_key
from weave.weave_walk_frame import Frame

POSITIONS: int = 75            # diatonic positions searched for a seat: every MIDI pitch a compass can hold
# root motion into a seat (semitones mod 12) -> the seat table's class; a step and a third are classed below
_MOTION_CLASS: dict[int, str] = {0: "same_after_other", 5: "fifth_fall", 7: "fifth_rise", 6: "tritone"}
_STEPS: frozenset[int] = frozenset({1, 2, 10, 11})


@dataclass(frozen=True)
class BassNote:
    pos: int                    # diatonic position in the station key
    pitch: int
    onset: Ticks
    duration: Ticks


@cache
def _scale(key: str) -> tuple[int, tuple[int, ...]]:
    root_pc, mode = parse_key(key=key)
    return root_pc, MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST


def pitch_of(fr: Frame, pos: int, t: Ticks) -> int:
    """Position *pos* sounded at *t*: the natural scale, raised where the slot raises that pitch class -- a pure
    function of the frame, read from its table (``WalkMemo.pitches``, filled on first use; S8.13.20 C2)."""
    key: tuple[int, int] = (pos, t.ticks)
    got: int | None = fr.memo.pitches.get(key)
    if got is None:
        got = fr.memo.pitches[key] = _sounded(fr, pos, t)
    return got


def _sounded(fr: Frame, pos: int, t: Ticks) -> int:
    root_pc, scale = _scale(fr.cx.key)
    natural: int = diatonic_pos_to_midi(pos=pos, root_pc=root_pc, scale=scale)
    return natural + (1 if natural % 12 in fr.slot(t).raised_natural_pcs else 0)  # lawcheck: L028 a pitch class


def preferred(fr: Frame, k: int) -> str:
    """The seat table's preferred member at half bar *k* (the first half bar seats its root)."""
    if k == 0:
        return "root"
    d: int = (fr.slots[k].root_pc - fr.slots[k - 1].root_pc) % 12  # lawcheck: L028 root motion, a pitch-class interval
    cls: str | None = _MOTION_CLASS.get(d)
    if cls is None:
        cls = "step_after_other" if d in _STEPS else "third_root_new"
    return fr.idiom.preferred.get(cls, "root")


def _members(fr: Frame, k: int) -> list[tuple[str, int]]:
    """(member, pc) of half bar *k*'s seats: root and third, the preferred first; a diminished triad its third only."""
    slot = fr.slots[k]
    third: int = next(pc for pc in slot.chord_pcs if (pc - slot.root_pc) % 12 in (3, 4))  # lawcheck: L028 a third above the root
    if (slot.root_pc + 6) % 12 in slot.chord_pcs and (third - slot.root_pc) % 12 == 3:  # lawcheck: L028 the diminished fifth
        return [("third", third)]
    pref: str = preferred(fr, k)
    return sorted([("root", slot.root_pc), ("third", third)], key=lambda m: m[0] != pref)


def seats(fr: Frame, k: int) -> list[tuple[str, int]]:
    """(member, pos) seats at half bar *k*, in member order then upward (module docstring)."""
    t: Fraction = fr.halves[k]
    lo, hi = fr.cx.compass[fr.foundation]
    out: list[tuple[str, int]] = []
    for member, pc in _members(fr, k):
        for pos in range(POSITIONS):
            p: int = pitch_of(fr, pos, t)
            if p % 12 == pc and lo <= p <= hi:  # lawcheck: L028 a pitch class
                out.append((member, pos))
    return out


def as_notes(fr: Frame, line: Sequence[BassNote]) -> list[Note]:
    """The walk as the checker's notes, in the foundation part."""
    return [Note(pitch=n.pitch, onset=n.onset, duration=n.duration, voice=fr.foundation,
                 degree=degree_of_pc(pc=n.pitch % 12, key=fr.cx.key), local_key=fr.cx.key) for n in line]  # lawcheck: L028 a pitch class
