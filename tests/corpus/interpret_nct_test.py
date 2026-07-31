"""Falsifiable tests for NCT-role classification (Tier 2, T3 / SPEC section 3, E007). Each validator
ships a reject fixture: a stepwise passing tone must be ``passing`` not ``chord``; a
suspension must be prepared + strong + resolve down; a leapt dissonance is R015-flagged.
"""
from __future__ import annotations

from corpus.tools.canonical.interpret_nct import classify, r015_flagged

_W, _S = 0.5, 1.0       # weak / strong beat_strength


def _role(is_chord: bool, approach, departure, bs=_W, prev=True, nxt=True,
          pedal=False) -> str:
    return classify(is_chord, approach, departure, bs, prev, nxt, pedal).role


def check_chord_tone_labelled_chord() -> None:
    assert _role(True, 2, -2) == "chord"


def check_passing_tone_labelled_passing_not_chord() -> None:
    assert _role(False, -2, -2) == "passing"           # step down through
    assert _role(False, 1, 1) == "passing"             # step up through
    assert _role(True, -2, -2) == "chord"              # reject: chord tone stays chord


def check_neighbour_turns_back() -> None:
    assert _role(False, 1, -1) == "neighbour"          # upper neighbour, returns
    assert _role(False, -2, 2) == "neighbour"          # lower neighbour, returns


def check_suspension_prepared_strong_resolves_down() -> None:
    assert _role(False, 0, -1, bs=_S) == "suspension"
    assert _role(False, 0, -2, bs=_S) == "suspension"
    assert _role(False, -1, -1, bs=_S) != "suspension"          # reject: unprepared
    assert _role(False, 0, 1, bs=_S) != "suspension"            # reject: resolves up
    assert _role(False, 0, -1, bs=_S, prev=False) != "suspension"   # reject: no prep tone


def check_appoggiatura_leap_in_step_out() -> None:
    assert _role(False, -4, 1, bs=_S) == "appoggiatura"


def check_escape_step_in_leap_out() -> None:
    assert _role(False, 2, -4) == "escape"


def check_anticipation_departs_to_next_chord() -> None:
    assert _role(False, -2, 0, bs=_W) == "anticipation"
    assert _role(False, -2, 0, bs=_S) != "anticipation"        # strong-beat: not anticip.


def check_pedal_role_and_r015_exemption() -> None:
    assert _role(False, 5, -4, pedal=True) == "pedal"
    assert r015_flagged("pedal", 5, -4) is False               # R015 pedal exemption


def check_r015_flags_leapt_dissonance_but_not_stepwise() -> None:
    assert _role(False, 5, -4) != "chord"                      # leapt to AND from: NCT
    assert r015_flagged("appoggiatura", 5, -4) is True         # reject fixture (R015)
    assert r015_flagged("appoggiatura", -4, 1) is True         # leapt TO is enough
    assert r015_flagged("escape", 2, -4) is True               # leapt FROM is enough
    assert r015_flagged("passing", -2, -2) is False            # stepwise: not flagged
    assert r015_flagged("chord", 5, -4) is False               # consonant: not flagged
