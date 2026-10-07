"""`carrier_texture` gates the division-of-labour arpeggio path (finding 0314).

It must admit a MODULATING two-voice episode -- the Am->C descending-sequence case
whose half-bar thirds go unstated on the joint net (chord_not_stated), and whose
descending sequenced-support fonte is the idiomatic line -- and not only a static one.
It must still EXCLUDE a >2-voice texture, which states the chord via its own middle
voice and is not this path's business.

The predicate was the renderer's private `_arpeggio_mode(ctx)`; it now lives in
`episode_planner_schedule` because the planner consults the SAME rule to decide which
transforms a schedule may name (A007). It reads the scoring alone, so a
`transposition_interval == 0` guard (the retired one this file used to falsify) cannot
be reinstated without changing its signature -- which these calls would then refuse.
"""
from common.testing.dto_builders import a_instrument, a_scoring
from episode.episode_planner_schedule import carrier_texture


def _three_voices() -> object:
    """A three-voice harpsichord: RH, a middle hand, LH."""
    return a_scoring(
        assignments={
            0: a_instrument(name="rh", sounding_low=53, sounding_high=89),
            1: a_instrument(name="mid", sounding_low=41, sounding_high=77),
            2: a_instrument(name="lh", sounding_low=29, sounding_high=65),
        },
    )


def check_two_voice_texture_is_arpeggio_eligible() -> None:
    """The finding-0314 case, static or modulating alike: the predicate never reads the
    transposition, so a modulating two-voice episode is eligible exactly as a static one."""
    assert carrier_texture(scoring=a_scoring())


def check_three_voice_texture_is_not_arpeggio_eligible() -> None:
    """A >2-voice texture states the chord through its middle voice -- excluded."""
    assert not carrier_texture(scoring=_three_voices())


def check_the_gate_counts_the_thematic_parts_not_every_part() -> None:
    """Four parts of which two are thematic (the shape of trio_continuo's two leads over a continuo, a stage deleted
    2026-10-07: florence's formation cut to two eligible parts) is a two-line carrier texture; four thematic parts
    (florence) is not."""
    from dataclasses import replace
    from common.testing.scoring_builders import a_consort_scoring
    florence = a_consort_scoring(consort="florence")
    assert florence.formation is not None
    two_leads = replace(florence, formation=replace(florence.formation, eligible=florence.formation.eligible[:2]))
    assert carrier_texture(scoring=two_leads)
    assert not carrier_texture(scoring=florence)
