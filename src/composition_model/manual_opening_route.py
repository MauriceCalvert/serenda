"""Plan choices and per-bar routing for manual openings."""

from fractions import Fraction
from itertools import cycle

from common.constants_taxonomy import CHORD_FLOURISH_IDIOM, MANUAL_SWEEP_IDIOM, RUNNING_IMITATION_IDIOM
from common.domain import FigurationSpec, GestureCell, HarmonicGrid, HarmonicSlot, Scoring
from common.domain_chordal import Line
from common.section_parts import SectionParts
from composition_model.manual_chord_flourish import (
    OpeningLayout, chord_flourish_bar, draw_chord_flourish, draw_opening_chord, rhetorical_chord,
)
from composition_model.manual_chromatic import chromatic_descent
from composition_model.manual_fragments import FRAGMENT_ATTACKS, fragment_bar
from composition_model.manual_handoff import MANUAL_HANDOFF_DELAY
from composition_model.manual_handoff_rules import Continuation, OpeningArrival
from composition_model.manual_abrupt import ABRUPT_ENTRY_BARS, abrupt_entry_bar
from composition_model.manual_imitation import draw_imitation_delay, register_call, running_imitation_bar
from composition_model.manual_pedal_opening import call_bar
from composition_model.manual_pedal_point import arpeggiation_bar
from composition_model.manual_recitative import recitative_bar
from composition_model.manual_suspension import dissonant_answer, dissonant_attack
from composition_model.manual_sweep import reiterate_head, sweep_opening
from composition_model.manual_pedal_theme import head_line
from rng import RngSource
from theory.grid_harmony import slot_at
from tracer import Tracer


_CHORD_LAUNCHES = frozenset({Continuation.RHETORICAL_PAUSE, Continuation.CHORDAL_PROCLAMATION,
                             Continuation.DISSONANT_ATTACK})
_SWEEP_PICKUP_BARS = {
    **dict.fromkeys(_CHORD_LAUNCHES, 1),
    Continuation.TRILL: 1,
    Continuation.CHROMATIC_DESCENT: 1,
    Continuation.DISSONANT_ATTACK: 2,
    Continuation.REGISTER_OPPOSITION: 2,
}
_TRILL = GestureCell(
    intervals=(1, -1, 1, -1, 1, -1),
    durations=(Fraction(1, 16),) * 4 + (Fraction(1, 8),) * 2 + (Fraction(1, 4),),
)


_OPENING_WITNESSES = {
    Continuation.PEDAL_SWEEP: "pedal solo opening",
    Continuation.FRAGMENTED_GESTURES: "staggered fragments across the manuals",
    Continuation.TONIC_PEDAL: "tonic pedal with manual arpeggiation",
    Continuation.RHETORICAL_PAUSE: "opening chord and rhetorical silence",
    Continuation.CHORDAL_PROCLAMATION: "sustained tonic proclamation into manual sweep",
    Continuation.REPEATED_NOTE: "repeated-note launch into manual sweep",
    Continuation.TRILL: "opening trill into manual sweep",
    Continuation.REGISTER_OPPOSITION: "high and low manual calls into sweep",
    Continuation.CHROMATIC_DESCENT: "chromatic descent into manual sweep",
    Continuation.RECITATIVE: "recitative declamation and chordal punctuation",
    Continuation.ABRUPT_ENTRY: "close-staggered contrapuntal opening",
    Continuation.ARPEGGIATION: "unaccompanied manual arpeggiation",
    Continuation.DISSONANT_ATTACK: "resolving appoggiatura into manual sweep",
}


def opening_witness(*, name: str, phase: int, idiom: str | None, handoff: OpeningArrival) -> str:
    if phase != 0:
        return name
    default = "continuous manual sweep" if idiom == MANUAL_SWEEP_IDIOM else name
    return _OPENING_WITNESSES.get(handoff.continuation, default)


def draw_opening_layout(*, cell: GestureCell, idiom: str | None, bars: int, handoff: OpeningArrival, rng: RngSource,
                        tracer: Tracer) -> tuple[OpeningLayout, Fraction | None, tuple[int, ...]]:
    """Draw the timing decisions used by the selected opening."""
    chord_layout = idiom == CHORD_FLOURISH_IDIOM or handoff.carry_upper or handoff.continuation is Continuation.RECITATIVE
    flourishes = draw_chord_flourish(bars=bars, rng=rng) if chord_layout else ()
    delay = draw_imitation_delay(cell=cell, rng=rng) if idiom == RUNNING_IMITATION_IDIOM else (
        MANUAL_HANDOFF_DELAY if handoff.continuation is Continuation.OCTAVE_EXCHANGE else None)
    if handoff.continuation in _CHORD_LAUNCHES:
        flourishes = draw_opening_chord(bars=bars, rng=rng,
                                       pause=handoff.continuation is Continuation.RHETORICAL_PAUSE)
        tracer.trace_decision(f"L2s Opening chord: release at {flourishes[0]}, manual sweep on bar {_SWEEP_PICKUP_BARS[handoff.continuation] + 1}")
    elif flourishes:
        tracer.trace_decision(f"L2s Chord and flourish opening: chord durations by bar {flourishes}")
    if delay is not None:
        tracer.trace_decision(f"L2s Running imitation: answer delay {delay} whole notes")
    directions = cycle((1, -1))
    reaches = (3, 4) if handoff.continuation is Continuation.PEDAL_SWEEP else (6, 7, 8)
    if handoff.continuation is Continuation.FRAGMENTED_GESTURES:
        fragments = tuple(next(directions) * rng.choice(FRAGMENT_ATTACKS) for _ in range(bars))
        tracer.trace_decision(f"L2s Organ fragment answers: signed attack caps {fragments}")
        return flourishes, delay, fragments
    targets = tuple(next(directions) * rng.choice(reaches) for _ in range(bars - 1)) + (0,)
    tracer.trace_decision(f"L2s Organ opening register targets: {targets}")
    return flourishes, delay, targets


def opening_sweep(
    *, spec: FigurationSpec, grid: HarmonicGrid, cell: GestureCell, degree: int, scoring: Scoring,
    targets: tuple[int, ...], handoff: OpeningArrival,
) -> tuple[Line, ...]:
    offset = _SWEEP_PICKUP_BARS.get(handoff.continuation, 0)
    pedal = handoff.continuation is Continuation.PEDAL_SWEEP
    slots = tuple(slot_at(grid=grid, onset=Fraction(spec.start_bar + index - 1))
                  for index in range(offset, spec.bars))
    head = reiterate_head(cell) if handoff.continuation is Continuation.REPEATED_NOTE else cell
    lines = sweep_opening(cell=head, degree=1 if pedal else degree, slots=slots,
                          instrument=scoring.assignments[spec.lead_part], targets=targets[offset:], pedal=pedal)
    return ((),) * offset + lines


def opening_bar(
    *, slot: HarmonicSlot, index: int, parts: SectionParts, cell: GestureCell, degree: int, scoring: Scoring,
    sweep: tuple[Line, ...], flourishes: OpeningLayout, imitation_delay: Fraction | None,
    continuation: Continuation, target: int,
) -> dict[int, Line]:
    """Lay out the selected opening's notes in the planned bar."""
    if continuation is Continuation.REGISTER_OPPOSITION and index < _SWEEP_PICKUP_BARS[continuation]:
        return register_call(slot=slot, cell=cell, degree=degree, upper=index == 0, parts=parts, scoring=scoring)
    if continuation is Continuation.ABRUPT_ENTRY and index < ABRUPT_ENTRY_BARS:
        return abrupt_entry_bar(slot=slot, cell=cell, degree=degree, parts=parts, scoring=scoring, index=index)
    if continuation is Continuation.CHROMATIC_DESCENT and index == 0:
        return {parts.lead: chromatic_descent(slot=slot, instrument=scoring.assignments[parts.lead])}
    if continuation is Continuation.TRILL and index == 0:
        return {parts.lead: head_line(
            cell=_TRILL, key=slot.local_key, degree=degree, onset=slot.start,
            octaves=(4, 3, 5), instrument=scoring.assignments[parts.lead], fragment=False)}
    if continuation is Continuation.FRAGMENTED_GESTURES:
        return fragment_bar(slot=slot, cell=cell, target=target, parts=parts, scoring=scoring)
    if continuation is Continuation.RECITATIVE:
        return recitative_bar(slot=slot, parts=parts, cell=cell, scoring=scoring,
                              chord_length=flourishes[index], chord_first=target < 0)
    if continuation in (Continuation.TONIC_PEDAL, Continuation.ARPEGGIATION):
        return arpeggiation_bar(slot=slot, index=index, parts=parts, cell=cell, target=target,
                                pedal=continuation is Continuation.TONIC_PEDAL, scoring=scoring)
    if continuation is Continuation.DISSONANT_ATTACK and index < _SWEEP_PICKUP_BARS[continuation]:
        return (dissonant_attack(slot=slot, parts=parts) if index == 0
                else dissonant_answer(slot=slot, parts=parts, cell=cell))
    if continuation in _CHORD_LAUNCHES and index == 0:
        return rhetorical_chord(slot=slot, parts=parts, layout=flourishes)
    if flourishes and (flourishes[index] or imitation_delay is None):
        return chord_flourish_bar(slot=slot, figure=sweep[index], parts=parts, index=index, layout=flourishes)
    if imitation_delay is not None:
        return running_imitation_bar(slot=slot, cell=cell, degree=degree, index=index, delay=imitation_delay,
                                     parts=parts, scoring=scoring)
    return {parts.lead: sweep[index] if sweep else call_bar(
        onset=slot.start, index=index, slot=slot, degree=degree, cell=cell, instrument=scoring.assignments[parts.lead])}
