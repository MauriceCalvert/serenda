"""The warning price of one `beat_bass` note (G3d.2p, `surface.surface_beat_bass_price`; design_g3d2.md S4.3): the
arrivals of the checker's `beat_octaves` / `metric_parallels` inside the note's own span, each counted once, read
through the two-note state -- on hand-built 3/8 bass beats in C major under a hand-built lead."""
from __future__ import annotations

from fractions import Fraction

from gait.gait_bass import GaitBassBeat
from register.skeleton import key_pos_midi
from surface.surface_beat_bass_price import warning_units

_C = key_pos_midi(key="C")
_E: Fraction = Fraction(1, 8)
_S: Fraction = Fraction(1, 16)
_POS: dict[int, int] = {_C(p): p for p in range(7, 35)}       # MIDI -> its C-major position


def _beat(onset: Fraction, duration: Fraction, mel: int) -> GaitBassBeat:
    return GaitBassBeat(onset=onset, duration=duration, prev_mel_midi=None, mel_midi=mel, bass_base_pos=21,
                        target_midi=48, inst_low=36, inst_high=65, seam_mel_midi=None, pos_midi=_C,
                        require_root=False, prefer_motion=True, downbeat=onset == 0)


def _lead(*notes: tuple[Fraction, Fraction, int]) -> list[tuple[Fraction, Fraction, int, int]]:
    return [(o, d, m, 1) for o, d, m in notes]


def check_a_contrary_beat_octave_is_one_unit_of_the_note_that_arrives() -> None:
    """G5/G2 then E5/E3 on consecutive 8ths: the arrival at the second 8th is the second note's (1), never the first's
    (its own span holds no arrival); a sixth there costs 0."""
    beats = [_beat(Fraction(0), _E, 79), _beat(_E, _E, 76)]
    price = warning_units(lead=_lead((Fraction(0), _E, 79), (_E, _E, 76)), beats=beats, metre=(3, 8))
    assert price(0, (None, None), _POS[43]) == 0
    assert price(1, (None, _POS[43]), _POS[52]) == 1
    assert price(1, (None, _POS[43]), _POS[55]) == 0


def check_a_held_octave_costs_nothing() -> None:
    """Neither voice moves (C5/C3 re-struck under C5): no beat octave -- W4 needs motion."""
    beats = [_beat(Fraction(0), _E, 72), _beat(_E, _E, 72)]
    price = warning_units(lead=_lead((Fraction(0), 2 * _E, 72)), beats=beats, metre=(3, 8))
    assert price(1, (None, _POS[48]), _POS[48]) == 0


def check_the_arrival_a_beat_back_is_read_through_two_16ths() -> None:
    """Bass 16ths at 1/8 and 3/16, then an 8th at 1/4: the vertical one beat before 1/4 is the 16th TWO notes back, so
    an octave G5/G2 at 1/8 then E5/E3 at 1/4 is priced on the note at 1/4 -- and only when that two-back note is the
    octave (the one-note state could not see it)."""
    beats = [_beat(Fraction(0), _E, 72), _beat(_E, _S, 79), _beat(3 * _S, _S, 79), _beat(2 * _E, _E, 76)]
    lead = _lead((Fraction(0), _E, 72), (_E, _E, 79), (2 * _E, _E, 76))
    price = warning_units(lead=lead, beats=beats, metre=(3, 8))
    assert price(3, (_POS[43], _POS[47]), _POS[52]) == 1           # G2 at 1/8, B2 at 3/16, E3 at 1/4
    assert price(3, (_POS[47], _POS[47]), _POS[52]) == 0           # B2 at 1/8: no octave a beat back
