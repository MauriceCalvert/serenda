"""Idiom fill for the melody core (stage 1).

Build a singable line FROM the head gesture: every bar but the last RESTATES the
head's interval shape from that bar's arch anchor (goal), so the characterful
opening idiom is sequenced across the whole phrase and GENERATES the line -- it is
not a one-bar ornament the rest of the phrase ignores (the operator heard the
bar-0-only version as "identical to the pre-gesture tune": the head moved two
notes, then a head-independent walk reconverged on the legacy line). The final
bar settles toward its cadential goal with the gait renderer's walk (A007), so the
phrase spins the head and then lands. Strong beats are always chord tones (each
head bar snaps every strong onset, and every note reached or left by a skip, to
the nearest chord tone), so the inherited bass stays consonant; the arch of
per-bar anchors is what makes the sequence travel and return. The constructed line
is asserted asymmetric (D006).

Stage-1 ear lever still open inside this frozen interface (E001): a sparser,
longer-range cadential goal read from the grid (the reserved ``grid`` hook), so the
closing bars aim at a real phrase cadence rather than the per-bar arch chord tone.
The consonance model caps how sparse the goals can be -- every downbeat must remain
a chord tone -- so "long-range" is realised as the head SEQUENCING along the arch,
not by dropping per-bar anchors.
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


# Diatonic positions in an octave (7 scale steps == 12 semitones exactly), so an
# octave fold preserves a position's scale degree and any chord-tone membership.
_OCTAVE_POS: int = 7


def _into_compass(*, pos: int, lo: int, hi: int, pos_midi) -> int:
    """Octave-fold *pos* (by whole octaves, so its scale degree and any chord-tone
    membership survive) until its pitch sits within [lo, hi] -- the renderer's
    keyboard clamp the gait walk applies via ``_first_singable``. Without it a head
    sequenced up the arch in the transposed development half runs off the top of
    the instrument (a range hard-fault). The melody compass spans several octaves,
    so the fold always terminates."""
    p: int = pos
    while pos_midi(p) > hi:
        p -= _OCTAVE_POS
    while pos_midi(p) < lo:
        p += _OCTAVE_POS
    return p


def _head_positions(
    *,
    head: GestureSeed,
    anchor_pos: int,
    onsets: list[Fraction],
    metre: tuple[int, int],
    base_pos: int,
    inst_low: int,
    inst_high: int,
    pos_midi,
) -> list[int]:
    """One bar's diatonic positions: open on the bar's anchor chord tone, then
    follow the head's signed intervals. A note is kept LITERAL (a non-chord-tone
    is allowed) only when it is a true passing tone -- step-approached AND
    step-left; every strong onset, and every note reached or left by a skip/leap,
    SNAPS to the nearest chord tone so the inherited bass stays consonant (the
    passing-tone rule: an unprepared dissonance is one a leap lands on or leaves).
    This keeps a scalar/chromatic head's steps audible while a triadic head's
    leaps land on chord tones. A head shorter than the bar holds (snapped). Every
    position is octave-folded into the melody compass so the sequence stays on the
    instrument; the fold feeds the next step, so the line cannot run away upward."""
    fold = lambda p: _into_compass(pos=p, lo=inst_low, hi=inst_high, pos_midi=pos_midi)
    positions: list[int] = [fold(anchor_pos)]
    for k in range(1, len(onsets)):
        in_step: int = head.intervals[k - 1] if k - 1 < len(head.intervals) else 0
        out_step: int = head.intervals[k] if k < len(head.intervals) else 0
        nxt: int = positions[-1] + in_step
        passing: bool = abs(in_step) == 1 and abs(out_step) == 1
        if is_strong_beat_onset(onset=onsets[k], metre=metre) or not passing:
            nxt = _nearest_chord_tone(
                base_pos=base_pos, target_pos=nxt, pos_midi=pos_midi,
            )
        positions.append(fold(nxt))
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
    """Build the span's melody: the head sequenced bar by bar from each bar's arch
    anchor, the final bar a settling walk to its cadential goal, emitted as
    pre-spelling ``RawNote``s. ``grid`` is reserved for the stage-2 grid-read
    cadential goal."""
    raw: list[RawNote] = []
    n: int = span.bars
    for i in range(n):
        pos_midi = key_pos_midi(frame.local_keys[i])
        bar_start: Fraction = (span.start_bar - 1 + i) * frame.bar_length
        durs: list[Fraction] = rhythm[i]
        onsets: list[Fraction] = _bar_onsets(bar_start=bar_start, durs=durs)
        if i == n - 1 and n > 1:
            # The last bar settles to the cadence: the gait walk aimed at this
            # bar's own goal (a chord tone), so the phrase lands rather than
            # spinning the head into the cadence stamp. A one-bar span (n == 1)
            # is all head.
            is_strong: list[bool] = [
                is_strong_beat_onset(onset=o, metre=frame.metre) for o in onsets
            ]
            positions: list[int] = _walk_melody_pitches(
                onsets=onsets, is_strong=is_strong, anchor_pos=goals[i].pos,
                next_anchor_midi=goals[i].midi, chord_base_pos=frame.mel_base[i],
                inst_low=frame.mel_low, inst_high=frame.mel_high,
                pos_midi=pos_midi,
            )
        else:
            # Restate the head from this bar's arch anchor: the head idiom
            # pervades every bar, sequenced up and down the arch.
            positions = _head_positions(
                head=head, anchor_pos=goals[i].pos, onsets=onsets,
                metre=frame.metre, base_pos=frame.mel_base[i],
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
