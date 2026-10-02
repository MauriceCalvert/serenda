"""The episode register bands (`episode.episode_planner_register`): finding 0169 and stage M4.

Finding 0169: a two-hand keyboard's hands sit cleanly stacked -- no centre pull drags them into their overlap octave.
Stage M4 (nvoice_parts.md S10.6 item 121, literally): the coupling and the non-overlap floor walk consecutive parts
WITHIN one body only, and the consort centre pull, which ran only across bodies, is gone -- two players keep their own
instruments' registers until T1 plans their homes. Each scoring carries a formation whose bodies partition the parts as
its instruments do (the consort: `duo_2`); the falsifier uses a hand-built formation whose body order is reversed.
"""
from __future__ import annotations

import pytest

from common.domain import Instrument, Scoring
from common.formation_load import load_formation
from common.testing.dto_builders import a_scoring
from common.testing.scoring_builders import a_keyboard_scoring
from episode.episode_planner_register import _compute_register, _neighbours, _voice_register
from planner.arc_planner import plan_arc
from tests.formed_scoring import formed, with_bodies_reversed


def _consort_scoring() -> Scoring:
    """A DISTINCT-body consort: flute (top) + cello (bottom), each its own physical body, on `duo_2`."""
    flute = Instrument(
        name="flute", sounding_low=60, sounding_high=96,
        written_low=60, written_high=96, transposition=0, monophonic=True,
        body="flute", stem="flute_concert", gm_program=6,
    )
    cello = Instrument(
        name="cello", sounding_low=36, sounding_high=72,
        written_low=36, written_high=72, transposition=0, monophonic=True,
        body="cello", stem="cello", gm_program=6,
    )
    return formed(Scoring(assignments={0: flute, 1: cello}), formation="duo_2")


class CheckVoiceRegister:
    def check_keyboard_hands_do_not_overlap(self) -> None:
        """The harpsichord hands (RH plan 53-84, LH plan 41-65) sit cleanly stacked: the RH floor is at or above the
        LH ceiling (finding 0169)."""
        ks: Scoring = a_keyboard_scoring(voice_count=2)
        rh_band = _voice_register(inst=ks.assignments[0], tension=0.3)
        lh_band = _voice_register(inst=ks.assignments[1], tension=0.3)
        assert rh_band[0] >= lh_band[1], f"keyboard hands overlap: RH {rh_band} LH {lh_band}"


class CheckComputeRegisterBodyAware:
    def check_keyboard_hands_are_stacked(self) -> None:
        """A shared-body keyboard scoring seats its hands with no overlap at a low-tension bar."""
        ks: Scoring = a_keyboard_scoring(voice_count=2)
        arc = plan_arc(total_bars=32, curve_name="arch", scoring=ks)
        reg = _compute_register(arc=arc, scoring=ks, total_bars=32, voice_count=2, bar=1)
        assert reg[0][0] >= reg[1][1], f"keyboard hands overlap at bar 1: {reg}"

    def check_two_players_keep_their_own_bands(self) -> None:
        """Stage M4, MUST REJECT a pull, a coupling or a floor between two players: on `duo_2` each voice's band is
        exactly its own instrument's, at the bar's tension."""
        cs: Scoring = _consort_scoring()
        arc = plan_arc(total_bars=32, curve_name="arch", scoring=cs)
        bar: int = 8
        reg = _compute_register(arc=arc, scoring=cs, total_bars=32, voice_count=2, bar=bar)
        tension: float = arc.tension_curve[min(bar - 1, len(arc.tension_curve) - 1)]
        for voice in (0, 1):
            own = _voice_register(inst=cs.assignments[voice], tension=tension)
            assert reg[voice] == own, f"voice {voice}: band {reg[voice]} is not its own instrument's {own}"

    def check_a_scoring_with_no_formation_is_refused(self) -> None:
        """MUST REJECT: the neighbour pairs read the formation, so a scoring with none is refused by name."""
        scoring: Scoring = a_scoring()
        arc = plan_arc(total_bars=32, curve_name="arch", scoring=scoring)
        with pytest.raises(AssertionError, match="carries none"):
            _compute_register(arc=arc, scoring=scoring, total_bars=32, voice_count=2, bar=1)


class CheckNeighbourPairs:
    def check_the_neighbours_are_consecutive_parts_within_one_body(self) -> None:
        """Stage M4 (item 121): the coupling and the floor walk consecutive parts of ONE body. On obbligato_1 the solo
        and the right hand are two players -- no longer a pair -- while the two hands stay one; trio_3 has none."""
        register = {0: (70, 84), 1: (55, 67), 2: (40, 52)}
        assert _neighbours(register, load_formation("obbligato_1")) == [(1, 2)]
        assert _neighbours(register, load_formation("trio_3")) == []
        assert _neighbours({0: (60, 72), 1: (40, 52)}, load_formation("keyboard_2")) == [(0, 1)]

    def check_a_body_order_against_the_part_order_is_refused_naming_t1(self) -> None:
        """MUST REJECT: a formation whose body order contradicts its part order has no interim vertical order
        (`vertical_order`); that is T1's, and the refusal names it."""
        with pytest.raises(AssertionError, match="T1"):
            _neighbours({0: (60, 72), 1: (40, 52)}, with_bodies_reversed(load_formation("keyboard_2")))
