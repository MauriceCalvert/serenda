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
count (Wilson). Every refusal ships the input it must reject (E007).
"""
from __future__ import annotations

import functools
import math
import random
from fractions import Fraction
from pathlib import Path

import pytest
import yaml

from common.domain import FigurationSpec, FrameWalkView, HarmonicGrid
from composition_model.solo_line_quality import applied_dominants, load_applied, parse_applied
from composition_model.solo_line_walk import walk_roots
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
    """Bach's share `count / n` widened to `_Z` standard errors at his count `n` (the weave's tests hold their own
    copy in `tests/solo_line_fixtures.py`, deleted with them at the flip, `cello_prelude_passage.md` S5.5)."""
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


@pytest.mark.parametrize("genre", each_genre())
def check_the_applied_shares_sit_inside_bachs_bands(genre: PassageGenre) -> None:
    """THE S3b GATE: per mode and degree, the share of eligible chords the draws make applied, pooled over the genre's
    gate plans. A chord is eligible where its root falls a perfect fifth, it is not V, and its bar is not plain."""
    bach = yaml.safe_load((Path(__file__).resolve().parents[1] / "data" / "grammars" / genre.walk_grammar
                           / "walk_free.yaml").read_text(encoding="utf-8"))["applied"]["counts"]["value"]
    eligible: dict[tuple[str, str], int] = {}
    made: dict[tuple[str, str], int] = {}
    for index in range(len(gate_plans(genre))):
        view, rules, draws = _draws(genre, index)
        for walk, roots, applied in draws:
            for bar in range(1, len(walk)):
                leaving = NUMERALS[walk[bar - 1] - 1]
                if (roots[bar] - roots[bar - 1]) % 12 != 5 or leaving == "V" or bar in view.plain:
                    continue
                key = (rules[bar - 1].key[1], leaving)
                eligible[key] = eligible.get(key, 0) + 1
                made[key] = made.get(key, 0) + int(bar in applied)
    assert eligible, "the walks must reach some chord before a falling fifth"
    for (mode, degree), n in eligible.items():
        counts = bach[mode].get(degree)
        if counts is None:
            assert made[(mode, degree)] == 0, f"{mode} {degree}: Bach has no share, so it is never applied"
            continue
        low, high = _wilson(counts["applied"], counts["applied"] + counts["plain"])
        share = made[(mode, degree)] / n
        assert low <= share <= high, f"{mode} {degree}: {share:.3f} of {n} outside Bach's [{low:.3f}, {high:.3f}]"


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
