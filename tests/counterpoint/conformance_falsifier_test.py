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

from counterpoint.law_beat_octaves import add_beat_octaves
from counterpoint.law_crossing import add_voice_crossing
from counterpoint.law_dissonance import add_unprepared_dissonance
from counterpoint.law_exposed import add_exposed_second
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
    "beat_octaves": add_beat_octaves,
}

# (kind, metre, n_bars, subject midis, cs midis) -- each pinned pair violates one law.
# beat_octaves is pinned in CONTRARY motion (C5 -> G5 over C4 -> G3: an octave, then two octaves
# on the next beat), so parallel_perfect -- similar motion only -- cannot be the rejecter. The
# oblique form is not expressible here: pin_realised merges a repeated quarter into a half note,
# which the default window's 1/4 cap refuses in every model.
_FIXTURES = [
    ("parallel_perfect", (2, 4), 1, [72, 74], [65, 67]),
    ("unprepared_dissonance", (2, 4), 1, [74, 76], [72, 74]),
    ("exposed_second", (4, 4), 1, [72, 79, 72, 74], [69, 77, 69, 71]),
    ("beat_octaves", (2, 4), 1, [72, 79], [60, 55]),
]
_RANGES = {0: (55, 84), 1: (55, 84)}


def _frame(metre, n_bars):
    bar = Fraction(metre[0], metre[1])
    return make_frame(key="C", metre=metre, slots=(tonic_slot("C", 0, Fraction(0), bar * n_bars),),
                      n_bars=n_bars, ranges=_RANGES)


def _quarters(midis: list[int]) -> list[Fraction]:
    return [Fraction(1, 4)] * len(midis)


def _pin(gm, subj, cs, durs=None) -> None:
    """Pin both voices; *durs* is the one rhythm both share (quarters when not given)."""
    durs = durs or _quarters(subj)
    pin_realised(gm, 0, cells_from_notes(durs, subj, gm.geom.unit, gm.n_cells))
    pin_realised(gm, 1, cells_from_notes(durs, cs, gm.geom.unit, gm.n_cells))


def _model_without(kind, frame):
    gm = build_grid(frame=frame)
    vt = build_verticals(gm=gm)
    md = build_melodic(gm=gm)
    for name, adder in _VERTICAL_LAWS.items():
        if name != kind:
            adder(gm=gm, vt=vt, md=md)
    add_voice_crossing(gm=gm, vt=vt)
    return gm


def _assert_load_bearing(kind, frame, subj, cs, durs=None) -> None:
    notes = _pinned_notes(subj, cs, durs or _quarters(subj))
    faults = {f.kind for f in detector_hard_faults(notes, frame)}
    assert faults == {kind}, f"fixture for {kind} is not single-fault: {sorted(faults)}"

    without = _model_without(kind, frame)
    _pin(without, subj, cs, durs)
    assert feasible(without), (
        f"the {kind} constraint is vacuous: a model without it still refuses the "
        f"{kind}-dirty fixture, so another constraint is doing its work"
    )

    full = build(frame)
    _pin(full, subj, cs, durs)
    assert not feasible(full), f"the full model failed to refuse the {kind}-dirty fixture"


def check_each_law_is_load_bearing() -> None:
    for kind, metre, n_bars, subj, cs in _FIXTURES:
        _assert_load_bearing(kind, _frame(metre, n_bars), subj, cs)


def check_beat_octaves_through_passing_notes_are_load_bearing() -> None:
    """The case that defines the W4 class: octaves on beats 1 and 2 of 2/4 with a passing note
    between them in BOTH voices -- C5 B4 A4 over C4 E4 A3, eighth-eighth-quarter: octave, fifth,
    octave. Each common-offset step changes class, so the note-to-note parallel_perfect law is
    silent and only the beat law can refuse it."""
    _assert_load_bearing(
        "beat_octaves", _frame((2, 4), 1), [72, 71, 69], [60, 64, 57],
        [Fraction(1, 8), Fraction(1, 8), Fraction(1, 4)])


def _pinned_notes(subj, cs, durs):
    """The pinned pair as checker notes: both voices on the shared rhythm *durs*."""
    from common.domain import Note
    onsets = [sum(durs[:i], Fraction(0)) for i in range(len(durs))]
    notes = []
    for voice, midis in ((0, subj), (1, cs)):
        for onset, dur, m in zip(onsets, durs, midis):
            notes.append(Note(pitch=m, onset=onset, duration=dur, voice=voice, degree=1))
    return notes
