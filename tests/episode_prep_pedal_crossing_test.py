# Degree convention: 1-based. Duration convention: whole-note units.
"""The dominant-prep pedal's no-cross decline (L004/#0318/#0015).

A prep rep pairs a SOLO-solved leader with a held dominant pedal; unlike the joint
solve it never co-solves the two lines, so nothing stops a leader whose tessitura
dips past the pedal from seating a crossing the emit gate then rejects. `_prep_pedal_win`
declines (returns None) so the caller falls through to the no-cross joint solve; the
decision is `_no_crossing`, the pure predicate tested here against the exact index sense
the piece checker enforces (piece_checker_crossing: the LOWER-index voice sounding below
the higher-index voice is the fault, `<` strict, so a unison clears).

Falsifiable fixtures it MUST reject (return False): a soprano-index leader dipping below
a bass-index pedal (the seed-42 crash distilled), and its mirror when the pedal is the
lower index.
"""
from __future__ import annotations

from episode.voice_leading import line_clears_constant


def check_leader_dipping_below_a_lower_pedal_is_a_crossing() -> None:
    """Leader is the lower-index (soprano) voice; its line dips to 48 while the pedal
    holds 55 -> the lower-index voice sounds below the higher-index voice -> crossing,
    so the pedal does NOT clear (the seed-42 prize_C_425_20 bar-42 case)."""
    assert not line_clears_constant(
        leader_midis=[60, 55, 57, 48], pedal_midi=55,
        leader_voice=0, follower_voice=1,
    ), "a soprano-index leader dipping below the bass pedal must be flagged as a crossing"


def check_leader_above_the_pedal_clears() -> None:
    """The same orientation, but the leader never falls below the pedal (a unison touch
    at 55 is allowed -- `>=` is inclusive, a unison is not a crossing)."""
    assert line_clears_constant(
        leader_midis=[60, 55, 57, 62], pedal_midi=55,
        leader_voice=0, follower_voice=1,
    ), "a leader that stays at or above the pedal must clear"


def check_pedal_as_lower_index_flags_a_leader_rising_above_it() -> None:
    """Mirror orientation: the pedal is the lower-index voice, so the leader (higher
    index) must stay at or BELOW it; a leader rising to 60 over a pedal at 55 crosses."""
    assert not line_clears_constant(
        leader_midis=[50, 55, 60], pedal_midi=55,
        leader_voice=1, follower_voice=0,
    ), "a higher-index leader rising above the lower-index pedal must be flagged"


def check_pedal_as_lower_index_clears_a_leader_below_it() -> None:
    """The converse: the higher-index leader stays at or below the lower-index pedal."""
    assert line_clears_constant(
        leader_midis=[50, 52, 55], pedal_midi=55,
        leader_voice=1, follower_voice=0,
    ), "a higher-index leader that stays at or below the pedal must clear"
