"""Organ opening processes over the shared subject head."""

from fractions import Fraction
from itertools import accumulate

from common.constants import DIATONIC_DEGREE_COUNT
from common.constants_piece import PIECE_OCTAVE_SEMITONES
from common.domain import GestureCell, HarmonicSlot, Instrument
from common.domain_chordal import Line
from common.section_parts import SectionParts
from composition_model.manual_pedal_theme import chordal_contour, contour_run, head_line
from planner.cell_transforms import invert_cell
from theory.grid_harmony import degree_of_pc
from theory.harmony_scale import MAJOR_SCALE_ST, MINOR_SCALE_ST, diatonic_pos_to_midi, parse_key

_UNIT = Fraction(1, 16)
PEDAL_PULSE = Fraction(1, 8)
PEDAL_HEAD_ATTACKS = 3
CALL_FORMS = 4   # statement, octave echo, inversion over V, fragment


def call_bar(*, onset: Fraction, index: int, slot: HarmonicSlot, degree: int,
             cell: GestureCell, instrument: Instrument) -> Line:
    """Statement, octave echo, inversion over V, then a two-attack fragment; a longer opening cycles the four. A
    two-attack head's fragment IS its statement, so a bar past the fourth restating the statement made the same
    cell three bars running (the checker's `literal_repeat`, an error): the cycle never states one cell more than
    twice running."""
    index %= CALL_FORMS
    if index == 2:
        cell = invert_cell(cell=cell)
    if index == 3:
        cell = GestureCell(intervals=cell.intervals[:1], durations=cell.durations[:2])
    octaves = (3, 4, 2) if index == 1 else (4, 5, 3)
    degree += 4 if index == 2 else 0
    return head_line(cell=cell, key=slot.local_key, degree=degree, onset=onset, octaves=octaves,
                     instrument=instrument, fragment=index == 2)


def turn_run(*, current: int, target: int, attacks: int) -> tuple[int, ...]:
    """Fill the travel budget with steps, spacing contrary turns through the run."""
    delta = target - current
    distance = abs(delta)
    assert attacks > 0, "an organ run needs space after its opening call"
    # In the first bar the borrowed head can end further from the crest
    # than its available attacks. Let the final step reach only the local crest.
    travel = min(distance, attacks)
    direction = 1 if delta >= 0 else -1
    turns, rest = divmod(attacks - travel, 2)
    steps = attacks - rest
    increments = tuple(
        -direction if (i + 1) * turns // steps > i * turns // steps else direction
        for i in range(steps)
    )
    if rest:
        # Use the leftover attack to rearticulate the arrival.
        increments += (0,)
    return tuple(accumulate(increments, initial=current))[1:]


def spell_run_bar(*, bar: tuple[tuple[int, Fraction], ...], slot: HarmonicSlot, octave: int,
               tonic: int, scale: tuple[int, ...]) -> Line:
    onsets = accumulate((duration for _, duration in bar), initial=slot.start)
    pitches = tuple(diatonic_pos_to_midi(pos=octave * DIATONIC_DEGREE_COUNT + degree, root_pc=tonic, scale=scale)
                    for degree, _ in bar)
    return tuple((onset, duration, pitch + (pitch % PIECE_OCTAVE_SEMITONES in slot.raised_natural_pcs))
                 for onset, (_, duration), pitch in zip(onsets, bar, pitches))


def pedal_entrance(
    *, cell: GestureCell, slot: HarmonicSlot, instrument: Instrument, transpose: bool = False,
) -> Line:
    """Recast a short head in pedal eighths and run back to its tonic."""
    fragment = tuple(accumulate(cell.intervals[:PEDAL_HEAD_ATTACKS - 1], initial=0))
    positions = fragment + turn_run(current=fragment[-1], target=0, attacks=int(1 / PEDAL_PULSE) - len(fragment))
    anchor = degree_of_pc(pc=slot.root_pc, key=slot.local_key) - 1 if transpose else 0
    bar = tuple((anchor + position, PEDAL_PULSE) for position in positions)
    tonic, mode = parse_key(slot.local_key)
    scale = MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST
    for octave in (2, 3):
        line = spell_run_bar(bar=bar, slot=slot, octave=octave, tonic=tonic, scale=scale)
        if all(instrument.sounding_low <= pitch <= instrument.sounding_high for _, _, pitch in line):
            return line
    assert False, f"the organ pedal entrance cannot fit {instrument.name} in {slot.local_key}"


def chord_stack(slot: HarmonicSlot, octave: int) -> tuple[int, ...]:
    """A closed triad whose root sits in the planned scientific octave."""
    cycle = PIECE_OCTAVE_SEMITONES
    root = (octave + 1) * cycle + slot.root_pc
    return tuple(sorted(root + (pc - slot.root_pc) % cycle for pc in slot.chord_pcs))


def pedal_reply(*, onset: Fraction, slot: HarmonicSlot, parts: SectionParts, cell: GestureCell, third_led: bool = False) -> dict[int, Line]:
    """The manuals answer the solo feet in close position, then run on."""
    alto, tenor = parts.inner
    middle, upper = chord_stack(slot, 3), chord_stack(slot, 4)
    root, third, fifth = middle
    span = slot.end - onset
    half = span / 2
    run = contour_run(onset=onset + half, chord=upper, contour=chordal_contour(cell),
                      reply=False, rhythm=(_UNIT,) * int(half / _UNIT))
    top = upper[1] if third_led else upper[0]
    if third_led:
        run = run[:-1] + ((run[-1][0], run[-1][1], top),)
    return {
        parts.lead: ((onset, half, top),) + run,
        alto: ((onset, half, fifth),),
        tenor: ((onset, half, root if third_led else third),),
        parts.foundation: ((onset, span, chord_stack(slot, 2)[0]),),
    }
