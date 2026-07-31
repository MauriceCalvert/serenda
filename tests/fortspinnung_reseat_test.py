"""The fortspinnung carrier-swap seam reseat -- unit checks.

Split from `fortspinnung_form_test.py` under M008 (#0176), along the same seam as
the source: `fortspinnung.py` became model + layout + reseat, and its battery follows.
"""
from fractions import Fraction

from common.domain import Note
from composition_model.fortspinnung_reseat import reseat_span_seam
from tracer import NULL_TRACER

_S16: Fraction = Fraction(1, 16)


def _note(pitch: int, onset: Fraction, voice: int) -> Note:
    return Note(pitch=pitch, onset=onset, duration=_S16, voice=voice, degree=1)
def check_seam_reseat_lifts_an_unreachable_span():
    """A carrier-swap span whose upper voice opens more than the physical ceiling BELOW its
    predecessor is octave-lifted (whole-span, preserving the spread) so the seam is reachable.
    Falsifiable: no reseat leaves the >24-st hand leap in the output."""
    notes = [_note(59, Fraction(0), 0), _note(48, Fraction(0), 1)]
    out = reseat_span_seam(
        phase_notes=notes, prev_close={0: 84, 1: 50},
        voice_max_leap={0: 24, 1: 24}, compass={0: (36, 89), 1: (24, 72)},
        tracer=NULL_TRACER, start_bar=5)
    v0_open = next(n.pitch for n in out if n.voice == 0)
    assert abs(v0_open - 84) <= 24, (v0_open, "voice 0 must reach the predecessor within 24 st")
    assert v0_open == 71 and next(n.pitch for n in out if n.voice == 1) == 60, out  # whole +1 octave
def check_seam_reseat_per_voice_when_whole_span_would_overflow():
    """When a single whole-octave shift cannot fit both voices (the upper must lift but the lower
    would leave its compass), the fallback lifts ONLY the upper voice -- widening the gap, never
    crossing. Falsifiable: a whole-span-only reseat leaves the seam faulted, or lifts the lower
    voice out of compass."""
    notes = [_note(59, Fraction(0), 0), _note(59, _S16, 0), _note(70, Fraction(0), 1)]
    out = reseat_span_seam(
        phase_notes=notes, prev_close={0: 84, 1: 68},
        voice_max_leap={0: 24, 1: 24}, compass={0: (36, 89), 1: (24, 72)},
        tracer=NULL_TRACER, start_bar=5)
    assert next(n.pitch for n in out if n.voice == 0) == 71, out   # upper lifted +12 (reaches 84)
    assert next(n.pitch for n in out if n.voice == 1) == 70, out   # lower unchanged (would overflow 72)
def check_seam_reseat_is_a_no_op_when_reachable():
    """A span already within the ceiling of its predecessor is returned byte-identical.
    Falsifiable: a reseat that always shifts would move a reachable span."""
    notes = [_note(70, Fraction(0), 0), _note(50, Fraction(0), 1)]
    out = reseat_span_seam(
        phase_notes=notes, prev_close={0: 72, 1: 52},
        voice_max_leap={0: 24, 1: 24}, compass={0: (36, 89), 1: (24, 72)},
        tracer=NULL_TRACER, start_bar=5)
    assert out == notes
