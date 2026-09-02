"""Stage C: the realiser and the pair-gate/certifier judge the solver's chromatic alterations
(the raised leading tone), not the natural minor the scale spells.

The realiser adds a per-note alteration to the diatonic MIDI; the statement gate then catches a
strong-beat dissonance the raised leading tone creates that the natural spelling hid; and the
derivative certifier keeps the shifted CS's alteration at the OCTAVE inversion (degrees
unchanged) but drops it at the tenth/twelfth (a raised leading tone moved to another degree is
no longer a leading tone). A pair with no alteration (majors, the 1-bar frames) is
byte-identical throughout.
"""
import dataclasses
from fractions import Fraction

from common.testing.dto_builders import a_brief, a_pair
from counterpoint.certify import _derived_faults, exchange_shift
from subject_generator.subject_dcp_statement_gate import statement_pair_faults
from theory.harmony_realise import realise_statement_voices

_Q = [Fraction(1, 4)] * 3


# --- step 1: the realiser applies the alteration --------------------------------------

def check_realiser_raises_the_altered_note_only() -> None:
    """A +1 alteration on a note lifts its realised MIDI by a semitone (the raised leading
    tone); the other notes are unchanged, and a None / four-tuple voice is byte-identical."""
    voice = ([1, 7, 1], _Q, [0, -1, 0], 5)
    natural = [n.pitch for n in sorted(
        realise_statement_voices(voices=[voice], key="Am"), key=lambda n: n.onset)]
    raised = [n.pitch for n in sorted(
        realise_statement_voices(voices=[(*voice, [0, 1, 0])], key="Am"), key=lambda n: n.onset)]
    assert raised[1] == natural[1] + 1, (natural, raised)   # the degree-7 note raised
    assert raised[0] == natural[0] and raised[2] == natural[2], (natural, raised)
    none_alt = [n.pitch for n in sorted(
        realise_statement_voices(voices=[(*voice, None)], key="Am"), key=lambda n: n.onset)]
    assert none_alt == natural, "a None fifth element is byte-identical to a four-tuple"


# --- step 5: the statement gate catches the raised-leading-tone dissonance -------------

def check_statement_gate_catches_a_struck_raised_leading_tone() -> None:
    """An A-minor pair whose raised degree 7 sounds a struck dissonance on a strong beat is now
    caught by the statement gate; the SAME pair spelled natural (no alteration) passes as
    before -- the falsifier for the gate judging natural minor while the solver wrote the raise."""
    q4 = [Fraction(1, 4)] * 4
    brief = a_brief(mode="minor", home_key="Am")
    common = dict(
        subject_degrees=[1, 1, 7, 1], subject_durations=q4, subject_pitch_levels=[0, 0, 6, 0],
        cs_degrees=[1, 1, 2, 2], cs_durations=q4, cs_pitch_levels=[0, 0, 1, 1],
        brief=brief, metre=(4, 4))
    assert not statement_pair_faults(**common), "the natural spelling is clean"
    raised = statement_pair_faults(
        **common, subject_alteration=[0, 0, 1, 0], cs_alteration=[0, 0, 0, 0])
    assert any(f.kind == "unprepared_dissonance" for f in raised), (
        f"the raised G# must strike a dissonance the gate catches; got {[f.kind for f in raised]}")


# --- step 3: the octave keeps the shifted CS's alteration, the tenth drops it ----------

def _minor_pair_with_cs_raise():
    """An A-minor pair whose CS carries a raised degree 7; its octave exchange keeps degrees,
    its tenth exchange moves them."""
    q4 = [Fraction(1, 4)] * 4
    pair = a_pair(
        subject_degrees=[1, 1, 1, 2], subject_durations=q4, subject_pitch_levels=[0, 0, 0, 1],
        cs1_degrees=[5, 5, 7, 6], cs1_durations=q4, cs1_pitch_levels=[0, 0, 2, 1],
        home_key="Am", metre=(4, 4))
    return pair


def check_derived_faults_keeps_cs_alteration_at_the_octave() -> None:
    """At the OCTAVE inversion (shift a whole octave, degrees unchanged) the shifted CS keeps
    its raised leading tone, so the derivative certification differs from the natural spelling."""
    pair = _minor_pair_with_cs_raise()
    with_alt = dataclasses.replace(pair, cs1_alteration=[0, 0, 1, 0])
    natural = dataclasses.replace(pair, cs1_alteration=None)
    shift = exchange_shift(
        subject_degrees=list(pair.subject_degrees), subject_pitch_levels=list(pair.subject_pitch_levels),
        cs_degrees=list(pair.cs1_degrees), cs_pitch_levels=list(pair.cs1_pitch_levels), distance=7)
    assert shift % 7 == 0, "the octave exchange is a whole-octave shift"
    assert bool(_derived_faults(pair=with_alt, distance=7, shift=shift)) != bool(
        _derived_faults(pair=natural, distance=7, shift=shift)), "the octave keeps the CS alteration"


def check_derived_faults_drops_cs_alteration_at_the_tenth() -> None:
    """At the TENTH (a non-octave shift that moves every CS degree) the shifted CS's alteration
    is dropped -- a raised leading tone on a moved degree is no longer a leading tone -- so the
    derivative certification is identical to the natural spelling."""
    pair = _minor_pair_with_cs_raise()
    with_alt = dataclasses.replace(pair, cs1_alteration=[0, 0, 1, 0])
    natural = dataclasses.replace(pair, cs1_alteration=None)
    shift = exchange_shift(
        subject_degrees=list(pair.subject_degrees), subject_pitch_levels=list(pair.subject_pitch_levels),
        cs_degrees=list(pair.cs1_degrees), cs_pitch_levels=list(pair.cs1_pitch_levels), distance=9)
    assert shift % 7 != 0, "the tenth exchange moves the CS degrees"
    assert bool(_derived_faults(pair=with_alt, distance=9, shift=shift)) == bool(
        _derived_faults(pair=natural, distance=9, shift=shift)), "the tenth drops the CS alteration"
