"""The committed subject head and its organ treatments."""

from fractions import Fraction
from itertools import accumulate, pairwise

from common.constants import DIATONIC_DEGREE_COUNT
from common.domain import GeneratedSubjectPair, GestureCell, Instrument
from common.domain_chordal import Line
from theory.harmony_scale import MAJOR_SCALE_ST, MINOR_SCALE_ST, diatonic_pos_to_midi, parse_key

_CALL_WINDOW = Fraction(1, 2)
_FRAGMENT_ATTACKS = 3


def subject_head(pair: GeneratedSubjectPair) -> GestureCell:
    """Take the complete attacks of the Kopf that fit inside the free call."""
    end = pair.zones.kopfmotiv_end
    durations = tuple(pair.subject_durations[:end])
    count = sum(t <= _CALL_WINDOW for t in accumulate(durations))
    assert count >= 2, f"{pair.source_stem}: the organ call needs two attacks inside its half-bar window"
    levels = pair.subject_pitch_levels[:count]
    return GestureCell(intervals=tuple(b - a for a, b in pairwise(levels)), durations=durations[:count])


def countersubject_head(pair: GeneratedSubjectPair, *, subject: GestureCell) -> GestureCell:
    """Extract the companion idea in the same time window as a manual relay."""
    count = sum(t <= _CALL_WINDOW for t in accumulate(pair.cs1_durations))
    assert len(pair.cs1_pitch_levels) >= 2, f"{pair.source_stem}: the organ body needs a countersubject interval"
    rhythm = tuple(pair.cs1_durations[:count]) if count >= 2 else subject.durations[:2]
    levels = pair.cs1_pitch_levels[:len(rhythm)]
    return GestureCell(intervals=tuple(b - a for a, b in pairwise(levels)), durations=rhythm)


def head_line(
    *, cell: GestureCell, key: str, degree: int, onset: Fraction, octaves: tuple[int, ...],
    instrument: Instrument, fragment: bool,
) -> Line:
    """Spell the planned diatonic statement at one of the role's authored octaves."""
    durations = cell.durations[:_FRAGMENT_ATTACKS] if fragment else cell.durations
    offsets = tuple(accumulate(durations, initial=Fraction(0)))
    levels = tuple(accumulate(cell.intervals, initial=0))[:len(durations)]
    tonic, mode = parse_key(key)
    scale = MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST
    for octave in octaves:
        pitches = tuple(diatonic_pos_to_midi(pos=octave * DIATONIC_DEGREE_COUNT + degree - 1 + level,
                                           root_pc=tonic, scale=scale) for level in levels)
        if all(instrument.sounding_low <= p <= instrument.sounding_high for p in pitches):
            return tuple(zip((onset + t for t in offsets), durations, pitches))
    assert False, f"organ head {levels} in {key} at degree {degree} cannot fit {instrument.name} in {octaves}"


def chordal_contour(cell: GestureCell) -> tuple[int, ...]:
    """Compress the subject's contour into three chord rungs for the running answer."""
    levels = tuple(accumulate(cell.intervals, initial=0))
    low, high = min(levels), max(levels)
    top_rung = 2
    return tuple(round(top_rung * Fraction(level - low, max(high - low, 1))) for level in levels)


def contour_run(*, onset: Fraction, chord: tuple[int, ...], contour: tuple[int, ...],
         reply: bool, rhythm: tuple[Fraction, ...]) -> Line:
    rungs = tuple(reversed(contour)) if reply else contour
    mirror = rungs + tuple(reversed(rungs[:-1]))
    return tuple((onset + sum(rhythm[:i], Fraction(0)), length, chord[mirror[i % len(mirror)]])  # lawcheck: L028 attack index folded into a sequence of chord-rung indices
                 for i, length in enumerate(rhythm))
