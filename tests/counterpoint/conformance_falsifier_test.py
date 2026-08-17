# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""Falsifiers (design S6): every checker ships with a fixture it MUST reject.

For each vertical law, a hand-seeded pair violating exactly that law is:
  * FAULTED by the real check_piece with that law's kind (the fixture is genuinely dirty);
  * ADMITTED by a model built WITHOUT that one law (the law is the sole rejecter -- it
    carries weight, it is not vacuous);
  * REFUSED by the full legal model (the law does its job).
Deterministic: pinned pairs, not a sampled enumeration.
"""

from fractions import Fraction

from counterpoint.law_crossing import add_voice_crossing
from counterpoint.law_dissonance import add_unprepared_dissonance
from counterpoint.law_exposed import add_exposed_second
from counterpoint.law_geometry import add_physical_leap
from counterpoint.law_parallels import add_parallel_perfect
from counterpoint.melodic import build_melodic
from counterpoint.model_grid import build_grid
from counterpoint.vertical import build_verticals
from tests.counterpoint.support import (
    build, cells_from_notes, detector_hard_faults, feasible, make_frame, pin_realised,
    tonic_slot,
)

_VERTICAL_LAWS = {
    "parallel_perfect": add_parallel_perfect,
    "unprepared_dissonance": add_unprepared_dissonance,
    "exposed_second": add_exposed_second,
}

# (kind, metre, n_bars, subject midis, cs midis) -- each pinned pair violates one law.
_FIXTURES = [
    ("parallel_perfect", (2, 4), 1, [72, 74], [65, 67]),
    ("unprepared_dissonance", (2, 4), 1, [74, 76], [72, 74]),
    ("exposed_second", (4, 4), 1, [72, 79, 72, 74], [69, 77, 69, 71]),
]
_RANGES = {0: (55, 84), 1: (55, 84)}
_LEAP = {0: 14, 1: 14}


def _frame(metre, n_bars):
    bar = Fraction(metre[0], metre[1])
    return make_frame(key="C", metre=metre, slots=(tonic_slot("C", 0, Fraction(0), bar * n_bars),),
                      n_bars=n_bars, ranges=_RANGES, max_leap=_LEAP)


def _pin(gm, subj, cs) -> None:
    dur_s = [Fraction(1, 4)] * len(subj)
    dur_c = [Fraction(1, 4)] * len(cs)
    pin_realised(gm, 0, cells_from_notes(dur_s, subj, gm.geom.unit, gm.n_cells))
    pin_realised(gm, 1, cells_from_notes(dur_c, cs, gm.geom.unit, gm.n_cells))


def _model_without(kind, frame):
    gm = build_grid(frame=frame)
    vt = build_verticals(gm=gm)
    md = build_melodic(gm=gm)
    for name, adder in _VERTICAL_LAWS.items():
        if name != kind:
            adder(gm=gm, vt=vt, md=md)
    add_voice_crossing(gm=gm, vt=vt)
    add_physical_leap(gm=gm)
    return gm


def check_each_law_is_load_bearing() -> None:
    for kind, metre, n_bars, subj, cs in _FIXTURES:
        frame = _frame(metre, n_bars)
        notes = _pinned_notes(frame, subj, cs)
        faults = {f.kind for f in detector_hard_faults(notes, frame)}
        assert faults == {kind}, f"fixture for {kind} is not single-fault: {sorted(faults)}"

        without = _model_without(kind, frame)
        _pin(without, subj, cs)
        assert feasible(without), (
            f"the {kind} constraint is vacuous: a model without it still refuses the "
            f"{kind}-dirty fixture, so another constraint is doing its work"
        )

        full = build(frame)
        _pin(full, subj, cs)
        assert not feasible(full), f"the full model failed to refuse the {kind}-dirty fixture"


def _pinned_notes(frame, subj, cs):
    from common.domain import Note
    notes = []
    for i, m in enumerate(subj):
        notes.append(Note(pitch=m, onset=Fraction(i, 4), duration=Fraction(1, 4), voice=0, degree=1))
    for i, m in enumerate(cs):
        notes.append(Note(pitch=m, onset=Fraction(i, 4), duration=Fraction(1, 4), voice=1, degree=1))
    return notes
