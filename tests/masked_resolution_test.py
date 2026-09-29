"""The proximity rule (design S16.4): a dissonance resolved by LEAP must be the nearest pitch.

Both directions pinned. Flags: the bar-16 shape -- C4 over B3 leaps an octave to C5 while B3 sounds
a semitone away, so the ear takes B3. Spares: a dissonance whose leap-resolution IS the nearest
pitch (no voice closer), a dissonance resolved by STEP (not a leap), and a CONSONANT note that
leaps (not a dissonance). Also pins that it is an ERROR (it gates), not a warning.
"""
from fractions import Fraction

from common.constants import (
    PAIR_GATE_HARD_KINDS,
    PIECE_CADENCE_SCOPED_KINDS,
    PIECE_ERROR_KINDS,
    TWO_VOICE_HARD_ERROR_KINDS,
)
from common.domain import Note
from checker.piece_checker import PieceSpan
from functools import partial

from checker import piece_checker
from checker.pair_scope import PAIR_DEFAULT
# The checker on the scoring-free pair input (checker.pair_scope): these fixtures carry no scoring. Aliased:
# pytest collects check_* names.
_check_piece = partial(piece_checker.check_piece, pairs=PAIR_DEFAULT)
from checker.piece_checker_proximity import KIND, _check_masked_resolutions
from checker.piece_checker_timeline import _split_by_voice

_Q: Fraction = Fraction(1, 4)
_E: Fraction = Fraction(1, 8)
_H: Fraction = Fraction(1, 2)


def _n(pitch: int, onset: Fraction, dur: Fraction, voice: int) -> Note:
    return Note(pitch=pitch, onset=onset, duration=dur, voice=voice, degree=1)


def _kinds(notes: list[Note]) -> set[str]:
    return {f.kind for f in _check_masked_resolutions(_split_by_voice(notes))}


def check_flags_the_bar16_masked_resolution() -> None:
    # upper D4 -> C4 -> C5 (C4 leaps an OCTAVE up); lower B3 sustains a semitone under C4.
    notes = [
        _n(62, Fraction(0), _Q, 0),      # D4
        _n(60, _Q, _E, 0),               # C4 (an 1/8), dissonant m2 with B3
        _n(72, _Q + _E, _Q, 0),          # C5 -- leaps an octave (12 st)
        _n(55, Fraction(0), _Q, 1),      # G3 (D4/G3 = P5, clean beat 1)
        _n(59, _Q, _Q, 1),               # B3 sustains under C4: B3 (1 st) is nearer than C5 (12)
    ]
    assert KIND in _kinds(notes), "the bar-16 masked leap-resolution must flag"


def check_spares_leap_resolution_that_is_the_nearest_pitch() -> None:
    # a M7 dissonance (C5/Db4 = 11 st) resolving by a 5-st leap: the partner (11) is FARTHER than
    # the resolution (5), so the resolution is the nearest pitch -- clean.
    notes = [
        _n(72, Fraction(0), _Q, 0),      # C5
        _n(67, _Q, _Q, 0),               # G4 -- leaps 5 st down (the resolution)
        _n(61, Fraction(0), _Q, 1),      # Db4: C5/Db4 = M7 dissonant, but 11 st away
        _n(60, _Q, _Q, 1),               # C4
    ]
    assert KIND not in _kinds(notes), "a leap-resolution nearer than the dissonant partner is clean"


def check_spares_equidistant_masker() -> None:
    """Operator ruling 2026-08-24: an EQUIDISTANT masker (exactly as far as the leap-resolution) is
    clean -- equal proximity gives the ear no cue to prefer the phantom. C5 (tritone-dissonant with
    F#5) leaps 6 st down to F#4; the F#5 masker sounds exactly 6 st above C5, so masker distance ==
    leap. Well beyond `PIECE_MASK_EQUIDISTANT_MIN_SEMITONES`, so it is spared."""
    notes = [
        _n(74, Fraction(0), _Q, 0),      # D5
        _n(72, _Q, _E, 0),               # C5 -- tritone (6 st) dissonant with F#5
        _n(66, _Q + _E, _Q, 0),          # F#4 -- leaps 6 st down (the resolution)
        _n(78, Fraction(0), _Q, 1),      # F#5
        _n(78, _Q, _Q, 1),               # F#5 sustains: exactly 6 st above C5 == the 6-st leap
    ]
    assert KIND not in _kinds(notes), "an equidistant masker beyond the close band is clean"


def check_flags_equidistant_masker_when_very_close() -> None:
    """Operator ruling 2026-08-24: the equidistant spare does NOT apply when the masker is very
    close (< `PIECE_MASK_EQUIDISTANT_MIN_SEMITONES`) -- a voice that near still grabs the resolution. Reachable
    only in >= 3 voices: C5 leaps 3 st down to A4 while D#5 (a consonant m3, the NEAREST voice) sits
    3 st above -- equidistant AND within the close band -- and C#4 (M7, far) makes C5 dissonant.
    (In two voices the smallest equidistant DISSONANCE is a perfect fourth at 5 st, so the close
    band is unreachable there; this pins the guard where it does bite.)"""
    notes = [
        _n(74, Fraction(0), _Q, 0),      # D5
        _n(72, _Q, _E, 0),               # C5 -- dissonant M7 with C#4 (far)
        _n(69, _Q + _E, _Q, 0),          # A4 -- leaps 3 st down (the resolution)
        _n(75, Fraction(0), _Q, 1),      # D#5
        _n(75, _Q, _Q, 1),               # D#5 sustains: 3 st above C5 == the 3-st leap, and < 4
        _n(61, Fraction(0), _Q, 2),      # C#4
        _n(61, _Q, _Q, 2),               # C#4 sustains: M7 (11 st) below C5 -- the dissonance
    ]
    assert KIND in _kinds(notes), "an equidistant masker within the close band must still flag"


def check_spares_step_resolution() -> None:
    # a m2 dissonance resolved by STEP (not a leap) is a normal passing/neighbour -- not this rule.
    notes = [
        _n(62, Fraction(0), _Q, 0),      # D4
        _n(60, _Q, _Q, 0),               # C4 (m2 with B3) -> steps to B... no, steps down to Bb/B
        _n(58, _H, _Q, 0),               # Bb3 -- a step (2 st) down: resolves by step
        _n(59, _Q, _Q, 1),               # B3
    ]
    assert KIND not in _kinds(notes), "a dissonance resolved by STEP is not a masked leap-resolution"


def check_spares_consonant_note_that_leaps() -> None:
    # a note that leaps but is CONSONANT with the other voice (C5/A4 = m3) is not a dissonance.
    notes = [
        _n(72, Fraction(0), _Q, 0),      # C5 (m3 with A4)
        _n(79, _Q, _Q, 0),               # G5 -- leaps up, but C5 was consonant
        _n(69, Fraction(0), _Q, 1),      # A4
        _n(69, _Q, _Q, 1),               # A4
    ]
    assert KIND not in _kinds(notes), "a consonant note that leaps is not a dissonance"


def check_masked_resolution_errors_at_cadence_and_is_silent_off_cadence() -> None:
    """Cadence-scoped, and SILENT off-cadence (operator ruling 2026-08-24, revising the
    2026-08-23 error/warning tiering): an error inside an authentic-cadence span, but DROPPED
    entirely on a span-carrying surface elsewhere -- masked leap-resolutions are idiomatic
    two-voice writing Bach does regularly, not something to warn about. The masked leap-resolution
    onset is 1/4, so a cadence span over it makes it an error; an episode span drops it."""
    notes = _masked_bar16()
    in_cadence = [f for f in _check_piece(
        notes=notes, metre=(4, 4),
        spans=[PieceSpan(name="cadence@1", start=Fraction(0), end=Fraction(1))],
    ) if f.kind == KIND]
    off_cadence = [f for f in _check_piece(
        notes=notes, metre=(4, 4),
        spans=[PieceSpan(name="episode@1", start=Fraction(0), end=Fraction(1))],
    ) if f.kind == KIND]
    assert in_cadence and all(f.severity == "error" for f in in_cadence), in_cadence
    assert not off_cadence, off_cadence


def check_masked_resolution_stays_hard_at_the_two_voice_gates() -> None:
    """The piece-level severity is cadence-scoped, but the context-free two-voice subject/seat
    gates (they pass NO spans and filter by KIND) must still refuse a masked resolution. The
    whole gate invariant, falsifiable on any single membership flip."""
    assert KIND not in PIECE_ERROR_KINDS
    assert KIND in PIECE_CADENCE_SCOPED_KINDS
    assert KIND in TWO_VOICE_HARD_ERROR_KINDS
    assert KIND in PAIR_GATE_HARD_KINDS
    # behavioural: with NO spans (the gate context) the fault still fires, so a gate reading
    # these tuples rejects it regardless of the piece-audition demotion.
    faults = [f for f in _check_piece(notes=_masked_bar16(), metre=(4, 4)) if f.kind == KIND]
    assert faults, "masked must still fire with no spans (the gate context)"


# --- directed free-tail scope (operator ruling 2026-08-23, finding 0314) ---
# D012 forbids a Fux-strict rule applied uniformly; a directed 2-voice transition is fast running
# figuration that idiomatically sheds its leading tone by leap (Bach does this). Masked is scoped
# out of an episode's free-tail span there -- but stays a hard error everywhere else.


def _masked_bar16() -> list[Note]:
    """The bar-16 masked shape: upper C4 (onset 1/4) leaps an octave to C5 while lower B3 sounds a
    semitone under it -- the resolving note `cur` is C4 at onset 1/4."""
    return [
        _n(62, Fraction(0), _Q, 0), _n(60, _Q, _E, 0), _n(72, _Q + _E, _Q, 0),
        _n(55, Fraction(0), _Q, 1), _n(59, _Q, _Q, 1),
    ]


def check_free_tail_span_exempts_the_masked_leap() -> None:
    """POSITIVE: the masked leap whose resolving note (onset 1/4) lies in a directed free-tail span
    is exempt -- fast running figuration, not a sustained phantom."""
    faults = _check_masked_resolutions(
        _split_by_voice(_masked_bar16()), free_tail_spans=((_Q, Fraction(1)),))
    assert KIND not in {f.kind for f in faults}, "a masked leap inside a free-tail span is exempt"


def check_free_tail_scope_is_not_a_blanket() -> None:
    """NEGATIVE: the SAME shape with the free-tail span ELSEWHERE (not covering onset 1/4) still
    fires -- the exemption is span-scoped, not a global demotion. Masked stays a hard error outside
    directed free tails."""
    faults = _check_masked_resolutions(
        _split_by_voice(_masked_bar16()), free_tail_spans=((Fraction(3), Fraction(4)),))
    assert KIND in {f.kind for f in faults}, "a masked outside the free-tail span still fires"


# --- verbatim retrieved-gesture interior scope (operator ruling 2026-08-24) ---
# A retrieved cadence final is real Bach seated by ONE rigid whole-gesture transpose, so an internal
# masked resolution (two of Bach's voices swapping resolution tones in fast figuration) is Bach's own
# writing, not a generated collision. The last of the four proximity/harmony checks to gain the
# retrieved-interior exemption its siblings (dissonance, chord_stated, rooted_arrivals) already have.
# The resolving note (onset 1/4), its leap-target (3/8) and the masker (B3 at 1/4) all sit in [0, 1).


def check_retrieved_interior_exempts_the_masked_leap() -> None:
    """POSITIVE: the masked leap whose note, leap-target and masker are ALL interior to a retrieved
    span is exempt -- verbatim Bach, not a generated collision."""
    faults = _check_masked_resolutions(
        _split_by_voice(_masked_bar16()), retrieved_spans=((Fraction(0), Fraction(1)),))
    assert KIND not in {f.kind for f in faults}, "a masked leap interior to a retrieved span is exempt"


def check_retrieved_scope_keeps_the_seam() -> None:
    """NEGATIVE: with the retrieved span covering only the leap-TARGET (from 3/8) and NOT the
    resolving note (1/4), a member is at the seam, so the rule stays live -- the exemption is
    interior-only (all three members inside), never a blanket over the whole cadence region."""
    faults = _check_masked_resolutions(
        _split_by_voice(_masked_bar16()), retrieved_spans=((Fraction(3, 8), Fraction(1)),))
    assert KIND in {f.kind for f in faults}, "a masked leap with a member outside the span still fires"
