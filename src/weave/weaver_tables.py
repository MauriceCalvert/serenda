# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""The certified tables and the Step-0 admission predicate (weave_solution_from_fable Step 0/1).

The weave draws every note from certified tables of the complex, computed once (deterministic): the
ORBIT (register permutations that certify, looped so the seam is included), the TRANSPOSITION levels,
the tonal-answer repair, the DISPLACEMENT dovetail shifts, the STRETTO deltas, and the SEQUENCE
models. This module owns the two that were missing (orbit, admission) and re-exports the rest so the
engine reads one table surface.

``admissible`` states the Step-0 contract for a complex ON ITS OWN (stations, episodes and a
repairable answer exist). The realizer does NOT call it, and it could not decide a piece: whether an
itinerary can be placed depends on the PLAN too -- each development entry needs an orbit order with the
subject in THAT entry's lead voice (a complex whose orbit only ever puts the subject on top cannot
place an entry the plan leads from the middle). The refusal the weave makes is per itinerary, in
``weaver_search``: a fixed station with no candidate refuses the search at once (finding #0376).
"""
from fractions import Fraction
from itertools import permutations

from common.constants import FULL_MIDI_RANGE
from weave.weave_complex import FREE, WeaveComplex, certified_seating, certify_complex
from weave.weave_entry import entry_notes, level_feasible, transposition_levels
from weave.weave_episode import sequence_models
from weave.weave_gate import cheapest_first, clean_tier
from weave.weave_note import surface_sorted, to_notes

_UNBOUNDED: dict[int, tuple[int, int]] = dict.fromkeys(range(8), FULL_MIDI_RANGE)
# Content-keyed memo of the deterministic orbit table (recomputed identically per candidate otherwise),
# keyed on the material AND certified_seating -- the centres the band-clear keeps (#0379 point 3).
_ORBIT_MEMO: dict[tuple, tuple[tuple[int, ...], ...]] = {}


def orbit(cx: WeaveComplex) -> tuple[tuple[int, ...], ...]:
    """The Orbit table: the register permutations ``order`` (line id per voice) whose level-0
    statement is counterpoint-clean over TWO looped statements (the seam included, per the design),
    in the fixed order ``itertools.permutations`` yields. Certified under UNBOUNDED ranges (register
    fit is screened at deployment); the complex is octave-invertible, so typically all ``n!`` certify;
    the realizer walks this set as the entry's seat candidates."""
    key: tuple = (cx.key, cx.metre, certified_seating(cx), cx.parts,
                  tuple((ln.degrees, ln.durations, ln.pitch_levels) for ln in cx.lines))
    if key in _ORBIT_MEMO:
        return _ORBIT_MEMO[key]
    wide: WeaveComplex = certify_complex(cx)
    span: Fraction = cx.lines[0].total   # the complex's own length: the second statement follows the first
    tiered: list[tuple[tuple[int, ...], int | None]] = []
    for order in _orders(cx):
        looped = (entry_notes(cx=wide, order=order, level=0, onset=Fraction(0), prov="orb")
                  + entry_notes(cx=wide, order=order, level=0, onset=span, prov="orb2"))
        tiered.append((order, clean_tier(notes=to_notes(surface_sorted(looped), cx.key), metre=cx.metre,
                                         compass=_UNBOUNDED)))
    _ORBIT_MEMO[key] = tuple(cheapest_first(tiered))
    return _ORBIT_MEMO[key]


def _orders(cx: WeaveComplex) -> list[tuple[int, ...]]:
    """Every order of the complex over its parts, ``itertools.permutations``' order: each line in one part, and over
    a four-part weave the FREE part anywhere but the foundation, which always carries a line (``weave_free``)."""
    ids: tuple[int, ...] = tuple(range(len(cx.lines))) + (FREE,) * cx.free_parts
    return [o for o in dict.fromkeys(permutations(ids)) if o[cx.parts.foundation] != FREE]


def orbit_for_lead(cx: WeaveComplex, lead_voice: int) -> tuple[tuple[int, ...], ...]:
    """The certified orbit permutations that seat the SUBJECT (line 0) in register position
    ``lead_voice`` -- the seat candidates for a development entry led by that voice."""
    return tuple(order for order in orbit(cx) if order[lead_voice] == 0)


def admissible(cx: WeaveComplex) -> bool:
    """Step-0 admission (weave_solution_from_fable Step 0): the complex admits the weave iff the home
    register ordering certifies (orbit non-empty), at least TWO whole-complex transposition levels
    besides 0 certify (stations exist), at least one sequence model certifies (episodes exist), and a
    non-zero level is clean as written (S4gg: no one-note repair). The stretto/displacement tables
    are genre-dependent (deploy-or-substitute), so they are NOT admission blockers. NOT called by the
    realizer (module docstring): the refusal a piece gets is ``weaver_search``'s, per itinerary."""
    if not orbit(cx):
        return False
    if len([lvl for lvl in transposition_levels(cx) if lvl != 0]) < 2:
        return False
    if not sequence_models(cx, copies=3):
        return False
    return any(level_feasible(cx, lvl) for lvl in (-3, -2, -1, 1, 2, 3))
