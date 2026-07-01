"""I1 -- the Fortspinnung development treatment on the periodic model.

Part B, component_refactor_plan.md: the periodic model may develop its
material by REUSING the freed soft-cost CounterpointSolver + episode
machinery, replacing the binary second-half body span with a spun-out
development episode. Fortspinnung is a SURFACE relation, not a
composition_model (genre_pluralism.md S6): the binary spine is untouched.

Falsifiable coverage (CLAUDE.md testing rule -- a validator ships with a
fixture it must REJECT):
  * the episode-aware coverage check ACCEPTS a plan that tiles cleanly with an
    episode + figurations + cadences, and REJECTS an episode/figuration overlap
    and a coverage gap;
  * the content generator (_development_cell) always yields a skeleton that
    satisfies the episode renderer's >= 2-notes-per-voice / matched-length /
    positive-duration contract;
  * end to end, the flag ON yields exactly one development episode in the
    second half with zero hard faults, and the flag OFF (the default) yields
    none -- the byte-identical pre-I1 minuet.
"""
import random
from fractions import Fraction

import pytest

from common.domain import CadenceSpec, EpisodeSpec, FigurationSpec, PairedSkeleton
from common.testing.dto_builders import a_arc, a_episode_spec, a_scoring
from composition_model import periodic
from composition_model.periodic import _development_cell, _plan_fortspinnung
from driver import compose
from episode.episode_planner import plan_development_episode
from planner.plan_invariants import validate_periodic_invariants
from planner.progression_planner import plan_figuration_progression


def _cad(bar: int, local_key: str, ctype: str = "PAC") -> CadenceSpec:
    return CadenceSpec(
        bar=bar, cadence_type=ctype, local_key=local_key,
        suspension=None, bars=2, octaves={}, template=None,
    )


def _fig(start_bar: int, bars: int) -> FigurationSpec:
    return FigurationSpec(
        start_bar=start_bar, bars=bars, from_key="C", lead_voice=0,
        progression=plan_figuration_progression(span_bars=bars),
    )


# ---------------------------------------------------------------------------
# Validator relaxation: episodes participate in the periodic coverage check.
# ---------------------------------------------------------------------------


def check_periodic_invariants_accept_development_episode():
    """A development episode may OWN a body span: figurations + episodes +
    cadences must jointly tile the piece with no gap or overlap. Here the
    first half (1-6) is a figuration, the second half (9-14) a development
    episode, split by the medial cadence (7-8) and closed by the final
    cadence (15-16)."""
    cads = [_cad(8, "G"), _cad(16, "C")]
    figs = [_fig(1, 6)]
    eps = (a_episode_spec(start_bar=9, bars=6, from_key="C", to_key="C"),)
    validate_periodic_invariants(
        figurations=figs, cadences=cads, total_bars=16,
        home_key="C", dominant_key="G", episodes=eps,
    )


def check_periodic_invariants_reject_episode_figuration_overlap():
    """A bar claimed by BOTH a figuration and a development episode is an
    overlap -- the carved figuration must be shrunk. Must be rejected."""
    cads = [_cad(8, "G"), _cad(16, "C")]
    # The second-half figuration was NOT removed, so it double-claims 9-14.
    figs = [_fig(1, 6), _fig(9, 6)]
    eps = (a_episode_spec(start_bar=9, bars=6, from_key="C", to_key="C"),)
    with pytest.raises(ValueError, match="overlap"):
        validate_periodic_invariants(
            figurations=figs, cadences=cads, total_bars=16,
            home_key="C", dominant_key="G", episodes=eps,
        )


def check_periodic_invariants_reject_episode_leaves_gap():
    """If the episode does not cover every carved body bar, the hole is a
    coverage gap. Here bar 14 is owned by nobody. Must be rejected."""
    cads = [_cad(8, "G"), _cad(16, "C")]
    figs = [_fig(1, 6)]
    eps = (a_episode_spec(start_bar=9, bars=5, from_key="C", to_key="C"),)  # 9-13
    with pytest.raises(ValueError, match="gaps"):
        validate_periodic_invariants(
            figurations=figs, cadences=cads, total_bars=16,
            home_key="C", dominant_key="G", episodes=eps,
        )


# ---------------------------------------------------------------------------
# Content generator: the development cell is always a valid skeleton.
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("metre", [(3, 4), (4, 4), (6, 8), (2, 4)])
@pytest.mark.parametrize("seed", [0, 1, 7, 13, 42, 3331])
def check_development_cell_is_a_valid_skeleton(metre, seed):
    """The seeded cell satisfies every contract the episode renderer relies on
    (the DTO carries no __post_init__, so the builder is the falsifier): >= 2
    notes per voice, matched tuple lengths, positive total duration, the
    pl[0] == 0 convention, degrees in [1, 7], and a valid source tag."""
    cell: PairedSkeleton = _development_cell(
        metre=metre, content_rng=random.Random(seed),
    )
    assert len(cell.upper_degrees) >= 2
    assert len(cell.lower_degrees) >= 2
    assert len(cell.upper_degrees) == len(cell.upper_durations) == len(cell.upper_pitch_levels)
    assert len(cell.lower_degrees) == len(cell.lower_durations) == len(cell.lower_pitch_levels)
    assert cell.total_duration == sum(cell.upper_durations, Fraction(0)) > Fraction(0)
    assert cell.upper_pitch_levels[0] == 0 and cell.lower_pitch_levels[0] == 0
    assert all(1 <= d <= 7 for d in cell.upper_degrees + cell.lower_degrees)
    assert cell.source == "fortspinnung"


def check_plan_development_episode_is_well_formed():
    """plan_development_episode builds a renderable EpisodeSpec from a
    hand-built cell (no pair): per-repetition schedules match the repetition
    count, both voices get a register and an opening octave, and the caller's
    skeleton / span / transposition are carried verbatim."""
    cell = _development_cell(metre=(3, 4), content_rng=random.Random(0))
    ep: EpisodeSpec = plan_development_episode(
        skeleton=cell, start_bar=9, bars=6, from_key="C", to_key="C",
        lead_voice=0, transposition_interval=-1, voice_count=2,
        total_bars=16, arc=a_arc(), scoring=a_scoring(), metre=(3, 4),
        scope="medium",
    )
    assert ep.repetition_count >= 1
    assert len(ep.fragmentation_schedule) == ep.repetition_count
    assert len(ep.transform_schedule) == ep.repetition_count
    assert len(ep.follower_transform_schedule) == ep.repetition_count
    assert set(ep.register) == {0, 1}
    assert set(ep.opening_octave) == {0, 1}
    assert ep.skeleton is cell
    assert ep.start_bar == 9 and ep.bars == 6
    assert ep.from_key == "C" and ep.transposition_interval == -1


def check_plan_development_episode_rejects_bad_lead_voice():
    """A lead voice outside [0, voice_count) is a caller error -- asserted."""
    cell = _development_cell(metre=(3, 4), content_rng=random.Random(0))
    with pytest.raises(AssertionError, match="lead_voice"):
        plan_development_episode(
            skeleton=cell, start_bar=9, bars=6, from_key="C", to_key="C",
            lead_voice=2, transposition_interval=-1, voice_count=2,
            total_bars=16, arc=a_arc(), scoring=a_scoring(), metre=(3, 4),
            scope="medium",
        )


# ---------------------------------------------------------------------------
# End to end: the flag gates a real development episode in the second half.
# ---------------------------------------------------------------------------


def check_fortspinnung_off_yields_no_episode():
    """The default (flag OFF) periodic plan is the pre-I1 shape: figurations
    only, no episode. This is the byte-identical path the guard pins."""
    assert periodic.PERIODIC_USE_FORTSPINNUNG is False, (
        "the committed default must be OFF (byte-identical corpus)"
    )
    r = compose(
        brief_dict={"genre": "minuet", "seed": 42, "home_key": "C"},
        output_dir=None, trace=False, humanise_profile=None,
    )
    assert not r.plan.episodes
    assert r.plan.figurations


def check_fortspinnung_on_develops_the_second_half(monkeypatch):
    """Flag ON: the binary second-half body becomes exactly one development
    episode (start after the midpoint), the figurations no longer cover it,
    and the piece still has zero hard faults. Falsifiable against
    check_fortspinnung_off_yields_no_episode (same brief, no episode when
    OFF)."""
    monkeypatch.setattr(periodic, "PERIODIC_USE_FORTSPINNUNG", True)
    r = compose(
        brief_dict={"genre": "minuet", "seed": 42, "home_key": "C"},
        output_dir=None, trace=False, humanise_profile=None,
    )
    assert len(r.plan.episodes) == 1, "flag ON must plant one development episode"
    ep = r.plan.episodes[0]
    midpoint = r.plan.total_bars // 2
    assert ep.start_bar > midpoint, "the development belongs to the second half"
    # No figuration overlaps the episode's bars (the carved span was removed).
    ep_bars = set(range(ep.start_bar, ep.start_bar + ep.bars))
    fig_bars = {
        b for fg in r.plan.figurations
        for b in range(fg.start_bar, fg.start_bar + fg.bars)
    }
    assert ep_bars.isdisjoint(fig_bars), "figurations must not double-own episode bars"
    errors = [f for f in r.faults if f.severity == "error"]
    assert not errors, f"developed minuet has hard faults: {[f.kind for f in errors]}"
