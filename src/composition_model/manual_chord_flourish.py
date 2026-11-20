"""Seeded manual chord placements and subject-derived flourishes."""

from fractions import Fraction

from common.domain import HarmonicSlot
from common.domain_chordal import Line
from common.section_parts import SectionParts
from composition_model.manual_pedal_opening import chord_stack
from rng import RngSource

_SHORT, _LONG = Fraction(1, 4), Fraction(1, 2)
OpeningLayout = tuple[Fraction, ...]


def draw_chord_flourish(*, bars: int, rng: RngSource) -> OpeningLayout:
    """The opening and landing chords frame one uninterrupted interior run."""
    durations = [rng.choice((_SHORT, _LONG)) for _ in range(bars - 1)]
    durations.insert(rng.randrange(1, bars - 1), Fraction(0))
    return tuple(durations)


def draw_rhetorical_pause(*, bars: int, rng: RngSource) -> OpeningLayout:
    return (rng.choice((_SHORT, _LONG)),) + (Fraction(0),) * (bars - 1)


def rhetorical_chord(*, slot: HarmonicSlot, parts: SectionParts, layout: OpeningLayout) -> dict[int, Line]:
    voices = chord_flourish_bar(slot=slot, figure=(), parts=parts, index=0, layout=layout)
    return {**voices, parts.foundation: ((slot.start, layout[0], chord_stack(slot, 2)[0]),)}


def chord_flourish_bar(
    *, slot: HarmonicSlot, figure: Line, parts: SectionParts, index: int, layout: OpeningLayout,
) -> dict[int, Line]:
    """A chordal interruption before the run, except at the last bar's arrival."""
    held = layout[index]
    landing = index == len(layout) - 1
    run_span = slot.end - slot.start - held
    chord_at = slot.start + (run_span if landing else Fraction(0))
    run_at = slot.start + (Fraction(0) if landing else held)
    middle = chord_stack(slot, 3)
    upper = chord_stack(slot, 4)
    shift = run_at - slot.start
    end = run_at + run_span
    run = tuple((onset + shift, min(length, end - onset - shift), pitch)
                for onset, length, pitch in figure if onset + shift < end)
    if not held:
        return {parts.lead: run}
    alto, tenor = parts.inner
    top, high, low = (2, 1, 0) if index == 0 else (0, 2, 1)
    return {
        parts.lead: run + ((chord_at, held, upper[top]),),
        alto: ((chord_at, held, middle[high]),),
        tenor: ((chord_at, held, middle[low]),),
    }
