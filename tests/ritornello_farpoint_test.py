"""Ritornello far-point (B7) station tests (finding #0146, E004/E007).

#0146 renders the B7 station bars as sustained harmonic PILLARS (re-struck
halves) instead of the former one-beat quarter-note canon, which in two voices
read as a thin *arrival* landing just before B7's four-bar dominant pedal --
"dominant preparation after the arrival it should prepare". The pillar
predicate is falsifiable: it accepts the new station bar and rejects the old
ascending quarter-note arrival fixture (E007).
"""

from fractions import Fraction

import grammar.figures.ritornello.figure_registry  # noqa: F401 (registers the figures)
from common.domain import CadenceSpec, Note
from grammar.render_dispatch import render_segment
from grammar.figures.ritornello.grid_builder import build_grid
from grammar.figures.ritornello.plan_builder import plan_movement

_HOME = "G"
_SEED = 42
_HALF = Fraction(1, 2)
_QUARTER = Fraction(1, 4)


def _b7_first_station_bar() -> tuple[list[Note], Fraction]:
    """Render the B7 segment and return its first bar (always a station) plus
    that bar's onset. B7 opens with `station` (repeat 2 or 3) per
    data/grammars/ritornello/bar_programs.yaml, so bar 1 of the segment is a
    station regardless of the seed-drawn station count."""
    plan = plan_movement(seed=_SEED, home_key=_HOME, requested=None)
    final = CadenceSpec(bar=plan.total_bars + 2, cadence_type="PAC",  # appended past the body
                        local_key=plan.home_key, suspension=None, bars=2,
                        octaves={})
    grid = build_grid(plan=plan, final_cadence=final)
    seg = next(s for s in plan.b_segments if s.kind == "B7")
    notes = render_segment(seg=seg, grid=grid)
    onset0: Fraction = Fraction(seg.start_bar - 1)
    bar: list[Note] = [n for n in notes if onset0 <= n.onset < onset0 + 1]
    return bar, onset0


def _reads_as_pillar(bar_notes: list[Note]) -> bool:
    """A station bar reads as a harmonic freeze, not an arrival, when every
    note is a sustained half (no quarter-or-shorter strike, so no unfolding
    climax) and the upper voice never ASCENDS across the bar (the old arrival
    climbed root -> third -> fifth)."""
    if not bar_notes:
        return False
    if any(n.duration != _HALF for n in bar_notes):
        return False
    rh: list[Note] = sorted((n for n in bar_notes if n.voice == 0),
                            key=lambda n: n.onset)
    if len(rh) < 2:
        return False
    return all(later.pitch <= earlier.pitch for earlier, later in zip(rh, rh[1:]))


def check_b7_station_reads_as_pillar_and_is_falsifiable() -> None:
    bar, onset0 = _b7_first_station_bar()
    assert _reads_as_pillar(bar), "B7 station lost its pillar reading (#0146)"
    # The OLD arrival gesture: a half on the root, then the triad UNFOLDING
    # upward in two quarter strikes -- the predicate must reject it (E007).
    root: int = min(n.pitch for n in bar if n.voice == 0)
    arrival: list[Note] = [
        Note(pitch=root, onset=onset0, duration=_HALF, voice=0, degree=1),
        Note(pitch=root + 2, onset=onset0 + _HALF, duration=_QUARTER, voice=0,
             degree=3),
        Note(pitch=root + 4, onset=onset0 + _HALF + _QUARTER, duration=_QUARTER,
             voice=0, degree=5),
    ]
    assert not _reads_as_pillar(arrival), (
        "the pillar predicate accepted the old ascending quarter-note arrival "
        "-- it proves nothing (E007)"
    )


def check_b7_station_has_no_short_strikes() -> None:
    """No attack shorter than a half anywhere in the station bar -- the
    arrival gesture's quarter strikes are gone in both hands (#0146)."""
    bar, _ = _b7_first_station_bar()
    assert bar, "B7 produced no station bar"
    assert all(n.duration == _HALF for n in bar), (
        "a station bar still emits a sub-half strike -- not a pillar (#0146)"
    )


def check_b7_station_is_deterministic() -> None:
    """The render is pure (A005): two renders of the B7 station agree."""
    first, _ = _b7_first_station_bar()
    second, _ = _b7_first_station_bar()
    assert first == second, "B7 station render is not deterministic (A005)"
