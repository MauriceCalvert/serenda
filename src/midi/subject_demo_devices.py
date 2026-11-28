"""The transform DEVICES: the subject and countersubject sounded against each other (or themselves) under the
transforms that keep a line recognisable, one labelled section per combination.

A line is the subject or the first countersubject; a transform is none, the melodic inversion (contour reflected
about the first degree), augmentation (every value doubled) or diminution (every value halved). A device is two
different (line, transform) items sounding together from the same downbeat: the inverted pair (S inverted over CS
inverted, and each half inverted alone), the subject against its own augmentation, the countersubject diminished
under the subject, and so on. The plain pair (neither transformed) is the upright section, and a pair that is
only the plain pair at half or double speed (both augmented, both diminished) is no new device, so neither is
emitted. The sections are judged by the clean audition like every other (`subject_dcp_clean_audition`): a device
counts only when its section is clean, which is how `--devices N` counts them."""
from fractions import Fraction
from itertools import combinations, product

from common.domain import GeneratedSubjectPair
from counterpoint.subject_search_rhythm import SUBJECT_NOTE_UNIT
from midi.subject_demo_seat import (
    CS_ANCHOR_OCT, FOLLOW_CHANNEL, LEAD_CHANNEL, SUBJECT_ANCHOR_OCT, V_FOLLOW, V_LEAD)
from midi.subject_demo_timeline import DemoTimeline
from theory.harmony import melodic_inversion

DEVICE_PREFIX: str = "Device: "
_LINES: tuple[str, ...] = ("Subject", "Countersubject")
_TRANSFORMS: tuple[str, ...] = ("", "inverted", "augmented", "diminished")
_SPEED: dict[str, Fraction] = {"augmented": Fraction(2), "diminished": Fraction(1, 2)}
_SCALED: frozenset[str] = frozenset(_SPEED)


def _line_of(pair: GeneratedSubjectPair, name: str) -> tuple[list[int], list[Fraction], list[int], list[int] | None]:
    if name == "Subject":
        return (list(pair.subject_degrees), list(pair.subject_durations), list(pair.subject_pitch_levels),
                None if pair.subject_alteration is None else list(pair.subject_alteration))
    return (list(pair.cs1_degrees), list(pair.cs1_durations), list(pair.cs1_pitch_levels),
            None if pair.cs1_alteration is None else list(pair.cs1_alteration))


def transformed(line: tuple[list[int], list[Fraction], list[int], list[int] | None], transform: str,
                ) -> tuple[list[int], list[Fraction], list[int], list[int] | None]:
    """*line* under *transform*: an inversion drops the alteration (its degrees are new), a scaling keeps it."""
    degrees, durations, levels, alteration = line
    if transform == "inverted":
        inverted, inverted_levels = melodic_inversion(degrees=degrees, pitch_levels=levels, opening_degree=degrees[0])
        return inverted, durations, inverted_levels, None
    if transform in _SCALED:
        return degrees, [value * _SPEED[transform] for value in durations], levels, alteration
    return degrees, durations, levels, alteration


def _repeated(line: tuple[list[int], list[Fraction], list[int], list[int] | None], times: int,
              ) -> tuple[list[int], list[Fraction], list[int], list[int] | None]:
    """*line* sounded *times* in a row, each time from its own first note."""
    degrees, durations, levels, alteration = line
    return (degrees * times, durations * times, levels * times, None if alteration is None else alteration * times)


def _matched(first: tuple, second: tuple) -> tuple[tuple, tuple]:
    """Both lines to one length: the shorter sounds again until the longer finishes, so no voice stops while the
    other runs on alone into the next bar (an augmented subject is twice the subject, a diminished one half)."""
    long_, short = sum(first[1], Fraction(0)), sum(second[1], Fraction(0))
    if long_ == short:
        return first, second
    assert max(long_, short) % min(long_, short) == 0, f"lengths {long_} and {short} are not whole multiples"
    times = int(max(long_, short) / min(long_, short))
    return (_repeated(first, times), second) if long_ < short else (first, _repeated(second, times))


def device_items() -> list[tuple[str, str]]:
    return list(product(_LINES, _TRANSFORMS))


def device_pairs() -> list[tuple[tuple[str, str], tuple[str, str]]]:
    """Every unordered pair of distinct (line, transform) items except the upright pair and the plain pair at
    one common speed."""
    pairs = []
    for first, second in combinations(device_items(), 2):
        plain = {first[1], second[1]} == {""} or (first[1] == second[1] and first[1] in _SCALED
                                                  and first[0] != second[0])
        if not plain:
            pairs.append((first, second))
    return pairs


def _name(item: tuple[str, str]) -> str:
    return " ".join(part for part in item if part)


def emit_device_sections(tl: DemoTimeline, *, pair: GeneratedSubjectPair) -> None:
    """Append one section per device, numbered after the sections already on *tl*."""
    for first, second in device_pairs():
        lines = []
        built = _matched(*(transformed(_line_of(pair, item[0]), item[1]) for item in (first, second)))
        if min(min(line[1]) for line in built) < SUBJECT_NOTE_UNIT:
            continue   # a diminution that leaves a note shorter than a subject note (1/16) is too fast to play as one
        for item, line, channel, velocity in ((first, built[0], LEAD_CHANNEL, V_LEAD),
                                              (second, built[1], FOLLOW_CHANNEL, V_FOLLOW)):
            degrees, durations, levels, alteration = line
            octave = SUBJECT_ANCHOR_OCT if item[0] == "Subject" else CS_ANCHOR_OCT
            lines.append(dict(degrees=degrees, durations=durations, pitch_levels=levels,
                              opening_octave=octave - (item == second and first[0] == second[0]),
                              channel=channel, velocity=velocity, alteration=alteration,
                              roles=[(0, _name(item))]))
        tl.pair_lines(f"{len(tl.markers) + 1}. {DEVICE_PREFIX}{_name(first)} + {_name(second)}", lines=lines)
