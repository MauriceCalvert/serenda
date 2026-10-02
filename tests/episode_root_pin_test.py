# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.
"""The episode bass's HOME-CHORD root (operator ruling 2026-09-28): the formation's foundation stands on the
root of every chord that is its local key's tonic and starts on a strong beat.

Four layers, each with the fixture it must reject (CLAUDE.md Testing):
  * the plan -- `stamp_episode_root_pins` puts the `tonic` rule on the formation's FOUNDATION (nvoice_parts.md
    S9.1 S38, the parts core's K6), never the register bass, and refuses a scoring with no formation;
  * the one executor resolve -- `window_root_pin` pins a strong-beat home chord and NOTHING else (not
    a weak beat, not III, not an applied V/iv standing on the tonic root, not the other voice, not a
    3/4 bar's midpoint);
  * the rotation -- `slot_shift` turns a figure opening on its 3rd or 5th onto its root, and leaves
    the figure alone where no root is owed;
  * the carrier -- a compound figure that opens a home chord on its 3rd opens it on its ROOT once
    the slot is pinned;
  * the scope (operator ruling 2026-10-02) -- the pin binds only the slot's OPENING: a carrier line
    that meets a pinned slot after its start (a one-beat rep entering on beat 2) owes nothing there.
"""
from dataclasses import replace
from fractions import Fraction

import pytest

from common.constants import ROOT_PIN_WINDOW_TONIC
from common.domain import RootPinRule
from common.formation_load import load_formation
from common.testing.dto_builders import a_episode_spec, a_grid, a_scoring, a_slot
from counterpoint.arpeggiate import _arpeggio_line
from counterpoint.arpeggio_anchor import rotated, slot_shift
from counterpoint.duration_window import CORPUS_NOTE_VALUE_SHARE, default_window
from episode.render_root_pin import carrier_root_owed
from planner.root_pin import stamp_episode_root_pins
from realizer.spun_request import window_root_pin
from tests.formed_scoring import formed, with_foundation

_BASS: int = 1                                    # a_scoring's foundation on keyboard_2 (the LH)
_RULE: RootPinRule = RootPinRule(voice=_BASS, windows=ROOT_PIN_WINDOW_TONIC)
_E_MINOR_TONIC = a_slot(local_key="Em", function="T", numeral="i", root_pc=4,
                        chord_pcs=frozenset({4, 7, 11}))
_E_MINOR_MEDIANT = a_slot(local_key="Em", function="T", numeral="III", root_pc=7,
                          chord_pcs=frozenset({7, 11, 2}))
_E_MINOR_V_OF_IV = a_slot(local_key="Em", function="D", numeral="V/iv", root_pc=4,
                          chord_pcs=frozenset({4, 8, 11}))


def _pin(slot, *, win_start: Fraction, voice: int = _BASS, metre: tuple[int, int] = (4, 4)):
    return window_root_pin(rule=_RULE, slot=slot, second_voice=voice, win_start=win_start,
                           bar_start=Fraction(0), metre=metre)


def check_the_plan_stamps_the_tonic_rule_on_the_bass() -> None:
    """Every episode carries the home-chord rule, on the formation's foundation (the LH of the keyboard)."""
    stamped = stamp_episode_root_pins(episodes=[a_episode_spec(), a_episode_spec(start_bar=5)],
                                      scoring=formed(a_scoring(), formation="keyboard_2"))
    assert [ep.root_pin for ep in stamped] == [_RULE, _RULE], stamped


def check_the_plan_pins_the_foundation_not_the_register_bass() -> None:
    """S38 (K6): the pinned part is READ off the formation. The fixture moves the foundation onto part 0 (a unit
    fixture the loader refuses: its foundation is not the last part), where the register bass, the last part and a
    fixed index all give 1 -- the rule names part 0."""
    scoring = replace(formed(a_scoring(), formation="keyboard_2"),
                      formation=with_foundation(load_formation("keyboard_2"), part=0))
    (stamped,) = stamp_episode_root_pins(episodes=[a_episode_spec()], scoring=scoring)
    assert stamped.root_pin == RootPinRule(voice=0, windows=ROOT_PIN_WINDOW_TONIC), stamped.root_pin


def check_the_plan_refuses_a_scoring_with_no_formation() -> None:
    """REJECT: the rule names the formation's foundation, so a formation-less scoring is refused by name."""
    with pytest.raises(AssertionError, match="the root pin names the formation's foundation"):
        stamp_episode_root_pins(episodes=[a_episode_spec()], scoring=a_scoring())


def check_a_strong_beat_home_chord_is_pinned() -> None:
    """The bar's downbeat and its half-bar (4/4 beats 1 and 3) both pin the tonic's root."""
    for onset in (Fraction(0), Fraction(1, 2)):
        pin = _pin(_E_MINOR_TONIC, win_start=onset)
        assert pin is not None and pin.root_pc == 4 and pin.voice == _BASS, (onset, pin)


def check_only_the_home_chord_on_a_strong_beat_is_pinned() -> None:
    """REJECT each thing the rule must not bind: a weak beat, the relative major III (function T,
    another root), an applied V/iv standing on the tonic root, the upper voice, and a 3/4 bar's
    midpoint (not a beat)."""
    assert _pin(_E_MINOR_TONIC, win_start=Fraction(1, 4)) is None, "beat 2 is weak"
    assert _pin(_E_MINOR_MEDIANT, win_start=Fraction(0)) is None, "III is not the home chord"
    assert _pin(_E_MINOR_V_OF_IV, win_start=Fraction(0)) is None, "V/iv is not the home chord"
    assert _pin(_E_MINOR_TONIC, win_start=Fraction(0), voice=0) is None, "the upper voice owes none"
    assert _pin(_E_MINOR_TONIC, win_start=Fraction(3, 8), metre=(3, 4)) is None, (
        "a 3/4 bar has no half-bar beat")


def check_a_pinned_slot_rotates_onto_its_root() -> None:
    """A figure opening on the 3rd or the 5th is turned onto the root; one opening on the root is
    left as drawn."""
    for first in (0, 2, 4):
        shift = slot_shift(first_offset=first, root_deg=1, near=None,
                           reachable_pls=lambda deg: [deg], root_owed=True)
        assert rotated(first, shift) == 0, (first, shift)


def check_an_unpinned_slot_keeps_its_figure() -> None:
    """HOLD: no root owed and no rep joint -- the figure opens where it was drawn."""
    assert slot_shift(first_offset=2, root_deg=1, near=None, reachable_pls=lambda deg: [deg],
                      root_owed=False) == 0


def _tonic_chord_at(onset: Fraction) -> tuple[int, Fraction]:
    """One home-chord slot over the whole span."""
    return 1, Fraction(0)


def _first_degree(root_owed) -> int:
    degs, _durs, _pls, _anchor = _arpeggio_line(
        frame=(3, 1), span=Fraction(1, 2), window=default_window(), mix=CORPUS_NOTE_VALUE_SHARE,
        token="t", chord_at=_tonic_chord_at, start_onset=Fraction(0), pattern=(2, 4, 0, 4),
        root_owed=root_owed)
    return degs[0]


def check_the_carrier_opens_a_pinned_home_chord_on_its_root() -> None:
    """The compound shape 3rd-5th-root-5th opens the home chord on its 3rd (REJECT: that is the
    duetto's bar-11 bass) and, once the plan pins the slot, on its ROOT."""
    assert _first_degree(None) == 3, "unpinned, the shape opens on the chord's 3rd"
    assert _first_degree(lambda start: True) == 1, "pinned, the home chord opens on its root"


def _pinned_bar_owed():
    """The carrier's owed-test over one E-minor tonic slot filling a 4/4 bar (pinned on its downbeat)."""
    grid = a_grid(slots=(replace(_E_MINOR_TONIC, start=Fraction(0), end=Fraction(1)),))
    owed = carrier_root_owed(rule=_RULE, grid=grid, voice=_BASS, metre=(4, 4))
    assert owed is not None
    return owed


def check_the_pin_binds_the_slot_opening() -> None:
    """HOLD: a line that opens the pinned slot owes its root."""
    assert _pinned_bar_owed()(Fraction(0)), "the slot's opening owes its root"


def check_a_rep_entering_a_pinned_slot_mid_slot_is_free() -> None:
    """REJECT the pre-ruling reading: a rep that enters the pinned slot on beat 2 (C/1000 bar 20) or on
    the strong beat 3 does not open the slot, so it owes nothing -- the slot's root was owed at its start."""
    owed = _pinned_bar_owed()
    assert not owed(Fraction(1, 4)), "a beat-2 entry into a pinned slot is free"
    assert not owed(Fraction(1, 2)), "a mid-slot entry is free even on a strong beat"


def _first_degree_from(start: Fraction, root_owed) -> int:
    def chord_at(onset: Fraction) -> tuple[int, Fraction]:
        return 1, Fraction(0)
    degs, _durs, _pls, _anchor = _arpeggio_line(
        frame=(3, 1), span=Fraction(1, 4), window=default_window(), mix=CORPUS_NOTE_VALUE_SHARE,
        token="t", chord_at=chord_at, start_onset=start, pattern=(2, 4, 0, 4), root_owed=root_owed)
    return degs[0]


def check_the_carrier_asks_with_its_entry_onset() -> None:
    """The carrier line asks the owed-test with the onset where it MEETS the slot, not the slot's start:
    entering the bar's slot on beat 2 it keeps the figure's 3rd (REJECT: re-rooted), opening it, the root."""
    assert _first_degree_from(Fraction(1, 4), _pinned_bar_owed()) == 3, "a beat-2 entry is not re-rooted"
    assert _first_degree_from(Fraction(0), _pinned_bar_owed()) == 1, "the slot's opening is re-rooted"
