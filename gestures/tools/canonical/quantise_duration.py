"""Duration recovery from the inter-onset interval (population design S4b).

`release_tick` is a MIDI GATE TIME, not notation -- a notated 1/16 is stored as
11/192. Duration therefore comes from the IOI on the trusted onset axis, and the gate
serves only to detect that a REST follows. Never read `release_tick - onset_tick` as
a notated value.

The four branches, all in ticks:
  fill  ioi - gate <= delta      -> Duration = ioi          (measured, never doubtful)
  rest  otherwise                -> nearest notated <= ioi to (gate + delta)
  F1    the source's final onset -> nearest notated to the RAW gate, no delta
  F2    the stream ends early    -> rest rule, capped at source_end - onset
`delta` is the source's modal (IOI - gate): its articulation constant, and the
`gate_constant` quality column is that shortfall's denominator in whole notes.
"""
from __future__ import annotations

import collections
from dataclasses import dataclass
from fractions import Fraction

from tools.canonical.quantise_grid import whole_notes
from tools.canonical.quantise_notated import (NOTATED_SET, nearest_notated,
                                              nearest_notated_capped)


@dataclass(frozen=True)
class Recovered:
    duration: Fraction
    doubt: int


def modal_shortfall(shortfalls: tuple[int, ...]) -> int:
    """The modal (IOI - gate) in ticks; 0 when there is nothing to measure.

    Ties break on the shortfall CLOSEST TO ZERO: articulation is a small constant a
    sequencer subtracts, so the smaller correction is the conservative reading, and
    on a corpus that also contains overlapping-gate sources (negative shortfalls)
    "smallest" must mean smallest in magnitude, not most negative.
    """
    if not shortfalls:
        return 0
    counts = collections.Counter(shortfalls)
    best = max(counts.values())
    return min((v for v, n in counts.items() if n == best), key=lambda v: (abs(v), v))


def source_gate_constant(*, shortfalls: tuple[int, ...], ppq: int) -> int:
    """The modal gate shortfall as a whole-note fraction denominator (S6 column).

    0 means "no shortfall at all". A source in the overlapping-gate regime (negative
    modal shortfall, 27 measured) reports the denominator of its shortfall's
    MAGNITUDE: the number still fingerprints the writing tool, which is what the
    column is for, and the sign has no home in the spec's fixed INTEGER column. Since
    nothing ranks on gate_constant (selection_rules.yaml says why), an unsigned value
    cannot mis-order a selection -- it is a diagnostic and an agreement check.
    """
    delta = modal_shortfall(shortfalls)
    if delta == 0:
        return 0
    return whole_notes(tick=abs(delta), ppq=ppq).denominator


def shortfall_model(delta: int) -> int:
    """The articulation constant the estimator may use.

    `delta` is a SHORTFALL: how much shorter than the IOI the gate is written. A
    NEGATIVE modal value means the opposite regime -- gates that outlast their IOI,
    i.e. overlapping legato -- where the shortfall model simply does not hold, and
    subtracting a negative constant would shorten every recovered duration. Measured:
    27 of 1,884 sources are in that regime (BWV777's is -60 ticks at ppq 240, a
    quarter of a quarter note), so this is a real corpus state, not a guard against
    the impossible. There the honest estimator is the gate itself.
    """
    return max(delta, 0)


def recover_interior(*, ioi: int, gate: int, delta: int, ppq: int) -> Recovered:
    """A note with a successor onset in its stream: fill or rest."""
    assert ioi > 0, f"interior IOI must be positive, got {ioi}"
    ioi_whole = whole_notes(tick=ioi, ppq=ppq)
    articulation = shortfall_model(delta)
    if ioi - gate <= articulation:
        return Recovered(duration=ioi_whole,
                         doubt=int(_outlasts(gate=gate, ioi=ioi, ppq=ppq,
                                             articulation=articulation)))
    guess = whole_notes(tick=gate + articulation, ppq=ppq)
    value = nearest_notated_capped(guess, cap=ioi_whole)
    if value is None:
        return Recovered(duration=ioi_whole, doubt=1)
    leftover = ioi_whole - value
    return Recovered(duration=value,
                     doubt=int(leftover != 0 and leftover not in NOTATED_SET))


def _outlasts(*, gate: int, ioi: int, ppq: int, articulation: int) -> bool:
    """Does the gate materially outlast the IOI -- a HELD note under a moving line?

    Until voice separation lands (spec S15) a stream is one (track, channel), which
    for a keyboard hand is polyphonic: a sustained bass and the quavers above it
    share a stream, so the bass's IOI is the quaver's, not the bass's value. The IOI
    is still the only defensible number here -- but the note's own gate says it
    sounds past that -- so the duration is a TRUNCATION and `durationDoubt` is what
    says so. Measured: 129,440 of 3.86M interior notes (3.35%).
    """
    return gate - ioi > articulation + ppq // _HELD_TOLERANCE_DIVISOR


# A gate may overshoot its IOI by a hair through rounding or a lazy release without
# meaning the note is held; a 1/32 at the source's own resolution is the margin.
_HELD_TOLERANCE_DIVISOR = 8


def recover_final(*, gate: int, delta: int, ppq: int, is_source_final: bool,
                  cap_ticks: int) -> Recovered:
    """The last note of a stream: F1 at the source's final onset, else F2."""
    gate_whole = whole_notes(tick=gate, ppq=ppq)
    articulation = shortfall_model(delta)
    if is_source_final:
        value = nearest_notated(gate_whole)
        tolerance = whole_notes(tick=articulation, ppq=ppq)
        return Recovered(duration=value,
                         doubt=int(abs(value - gate_whole) > tolerance))
    assert cap_ticks >= gate, (
        f"F2 cap {cap_ticks} is shorter than the note's own gate {gate}: the cap is "
        f"the span to the source's last sounding tick, which cannot end before this "
        f"note releases. The caller passed the wrong end_of_sound."
    )
    guess = whole_notes(tick=gate + articulation, ppq=ppq)
    value = nearest_notated_capped(guess, cap=whole_notes(tick=cap_ticks, ppq=ppq))
    if value is None:
        return Recovered(duration=whole_notes(tick=cap_ticks, ppq=ppq), doubt=1)
    # The doubt test measures the leftover against the note's OWN gate, not against
    # the span to the end of the source: a voice that drops out early is followed by
    # a rest of arbitrary length, and judging that rest notatable would flag every
    # clean dropout as doubtful.
    leftover = whole_notes(tick=gate, ppq=ppq) - value
    return Recovered(duration=value,
                     doubt=int(leftover != 0 and leftover not in NOTATED_SET
                               and abs(leftover) > whole_notes(tick=articulation,
                                                               ppq=ppq)))
