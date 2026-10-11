"""The LANDING of the head-derived line (scarlatti_genre.md S4 G3; moved out of `surface.melody_fill` unchanged so that
module could take the two-tune bar without growing, scarlatti_two_tunes.md T2): the span's last bar walks from its
goal toward the cadence that follows and ends on the CLAUSULA, the chord tone a step from the cadence's first lead
pitch -- the line arrives at its cadence instead of leaping into it.
"""

from fractions import Fraction

from gait.gait_renderer import _walk_melody_pitches
from register.melody_skeleton import MelodyFrame
from theory.metre import is_pulse_onset

_TRIAD_OFFSETS: tuple[int, ...] = (0, 2, 4)   # the triad's tones above its root, in scale steps


def _clausula(*, base_pos: int, departure: int | None, near: int, pos_midi, frame: MelodyFrame) -> int | None:
    """The CLAUSULA note the span's last bar ends on: the chord tone a step (one or two semitones) from the cadence's
    first lead pitch, nearest *near*, in the compass -- the upper voice of a close reaches it by step (7 or 2 into 1
    over the dominant; the screen of the phrase plan, P1: a held 5 over the planted root leapt to 1 in octaves with the
    bass). None with no departure, or no chord tone a step from it (the bar is not the close's approach)."""
    if departure is None:
        return None
    steps: list[int] = [base_pos + o + 7 * oc for o in _TRIAD_OFFSETS for oc in (-2, -1, 0, 1, 2)
                        if 1 <= abs(pos_midi(base_pos + o + 7 * oc) - departure) <= 2
                        and frame.mel_low <= pos_midi(base_pos + o + 7 * oc) <= frame.mel_high]
    return min(steps, key=lambda p: (abs(pos_midi(p) - near), p)) if steps else None


def _landing(*, onsets: list[Fraction], anchor: int, toward: int, base: int, pos_midi, frame: MelodyFrame,
             clausula: int | None) -> list[int]:
    """The span's last bar: the walk from its anchor toward the cadence (`_walk_melody_pitches`), ending on the
    CLAUSULA where one exists -- the walk then aims at it and the bar's last note is it (a one-note bar is it)."""
    if clausula is None:
        return _walk_melody_pitches(
            onsets=onsets, is_strong=[is_pulse_onset(onset=o, metre=frame.metre) for o in onsets], anchor_pos=anchor,
            next_anchor_midi=toward, chord_base_pos=base, inst_low=frame.mel_low, inst_high=frame.mel_high,
            pos_midi=pos_midi)
    if len(onsets) == 1:
        return [clausula]
    head: list[int] = _walk_melody_pitches(
        onsets=onsets[:-1], is_strong=[is_pulse_onset(onset=o, metre=frame.metre) for o in onsets[:-1]],
        anchor_pos=anchor, next_anchor_midi=pos_midi(clausula), chord_base_pos=base, inst_low=frame.mel_low,
        inst_high=frame.mel_high, pos_midi=pos_midi)
    return [*head, clausula]
