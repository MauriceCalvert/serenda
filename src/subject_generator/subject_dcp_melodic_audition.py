"""Check the spelled answer and the pitches actually sounded by each demo section."""
from itertools import accumulate

from common.constants import ANSWER_FIFTH_STEP, ANSWER_STEP_SEMITONES
from common.domain import GeneratedSubjectPair
from common.domain_model_parts import PITCH_CLASSES
from common.note_event import NoteEvent
from counterpoint.answer_transposition import answer_step_runs, second_entry
from counterpoint.subject_search_melody import spelled_intervals_legal
from theory.harmony_scale import (
    MAJOR_SCALE_ST, MINOR_MELODIC_ST, MINOR_SCALE_ST, degrees_to_midi_with_octave,
    diatonic_pos_of_midi, parse_key,
)
from theory.leading_tone import LEADING_TONE_DEGREE, SUBMEDIANT_DEGREE
from theory.subject_minor_inflection import minor_inflections_legal


def answer_melody_legal(pair: GeneratedSubjectPair) -> bool:
    degrees, durations, levels, alterations = second_entry(pair)[0]
    pitches = degrees_to_midi_with_octave(
        degrees=degrees, pitch_levels=levels, home_key=pair.home_key,
        opening_degree=degrees[0], opening_octave=4, alterations=alterations)
    if not spelled_intervals_legal(levels=levels, pitches=pitches):
        return False
    home, mode = parse_key(pair.home_key)
    if mode != "minor":
        return True
    runs = answer_step_runs(pair)
    fifth = ANSWER_STEP_SEMITONES[ANSWER_FIFTH_STEP]
    roots = [home + (fifth if next((step for start, step in reversed(runs) if start <= onset), None)
                     == ANSWER_FIFTH_STEP else 0) for onset in [0, *accumulate(durations[:-1])]]
    return all(_answer_inflections(pitches, roots=roots, tonic=tonic) for tonic in set(roots))


def _answer_inflections(pitches: list[int], *, roots: list[int], tonic: int) -> bool:
    degrees_by_pc = {pc: i for i, pc in enumerate(MINOR_SCALE_ST, start=1)}
    degrees_by_pc.update({MINOR_MELODIC_ST[i - 1]: i for i in (SUBMEDIANT_DEGREE, LEADING_TONE_DEGREE)})
    relative = [(pitch - tonic) % PITCH_CLASSES for pitch in pitches]  # lawcheck: L028 pitch-class fold
    degrees = [degrees_by_pc.get(pc, 0) for pc in relative]
    alterations = [int(pc not in MINOR_SCALE_ST) for pc in relative]
    return minor_inflections_legal(degrees, pitches, alterations,
                                   indices=(i for i, root in enumerate(roots) if root == tonic))


def _dominant_support(line: list[NoteEvent], other: list[NoteEvent], *, tonic: int) -> frozenset[int]:
    partners = {MINOR_SCALE_ST[1], MINOR_SCALE_ST[4]}
    dominant = partners | {MINOR_MELODIC_ST[LEADING_TONE_DEGREE - 1]}
    supported: set[int] = set()
    for i, note in enumerate(line):
        pcs = {(event.pitch - tonic) % PITCH_CLASSES for event in other  # lawcheck: L028 pitch-class fold
               if event.onset <= note.onset < event.onset + event.duration}
        if pcs <= dominant and pcs & partners:
            supported.add(i)
    return frozenset(supported)


def _line_is_legal(line: list[NoteEvent], *, other: list[NoteEvent], tonic: int, minor: bool) -> bool:
    pitches = [note.pitch for note in line]
    scale = MINOR_SCALE_ST if minor else MAJOR_SCALE_ST
    raises = ({MINOR_MELODIC_ST[degree - 1]: MINOR_MELODIC_ST[degree - 1] - scale[degree - 1]
               for degree in (SUBMEDIANT_DEGREE, LEADING_TONE_DEGREE)} if minor else {})
    offsets = [raises.get((pitch - tonic) % PITCH_CLASSES, 0) for pitch in pitches]  # lawcheck: L028 pitch-class fold
    positions = [diatonic_pos_of_midi(midi=pitch - alt, root_pc=tonic, scale=scale) for pitch, alt in zip(pitches, offsets)]
    if any(position is None for position in positions):
        return False
    levels = [position for position in positions if position is not None]
    if not spelled_intervals_legal(levels=levels, pitches=pitches):
        return False
    degrees = [scale.index((pitch - alt - tonic) % PITCH_CLASSES) + 1  # lawcheck: L028 pitch-class fold
               for pitch, alt in zip(pitches, offsets)]
    return not minor or minor_inflections_legal(
        degrees, pitches, offsets, dominant_support=_dominant_support(line, other, tonic=tonic))


def section_melody_legal(lines: dict[int, list[NoteEvent]], *, key: str) -> bool:
    tonic, mode = parse_key(key)
    return all(_line_is_legal(line, other=[ev for voice, events in lines.items() if voice != chan for ev in events],
                              tonic=tonic, minor=mode == "minor") for chan, line in lines.items())
