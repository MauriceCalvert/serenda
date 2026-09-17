# Degree convention: 1-based (tonic=1, leading tone=7)

"""The solver's REGISTER-NEUTRAL pitch domain (counterpoint_solver_legal_set.md sec 20).

A subject pair is register-free by design: a library row stores degrees and per-voice pitch levels,
every consumer seats each line by whole octaves itself, and the certifier judges the pair at its own
anchors. So the domain a solve runs in must decide nothing musical. It used to: the sweep took a
harpsichord's hands (subject = right hand 53-89, countersubject = left hand 29-65, and in the triple
BOTH upper voices the right hand), which put a floor under every countersubject for the objective's
run reward to slide down to, and seated the two frozen upper voices of the triple on one centre, crossed.

Here every voice gets the SAME range, and only the voices' ORDER is a decision (the crossing law, and the
ordering seat of `law_freeze`). Every sweep solve freezes the lines it already has and solves the last:
the complex solve freezes the subject and solves CS1, the layered solve freezes S and CS1 and solves CS2.
The range is derived from what that register-free stack needs, so no law is ever pre-empted by it:

 * the top line is seated at its highest whole-octave placement inside the range (`law_freeze`), so it
   occupies at most an octave of slack plus its own ambitus (the subject composer's cap,
   `gesture_legal.AMBITUS_CAP_ST`);
 * a FROZEN line under it needs its nearest uncrossed placement: an octave plus its own width;
 * the FREE line at the bottom needs TWO whole-octave placements under the line above it, the nearest and
   the octave below, because the literal-interval laws (the exposed second, the dissonance's third below)
   can refuse the nearest where the next is clean: two octaves plus its width.

A countersubject's width is the widest a line of the span law's ceiling (`span_draw.span_ceiling`) can sound,
so the domain follows the corpus and never the other way round. The range is centred on the middle of the
MIDI compass; absolute pitch is irrelevant to a row, which records none.
"""
from counterpoint.counterpoint_spelling import MIDI_HI, MIDI_LO
from counterpoint.gesture_legal import AMBITUS_CAP_ST
from counterpoint.span_draw import span_ceiling

_OCTAVE: int = 12
_DIATONIC_OCTAVE: int = 7
# Whole-octave placements the free bottom line must be able to take under the line above it.
_FREE_PLACEMENTS: int = 2
# The widest a line spanning r < 7 diatonic steps sounds, in semitones, over the major and minor scales with
# minor's raised sixth and seventh: a raised seventh over the natural one sounds a unison a semitone apart,
# F to G# an augmented second, C to G# an augmented fifth, F to E a major seventh.
_WIDEST_WITHIN_OCTAVE: tuple[int, ...] = (1, 3, 4, 6, 8, 9, 11)


def line_width_semitones(steps: int) -> int:
    """The widest a line spanning *steps* diatonic steps can sound, in semitones."""
    assert steps >= 0, f"a diatonic span is a non-negative step count, got {steps}"
    return _OCTAVE * (steps // _DIATONIC_OCTAVE) + _WIDEST_WITHIN_OCTAVE[steps % _DIATONIC_OCTAVE]  # lawcheck: L028 a diatonic interval split into whole octaves and a remainder (an identity)


def neutral_voice_ranges(*, n_voices: int, n_bars: int) -> dict[int, tuple[int, int]]:
    """The one concert-MIDI range every voice of an *n_voices* sweep solve over an *n_bars* subject shares: the
    top line frozen, the lines under it frozen, the bottom line free."""
    assert n_voices >= 2, f"a sweep solve seats a frozen line over the line it solves, got {n_voices} voice(s)"
    width: int = line_width_semitones(span_ceiling(n_bars))
    frozen_below: int = n_voices - 2
    depth: int = (_OCTAVE + AMBITUS_CAP_ST + frozen_below * (_OCTAVE + width)
                  + _FREE_PLACEMENTS * _OCTAVE + width)
    lo: int = (MIDI_LO + MIDI_HI - depth) // 2
    hi: int = lo + depth
    assert MIDI_LO <= lo and hi <= MIDI_HI, (
        f"a {n_voices}-voice stack over a {n_bars}-bar subject needs {depth} semitones, more than the MIDI "
        f"compass [{MIDI_LO}, {MIDI_HI}] holds; the solver seats at most as many voices as fit")
    return dict.fromkeys(range(n_voices), (lo, hi))
