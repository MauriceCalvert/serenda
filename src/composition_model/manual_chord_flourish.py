"""Seeded manual chord placements and subject-derived flourishes."""

from collections.abc import Iterable, Mapping
from fractions import Fraction
from itertools import groupby
from operator import itemgetter

from common.domain import GestureCell, HarmonicSlot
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


def draw_opening_chord(*, bars: int, rng: RngSource, pause: bool) -> OpeningLayout:
    held = rng.choice((_SHORT, _LONG)) if pause else Fraction(1)
    return (held,) + (Fraction(0),) * (bars - 1)


def rhetorical_chord(*, slot: HarmonicSlot, parts: SectionParts, layout: OpeningLayout) -> dict[int, Line]:
    voices = chord_flourish_bar(slot=slot, figure=(), parts=parts, index=0, layout=layout)
    return {**voices, parts.foundation: ((slot.start, layout[0], chord_stack(slot, 2)[0]),)}


def split_manual_grips(
    *, voices: Mapping[int, Iterable[tuple[Fraction, Fraction, int]]], lead: int,
) -> tuple[dict[int, Line], dict[int, Line]]:
    """Keep one melodic line per part and assign its other grip tones to strikes."""
    lines: dict[int, Line] = {}
    struck: dict[int, Line] = {}
    for part, notes in voices.items():
        groups = [tuple(group) for _, group in groupby(sorted(notes), key=itemgetter(0))]
        lines[part] = tuple(group[-1 if part == lead else 0] for group in groups)
        extra = tuple(note for group, main in zip(groups, lines[part], strict=True) for note in group if note != main)
        if extra:
            struck[part] = extra
    return lines, struck


def antiphonal_chords(*, slot: HarmonicSlot, parts: SectionParts, cell: GestureCell) -> dict[int, Line]:
    """Exchange close-position grips without overlapping the manuals."""
    upper, lower = chord_stack(slot, 4), chord_stack(slot, 3)
    short = _SHORT / 2
    call, answer = (_SHORT, short) if cell.intervals[0] <= 0 else (short, _SHORT)
    return {
        parts.lead: tuple((slot.start, call, pitch) for pitch in upper)
        + tuple((slot.start + _LONG + _SHORT, answer, pitch) for pitch in upper[:2]),
        parts.inner[-1]: tuple((slot.start + _LONG, call, pitch) for pitch in lower),
    }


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
