"""One player's hands (`playability.playability_hand_reach`, `checker.piece_checker_hand_reach`, the woven veto's reach
hit; lane C 2026-10-03, the one-harpsichord fugue4).

Must-pass: on `harpsichord4_hands` the keyboard body states span 12 and its four parts ride one harpsichord; J. S.
Bach's 2+2 and 3+1 hand splits hold; a hand reaches any key of the instrument (a hand's declared range is a planning
split on one player's body). Must-reject (E007): a hand stretched past the octave; four notes that need three hands;
the checker files each as a `hand_reach` WARNING; the woven veto refuses it even where the formation vetoes no pair.
A formation stating no hand_span (separate players, `harpsichord4_woven`) reads nothing.
"""
from fractions import Fraction

from common.domain import Note
from driver_scoring import scoring_from_formation
from mix.consort import load_consort_binding
from playability.playability_hand_reach import reach_bodies, reach_faults

from checker.piece_checker_hand_reach import hand_reach_faults
from weave.weave_veto import veto_faults, weave_veto

_Q: Fraction = Fraction(1, 4)


def _scoring(consort: str):
    return scoring_from_formation(load_consort_binding(consort, voice_count=4))


def _chord(pitches: list[int], at: Fraction = Fraction(0)) -> list[Note]:
    """One note per part (soprano first), struck together."""
    return [Note(pitch=p, onset=at, duration=_Q, voice=v, degree=1) for v, p in enumerate(pitches)]


def check_the_one_harpsichord_body_states_its_span() -> None:
    bodies = reach_bodies(_scoring("harpsichord4_hands"))
    assert [(b.name, b.voices) for b in bodies] == [("keyboard", (0, 1, 2, 3))]
    assert {a.span for a in bodies[0].reach.actuators} == {12}


def check_separate_players_read_nothing() -> None:
    assert reach_bodies(_scoring("harpsichord4_woven")) == ()


def check_bach_splits_hold() -> None:
    bodies = reach_bodies(_scoring("harpsichord4_hands"))
    assert reach_faults(notes=_chord([76, 67, 55, 48]), bodies=bodies) == ()    # 2+2
    assert reach_faults(notes=_chord([72, 67, 64, 48]), bodies=bodies) == ()    # 3+1: the alto in the right hand
    assert reach_faults(notes=_chord([79, 60, 55, 50]), bodies=bodies) == ()    # 1+3: the alto in the left hand


def check_a_hand_reaches_any_key() -> None:
    """Two low notes the declared right hand ([53, 89]) cannot reach, beside two the left holds: on one body, fine."""
    bodies = reach_bodies(_scoring("harpsichord4_hands"))
    assert reach_faults(notes=_chord([50, 45, 41, 36]), bodies=bodies) == ()


def check_refuses_a_stretch_past_the_octave() -> None:
    bodies = reach_bodies(_scoring("harpsichord4_hands"))
    assert reach_faults(notes=_chord([85, 72, 50, 40]), bodies=bodies), "13 semitones in the right hand"


def check_refuses_four_notes_needing_three_hands() -> None:
    bodies = reach_bodies(_scoring("harpsichord4_hands"))
    hits = reach_faults(notes=_chord([84, 70, 56, 40]), bodies=bodies)
    assert [(h[0], h[1]) for h in hits] == [(Fraction(0), "keyboard")]


def check_the_checker_files_a_warning() -> None:
    bodies = reach_bodies(_scoring("harpsichord4_hands"))
    faults = hand_reach_faults(notes=_chord([84, 70, 56, 40]), metre=(4, 4), bodies=bodies)
    assert [(f.kind, f.severity, f.voices) for f in faults] == [("hand_reach", "warning", (0, 1, 2, 3))]
    assert hand_reach_faults(notes=_chord([76, 67, 55, 48]), metre=(4, 4), bodies=bodies) == []


def check_the_woven_veto_refuses_it() -> None:
    veto = weave_veto(_scoring("harpsichord4_hands"))
    assert veto is not None and veto.reach
    assert veto_faults(notes=_chord([84, 70, 56, 40]), metre=(4, 4), veto=veto)
    assert not any(isinstance(h, tuple) and len(h) == 3 and h[1] == "keyboard"
                   for h in veto_faults(notes=_chord([76, 67, 55, 48]), metre=(4, 4), veto=veto))


def check_refuses_one_key_struck_for_two_parts() -> None:
    """Two parts striking one key together, and a part striking a key another part holds: one keyboard, one key."""
    bodies = reach_bodies(_scoring("harpsichord4_hands"))
    assert reach_faults(notes=_chord([72, 67, 67, 48]), bodies=bodies, one_key=True), "alto and tenor strike G4"
    assert reach_faults(notes=_chord([72, 67, 67, 48]), bodies=bodies) == (), "the hands alone hold it (the veto)"
    held = [Note(pitch=67, onset=Fraction(0), duration=2 * _Q, voice=1, degree=1),
            Note(pitch=67, onset=_Q, duration=_Q, voice=2, degree=1)]
    assert [h[0] for h in reach_faults(notes=held, bodies=bodies, one_key=True)] == [_Q], "the tenor strikes the held G4"
    apart = [Note(pitch=67, onset=Fraction(0), duration=_Q, voice=1, degree=1),
             Note(pitch=67, onset=_Q, duration=_Q, voice=2, degree=1)]
    assert reach_faults(notes=apart, bodies=bodies, one_key=True) == (), "the alto released G4 before the tenor strikes it"
