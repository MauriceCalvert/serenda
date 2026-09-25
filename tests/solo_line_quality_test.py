"""The solo line's applied dominants (S3b, `docs/Tier3_Design/cello_prelude.md` S8.12) on the plans the passage
engine's FRAME places.

After the walk, a chord whose root falls a perfect fifth to the next (into a major or minor triad) becomes the dominant
of that chord with the share Bach gave its degree. The plans are every gate placement of every genre on the passage
engine (the harness, `tests/solo_line_frame_fixtures.py`; the walk chain is shared, `cello_prelude_passage.md` S7.10),
walked and coloured under the frame's own conditioning: a bar the frame keeps `plain` -- every bar outside the sections
that may carry an applied dominant, the violin's M1 -- is never one. What every draw keeps: an applied chord is the
dominant of the chord after it, V is never one, a plain bar is never one, and a degree Bach never applied is never
applied; the grid raises its third. The gate: pooled over 200 draws of each of a genre's gate plans, each degree's
applied share of the eligible (non-plain) chords sits inside Bach's own share widened to two standard errors at his
count (Wilson) -- for a genre whose expectation file names an applied section (the violin's M1). A genre that names
NONE (the cello since C2: its M1, M3 and M4 are a key's own V -> I, never coloured, so they state `applied: false`)
asserts instead that no draw makes a colour; its must-reject is a gate plan doctored to mark M1 applied with a free
falling fifth in it (II -> V), whose colours the no-colour assertion refuses and the band assertion then governs.
Every refusal ships the input it must reject (E007).
"""
from __future__ import annotations

import functools
import math
import random
from dataclasses import replace
from fractions import Fraction
from pathlib import Path

import pytest
import yaml

from common.domain import FigurationSpec, FrameWalkView, HarmonicGrid
from composition_model.solo_line_quality import applied_dominants, load_applied, parse_applied
from composition_model.solo_line_walk import walk_roots
from composition_model.solo_line_walk_anchors import natural_scale
from composition_model.solo_line_walk_rules import NUMERALS, BarRule, token
from planner.harmonic_planner import plan_harmonic_grid
from tests.solo_line_frame_fixtures import (DRAWS, GENRES, PassageGenre, each_genre, each_placement, gate_plans,
                                            grammar, plan_rules)
from theory.harmony_scale import parse_key

_Z = 2.0                            # Bach's share widened to this many standard errors at his own count
Draw = tuple[tuple[int, ...], tuple[int, ...], dict[int, tuple[str, str]]]   # degrees, roots, applied


@functools.lru_cache(maxsize=None)
def _draws(genre: PassageGenre, index: int) -> tuple[FrameWalkView, tuple[BarRule, ...], tuple[Draw, ...]]:
    """A gate plan's walk view, its bar rules, and per draw: the walk as degrees, its roots, and the applied dominants
    drawn after it on the same stream, the frame's plain bars kept plain."""
    plan = gate_plans(genre)[index]
    rules, beta = plan_rules(genre, plan)
    shares = load_applied(slice_name=genre.walk_grammar)
    out = []
    for seed in range(DRAWS):
        rng = random.Random(seed)
        roots = walk_roots(rules=rules, grammar=grammar(genre), beta=beta, rng=rng)
        walk = tuple(NUMERALS.index(token(root=r, key=rules[i].key)) + 1 for i, r in enumerate(roots))
        out.append((walk, tuple(roots), applied_dominants(plan=plan.walk, walk=walk, shares=shares, rng=rng,
                                                          plain=plan.walk.plain)))
    return plan.walk, rules, tuple(out)


def _wilson(count: int, n: int) -> tuple[float, float]:
    """Bach's share `count / n` widened to `_Z` standard errors at his count `n` (the weave's tests held their own
    copy, deleted with them at the flip, `cello_prelude_passage.md` S5.5)."""
    share = count / n
    centre = (share + _Z * _Z / (2 * n)) / (1 + _Z * _Z / n)
    half = _Z * math.sqrt(share * (1 - share) / n + _Z * _Z / (4 * n * n)) / (1 + _Z * _Z / n)
    return centre - half, centre + half


@pytest.mark.parametrize("genre, index", each_placement())
def check_every_applied_chord_is_the_dominant_of_the_next(genre: PassageGenre, index: int) -> None:
    view, _rules, draws = _draws(genre, index)
    for walk, roots, applied in draws:
        for bar, (target, numeral) in applied.items():
            tonic, _mode = parse_key(target)
            assert bar not in view.plain, f"bar {bar} is kept plain but became {numeral}"
            assert roots[bar] == tonic, f"bar {bar} is {numeral} but bar {bar + 1} is not {target}'s tonic"
            assert roots[bar - 1] == (tonic + 7) % 12, f"bar {bar}'s root is not {target}'s dominant"
            assert NUMERALS[walk[bar - 1] - 1] != "V", "the key's own V is the planner's, never an applied one"


Tally = tuple[dict[tuple[str, str], int], dict[tuple[str, str], int], int]   # eligible, made, every colour


def _tally(plans: list[tuple[FrameWalkView, tuple[BarRule, ...], tuple[Draw, ...]]]) -> Tally:
    """Per (mode, degree): the eligible chords -- the root falls a perfect fifth, it is not V, its bar is not plain --
    and those the draws made applied; and every colour any draw made."""
    eligible: dict[tuple[str, str], int] = {}
    made: dict[tuple[str, str], int] = {}
    colours = 0
    for view, rules, draws in plans:
        for walk, roots, applied in draws:
            colours += len(applied)
            for bar in range(1, len(walk)):
                leaving = NUMERALS[walk[bar - 1] - 1]
                if (roots[bar] - roots[bar - 1]) % 12 != 5 or leaving == "V" or bar in view.plain:
                    continue
                key = (rules[bar - 1].key[1], leaving)
                eligible[key] = eligible.get(key, 0) + 1
                made[key] = made.get(key, 0) + int(bar in applied)
    return eligible, made, colours


def _bach(genre: PassageGenre) -> dict:
    return yaml.safe_load((Path(__file__).resolve().parents[1] / "data" / "grammars" / genre.walk_grammar
                           / "walk_free.yaml").read_text(encoding="utf-8"))["applied"]["counts"]["value"]


def _band_faults(*, named: tuple[str, ...], tally: Tally, bach: dict) -> list[str]:
    """The S3b verdict, as faults. A frame naming no applied section colours nothing; one naming some keeps each
    eligible degree's share inside Bach's band, and a degree Bach never applied is never applied."""
    eligible, made, colours = tally
    if not named:
        return [] if colours == 0 else [f"{colours} colour(s) where the frame names no applied section"]
    faults = [] if eligible else ["the walks must reach some chord before a falling fifth"]
    for (mode, degree), n in eligible.items():
        counts = bach[mode].get(degree)
        if counts is None:
            faults += [f"{mode} {degree}: Bach has no share, so it is never applied"] if made[(mode, degree)] else []
            continue
        low, high = _wilson(counts["applied"], counts["applied"] + counts["plain"])
        share = made[(mode, degree)] / n
        faults += [] if low <= share <= high else [
            f"{mode} {degree}: {share:.3f} of {n} outside Bach's [{low:.3f}, {high:.3f}]"]
    return faults


@pytest.mark.parametrize("genre", each_genre())
def check_the_applied_shares_sit_inside_bachs_bands(genre: PassageGenre) -> None:
    """THE S3b GATE: per mode and degree, the share of eligible chords the draws make applied, pooled over the genre's
    gate plans, inside Bach's band -- or, for a genre whose expectation file names no applied section, no colour at
    all. A chord is eligible where its root falls a perfect fifth, it is not V, and its bar is not plain."""
    tally = _tally([_draws(genre, index) for index in range(len(gate_plans(genre)))])
    assert not _band_faults(named=genre.expected.rules.applied, tally=tally, bach=_bach(genre))


@pytest.mark.parametrize("genre", each_genre())
def check_a_colour_where_the_frame_names_none_is_refused(genre: PassageGenre) -> None:
    """Must reject: the genre's first gate plan doctored to mark M1 applied, a free falling fifth (II -> V of its
    key) written into M1's first two bars of a drawn walk. Its draws make colours there: a frame naming no applied
    section refuses them, and a frame naming M1 governs them by the band assertion (M1's II is eligible)."""
    view, rules, draws = _draws(genre, 0)
    first, last = next((p.first_bar, p.last_bar) for p in view.phases if p.name == "M1")
    walk = list(draws[0][0])
    walk[first - 1:first + 1] = [2, 5]
    roots = tuple(natural_scale(rules[i].key)[degree - 1] for i, degree in enumerate(walk))
    plain = view.plain - frozenset(range(first, last + 1))
    doctored = replace(view, plain=plain)
    shares = load_applied(slice_name=genre.walk_grammar)
    coloured = tuple((tuple(walk), roots, applied_dominants(plan=doctored, walk=tuple(walk), shares=shares,
                                                            rng=random.Random(seed), plain=plain))
                     for seed in range(DRAWS))
    tally = _tally([(doctored, rules, coloured)])
    eligible, _made, colours = tally
    assert colours > 0 and (rules[first - 1].key[1], "II") in eligible, "the doctored M1 makes colours"
    assert _band_faults(named=(), tally=tally, bach=_bach(genre)), "a colour where the frame names none refuses"
    governed = _band_faults(named=("M1",), tally=tally, bach=_bach(genre))
    assert all("outside Bach's" in fault or "never applied" in fault for fault in governed), governed


def check_a_degree_bach_never_applied_is_never_applied() -> None:
    """Bach's major-key vii before a falling fifth is never applied (0 of 2), so no draw makes one."""
    for genre in GENRES:
        assert load_applied(slice_name=genre.walk_grammar)["major"]["VII"] == 0.0
        for index in range(len(gate_plans(genre))):
            _view, rules, draws = _draws(genre, index)
            for walk, _roots, applied in draws:
                for bar in applied:
                    assert not (NUMERALS[walk[bar - 1] - 1] == "VII" and rules[bar - 1].key[1] == "major"), (
                        f"bar {bar}: a major-key vii became an applied dominant")


def _grid(secondaries: dict[int, tuple[str, str]]) -> HarmonicGrid:
    """Two bars in C: vi then ii, the textbook place for V/ii."""
    spec = FigurationSpec(start_bar=1, bars=2, from_key="C", lead_voice=0, progression=(6, 2))
    return plan_harmonic_grid(key_journey=[(1, "C")], cadences=[], entries=[], episodes=[], total_bars=2,
                              metre=(4, 4), figurations=[spec], secondaries=secondaries)


def check_the_grid_raises_an_applied_third() -> None:
    plain, applied = _grid({}), _grid({1: ("Dm", "V/ii")})
    assert plain.slots[0].chord_pcs == frozenset({9, 0, 4}), "vi of C is A C E"
    assert applied.slots[0].chord_pcs == frozenset({9, 1, 4}) and applied.slots[0].numeral == "V/ii"
    assert applied.slots[0].start == Fraction(0) and applied.slots[1].chord_pcs == plain.slots[1].chord_pcs


# --- refusals: each ships the input it must reject ---------------------------------------------


def check_a_planned_dominant_on_the_wrong_root_refuses() -> None:
    """Bar 1 is vi (A); A is not the dominant of G, so V/V cannot be planned there."""
    with pytest.raises(AssertionError, match="needs a root a fifth above"):
        _grid({1: ("G", "V/V")})


@pytest.mark.parametrize("raw, message", [
    ({"major": {"V": {"applied": 1, "plain": 1}}, "minor": {}}, "other than V"),
    ({"major": {"II": {"applied": -1, "plain": 3}}, "minor": {}}, "not a count"),
    ({"major": {"II": {"applied": 0, "plain": 0}}, "minor": {}}, "not a count"),
    ({"major": {"IX": {"applied": 1, "plain": 1}}, "minor": {}}, "not a count"),
])
def check_a_malformed_applied_table_refuses(raw: dict, message: str) -> None:
    with pytest.raises(AssertionError, match=message):
        parse_applied(raw)
