"""The SUSPENSIONS of an Adagio's chordal body and the choices at a strike (docs/Tier3_Design/toccata.md S6h.3, S6i.3),
split out of `planner.chordal_heads` at the M008 gate; the rules are stated there.
"""
from __future__ import annotations

from fractions import Fraction
from itertools import product

from common.domain import HarmonicSlot
from planner.chordal_figure import dissonant
from planner.chordal_heads import ALTO, TOP, ChordalRequest, Step, options
from theory.grid_harmony import natural_scale_pcs
from theory.metre import VALID_DURATIONS

_PITCH_CLASSES: int = 12
_STEP: frozenset[int] = frozenset({1, 2})       # a scale step down, in semitones
_STEP_SEMITONES: int = 2                        # a resolution moves this far at most


def free(r: ChordalRequest, *, k: int, i: int) -> bool:
    """Whether part *i* MOVES NOT over strike *k* (module docstring), so it may suspend there."""
    cell = r.roles[k].cell
    if i == TOP:
        return cell.top.onsets in ((), (Fraction(0),))
    return i != ALTO or set(cell.inner) <= {Fraction(0)}


def _diatonic(*, pitch: int, slot: HarmonicSlot) -> bool:
    """Whether *pitch* is a degree of the slot's key or a natural it raises: a scale step, not a chromatic one."""
    scale: frozenset[int] = frozenset(natural_scale_pcs(slot.local_key))
    raised = frozenset((pc + 1) % _PITCH_CLASSES for pc in slot.raised_natural_pcs)  # lawcheck: L028 pc
    return pitch % _PITCH_CLASSES in (scale - slot.raised_natural_pcs) | raised  # lawcheck: L028 pc


def suspension_option(r: ChordalRequest, *, k: int, prev: int, prev_len: Fraction) -> int | None:
    """The resolution of holding *prev* (sounded *prev_len* before strike *k*, re-struck on the beat before where
    longer) over strike *k*'s first beat (module docstring), or None where the strike cannot carry a suspension."""
    s, slot = r.strikes[k], r.slots[k]
    if k == 0 or not s.opens_slot or s.onset in r.seams or prev % _PITCH_CLASSES in slot.chord_pcs:  # lawcheck: L028
        return None
    if s.duration <= r.beat or min(prev_len, r.beat) + r.beat not in VALID_DURATIONS:
        return None
    if not _diatonic(pitch=prev, slot=slot):
        return None
    below = [prev - d for d in sorted(_STEP) if (prev - d) % _PITCH_CLASSES in slot.chord_pcs  # lawcheck: L028 pc
             and _diatonic(pitch=prev - d, slot=slot)]
    return below[0] if below else None


def _resolves(r: ChordalRequest, *, k: int, head: int, held_from: tuple[tuple[int, Fraction], ...]) -> bool:
    """Whether the top's *head* at strike *k* resolves its line's last note before it, where that note is a dissonance
    over its slot: by a step (S6i.5, Bob's BLOCKER on D/1004 b12-13, a seventh left by a leap). Hard, by S6f.2's ruling on
    passing-tone treatment."""
    if not held_from or k == 0:
        return True
    last: int = held_from[TOP][0]
    return not dissonant(pitch=last, slot=r.slots[k - 1]) or abs(head - last) <= _STEP_SEMITONES


def head_sets(r: ChordalRequest, *, k: int, held_from: tuple[tuple[int, Fraction], ...]) -> list[Step]:
    """Every choice at strike *k*: each part a plain head or, where it is `free` and `suspension_option` allows, its
    held note; no two parts on one key, none on the bass's. *held_from* is each part's last sounding pitch and how long
    it has sounded."""
    bass: int = r.strikes[k].bass
    per_part: list[list[tuple[int, int | None]]] = []
    for i in range(len(r.parts)):
        plain: list[tuple[int, int | None]] = [(p, None) for p in options(r, k=k, i=i)
                                               if i != TOP or _resolves(r, k=k, head=p, held_from=held_from)]
        held: int | None = None if not held_from or not free(r, k=k, i=i) else suspension_option(
            r, k=k, prev=held_from[i][0], prev_len=held_from[i][1])
        per_part.append(plain + ([(held_from[i][0], held)] if held is not None else []))
    out: list[Step] = []
    for combo in product(*per_part):
        pitches: tuple[int, ...] = tuple(p for p, _res in combo)
        if len(set(pitches)) == len(pitches) and bass not in pitches:
            out.append(Step(heads=pitches, held=frozenset(i for i, (_p, res) in enumerate(combo) if res is not None),
                            resolves=tuple((i, res) for i, (_p, res) in enumerate(combo) if res is not None)))
    return out
