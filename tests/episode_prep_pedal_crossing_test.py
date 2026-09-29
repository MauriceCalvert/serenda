# Degree convention: 1-based. Duration convention: whole-note units.
"""The dominant-prep pedal's no-cross decline (L004/#0318/#0015).

A prep rep pairs a SOLO-solved leader with a held dominant pedal; unlike the joint
solve it never co-solves the two lines, so nothing stops a leader whose tessitura
dips past the pedal from seating a crossing the emit gate then rejects. `_prep_pedal_win`
declines (returns None) so the caller falls through to the no-cross joint solve; the
decision is `line_clears_constant`, the pure predicate tested here in the crossing
check's sense (`piece_checker_crossing`: the UPPER voice of a same-body pair sounding
below the lower is the fault, `<` strict, so a unison clears). Which of the two is the
upper is the caller's (`leader_above`): the episode reads it off its formation
(`_EpisodeContext.is_above`, `Formation.partner_side`) since the parts core's K10.

Falsifiable fixtures it MUST reject (return False): an upper leader dipping below the
pedal (the seed-42 crash distilled), and its mirror when the pedal's part is the upper.
"""
from __future__ import annotations

from episode.voice_leading import line_clears_constant


def check_leader_dipping_below_a_lower_pedal_is_a_crossing() -> None:
    """Leader is the UPPER voice; its line dips to 48 while the pedal holds 55 -> the
    upper voice sounds below the lower -> crossing, so the pedal does NOT clear (the
    seed-42 prize_C_425_20 bar-42 case)."""
    assert not line_clears_constant(
        leader_midis=[60, 55, 57, 48], pedal_midi=55, leader_above=True,
    ), "an upper leader dipping below the pedal must be flagged as a crossing"


def check_leader_above_the_pedal_clears() -> None:
    """The same orientation, but the leader never falls below the pedal (a unison touch
    at 55 is allowed -- `>=` is inclusive, a unison is not a crossing)."""
    assert line_clears_constant(
        leader_midis=[60, 55, 57, 62], pedal_midi=55, leader_above=True,
    ), "a leader that stays at or above the pedal must clear"


def check_pedal_as_the_upper_voice_flags_a_leader_rising_above_it() -> None:
    """Mirror orientation: the pedal's part is the upper, so the leader must stay at or
    BELOW it; a leader rising to 60 over a pedal at 55 crosses."""
    assert not line_clears_constant(
        leader_midis=[50, 55, 60], pedal_midi=55, leader_above=False,
    ), "a lower leader rising above the upper pedal must be flagged"


def check_pedal_as_the_upper_voice_clears_a_leader_below_it() -> None:
    """The converse: the lower leader stays at or below the upper pedal."""
    assert line_clears_constant(
        leader_midis=[50, 52, 55], pedal_midi=55, leader_above=False,
    ), "a lower leader that stays at or below the pedal must clear"
