"""Finding 0169: the episode centre-pull must not collapse a two-hand
keyboard's hands into their overlap octave.

The consort centre-pull in `_voice_register` draws two DISTINCT-body voices
toward the texture middle for dialogue. A two-hand keyboard shares one physical
body and its hands already have deliberately separated tessiture; pulling them
dragged the right hand down and the left hand up into their single overlap
octave, where a voice-exchange smeared (no precedent in Bach's two-part
inventions -- the hands sit a median octave-plus apart). The pull is now gated
on distinct bodies.
"""
from __future__ import annotations

from fractions import Fraction  # noqa: F401  (kept for parity with sibling tests)

from common.domain import Instrument, Scoring
from common.testing.scoring_builders import a_keyboard_scoring
from episode.episode_planner_register import _compute_register, _voice_register
from planner.arc_planner import plan_arc


def _consort_scoring() -> Scoring:
    """A DISTINCT-body consort: flute (top) + cello (bottom), each its own
    physical body. The pull must still fire here."""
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
    return Scoring(
        assignments={0: flute, 1: cello}, preferences={0: "high", 1: "low"},
    )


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
            inst=rh, voice=0, voice_count=2, tension=tension,
            pull_to_middle=False,
        )
        lh_band = _voice_register(
            inst=lh, voice=1, voice_count=2, tension=tension,
            pull_to_middle=False,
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
            inst=rh, voice=0, voice_count=2, tension=tension,
            pull_to_middle=True,
        )
        lh_band = _voice_register(
            inst=lh, voice=1, voice_count=2, tension=tension,
            pull_to_middle=True,
        )
        assert rh_band[0] < lh_band[1], (
            f"the pull was expected to overlap the hands (the 0169 fault): "
            f"RH {rh_band} LH {lh_band}"
        )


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
        """A distinct-body consort still applies the pull: voice 0's centre is
        drawn DOWN (its ceiling falls below the un-pulled ceiling)."""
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
            inst=cs.assignments[0], voice=0, voice_count=2, tension=tension,
            pull_to_middle=False,
        )
        assert reg[0][1] < hi_nopull[1], (
            f"consort should still pull voice 0 toward the middle: "
            f"pulled {reg[0]} vs un-pulled {hi_nopull}"
        )
