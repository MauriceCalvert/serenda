"""D018's falsifiable half: no two seeds share an entry grid, and the gaps sit inside Bach's.

The retired density grid placed a statement every (subject + MIN_EPISODE_BARS) bars, so every
seed of a genre had the SAME development entry bars -- a period no listener could account for and
the thing Bob heard as "clockwork entries every three bars". W1 replaces it with causes and a
corpus-drawn link, and the corpus is the RULER here, never the generator: the bin shares come from
the committed `entry_spacing.yaml`, which nothing in the planner reads.

Compose-free: the plan alone, so this runs at the gate without a render.
"""
from __future__ import annotations

from fractions import Fraction
from pathlib import Path

import yaml

from common.constants import _ROOT, MIN_EPISODE_BARS
from planner import formal_planner
from tests.genre_fixture import form_field

_SEEDS: tuple[int, ...] = (1000, 1001, 1002, 1003, 1004)
_SLICE: str = form_field(form="imitative", field="device_grammar")
# The renderer cannot build an episode under MIN_EPISODE_BARS bars, so a gap of
# (subject + a shorter episode) cannot occur here whatever Bach does. That bin is excluded by
# NAME rather than by silently widening the envelope.
_EXCLUDED_BIN: str = "1-2"


def _entry_bars_of(plan) -> list[int]:
    """The DEVELOPMENT entry bars: the exposition's chain is the same on every seed by
    construction (one statement per voice from bar 1), so it says nothing about the draw."""
    return sorted(e.bar for e in plan.entries if e.cause not in ("", "exposition"))


def _plan_for(seed: int):
    from common.testing.dto_builders import a_brief, a_pair, a_scoring
    from planner.entry_planner_spans import _entry_bars
    import dataclasses
    # A REAL answer: the DTO subject's head carries no structural dominant, so a tonal answer
    # has nothing to answer at the fourth. A property of this fixture's subject, not of a genre.
    pair = dataclasses.replace(a_pair(), answer_type="real")
    brief = dataclasses.replace(
        a_brief(), seed=seed, device_grammar=_SLICE,
        # The frame is what the subject library is INDEXED by, so it must agree with the pair the
        # fixture hands over -- the engine asserts the identity and this is where it comes from.
        subject_length_bars=_entry_bars(pair),
        continuous_flow=bool(form_field(form="imitative", field="continuous_flow")))
    return formal_planner.plan(
        brief=brief, pair=pair, scoring=a_scoring(), tension_curve="arch")


def _bin_of(gap: Fraction) -> str:
    """The committed artefact's own bins, so the two series are comparable at all."""
    edges = ((Fraction(1, 2), "0-0.5"), (Fraction(1), "0.5-1"), (Fraction(2), "1-2"),
             (Fraction(3), "2-3"), (Fraction(5), "3-5"), (Fraction(8), "5-8"))
    for edge, name in edges:
        if gap <= edge:
            return name
    return "8+"


def _corpus_envelope() -> dict[str, tuple[float, float]]:
    """Bach's per-WORK p10-p90 share of each bin, from the committed mine."""
    path: Path = _ROOT / "data" / "mined" / _SLICE / "entry_spacing.yaml"
    doc = yaml.safe_load(path.read_text(encoding="utf-8"))
    ruled: str = doc["population"]["population_ruling"]
    shares = doc["pooled"][ruled]["per_work_bin_shares"]
    return {name: (float(v[0]), float(v[2])) for name, v in shares.items()}


def check_no_two_seeds_share_the_development_entry_grid() -> None:
    """The D018 signature test. Under the retired grid all five lists were identical."""
    grids = {seed: _entry_bars_of(_plan_for(seed)) for seed in _SEEDS}
    for a in _SEEDS:
        for b in _SEEDS:
            if a < b:
                assert grids[a] != grids[b], (
                    f"seeds {a} and {b} share the entry grid {grids[a]}: the development is on a "
                    f"period again")


def check_every_development_entry_has_a_cause_and_every_arrival_is_stated() -> None:
    """The invariants, exercised end to end on a real plan rather than a DTO."""
    for seed in _SEEDS:
        plan = _plan_for(seed)
        development = [e for e in plan.entries if e.cause not in ("", "exposition")]
        assert development, f"seed {seed} planned no development entry"
        assert all(e.cause for e in plan.entries), f"seed {seed} has an uncaused entry"
        assert all(ep.device for ep in plan.episodes), f"seed {seed} has an episode with no device"
        assert sum(1 for e in plan.entries if e.cause == "peroration") == 1


def check_each_seeds_gap_histogram_sits_inside_bachs_envelope() -> None:
    """Every bin's share within the corpus's own per-work p10-p90 spread.

    The ruler is a DIFFERENT statistic from anything the planner draws: the links come from the
    positive `gap - subject` series and the panels from the grammar's mined spans, while this
    reads the per-work BIN SHARES. A composite that leaves the envelope means the two halves do
    not add up to Bach's spacing, which is exactly what the test is for."""
    envelope = _corpus_envelope()
    for seed in _SEEDS:
        bars = _entry_bars_of(_plan_for(seed))
        gaps = [Fraction(b - a) for a, b in zip(bars, bars[1:])]
        assert gaps, f"seed {seed} planned a single development entry"
        counted: dict[str, int] = {}
        for gap in gaps:
            counted[_bin_of(gap)] = counted.get(_bin_of(gap), 0) + 1
        for name, count in counted.items():
            if name == _EXCLUDED_BIN:
                continue          # unrenderable below MIN_EPISODE_BARS -- excluded by name
            share = count / len(gaps)
            low, high = envelope[name]
            assert low <= share <= high + 1e-9, (
                f"seed {seed}: {share:.2f} of its gaps fall in the {name}-bar bin, outside "
                f"Bach's per-work {low:.2f}-{high:.2f} (gaps {[str(g) for g in gaps]}). The "
                f"renderable floor is {MIN_EPISODE_BARS} bars")
