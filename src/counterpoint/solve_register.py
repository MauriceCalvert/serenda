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

A countersubject's width is the widest a line of the span law's ceiling (`span_windows.windowed_ceiling`: the
subject's length class, or Bach's longest for an import past it) can sound,
so the domain follows the corpus and never the other way round. The range is centred on the middle of the
MIDI compass; absolute pitch is irrelevant to a row, which records none.

That shared range is where the frozen lines are SEATED (`law_freeze.seat_top`, `seat_under`). The grid a solve
builds does not span it: each voice gets only the range its part of the stack needs (`stack_ranges`) -- a frozen
line exactly its seat, the free line two whole-octave placements under the seated line above it at the width of
the span bound it DREW. Every per-cell pitch table is as wide as its voice's range, and CP-SAT's deterministic
budget pays for propagating all of them: measured on 12 re-swept 2-bar survivors (8 CS2 draws each), the layered
solve found a triple in 96 of 96 draws over a 60-semitone range, 47 over 82, 10 over 100 and 1 over the shared
121, every draw feasible given ten times the budget. The per-solve ranges admit exactly what the shared one did
for the free line's two placements, at a fraction of the width.
"""
from counterpoint.counterpoint_spelling import MIDI_HI, MIDI_LO
from counterpoint.frame import SolveFrame
from counterpoint.gesture_legal import AMBITUS_CAP_ST
from counterpoint.law_freeze import Seat
from counterpoint.span_windows import windowed_ceiling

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
    width: int = line_width_semitones(windowed_ceiling(n_bars))
    frozen_below: int = n_voices - 2
    depth: int = (_OCTAVE + AMBITUS_CAP_ST + frozen_below * (_OCTAVE + width)
                  + _FREE_PLACEMENTS * _OCTAVE + width)
    lo: int = (MIDI_LO + MIDI_HI - depth) // 2
    hi: int = lo + depth
    assert MIDI_LO <= lo and hi <= MIDI_HI, (
        f"a {n_voices}-voice stack over a {n_bars}-bar subject needs {depth} semitones, more than the MIDI "
        f"compass [{MIDI_LO}, {MIDI_HI}] holds; the solver seats at most as many voices as fit")
    return dict.fromkeys(range(n_voices), (lo, hi))


def stack_ranges(*, frozen: list[Seat], bound: int, domain: tuple[int, int]) -> dict[int, tuple[int, int]]:
    """Per-voice ranges for one solve: voices 0..len(frozen)-1 are the seated frozen lines, each its own compass;
    the next voice is the free line, two whole-octave placements under the lowest frozen line at the width of its
    drawn span *bound*. Inside the shared *domain* the seats were chosen in, by construction."""
    assert frozen, "a sweep solve seats at least one frozen line over the line it solves"
    above: Seat = frozen[-1]
    free_lo: int = min(above.midis) - _FREE_PLACEMENTS * _OCTAVE - line_width_semitones(bound)
    assert domain[0] <= free_lo, (
        f"the free line's two placements under {above.compass} reach {free_lo}, below the shared domain {domain}: "
        f"the domain derivation (neutral_voice_ranges) no longer covers the span bound {bound}")
    ranges: dict[int, tuple[int, int]] = {v: seat.compass for v, seat in enumerate(frozen)}
    ranges[len(frozen)] = (free_lo, max(above.midis))
    return ranges


def shared_domain(frame: SolveFrame) -> tuple[int, int]:
    """The one range a sweep frame gives every voice (neutral_voice_ranges), or a refusal: a frame whose voices
    differ in register is not register-neutral."""
    ranges: set[tuple[int, int]] = set(frame.voice_ranges.values())
    assert len(ranges) == 1 and set(frame.voice_ranges) == set(range(frame.n_voices)), (
        f"a sweep solve takes ONE shared register-neutral range for all {frame.n_voices} voices "
        f"(solve_register.neutral_voice_ranges), got {frame.voice_ranges}")
    return next(iter(ranges))
