"""The episode's PLANNED pair (docs/Tier3_Design/nvoice_parts.md S10.6 items 122, 123, 127; the parts core's K10).

An episode names its two parts once, at plan time: its lead (`common.imitative_parts.episode_lead`, the part that
did not lead the entry before it) and its follower (the lead's companion), carried as `EpisodeSpec.lead_voice` /
`follower_voice`. Every later reader takes the pair from there and orients it by the formation
(`Formation.partner_side`), never by a voice index or the dense layout's outer seats:

- `EpisodeSpec.pair_other` -- the other member, the follower of a repetition a member leads;
- the render context's `bottom_voice` / `is_above` / `pair_other`, over its `formation`, read off the scoring;
- `voice_exchange_viable` -- the pair's upper and lower bands;
- `_compute_octaves` -- the skeleton lines ride the planned pair.

Falsifiers use hand-built formations no shipped file has (a body order read bottom to top), so each proves the reader
takes the formation's order; must-rejects cover every new refusal (a part outside the pair, a scoring with no
formation at the planner, the render and the emit gate).
"""
from dataclasses import replace
from fractions import Fraction

import pytest

from common.domain import LINK_DEVICE, Scoring
from common.formation_load import load_formation
from common.testing.dto_builders import a_arc, a_entry_spec, a_episode_spec, a_grid, a_pair, a_scoring, a_skeleton
from common.testing.scoring_builders import a_keyboard_scoring
from counterpoint_solver import DEFAULT_COUNTERPOINT_SOLVER
from episode.episode_planner_build import _plan_one_episode
from episode.episode_planner_material import planned_pair
from episode.episode_planner_octaves import _compute_octaves
from episode.episode_planner_skeleton import voice_exchange_viable
from episode.episode_renderer import _build_episode_context, render_episode
from episode.render_finalise import episode_texture_faults
from episode.render_types import _EpisodeContext
from tests.formed_scoring import with_bodies_reversed, with_foundation

_METRE: tuple[int, int] = (4, 4)


def _ctx(*, scoring: Scoring, lead: int, follower: int) -> _EpisodeContext:
    """The render context of a bare episode led by *lead* and followed by *follower* on *scoring*."""
    spec = a_episode_spec(lead_voice=lead, follower_voice=follower,
                          register={v: (40 + 12 * v, 52 + 12 * v) for v in scoring.assignments},
                          opening_octave={v: 5 - v for v in scoring.assignments})
    return _build_episode_context(spec=spec, scoring=scoring, bar_length=Fraction(1), metre=_METRE,
                                  harmonic_grid=a_grid(), prev_seam=None, next_seam=None, arrival={},
                                  departure={}, entry_seam={}, neighbours=(), solver=DEFAULT_COUNTERPOINT_SOLVER)


# --- EpisodeSpec.pair_other -------------------------------------------------------------------------------------------


def check_the_pair_other_is_the_planned_partner_either_way() -> None:
    spec = a_episode_spec(lead_voice=2, follower_voice=0)
    assert (spec.pair_other(2), spec.pair_other(0)) == (0, 2)


def check_a_part_outside_the_planned_pair_has_no_pair_other() -> None:
    """MUST REJECT: the third part of a three-part episode carries no skeleton line."""
    with pytest.raises(AssertionError, match="not in its planned pair"):
        a_episode_spec(lead_voice=2, follower_voice=0).pair_other(1)


# --- the planner ------------------------------------------------------------------------------------------------------


@pytest.mark.parametrize("formation, previous_lead, pair", [
    ("keyboard_2", None, (1, 0)), ("keyboard_2", 1, (0, 1)), ("keyboard_2", 0, (1, 0)),
    ("keyboard_3_rh", None, (2, 0)), ("keyboard_3_rh", 2, (0, 2)), ("keyboard_3_rh", 1, (2, 0)),
])
def check_the_episode_pair_is_the_hand_off_and_its_companion(formation: str, previous_lead: int | None,
                                                             pair: tuple[int, int]) -> None:
    """By hand: the foundation leads unless it led the entry before, then the first part; the follower is the
    lead's companion (the foundation beside the first part, else the first part)."""
    previous = None if previous_lead is None else a_entry_spec(lead_voice=previous_lead)
    assert planned_pair(formation=load_formation(formation), previous_entry=previous) == pair


def check_the_episode_pair_reads_the_foundation_not_the_last_part() -> None:
    """FALSIFIER: trio_3 with its MIDDLE part made the foundation. The pair follows the foundation (1), where the
    old dense-layout read took the last part (2) as the bass."""
    formation = with_foundation(load_formation("trio_3"), part=1)
    assert planned_pair(formation=formation, previous_entry=None) == (1, 0)
    assert planned_pair(formation=formation, previous_entry=a_entry_spec(lead_voice=1)) == (0, 1)


def check_the_planner_refuses_a_scoring_with_no_formation() -> None:
    """MUST REJECT: the lead and the follower are the formation's part rules, so a scoring with none is refused
    by name, with the fix."""
    with pytest.raises(AssertionError, match="carries none"):
        _plan_one_episode(gap_idx=0, gap_start=5, gap_bars=2, key_journey=[(1, "C")], skeletons={}, pair=a_pair(),
                          voice_count=2, total_bars=20, arc=a_arc(), scoring=a_scoring(), scope="extended",
                          bl=Fraction(1), transforms=[], device=LINK_DEVICE, previous_entry=None, next_entry=None)


def check_the_skeleton_lines_ride_the_planned_pair() -> None:
    """At three parts the lead (2) and its follower (0) take the skeleton's two lines, first; the part outside
    the pair takes a tonic anchor after them."""
    register = {0: (60, 84), 1: (48, 67), 2: (36, 55)}
    octaves = _compute_octaves(skeleton=a_skeleton(), key="C", register=register, follower=0, lead_voice=2)
    assert list(octaves) == [2, 0, 1]
    assert (len(octaves[2]), len(octaves[0]), len(octaves[1])) == (3, 3, 1)


# --- A7: the exchange's bands (item 123) ------------------------------------------------------------------------------

# The key motive spans 6 steps, the countersubject 1. Part 0's band fits 14 steps, part 1's 4, part 2's 14.
_WIDE_KM = a_skeleton(upper_pitch_levels=(0, 3, 6))
_BANDS = {0: (60, 84), 1: (48, 55), 2: (36, 60)}


def check_the_exchange_is_judged_on_the_pair_upper_and_lower_either_lead() -> None:
    """keyboard_2: after the exchange the key motive sits in the LOWER part (1), whose band is too narrow -- the
    same verdict whichever part leads (identical at N=2)."""
    formation = load_formation("keyboard_2")
    assert not voice_exchange_viable(skeleton=_WIDE_KM, register=_BANDS, formation=formation, lead=0, follower=1)
    assert not voice_exchange_viable(skeleton=_WIDE_KM, register=_BANDS, formation=formation, lead=1, follower=0)


def check_the_exchange_reads_the_formations_order() -> None:
    """FALSIFIER: keyboard_2 with its body order read bottom to top seats part 1 above part 0, so the key motive
    goes to part 0's wide band and the exchange fits. A register[0]-is-upper read cannot produce this."""
    formation = with_bodies_reversed(load_formation("keyboard_2"))
    assert voice_exchange_viable(skeleton=_WIDE_KM, register=_BANDS, formation=formation, lead=0, follower=1)


def check_a_three_part_exchange_reads_its_own_two_parts() -> None:
    """keyboard_3_rh, the pair (2, 0): the lower band is part 2's (wide), not part 1's, which the old
    register[1] read took although part 1 is outside the pair (the declared plan-only N=3 difference)."""
    formation = load_formation("keyboard_3_rh")
    assert voice_exchange_viable(skeleton=_WIDE_KM, register=_BANDS, formation=formation, lead=2, follower=0)


# --- the render context -----------------------------------------------------------------------------------------------


def check_the_render_context_orients_the_planned_pair() -> None:
    """keyboard_2, either lead: the upper member is part 0 and the foundation part 1."""
    for lead, follower in ((0, 1), (1, 0)):
        ctx = _ctx(scoring=a_keyboard_scoring(), lead=lead, follower=follower)
        assert (ctx.bottom_voice, ctx.pair_other(lead)) == (1, follower)
        assert (ctx.is_above(0), ctx.is_above(1)) == (True, False)


def check_a_three_part_context_reads_its_pair_and_its_foundation() -> None:
    """keyboard_3_rh, lead 2 (the foundation) followed by 0: the upper member is 0, the foundation 2, and the
    middle part is no member of the pair."""
    ctx = _ctx(scoring=a_keyboard_scoring(voice_count=3), lead=2, follower=0)
    assert (ctx.is_above(0), ctx.bottom_voice, ctx.pair_other(2), ctx.is_above(2)) == (True, 2, 0, False)
    with pytest.raises(AssertionError, match="not in its planned pair"):
        ctx.pair_other(1)


def check_the_render_context_reads_its_formation_off_the_scoring() -> None:
    """MUST REJECT: the context's formation is its scoring's (no second field beside it), so a context whose
    scoring carries none refuses to orient its pair, by name."""
    ctx = _ctx(scoring=a_keyboard_scoring(), lead=0, follower=1)
    assert ctx.formation is ctx.scoring.formation
    bare = replace(ctx, scoring=replace(ctx.scoring, formation=None))
    with pytest.raises(AssertionError, match="carries none"):
        bare.is_above(0)


def check_the_render_context_reads_the_formations_order() -> None:
    """FALSIFIER: on keyboard_2 with its body order read bottom to top, part 0 sits BELOW part 1."""
    scoring = replace(a_keyboard_scoring(), formation=with_bodies_reversed(load_formation("keyboard_2")))
    ctx = _ctx(scoring=scoring, lead=0, follower=1)
    assert (ctx.is_above(0), ctx.is_above(1)) == (False, True)


def check_the_render_refuses_a_scoring_with_no_formation() -> None:
    """MUST REJECT: the render orients its pair by the formation."""
    with pytest.raises(AssertionError, match="carries none"):
        render_episode(spec=a_episode_spec(), scoring=a_scoring(), bar_length=Fraction(1), metre=_METRE,
                       harmonic_grid=a_grid())


def check_the_texture_report_refuses_a_scoring_with_no_formation() -> None:
    """MUST REJECT: the texture report scopes its crossing check by the formation (`pair_scope.episode_scope`)."""
    with pytest.raises(AssertionError, match="carries none"):
        episode_texture_faults(raw={}, metre=_METRE, scoring=a_scoring())
