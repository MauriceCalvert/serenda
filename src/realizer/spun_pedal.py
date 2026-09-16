"""The spun_pedal family: the drawn figure over a HELD pedal -- the pedal-prelude line's opening
foundation (docs/Tier3_Design/prelude_break_plan.md S5.3 B1b, step 1).

The corpus: the motion slice's five tonic-pedal openings (BWV 846, 860, 861, 872 and 865, read from
data/mined/motion_preludes/decorated) all run the piece's OWN figure over the tonic from bar 1, the
tonic holding two to four bars -- held halves in 846 and 872, re-struck eighths in 860, a downbeat
pedal inside a running bass in 865 -- and at bar level every chord above it keeps the tonic.

The sixth second voice on `render_spun_span`'s seam (A007). It differs from the held strong-beat
support (spun_gesture) on one axis, the PITCH: the support re-chooses a consonance each strong beat,
the pedal strikes ONE pitch -- the span's pedal degree, seated nearest the bass seat of the span's
first bar and on its own side of the figure -- on every strong beat and holds it to the next, the
whole span through (846's and 872's held halves in 4/4). A static pitch forms no parallel by motion
(D013) and its dissonances are pedal-exempt (R015 as amended: one pitch sounding contiguously for at
least a bar), so it takes no veto. Two things it cannot repair and so refuses by name: a figure that
sweeps under it (L004), and a chord over it without its pitch class -- the harmony walk keeps the
held degree a chord tone (planner.phrase_plan `held`) and the applied-dominant bloom and key-seam
pivot skip this family (planner.harmonic_planner_dominant), so a slot without it is an upstream bug.

Determinism (A005): a pure function of the spec, the seat and the grid; no RNG.
"""
from __future__ import annotations

from fractions import Fraction
from functools import partial

from common.domain import FigurationSpec, HarmonicGrid, Note, Scoring
from realizer.spun_carry import EMPTY_SPUN_CARRY, SpunCarry
from realizer.spun_cell import RawNote
from realizer.spun_gesture import render_spun_span
from realizer.spun_request import SecondVoiceRequest
from realizer.spun_vertical import clears_the_figure, figure_clear_midi, on_own_side
from theory.grid_harmony import natural_scale_pcs
from theory.metre import strong_beat_onsets_in_range
from tracer import NULL_TRACER, Tracer

_DIATONIC_STEPS: int = 7


def _pedal_position(*, req: SecondVoiceRequest, degree: int, clear_midi: int) -> int:
    """The pedal's diatonic position: the previous bar's inside a span (the pedal never moves), else
    the *degree* position nearest the bar's bass seat, among the two that bracket it, that sounds in
    the compass on its own side of the figure -- one that opens the ruled gap first."""
    if req.prev_pos is not None:
        return req.prev_pos
    up: int = (degree - 1 - req.base_pos) % _DIATONIC_STEPS  # lawcheck: L028 diatonic-degree wrap -- an identity, not a clock
    admissible: list[int] = [
        pos for pos in (req.base_pos + up - _DIATONIC_STEPS, req.base_pos + up)
        if req.inst_low <= req.pos_midi(pos) <= req.inst_high
        and on_own_side(midi=req.pos_midi(pos), clear_midi=clear_midi, fig_is_upper=req.fig_is_upper)]
    assert admissible, (
        f"no degree-{degree} pedal pitch next to the bass seat (position {req.base_pos}) sounds in "
        f"the compass [{req.inst_low}, {req.inst_high}] on its own side of the figure's extreme "
        f"{clear_midi} at {req.bar_start}: the register authority seated the bass where no pedal fits")
    return min(admissible, key=lambda pos: (
        not clears_the_figure(midi=req.pos_midi(pos), clear_midi=clear_midi, fig_is_upper=req.fig_is_upper),
        abs(pos - req.base_pos)))


def _held_pedal(req: SecondVoiceRequest, *, degree: int) -> tuple[list[RawNote], int]:
    """One bar of the held pedal: its fixed pitch struck on each strong beat, held to the next."""
    clear_midi: int = figure_clear_midi(fig_notes=req.fig_notes, fig_is_upper=req.fig_is_upper)
    pos: int = _pedal_position(req=req, degree=degree, clear_midi=clear_midi)
    midi: int = req.pos_midi(pos)
    assert on_own_side(midi=midi, clear_midi=clear_midi, fig_is_upper=req.fig_is_upper), (
        f"the held pedal {midi} is crossed by the figure's extreme {clear_midi} in the bar at "
        f"{req.bar_start} (L004): the figure's register trajectory sinks into its own pedal")
    strikes: list[Fraction] = strong_beat_onsets_in_range(
        start=req.bar_start, end=req.bar_end, metre=req.metre)
    ends: list[Fraction] = strikes[1:] + [req.bar_end]
    return [(onset, end - onset, midi, degree) for onset, end in zip(strikes, ends)], pos


def _render_spun_pedal_span(
    spec: FigurationSpec,
    scoring: Scoring,
    bar_length: Fraction,
    metre: tuple[int, int],
    harmonic_grid: HarmonicGrid,
    tracer: Tracer = NULL_TRACER,
    spun_carry: SpunCarry = EMPTY_SPUN_CARRY,
) -> list[Note]:
    """Render one pedal span: the drawn cell tiled per chord in the running voice over the held
    pedal, refusing a slot whose chord lacks the pedal's pitch class."""
    assert 1 <= spec.pedal_degree <= _DIATONIC_STEPS, (
        f"pedal span at bar {spec.start_bar} holds degree {spec.pedal_degree!r}; a pedal holds a "
        f"diatonic degree 1-7 (the recipe's harmony degree, device_isa)")
    pedal_pc: int = natural_scale_pcs(key=spec.from_key)[spec.pedal_degree - 1]
    span_start: Fraction = (spec.start_bar - 1) * bar_length
    span_end: Fraction = span_start + spec.bars * bar_length
    lacking: list[tuple[Fraction, str]] = [
        (s.start, s.numeral) for s in harmonic_grid.slots
        if s.start < span_end and s.end > span_start and pedal_pc not in s.chord_pcs]
    assert not lacking, (
        f"the pedal on degree {spec.pedal_degree} of {spec.from_key} (bars {spec.start_bar}-"
        f"{spec.start_bar + spec.bars - 1}) sounds under chords without its pitch class at "
        f"(onset, numeral) {lacking}. The walk must keep the held degree a chord tone "
        f"(phrase_plan `held`) and no bloom or pivot may touch a spun_pedal span")
    return render_spun_span(
        spec, scoring, bar_length, metre, harmonic_grid,
        second_voice=partial(_held_pedal, degree=spec.pedal_degree), label="SpunPedal",
        tracer=tracer, carry=spun_carry)
