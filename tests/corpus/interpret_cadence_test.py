"""Falsifiable tests for cadence classification (Tier 2, T4 / SPEC section 3, E007). Each type ships a
reject fixture that removes one requirement and asserts the label changes."""
from __future__ import annotations

from corpus.tools.canonical.interpret_cadence import UNKNOWN, classify, make


def check_pac_requires_v_i_and_soprano_one() -> None:
    assert classify(5, 1, 1, "major") == "PAC"
    assert classify(5, 1, 3, "major") == "IAC"      # reject: soprano not on 1 -> IAC
    assert classify(7, 1, 1, "major") == "IAC"      # reject: V6 bass (deg7) -> IAC


def check_plagal_and_iac() -> None:
    assert classify(4, 1, 1, "major") == "plagal"   # IV->I
    assert classify(2, 1, 5, "major") == "IAC"      # ii->I, soprano on 5


def check_half_and_phrygian() -> None:
    assert classify(1, 5, 2, "major") == "HC"       # arrives and rests on V
    assert classify(6, 5, 2, "minor") == "Phrygian"  # b6->5 bass in minor
    assert classify(6, 5, 2, "major") == "HC"       # reject: major key -> not Phrygian


def check_deceptive_and_unknown() -> None:
    assert classify(5, 6, 1, "major") == "deceptive"   # V->vi
    assert classify(2, 3, 1, "major") == UNKNOWN       # reject: deg3 arrival not cadential
    assert classify(5, None, None, "major") == UNKNOWN  # no arrival degree


def check_strength_scale_matches_d017() -> None:
    assert make(10, 0.0, "PAC", True).strength == 5    # final PAC closes hardest
    assert make(10, 0.0, "HC", False).strength == 2
    assert make(10, 0.0, UNKNOWN, True).confidence == 0.0   # flaggable: no confidence
