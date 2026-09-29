"""Finding 0169: the episode centre-pull must not collapse a two-hand
keyboard's hands into their overlap octave.

The consort centre-pull in `_voice_register` draws two DISTINCT-body voices
toward the texture middle for dialogue. A two-hand keyboard shares one physical
body and its hands already have deliberately separated tessiture; pulling them
dragged the right hand down and the left hand up into their single overlap
octave, where a voice-exchange smeared (no precedent in Bach's two-part
inventions -- the hands sit a median octave-plus apart). The pull is now gated
on distinct bodies.

Since the parts core's K10 (nvoice_parts.md S10.6 items 121, 125) the pull's
DIRECTION and the neighbour pairs the coupling walks read the scoring's
FORMATION (`Formation.partner_side`, `common.imitative_parts.vertical_order`),
not the voice index; the body test and the two-voice gate are unchanged. So each
scoring here carries a formation whose bodies partition the parts as its
instruments do (the consort: `duo_2`), and the falsifiers use a hand-built
formation whose body order is reversed.
"""
from __future__ import annotations

import pytest

from common.domain import Instrument, Scoring
from common.formation_load import load_formation
from common.testing.dto_builders import a_scoring
from common.testing.scoring_builders import a_keyboard_scoring
from episode.episode_planner_register import _compute_register, _neighbours, _pulls_down, _voice_register
from planner.arc_planner import plan_arc
from tests.formed_scoring import formed, with_bodies_reversed


def _consort_scoring() -> Scoring:
    """A DISTINCT-body consort: flute (top) + cello (bottom), each its own
    physical body, on `duo_2` (two bodies, as the instruments). The pull must
    still fire here."""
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
    return formed(Scoring(
        assignments={0: flute, 1: cello}, preferences={0: "high", 1: "low"},
    ), formation="duo_2")


class CheckVoiceRegisterPull:
    def check_keyboard_hands_do_not_overlap_without_pull(self) -> None:
        """The harpsichord hands (RH plan 53-84, LH plan 41-65) sit cleanly
        stacked when the pull is disabled: the RH floor is at or above the LH
        ceiling. This is the shared-body keyboard path."""
        ks: Scoring = a_keyboard_scoring(voice_count=2)
        rh: Instrument = ks.assignments[0]
        lh: Instrument = ks.assignments[1]
        tension: float = 0.3
        rh_band = _voice_register(
            inst=rh, voice_count=2, tension=tension,
            pull_to_middle=False, pulls_down=True,
        )
        lh_band = _voice_register(
            inst=lh, voice_count=2, tension=tension,
            pull_to_middle=False, pulls_down=False,
        )
        assert rh_band[0] >= lh_band[1], (
            f"keyboard hands overlap without the pull: RH {rh_band} LH {lh_band}"
        )

    def check_pull_collapses_the_hands_into_overlap(self) -> None:
        """The 0169 fault, reproduced: with the pull ON the two hands overlap
        (RH floor drops below the LH ceiling) -- the F3-F4 smear zone."""
        ks: Scoring = a_keyboard_scoring(voice_count=2)
        rh: Instrument = ks.assignments[0]
        lh: Instrument = ks.assignments[1]
        tension: float = 0.3
        rh_band = _voice_register(
            inst=rh, voice_count=2, tension=tension,
            pull_to_middle=True, pulls_down=True,
        )
        lh_band = _voice_register(
            inst=lh, voice_count=2, tension=tension,
            pull_to_middle=True, pulls_down=False,
        )
        assert rh_band[0] < lh_band[1], (
            f"the pull was expected to overlap the hands (the 0169 fault): "
            f"RH {rh_band} LH {lh_band}"
        )

    def check_the_pull_goes_the_way_it_is_told(self) -> None:
        """`pulls_down` alone decides the direction: the same instrument pulled down sits
        lower than pulled up, and the voice index is no longer an input."""
        inst: Instrument = _consort_scoring().assignments[0]
        down = _voice_register(inst=inst, voice_count=2, tension=0.3, pull_to_middle=True, pulls_down=True)
        up = _voice_register(inst=inst, voice_count=2, tension=0.3, pull_to_middle=True, pulls_down=False)
        assert down[0] < up[0] and down[1] < up[1], f"down {down} vs up {up}"


class CheckPullDirectionFromTheFormation:
    def check_the_part_above_its_partner_pulls_down(self) -> None:
        """On every shipped two-part formation the first part sits above the second, so it pulls DOWN and the
        second pulls UP -- today's `voice == 0`, read from the formation."""
        for name in ("keyboard_2", "duo_2", "one_player_2"):
            formation = load_formation(name)
            assert [_pulls_down(formation=formation, voice=v, voice_count=2) for v in (0, 1)] == [True, False], name

    def check_a_body_order_read_bottom_to_top_flips_the_direction(self) -> None:
        """FALSIFIER: keyboard_2 with its body order reversed seats part 1 above part 0, so part 0 pulls UP. An
        index read (`voice == 0`) cannot produce this."""
        formation = with_bodies_reversed(load_formation("keyboard_2"))
        assert [_pulls_down(formation=formation, voice=v, voice_count=2) for v in (0, 1)] == [False, True]

    def check_no_direction_off_two_parts(self) -> None:
        """The pull runs only between two parts; at three there is no one partner, so no direction."""
        formation = load_formation("keyboard_3_rh")
        assert not any(_pulls_down(formation=formation, voice=v, voice_count=3) for v in range(3))


class CheckComputeRegisterBodyAware:
    def check_keyboard_disables_the_pull(self) -> None:
        """A shared-body keyboard scoring seats its hands with no overlap at a
        low-tension bar -- the pull is off."""
        ks: Scoring = a_keyboard_scoring(voice_count=2)
        arc = plan_arc(total_bars=32, curve_name="arch", scoring=ks)
        reg = _compute_register(
            arc=arc, scoring=ks, total_bars=32, voice_count=2, bar=1,
        )
        assert reg[0][0] >= reg[1][1], (
            f"keyboard hands overlap at bar 1 (pull not disabled): {reg}"
        )

    def check_consort_keeps_the_pull(self) -> None:
        """A distinct-body consort still applies the pull: voice 0 sits above
        voice 1 on `duo_2`, so its centre is drawn DOWN (its ceiling falls below
        the un-pulled ceiling)."""
        cs: Scoring = _consort_scoring()
        arc = plan_arc(total_bars=32, curve_name="arch", scoring=cs)
        bar: int = 8
        reg = _compute_register(
            arc=arc, scoring=cs, total_bars=32, voice_count=2, bar=bar,
        )
        tension: float = arc.tension_curve[
            min(bar - 1, len(arc.tension_curve) - 1)
        ]
        hi_nopull = _voice_register(
            inst=cs.assignments[0], voice_count=2, tension=tension,
            pull_to_middle=False, pulls_down=True,
        )
        assert reg[0][1] < hi_nopull[1], (
            f"consort should still pull voice 0 toward the middle: "
            f"pulled {reg[0]} vs un-pulled {hi_nopull}"
        )

    def check_a_scoring_with_no_formation_is_refused(self) -> None:
        """MUST REJECT: the direction and the neighbour pairs read the formation, so a scoring with none is
        refused by name, with the fix."""
        scoring: Scoring = a_scoring()
        arc = plan_arc(total_bars=32, curve_name="arch", scoring=scoring)
        with pytest.raises(AssertionError, match="carries none"):
            _compute_register(arc=arc, scoring=scoring, total_bars=32, voice_count=2, bar=1)


class CheckNeighbourPairs:
    def check_the_neighbours_are_consecutive_parts_across_bodies(self) -> None:
        """The coupling and the non-overlap floor walk consecutive parts of the formation's order ACROSS bodies
        (item 121): on obbligato_1 the solo and the right hand are two players and still a neighbour pair, which
        `Formation.order_pairs()` (one body at a time) would drop."""
        register = {0: (70, 84), 1: (55, 67), 2: (40, 52)}
        assert _neighbours(register, load_formation("obbligato_1")) == [(0, 1), (1, 2)]
        assert _neighbours(register, load_formation("trio_3")) == [(0, 1), (1, 2)]
        assert _neighbours({0: (60, 72), 1: (40, 52)}, load_formation("keyboard_2")) == [(0, 1)]

    def check_a_body_order_against_the_part_order_is_refused_naming_t1(self) -> None:
        """MUST REJECT: a formation whose body order contradicts its part order has no interim vertical order
        for the neighbour pairs (`vertical_order`); that is T1's, and the refusal names it."""
        with pytest.raises(AssertionError, match="T1"):
            _neighbours({0: (60, 72), 1: (40, 52)}, with_bodies_reversed(load_formation("keyboard_2")))
