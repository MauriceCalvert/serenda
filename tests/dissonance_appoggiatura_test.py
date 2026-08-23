"""R015 strong-beat dissonance treatment (checker.piece_checker_dissonance).

The treatment R015 tests for is the RESOLUTION by step, not the approach, so an
APPOGGIATURA (leapt into, resolved by step) is legal -- a figure real Bach uses
(an accented 7th leapt into and resolved down by step). These fixtures pin that
the appoggiatura is now accepted, that the passing tone and suspension still
are, and -- the falsifying case the checker must keep rejecting -- that a
dissonance leapt into AND left by leap (unresolved) is still flagged.
"""

from fractions import Fraction

from common.domain import Note
from checker.piece_checker_dissonance import _check_strong_beat_dissonance

_Q = Fraction(1, 4)


def _n(pitch: int, onset: Fraction, dur: Fraction, voice: int) -> Note:
    return Note(pitch=pitch, onset=onset, duration=dur, voice=voice, degree=1)


def check_appoggiatura_accepted() -> None:
    # Beat 1 (strong): upper C5 is a 7th over lower D4, LEAPT into (no step
    # approach) and resolved down by step to B4. The former rule demanded a
    # step approach and wrongly flagged this; it is legal.
    upper = [_n(72, Fraction(0), _Q, 0), _n(71, _Q, _Q, 0)]
    lower = [_n(62, Fraction(0), _Q, 1), _n(62, _Q, _Q, 1)]
    faults = _check_strong_beat_dissonance(by_voice={0: upper, 1: lower}, metre=(4, 4))
    assert faults == [], f"appoggiatura resolving by step must be accepted, got {faults}"


def check_unresolved_leap_clash_still_flagged() -> None:
    # Beat 1: the same 7th, but BOTH voices leap away -- unresolved. The checker
    # MUST still flag it (the falsifying safeguard: the fix did not blanket-accept
    # every attacked dissonance, only those resolved by step).
    upper = [_n(72, Fraction(0), _Q, 0), _n(79, _Q, _Q, 0)]   # C5 -> G5 (leap up)
    lower = [_n(62, Fraction(0), _Q, 1), _n(55, _Q, _Q, 1)]   # D4 -> G3 (leap down)
    faults = _check_strong_beat_dissonance(by_voice={0: upper, 1: lower}, metre=(4, 4))
    assert len(faults) == 1, f"an unresolved leap-in/leap-out clash must be flagged, got {faults}"
    assert faults[0].kind == "unprepared_dissonance"


def check_passing_tone_still_accepted() -> None:
    # Beat 3 (strong): upper D5 is a 7th over lower E4, approached by step (C5)
    # and left by step (E5) -- the classic accented passing tone, still legal.
    upper = [
        _n(67, Fraction(0), _Q, 0), _n(72, _Q, _Q, 0),
        _n(74, Fraction(1, 2), _Q, 0), _n(76, Fraction(3, 4), _Q, 0),
    ]
    lower = [_n(64, k * _Q, _Q, 1) for k in range(4)]  # E4 re-struck each beat
    faults = _check_strong_beat_dissonance(by_voice={0: upper, 1: lower}, metre=(4, 4))
    assert faults == [], f"accented passing tone must be accepted, got {faults}"


# Both voices LEAP around the beat-3 dissonance -- so neither is a passing tone
# (step in/out), a step resolution, or a pedal. Only the interval quality
# (tritone vs seventh) then decides, isolating the tritone exemption.
def _lower_leaping() -> list:
    return [_n(57, Fraction(0), _Q, 1), _n(53, _Q, _Q, 1),
            _n(60, Fraction(1, 2), _Q, 1), _n(53, Fraction(3, 4), _Q, 1)]


def check_arpeggiated_tritone_accepted() -> None:
    # Beat 3: upper F#5 over the bass C4 is a TRITONE, leapt into (C5->F#5) and
    # out of (F#5->C5); the bass also leaps (F3->C4->F3). An arpeggiated
    # dominant/diminished chord tone -- accepted. Real Bach arpeggiates the V7.
    upper = [
        _n(69, Fraction(0), _Q, 0), _n(72, _Q, _Q, 0),
        _n(78, Fraction(1, 2), _Q, 0), _n(72, Fraction(3, 4), _Q, 0),
    ]
    faults = _check_strong_beat_dissonance(by_voice={0: upper, 1: _lower_leaping()}, metre=(4, 4))
    assert faults == [], f"arpeggiated tritone (chord tone) must be accepted, got {faults}"


def check_leapt_around_seventh_still_flagged() -> None:
    # Identical shape, but Bb5 over C4 is a SEVENTH -- a harsh non-chord clash,
    # not a chord tone. The exemption is narrowed to the tritone, so a
    # leapt-around seventh (neither voice resolving) MUST stay flagged.
    upper = [
        _n(69, Fraction(0), _Q, 0), _n(72, _Q, _Q, 0),
        _n(82, Fraction(1, 2), _Q, 0), _n(72, Fraction(3, 4), _Q, 0),
    ]
    faults = _check_strong_beat_dissonance(by_voice={0: upper, 1: _lower_leaping()}, metre=(4, 4))
    assert len(faults) == 1, f"a leapt-around seventh must stay flagged, got {faults}"


def check_suspension_still_accepted() -> None:
    # Beat 3 (strong): upper D5 is SUSTAINED into the beat (attacked on beat 2)
    # and resolves down by step to C5 -- a suspension, still legal.
    upper = [
        _n(67, Fraction(0), _Q, 0), _n(74, _Q, Fraction(1, 2), 0),
        _n(72, Fraction(3, 4), _Q, 0),
    ]
    lower = [_n(64, k * _Q, _Q, 1) for k in range(4)]  # E4 re-struck each beat
    faults = _check_strong_beat_dissonance(by_voice={0: upper, 1: lower}, metre=(4, 4))
    assert faults == [], f"downward-step suspension must be accepted, got {faults}"


# --- retrieved-gesture interior exemption (finding 0314 / #0310) -----------


def check_retrieved_interior_dissonance_is_exempt() -> None:
    # The same unresolved leap-in/leap-out 7th as check_unresolved_leap_clash_still_flagged,
    # but BOTH members are attacked INSIDE a retrieved cadence span (onsets 0 and, being the
    # downbeat vertical, both in [0,1/2)). A retrieved final is verbatim Bach seated by ONE
    # rigid transpose, so its interior spacing is Bach's own (a running final's dominant root
    # over its seventh, BWV606), not a generator-chosen clash -- R015 is scoped out.
    upper = [_n(72, Fraction(0), _Q, 0), _n(79, _Q, _Q, 0)]   # C5 -> G5 (leap up)
    lower = [_n(62, Fraction(0), _Q, 1), _n(55, _Q, _Q, 1)]   # D4 -> G3 (leap down)
    faults = _check_strong_beat_dissonance(
        by_voice={0: upper, 1: lower}, metre=(4, 4),
        retrieved_spans=((Fraction(0), Fraction(1, 2)),))
    assert faults == [], f"a retrieved gesture's interior vertical must be exempt, got {faults}"


def check_retrieved_seam_dissonance_still_flagged() -> None:
    # A seam collision: a GENERATED upper C#5 attacked BEFORE the span (onset -1/4) and
    # sustained across the downbeat clashes a m2 with the transplant's C5 at onset 0. One
    # member's onset is out-of-span, so this is a bad SEATING at the join, not the
    # transplant's interior -- R015 MUST still fire (exactly the defect the guard keeps).
    upper = [_n(73, Fraction(-1, 4), Fraction(1, 2), 0)]        # C#5, generated, held across seam
    lower = [_n(72, Fraction(0), _Q, 1), _n(67, _Q, _Q, 1)]     # C5 (transplant) -> G4 (leap, no resolve)
    faults = _check_strong_beat_dissonance(
        by_voice={0: upper, 1: lower}, metre=(4, 4),
        retrieved_spans=((Fraction(0), Fraction(1, 2)),))
    assert len(faults) == 1, f"a seam clash (one note pre-span) must still fire, got {faults}"
    assert faults[0].kind == "unprepared_dissonance"


def check_body_dissonance_unaffected_by_retrieved_scope() -> None:
    # No retrieved span at all: the unresolved leap clash in generated body still fires,
    # exactly as before -- the scoping changes nothing off a retrieved span.
    upper = [_n(72, Fraction(0), _Q, 0), _n(79, _Q, _Q, 0)]
    lower = [_n(62, Fraction(0), _Q, 1), _n(55, _Q, _Q, 1)]
    faults = _check_strong_beat_dissonance(
        by_voice={0: upper, 1: lower}, metre=(4, 4), retrieved_spans=())
    assert len(faults) == 1, f"generated-body clash with no span must still fire, got {faults}"
