"""The solo line's applied dominants (S3b, `docs/Tier3_Design/cello_prelude.md` S8.12).

After the walk, a chord whose root falls a perfect fifth to the next (into a major or minor triad) becomes
the dominant of that chord with the share Bach gave its degree. What every draw keeps: an applied chord is
the dominant of the chord after it, V is never one, a degree Bach never applied is never applied, and the
grid raises its third. The gate: over 200 draws per model, each degree's applied share sits inside Bach's
own share widened to two standard errors at his count (Wilson). Every refusal ships the input it must
reject (E007).
"""
from __future__ import annotations

import copy
import functools
import math
import random
from fractions import Fraction
from pathlib import Path

import pytest
import yaml

from common.domain import FigurationSpec
from composition_model.solo_line_plan import model_files, model_labels, model_metre, model_plan
from composition_model.solo_line_quality import applied_dominants, load_applied, parse_applied
from composition_model.solo_line_walk import backward, walk_roots
from composition_model.solo_line_walk_grammar import load_walk_grammar
from composition_model.solo_line_walk_rules import NUMERALS, bar_rules, token
from planner.harmonic_planner import plan_harmonic_grid
from planner.key_journey_resolver import resolve_journey
from theory.harmony_scale import parse_key

_DRAWS = 200
_Z = 2.0
_CASES = (("1007", "C"), ("1009", "F"))
_TABLE = Path(__file__).resolve().parents[1] / "data" / "grammars" / "cello_prelude" / "walk_free.yaml"


def _plan(bwv: str, home_key: str):
    model = copy.deepcopy(next(m for m in model_files(slice_name="cello_prelude") if m["identity"]["bwv"] == bwv))
    return model_plan(model=model, home_key=home_key, key_path=resolve_journey(home_key, model_labels(model=model)),
                      metre=model_metre(model=model))


@functools.lru_cache(maxsize=None)
def _draws(bwv: str, home_key: str):
    """The bar rules, and per draw: the walk as degrees, its roots, and the applied dominants drawn after it."""
    plan = _plan(bwv, home_key)
    rules = bar_rules(plan=plan)
    grammar = load_walk_grammar()
    beta = backward(rules=rules, grammar=grammar)
    shares = load_applied()
    out = []
    for seed in range(_DRAWS):
        rng = random.Random(seed)
        roots = walk_roots(rules=rules, grammar=grammar, beta=beta, rng=rng)
        walk = tuple(NUMERALS.index(token(root=r, key=rules[i].key)) + 1 for i, r in enumerate(roots))
        out.append((walk, tuple(roots), applied_dominants(plan=plan, walk=walk, shares=shares, rng=rng)))
    return rules, out


def _wilson(count: int, n: int) -> tuple[float, float]:
    share = count / n
    centre = (share + _Z * _Z / (2 * n)) / (1 + _Z * _Z / n)
    half = _Z * math.sqrt(share * (1 - share) / n + _Z * _Z / (4 * n * n)) / (1 + _Z * _Z / n)
    return centre - half, centre + half


@pytest.mark.parametrize("bwv, home_key", _CASES)
def check_every_applied_chord_is_the_dominant_of_the_next(bwv: str, home_key: str) -> None:
    _rules, draws = _draws(bwv, home_key)
    for walk, roots, applied in draws:
        for bar, (target, numeral) in applied.items():
            tonic, _mode = parse_key(target)
            assert roots[bar] == tonic, f"bar {bar} is {numeral} but bar {bar + 1} is not {target}'s tonic"
            assert roots[bar - 1] == (tonic + 7) % 12, f"bar {bar}'s root is not {target}'s dominant"
            assert NUMERALS[walk[bar - 1] - 1] != "V", "the key's own V is the planner's, never an applied one"


@pytest.mark.parametrize("bwv, home_key", _CASES)
def check_the_applied_shares_sit_inside_bachs_bands(bwv: str, home_key: str) -> None:
    """THE S3b GATE: per mode and degree, the share of eligible chords the draws make applied."""
    bach = yaml.safe_load(_TABLE.read_text(encoding="utf-8"))["applied"]["counts"]["value"]
    rules, draws = _draws(bwv, home_key)
    eligible: dict[tuple[str, str], int] = {}
    made: dict[tuple[str, str], int] = {}
    for walk, roots, applied in draws:
        for bar in range(1, len(walk)):
            leaving = NUMERALS[walk[bar - 1] - 1]
            if (roots[bar] - roots[bar - 1]) % 12 != 5 or leaving == "V":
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
    assert load_applied()["major"]["VII"] == 0.0
    for bwv, home_key in _CASES:
        rules, draws = _draws(bwv, home_key)
        for walk, _roots, applied in draws:
            for bar in applied:
                assert not (NUMERALS[walk[bar - 1] - 1] == "VII" and rules[bar - 1].key[1] == "major"), (
                    f"bar {bar}: a major-key vii became an applied dominant")


def _grid(secondaries: dict[int, tuple[str, str]]):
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
