"""S2's gate: the synthesised architecture is PURE in its triple, and obeys the family it came from.

`docs/Tier3_Design/cello_prelude_rules_layer.md` S6.1 states the hard constraint and S7 makes it
stage S2's gate. A piece's architecture is derived five separate times -- `pinned_metre` and
`journey_labels` above the Form, `body_bars`, `plan_spine` and `build_spans` inside it -- and those
five agree today only because the draw is a pure function of `(slice, seed, mode)`. Break that and
the resolver composes one piece while the planner composes another, silently.

So the purity checks come first and are the point of the module. After them: that the draw stays
inside the rules it was drawn from, at the plan and at the tiled bars alike, and that a length the
family's proportions cannot describe is REFUSED by name rather than squeezed into shape.

The acceptance rate is measured here too, and deliberately: recombining independent draws and
holding them to the family's own bands accepts about two seeds in five. That number is R4's
evidence objection made quantitative, it belongs in front of the operator rather than in a comment,
and a change that quietly halves it should fail a test.
"""
from __future__ import annotations

from collections import Counter

import pytest

from composition_model.solo_line_form_rules import load_form_rules
from composition_model.solo_line_synth import synthesized_plan
from composition_model.solo_line_synth_draw import admissible_lengths, draw_bars
from composition_model.solo_line_synth_spans import bar_at, synth_spans

_SLICE = "cello_prelude"
_MAJOR, _MINOR = "major", "minor"
_SEEDS = range(1000, 1100)
_LENGTHS = (42, 50, 63, 70, 88)
# The range a caller offers; the Form draws from the admissible lengths inside it.
_RANGE = (30, 120)
# Measured at 462 of 1000 with the length drawn; the floor is well under it so ordinary drift does
# not fail the suite, while a collapse does.
_MIN_ACCEPTANCE = 0.25


@pytest.fixture(scope="module")
def rules():
    return load_form_rules(slice_name=_SLICE)


def _plan(seed: int, mode: str = _MAJOR):
    return synthesized_plan(slice_name=_SLICE, seed=seed, mode=mode)


def _accepted(rules, seed: int, bars: int):
    """The tiled architecture, or None where a band refused this recombination."""
    try:  # a rejected draw is the designed outcome, not an error: L030 refuses rather than degrades
        return synth_spans(plan=_plan(seed), rules=rules, bars=bars)
    except AssertionError:
        return None


# ------------------------------------------------------------------------------------------------
# purity: the whole contract

def check_the_same_triple_always_answers_the_same() -> None:
    """Five callers ask; a second draw answering differently is the failure this forbids."""
    for seed in _SEEDS:
        first, second = _plan(seed), _plan(seed)
        assert first == second and first is second, (
            f"seed {seed}: the synthesis is not memoized on its triple")


def check_each_part_of_the_triple_changes_the_answer() -> None:
    """Seed and mode must both reach the draw, or two pieces would share an architecture."""
    assert _plan(1000).itinerary[0] != _plan(1000, _MINOR).itinerary[0], (
        "the mode does not reach the itinerary")
    plans = {(_plan(seed).metre, _plan(seed).itinerary, _plan(seed).figure_window)
             for seed in _SEEDS}
    assert len(plans) > 1, "every seed draws the same architecture; the seed does not reach the draw"


def check_the_resolve_time_answers_match_the_plan_time_ones(rules) -> None:
    """`pinned_metre` and `journey_labels` read the plan; the tiling must not contradict them."""
    for seed in _SEEDS:
        plan = _plan(seed)
        spans = _accepted(rules, seed, 63)
        if spans is None:
            continue
        assert tuple(r.degree for r in spans.regions) == plan.itinerary, (
            f"seed {seed}: the tiled regions are not the itinerary the resolver was given")


def check_the_tiling_is_deterministic_in_its_plan_and_its_length(rules) -> None:
    """`plan_spine` and `build_spans` both tile; they must get the same bars."""
    for seed in list(_SEEDS)[:20]:
        for bars in _LENGTHS:
            first, second = _accepted(rules, seed, bars), _accepted(rules, seed, bars)
            assert first == second, f"seed {seed} at {bars} bars tiles differently on a second call"


# ------------------------------------------------------------------------------------------------
# the draw stays inside the rules it was drawn from

def check_every_plan_obeys_the_frame_rules(rules) -> None:
    """Metre, window and itinerary, each against what the family attests."""
    for mode in (_MAJOR, _MINOR):
        vocabulary = {degree for degree, _count in rules.mode(mode).away_counts}
        home = rules.mode(mode).itineraries[0][0]
        for seed in _SEEDS:
            plan = _plan(seed, mode)
            assert plan.metre in rules.metre, f"{plan.where}: metre {plan.metre} is not attested"
            assert plan.figure_window in (None,) + rules.figure_windows, (
                f"{plan.where}: figure window {plan.figure_window} is not attested")
            assert len(plan.itinerary) == rules.mode(mode).regions
            assert plan.itinerary[0] == plan.itinerary[-1] == home
            assert set(plan.itinerary[1:-1]) <= vocabulary, (
                f"{plan.where}: {plan.itinerary} leaves the attested vocabulary {vocabulary}")
            assert plan.itinerary[1] in rules.mode(mode).first_away


def check_the_window_is_as_common_as_the_family_makes_it(rules) -> None:
    """Two pieces in three carry one. A share drawn as a count of pieces, not written as a decimal."""
    windowed = sum(1 for seed in _SEEDS if _plan(seed).figure_window is not None)
    expected = len(_SEEDS) * rules.windowed_pieces / rules.population
    assert abs(windowed - expected) < len(_SEEDS) / 5, (
        f"{windowed} of {len(_SEEDS)} pieces carry a figure window, against {expected:.0f} expected")


def check_every_tiled_form_obeys_the_laws(rules) -> None:
    """The invariants, re-asserted on the realised bars rather than trusted from the draw."""
    seen = 0
    for bars in _LENGTHS:
        for seed in _SEEDS:
            spans = _accepted(rules, seed, bars)
            if spans is None:
                continue
            seen += 1
            assert len(spans.blocks) == rules.pedal_blocks
            assert spans.close[0] == spans.blocks[-1].first_bar and spans.close[1] == bars
            holder = [b for b in spans.blocks if b.home_dominant
                      and b.first_bar <= spans.apex_bars[0] <= spans.apex_bars[1] <= b.last_bar]
            assert holder, f"seed {seed} at {bars}: the apex is outside every dominant pedal"
            assert sum(r.last_bar - r.first_bar + 1 for r in spans.regions) == bars
            assert sum(p.last_bar - p.first_bar + 1 for p in spans.phases) == bars
    assert seen, "no seed was accepted at any length; the gate below measures that properly"


def check_the_mine_s_fraction_convention_is_the_one_used() -> None:
    """Bach's own placements, inverted: read any other way, every block moves by a bar."""
    assert bar_at(fraction=0.357, bars=42) == 16      # BWV 1007's second pedal block
    assert bar_at(fraction=0.857, bars=42) == 37      # its third, which the close opens on
    assert bar_at(fraction=0.5, bars=88) == 45        # BWV 1009's dominant pedal
    assert bar_at(fraction=0.0, bars=42) == 1


# ------------------------------------------------------------------------------------------------
# what is refused, and how often

def check_the_form_draws_a_length_its_architecture_admits(rules) -> None:
    """Operator ruling 2026-09-20: the Form owns `body_bars`, so it picks a length it can build at.

    Bach's own three are inside the admissible set, which is the check that matters -- a rule that
    excluded the pieces it was measured from would be describing something else."""
    lengths = admissible_lengths(rules=rules, lo=_RANGE[0], hi=_RANGE[1])
    assert lengths, "no length at all is admissible"
    for bach in (42, 63, 88):
        assert bach in lengths, f"{bach} bars is a prelude the family wrote, and it is refused"
    for seed in _SEEDS:
        assert draw_bars(plan=_plan(seed), rules=rules, **dict(zip(("lo", "hi"), _RANGE))) in lengths


def check_a_range_with_no_admissible_length_is_refused(rules) -> None:
    """Twenty bars cannot hold eight phases of three; the refusal says so rather than squeezing."""
    assert not admissible_lengths(rules=rules, lo=10, hi=20)
    with pytest.raises(AssertionError, match="admits an architecture"):
        draw_bars(plan=_plan(1000), rules=rules, lo=10, hi=20)


def check_the_acceptance_rate_is_recorded_and_has_not_collapsed(rules) -> None:
    """Independent draws held to the family's bands, the length drawn: about one seed in two."""
    counts = Counter()
    for seed in _SEEDS:
        bars = draw_bars(plan=_plan(seed), rules=rules, lo=_RANGE[0], hi=_RANGE[1])
        counts[_accepted(rules, seed, bars) is not None] += 1
    rate = counts[True] / sum(counts.values())
    assert rate >= _MIN_ACCEPTANCE, (
        f"only {rate:.0%} of recombinations land inside the family's bands (was 46%). Either a band "
        f"tightened or a draw stopped respecting one -- do NOT widen a band to fix this")


def check_a_length_the_family_cannot_describe_is_refused_by_name(rules) -> None:
    """Ten bars hold no return where the family puts one, and no eight phases of three either.

    The refusal names the quantity and the length. Which quantity fails first is the draw order's
    business -- the return is asked for before the phases -- so the check is on the refusal, not on
    which of the several impossibilities is reported."""
    with pytest.raises(AssertionError, match="outside what the family's proportions describe"):
        synth_spans(plan=_plan(1000), rules=rules, bars=10)


def check_a_length_with_no_close_placement_is_refused(rules) -> None:
    """The close places the last pedal block, so a length where no close length fits is refused."""
    narrow = rules.__class__(**{**rules.__dict__, "block_at": rules.block_at[:-1] + ((0.99, 0.999),)})
    with pytest.raises(AssertionError, match="opens the last"):
        synth_spans(plan=_plan(1000), rules=narrow, bars=63)


def check_a_mode_the_family_never_wrote_is_refused(rules) -> None:
    """The itinerary vocabulary is per mode, so a third mode has nothing to draw from."""
    with pytest.raises(AssertionError, match="attests no"):
        synthesized_plan(slice_name=_SLICE, seed=1000, mode="lydian")
