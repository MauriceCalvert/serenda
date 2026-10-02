"""weave.weave_veto: the woven path's fusion and collision veto (stage M4; nvoice_parts.md S5.3's woven row).

MUST REJECT: a vetoed pair that collides admitted; a vetoed pair that fuses for bars admitted; the veto biting a pair it
was not given; a selector that vetoes a pair on a shipped formation (none has a home group, so the woven notes stay
byte-identical until T1d widens the selector).
"""
from fractions import Fraction

from common.domain import Note
from common.formation_load import load_formation
from common.pair_relations_load import load_pair_relations
from common.testing.dto_builders import a_instrument, a_scoring
from tests.formed_scoring import formed
from weave.weave_veto import WeaveVeto, accent_octaves, octave_shadows, strong_strikes, veto_faults, weave_veto

_Q = Fraction(1, 4)
_VETO = WeaveVeto(pairs=((0, 1),), fusion_max_bars=1, collision_max_beats=1, relations=load_pair_relations())


def _line(voice: int, pitches: list[int], offset: Fraction = Fraction(0)) -> list[Note]:
    return [Note(pitch=p, onset=offset + _Q * i, duration=_Q, voice=voice, degree=1) for i, p in enumerate(pitches)]


def check_a_vetoed_pair_that_collides_is_refused() -> None:
    notes = _line(0, [67] * 4) + _line(1, [67] * 4) + _line(2, [48] * 4)
    assert veto_faults(notes=notes, metre=(4, 4), veto=_VETO)
    assert not veto_faults(notes=notes, metre=(4, 4), veto=WeaveVeto(pairs=((1, 2),), fusion_max_bars=1,
                                                                     collision_max_beats=1, relations=_VETO.relations)), "only its own pairs"


def check_a_vetoed_pair_that_fuses_for_bars_is_refused() -> None:
    upper = [72, 74, 76, 77, 79, 77, 76, 74, 72, 74, 76, 77]
    notes = _line(0, upper) + _line(1, [p - 3 for p in upper])
    assert veto_faults(notes=notes, metre=(4, 4), veto=_VETO)


def check_apart_lines_and_no_veto_admit_the_surface() -> None:
    notes = _line(0, [72, 76, 74, 79]) + _line(1, [48, 50, 47, 45], offset=_Q / 2)
    assert not veto_faults(notes=notes, metre=(4, 4), veto=_VETO)
    assert not veto_faults(notes=_line(0, [67] * 4) + _line(1, [67] * 4), metre=(4, 4), veto=None)


def check_no_shipped_formation_vetoes_a_woven_pair() -> None:
    for name in ("trio_3", "obbligato_1", "duo_2", "keyboard_2"):
        assert load_formation(name).shared_home_pairs() == (), name
    scoring = formed(a_scoring(assignments={i: a_instrument(name=f"p{i}", body=f"player_{i + 1}") for i in range(3)}),
                     formation="trio_3")
    veto = weave_veto(scoring)
    assert veto is not None and veto.pairs == ()

def check_a_strong_beat_strike_onto_the_held_pitch_is_refused() -> None:
    """T1d.2b, Bob's trio fault: part 0 holds E5 across the half bar; part 1 strikes E5 ON the half bar -- REJECT.
    The same strike off the strong beats (beat 2) and a strike of a different pitch both pass."""
    held = [Note(pitch=76, onset=Fraction(1, 4), duration=Fraction(1, 2), voice=0, degree=1)]
    on_half = [Note(pitch=76, onset=Fraction(1, 2), duration=_Q, voice=1, degree=1)]
    assert strong_strikes(notes=held + on_half, metre=(4, 4), pairs=[(0, 1)]) == ((Fraction(1, 2), 1, 0, 76),)
    off_beat = [Note(pitch=76, onset=Fraction(5, 8), duration=Fraction(1, 8), voice=1, degree=1)]
    assert not strong_strikes(notes=held + off_beat, metre=(4, 4), pairs=[(0, 1)])
    other_pitch = [Note(pitch=74, onset=Fraction(1, 2), duration=_Q, voice=1, degree=1)]
    assert not strong_strikes(notes=held + other_pitch, metre=(4, 4), pairs=[(0, 1)])
    assert veto_faults(notes=held + on_half + _line(2, [48]), metre=(4, 4), veto=_VETO)


def check_an_odd_metre_has_one_strong_beat() -> None:
    """In 3/4 only the bar is strong: a strike at 3/8 (the second beat's half) is not vetoed, one on the bar is."""
    held = [Note(pitch=76, onset=Fraction(0), duration=Fraction(3, 4), voice=0, degree=1)]
    assert not strong_strikes(notes=held + [Note(pitch=76, onset=Fraction(3, 8), duration=_Q, voice=1, degree=1)],
                              metre=(3, 4), pairs=[(0, 1)])
    assert strong_strikes(notes=held + [Note(pitch=76, onset=Fraction(0), duration=_Q, voice=1, degree=1)],
                          metre=(3, 4), pairs=[(0, 1)])


def check_an_octave_shadow_on_any_pair_is_refused() -> None:
    """T1d.2c: a treble doubling the bass two octaves up through three beats while moving (seed 5 bars 19-20) --
    REJECT on a pair the veto was never given; two beats of moving octaves (one W4 link, Bach's maximum) pass."""
    bass = [58, 60, 57, 58]
    shadow = _line(1, [p + 24 for p in bass]) + _line(2, bass)
    assert octave_shadows(notes=shadow, metre=(4, 4))
    assert veto_faults(notes=shadow + _line(0, [79, 81, 77, 76]), metre=(4, 4), veto=_VETO)
    assert not octave_shadows(notes=_line(1, [82, 84, 79, 77]) + _line(2, bass), metre=(4, 4))


def check_a_fusion_on_a_pair_the_veto_was_never_given_is_refused() -> None:
    """T1d.2h: a shared-home part fused with the foundation for bars (organ seed 3's manual II and pedal) -- REJECT,
    though the veto's own pair is (0, 1) and part 0 is silent in the window; apart lines pass."""
    upper = [72, 74, 76, 77, 79, 77, 76, 74, 72, 74, 76, 77]
    fused = _line(1, upper) + _line(2, [p - 3 for p in upper])
    assert veto_faults(notes=fused, metre=(4, 4), veto=_VETO)
    apart = _line(1, upper) + _line(2, [48, 52, 50, 47, 45, 48, 52, 50, 47, 45, 48, 52], offset=_Q / 2)
    assert not veto_faults(notes=apart, metre=(4, 4), veto=_VETO)


def check_accented_octaves_on_three_half_bar_accents_are_refused() -> None:
    """T1d.2j: two parts an octave apart at three successive points a half bar apart, moving, on the accents or on
    beats 2 and 4 -- REJECT on any pair; two points, or a held octave, pass."""
    half = Fraction(1, 2)

    def line(voice: int, pitches: list[int], start: Fraction = Fraction(0)) -> list[Note]:
        return [Note(pitch=p, onset=start + half * i, duration=half, voice=voice, degree=1)
                for i, p in enumerate(pitches)]
    assert accent_octaves(notes=line(1, [72, 74, 76]) + line(2, [60, 62, 64]), metre=(4, 4))
    # Octaves at beats 2 and 4 only (72/48, 70/46, 69/45); the accents between them (74/48, 71/46) are not.
    upper = [Note(pitch=q, onset=_Q * (i + 1), duration=_Q, voice=1, degree=1)
             for i, q in enumerate([72, 74, 70, 71, 69])]
    off = upper + line(2, [48, 46, 45], start=_Q)
    assert accent_octaves(notes=off, metre=(4, 4)), "on beats 2 and 4 (revision b: organ seed 5, bars 31-34)"
    assert not accent_octaves(notes=line(1, [72, 74, 79]) + line(2, [60, 62, 64]), metre=(4, 4)), "two accents"
    assert not accent_octaves(notes=line(1, [72, 72, 72]) + line(2, [60, 60, 60]), metre=(4, 4)), "a held octave"
