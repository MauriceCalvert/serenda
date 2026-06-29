"""Idiom fill for the melody core (stage 1).

Connect the tonal-plane goals into a singable line: the opening bar STATES the
head gesture's interval shape (the characterful Bach DNA at the opening), every
other bar walks toward its goal with the gait renderer's chord-tone-on-strong-
beat walk (A007). Strong beats are always chord tones (the head bar snaps to the
nearest chord tone on each strong onset), so the inherited bass stays consonant.
The constructed line is asserted asymmetric (D006).

Stage-1 ear levers inside this frozen interface (E001): pervade the head idiom
through the inner bars (not only bar 0); use sparser, longer-range goals so the
line travels across bars rather than re-anchoring each one.
"""

from dataclasses import dataclass
from fractions import Fraction

from common.domain import FigurationSpec, HarmonicGrid
from figuration._skeleton import key_pos_midi
from figuration.gait_renderer import _nearest_chord_tone, _walk_melody_pitches
from figuration.melody_core.melody_skeleton import GoalNote, MelodyFrame
from subject_generator.gestures import GestureSeed
from subject_generator.metre import is_strong_beat_onset


@dataclass(frozen=True)
class RawNote:
    """One pre-spelling melody note (the figuration family's raw tuple, as data):
    onset + duration in whole-note units, the natural MIDI before chromatic
    spelling, and the 1-based diatonic degree in the bar's local key."""

    onset:    Fraction
    duration: Fraction
    midi:     int
    degree:   int


def _bar_onsets(*, bar_start: Fraction, durs: list[Fraction]) -> list[Fraction]:
    """The absolute onsets of one bar's rhythmic cell."""
    onsets: list[Fraction] = []
    t: Fraction = bar_start
    for d in durs:
        onsets.append(t)
        t += d
    return onsets


def _head_positions(
    *,
    head: GestureSeed,
    anchor_pos: int,
    onsets: list[Fraction],
    metre: tuple[int, int],
    base_pos: int,
    pos_midi,
) -> list[int]:
    """The opening bar's diatonic positions: open on the anchor chord tone, then
    follow the head's signed intervals. A note is kept LITERAL (a non-chord-tone
    is allowed) only when it is a true passing tone -- step-approached AND
    step-left; every strong onset, and every note reached or left by a skip/leap,
    SNAPS to the nearest chord tone so the inherited bass stays consonant (the
    passing-tone rule: an unprepared dissonance is one a leap lands on or leaves).
    This keeps a scalar/chromatic head's steps audible while a triadic head's
    leaps land on chord tones. A head shorter than the bar holds (snapped)."""
    positions: list[int] = [anchor_pos]
    for k in range(1, len(onsets)):
        in_step: int = head.intervals[k - 1] if k - 1 < len(head.intervals) else 0
        out_step: int = head.intervals[k] if k < len(head.intervals) else 0
        nxt: int = positions[-1] + in_step
        passing: bool = abs(in_step) == 1 and abs(out_step) == 1
        if is_strong_beat_onset(onset=onsets[k], metre=metre) or not passing:
            nxt = _nearest_chord_tone(
                base_pos=base_pos, target_pos=nxt, pos_midi=pos_midi,
            )
        positions.append(nxt)
    return positions


def fill_line(
    *,
    head: GestureSeed,
    goals: list[GoalNote],
    rhythm: list[list[Fraction]],
    grid: HarmonicGrid,
    span: FigurationSpec,
    frame: MelodyFrame,
) -> list[RawNote]:
    """Build the span's melody: a head statement at bar 0, then a chord-tone walk
    aimed at the next goal each bar, emitted as pre-spelling ``RawNote``s.
    ``grid`` is reserved for the stage-2 grid-read cadential goal."""
    raw: list[RawNote] = []
    n: int = span.bars
    for i in range(n):
        pos_midi = key_pos_midi(frame.local_keys[i])
        bar_start: Fraction = (span.start_bar - 1 + i) * frame.bar_length
        durs: list[Fraction] = rhythm[i]
        onsets: list[Fraction] = _bar_onsets(bar_start=bar_start, durs=durs)
        if i == 0:
            positions: list[int] = _head_positions(
                head=head, anchor_pos=goals[0].pos, onsets=onsets,
                metre=frame.metre, base_pos=frame.mel_base[0], pos_midi=pos_midi,
            )
        else:
            is_strong: list[bool] = [
                is_strong_beat_onset(onset=o, metre=frame.metre) for o in onsets
            ]
            aim_midi: int = goals[i].midi if i + 1 >= n else goals[i + 1].midi
            positions = _walk_melody_pitches(
                onsets=onsets, is_strong=is_strong, anchor_pos=goals[i].pos,
                next_anchor_midi=aim_midi, chord_base_pos=frame.mel_base[i],
                inst_low=frame.mel_low, inst_high=frame.mel_high,
                pos_midi=pos_midi,
            )
        for onset, dur, p in zip(onsets, durs, positions):
            raw.append(RawNote(
                onset=onset, duration=dur, midi=pos_midi(p), degree=(p % 7) + 1,
            ))
    assert_asymmetric(raw=raw)
    return raw


def is_palindrome(*, raw: list[RawNote]) -> bool:
    """True if the pitch sequence reads the same forwards and backwards -- the
    directionless mirror symmetry D006 forbids."""
    pitches: list[int] = [r.midi for r in raw]
    return len(pitches) > 1 and pitches == pitches[::-1]


def assert_asymmetric(*, raw: list[RawNote]) -> None:
    """D006: the constructed line must not be a palindrome (a shape with no sense
    of travel). Asserted on every generated line; the negative-musical fixture
    feeds a palindrome and proves this rejects it (E007)."""
    assert not is_palindrome(raw=raw), (
        "melody line is a palindrome -- D006 forbids a directionless, "
        "mirror-symmetric line; the fill produced no sense of travel"
    )
