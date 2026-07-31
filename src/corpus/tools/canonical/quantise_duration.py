"""Duration recovery from the inter-onset interval (POP section 4b).

`release_tick` is a MIDI GATE TIME, not notation -- a notated 1/16 is stored as
11/192. Duration therefore comes from the IOI on the trusted onset axis, and the gate
serves only to detect that a REST follows. Never read `release_tick - onset_tick` as
a notated value.

The four branches, all in ticks (`delta` and `valid` come from the source's GateModel):
  fill  ioi - gate <= delta      -> Duration = ioi   (measured; doubtful only when the
                                    gate says the note is HELD past its IOI)
  rest  otherwise                -> nearest notated <= ioi to (gate + delta)
  F1    the source's final onset -> nearest notated to the RAW gate, no delta
  F2    the stream ends early    -> rest rule, capped at source_end - onset

Every branch that CONSULTS THE GATE for its value -- rest, F1, F2 -- is doubtful
outright when the source's gate model is irregular (D6): the estimate leans on a
constant the model has already declared meaningless. The fill branch is exempt because
its value is the IOI, which the gate never touched.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

from corpus.tools.canonical.quantise_gate import GateModel
from corpus.tools.canonical.quantise_grid import whole_notes
from corpus.tools.canonical.quantise_notated import (NOTATED_SET, nearest_notated,
                                              nearest_notated_capped)


@dataclass(frozen=True)
class Recovered:
    duration: Fraction
    doubt: int


def recover_interior(*, ioi: int, gate: int, model: GateModel, ppq: int) -> Recovered:
    """A note with a successor onset in its stream: fill or rest."""
    assert ioi > 0, f"interior IOI must be positive, got {ioi}"
    ioi_whole = whole_notes(tick=ioi, ppq=ppq)
    if ioi - gate <= model.delta:
        return Recovered(duration=ioi_whole,
                         doubt=int(_outlasts(gate=gate, ioi=ioi, ppq=ppq,
                                             delta=model.delta)))
    guess = whole_notes(tick=gate + model.delta, ppq=ppq)
    value = nearest_notated_capped(guess, cap=ioi_whole)
    if value is None:
        return Recovered(duration=ioi_whole, doubt=1)
    leftover = ioi_whole - value
    notatable = leftover == 0 or leftover in NOTATED_SET
    return Recovered(duration=value, doubt=int(not (notatable and model.valid)))


def _outlasts(*, gate: int, ioi: int, ppq: int, delta: int) -> bool:
    """Does the gate materially outlast the IOI -- a HELD note under a moving line?

    A stream is one (track, channel), which for a keyboard hand is polyphonic: a
    sustained bass and the quavers above it share a stream, so the bass's IOI is the
    quaver's, not the bass's value. The IOI is still the only defensible number here
    -- but the note's own gate says it sounds past that -- so the duration is a
    TRUNCATION and `durationDoubt` is what says so.
    Measured: 129,440 of 3.86M interior notes (3.35%).

    This is PERMANENT, not a wait for separation (SPEC section 4, excised 2026-07-29): the
    truncation is named rather than separated away, and reading `durationDoubt = 0` is
    what recovers agogic length for any consumer that needs it. (It was the gait
    measurement that first needed it; that axis was excised 2026-07-31 -- axes.md S3a --
    but the flag's justification is the truncation itself, not any one reader.)
    """
    return gate - ioi > delta + ppq // _HELD_TOLERANCE_DIVISOR


# A gate may overshoot its IOI by a hair through rounding or a lazy release without
# meaning the note is held; a 1/32 at the source's own resolution is the margin.
_HELD_TOLERANCE_DIVISOR = 8


def recover_final(*, gate: int, model: GateModel, ppq: int, is_source_final: bool,
                  cap_ticks: int) -> Recovered:
    """The last note of a stream: F1 at the source's final onset, else F2."""
    if is_source_final:
        return _recover_f1(gate=gate, model=model, ppq=ppq)
    assert cap_ticks >= gate, (
        f"F2 cap {cap_ticks} is shorter than the note's own gate {gate}: the cap is "
        f"the span to the source's last sounding tick, which cannot end before this "
        f"note releases. The caller passed the wrong end_of_sound."
    )
    guess = whole_notes(tick=gate + model.delta, ppq=ppq)
    value = nearest_notated_capped(guess, cap=whole_notes(tick=cap_ticks, ppq=ppq))
    if value is None:
        return Recovered(duration=whole_notes(tick=cap_ticks, ppq=ppq), doubt=1)
    # The doubt test measures the leftover against the note's OWN gate, not against
    # the span to the end of the source: a stream that drops out early is followed by a
    # rest of arbitrary length, and judging that rest notatable would flag every clean
    # dropout as doubtful.
    leftover = whole_notes(tick=gate, ppq=ppq) - value
    close = abs(leftover) <= whole_notes(tick=model.delta, ppq=ppq)
    notatable = leftover == 0 or leftover in NOTATED_SET or close
    return Recovered(duration=value, doubt=int(not (notatable and model.valid)))


def _recover_f1(*, gate: int, model: GateModel, ppq: int) -> Recovered:
    """The closing sonority (M17).

    The retired premise -- "the gate fills to the end", taken from p05-p95 ratios of
    1.0 -- is REFUTED on the sources: only 51.3% of finals gate exactly to the end and
    19.2% fall below half. Those percentiles came from the already-filtered clean
    corpus. So the gate is EVIDENCE TO BE CHECKED, not truth: a final whose gate sits
    within the source's own articulation constant of a notated value is confident;
    every other final -- and every final of an irregular source, which has no such
    constant -- is doubtful.
    """
    gate_whole = whole_notes(tick=gate, ppq=ppq)
    value = nearest_notated(gate_whole)
    tolerance = max(whole_notes(tick=model.delta, ppq=ppq),
                    whole_notes(tick=_MIN_TOLERANCE_TICKS, ppq=ppq))
    within = abs(value - gate_whole) <= tolerance
    return Recovered(duration=value, doubt=int(not (within and model.valid)))


# One tick of the source's own resolution: a gate that lands exactly on a notated
# value must not read as doubtful merely because the source's delta is 0.
_MIN_TOLERANCE_TICKS = 1
