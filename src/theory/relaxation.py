"""R014 relaxation hierarchy as data (#0001).

Loads data/rules/relaxation_order.yaml -- the constraint-relaxation
priority order laws.md R014 mandates "must be configurable data, not
embedded if-chains (A001)" -- and asserts at load time that the subject
generator's tunable weights respect it.

Two guards:

1. Structure: the file must express exactly R014's eight tiers in the
   law's order, so the data cannot silently drift from laws.md.
2. Magnitudes: every sg tunable that prices an R014 constraint class
   is mapped to its tier in SG_PENALTY_TIERS below; a penalty in a
   more severe tier (lower number) must be at least as large as any
   penalty in a less severe tier. Constraint classes from the
   never-relax tiers (1-3) must NOT appear as soft weights at all --
   they are hard model constraints (range/duration bounds, the
   crossing setup, PR-011/012 and the pair gate), and a soft knob for
   one of them would mean the hierarchy had been quietly softened.

The mapping activates pairwise as more R014 classes gain tunables --
today the subject generator exposes NONE (oscillation_penalty, the
former tier-5 pitch-repetition knob, was deleted in #0005: its class is
a hard generator ban, D010, not a priced soft penalty). So
SG_PENALTY_TIERS is empty and the magnitude-ordering branch is dormant
on the live config until a future knob prices an R014 class; the
never-relax-class guard (hard-class fragments) stays live regardless.
The ordering logic's falsifiability does NOT depend on a live knob:
assert_r014_ordering takes the penalty-tier map as a parameter, and
relaxation_test.py exercises the reject paths with synthetic maps.
"""
from __future__ import annotations

from pathlib import Path

import yaml

_RELAXATION_PATH: Path = (
    Path(__file__).resolve().parents[2]
    / "data" / "rules" / "relaxation_order.yaml"
)

# R014's tiers, in the law's order. Tier 6.5 (hidden perfects) lives
# between 6 and 7 in laws.md; the YAML file numbers tiers 1-8 with the
# hidden class folded into tier 6's neighbourhood, so the structural
# assertion checks ids per numbered tier.
_EXPECTED_TIER_IDS: dict[int, frozenset[str]] = {
    1: frozenset({"RANGE", "DURATION"}),
    2: frozenset({"voice_overlap"}),
    3: frozenset({
        "parallel_fifth", "parallel_octave", "parallel_unison", "ALL-03",
    }),
    4: frozenset({"CROSS_RELATION"}),
    5: frozenset({"pitch_repetition", "rhythm_monotony"}),
    6: frozenset({
        "leap_augmented", "leap_seventh", "leap_beyond_octave",
        "tritone_outline", "ALL-08", "ALL-11",
    }),
    7: frozenset({"consecutive_leaps_same_direction", "ALL-10"}),
    8: frozenset({"leap_not_compensated", "ALL-09"}),
}

# sg tunable name -> (constraint id, tier). Every soft penalty knob
# that prices an R014 class must be listed here; the assertion below
# enforces the cross-tier magnitude ordering over exactly this map.
# Empty since #0005 deleted oscillation_penalty (its pitch-repetition
# class is a hard ban, not a soft weight). Add an entry here the moment
# a real soft knob prices an R014 class again.
SG_PENALTY_TIERS: dict[str, tuple[str, int]] = {}

# Tunable-name fragments that would indicate a never-relax class had
# been softened into a weight.
_HARD_CLASS_FRAGMENTS: tuple[str, ...] = (
    "range_penalty", "duration_penalty", "crossing_penalty",
    "parallel_penalty", "parallel_fifth", "parallel_octave",
)


def load_relaxation_tiers() -> dict[str, int]:
    """Constraint id -> tier, from relaxation_order.yaml.

    Asserts the file mirrors R014 exactly (eight tiers, ascending,
    the law's constraint ids per tier)."""
    assert _RELAXATION_PATH.exists(), (
        f"relaxation_order.yaml not found: {_RELAXATION_PATH} -- R014's "
        f"hierarchy is data; restore the file"
    )
    with _RELAXATION_PATH.open(encoding="utf-8") as fh:
        doc: object = yaml.safe_load(fh)
    assert isinstance(doc, dict) and "tiers" in doc, (
        f"{_RELAXATION_PATH} must be a mapping with a 'tiers' list"
    )
    tiers: object = doc["tiers"]
    assert isinstance(tiers, list) and len(tiers) == len(_EXPECTED_TIER_IDS), (
        f"relaxation_order.yaml must define exactly "
        f"{len(_EXPECTED_TIER_IDS)} tiers (R014), got "
        f"{len(tiers) if isinstance(tiers, list) else type(tiers)}"
    )
    out: dict[str, int] = {}
    for i, entry in enumerate(tiers):
        assert isinstance(entry, dict), f"tier entry {i} must be a mapping"
        number: object = entry.get("tier")
        assert number == i + 1, (
            f"tiers must ascend 1..{len(_EXPECTED_TIER_IDS)} in R014 "
            f"order; entry {i} has tier {number!r}"
        )
        constraints: object = entry.get("constraints")
        assert isinstance(constraints, list) and constraints, (
            f"tier {number} must list its constraints"
        )
        ids: set[str] = set()
        for c in constraints:
            assert isinstance(c, dict) and isinstance(c.get("id"), str), (
                f"tier {number} constraint entries need an 'id'"
            )
            ids.add(c["id"])
        assert ids == set(_EXPECTED_TIER_IDS[i + 1]), (
            f"tier {number} ids {sorted(ids)} diverge from R014's "
            f"{sorted(_EXPECTED_TIER_IDS[i + 1])} -- fix the file or "
            f"amend laws.md and this module together"
        )
        for cid in ids:
            out[cid] = i + 1
    return out


def assert_r014_ordering(
    tunables: dict,
    penalty_tiers: dict[str, tuple[str, int]] | None = None,
) -> None:
    """Load-time guard (#0001): sg penalty magnitudes respect R014.

    Called by sg_constants once the tunables are loaded -- i.e. on
    every compose, every sweep subprocess, every lab shadow run.

    `penalty_tiers` defaults to the live SG_PENALTY_TIERS; tests inject a
    synthetic map so the reject paths stay falsifiable even while the live
    map is empty (#0005)."""
    mapping: dict[str, tuple[str, int]] = (
        SG_PENALTY_TIERS if penalty_tiers is None else penalty_tiers
    )
    tiers: dict[str, int] = load_relaxation_tiers()

    for name in tunables:
        lowered: str = name.lower()
        assert not any(frag in lowered for frag in _HARD_CLASS_FRAGMENTS), (
            f"sg_tunables.yaml key {name!r} prices a never-relax R014 "
            f"class (tiers 1-3) as a soft weight; these constraints "
            f"are hard by law -- remove the knob"
        )

    priced: list[tuple[int, str, int]] = []
    for knob, (constraint_id, tier) in mapping.items():
        assert constraint_id in tiers and tiers[constraint_id] == tier, (
            f"SG_PENALTY_TIERS maps {knob!r} to {constraint_id!r} tier "
            f"{tier}, but relaxation_order.yaml says "
            f"{tiers.get(constraint_id)!r}"
        )
        assert knob in tunables, (
            f"SG_PENALTY_TIERS lists {knob!r} but sg_tunables.yaml has "
            f"no such key"
        )
        value: object = tunables[knob]
        assert isinstance(value, int) and value >= 0, (
            f"penalty {knob!r} must be a non-negative integer, got "
            f"{value!r}"
        )
        priced.append((tier, knob, value))

    priced.sort()
    for (tier_a, knob_a, val_a), (tier_b, knob_b, val_b) in zip(
        priced, priced[1:],
    ):
        if tier_a < tier_b:
            assert val_a >= val_b, (
                f"R014 ordering violated: {knob_a!r} (tier {tier_a}, "
                f"more severe) = {val_a} is outweighed by {knob_b!r} "
                f"(tier {tier_b}) = {val_b}; a more severe class must "
                f"cost at least as much"
            )


def assert_knob_invariants(tunables: dict) -> None:
    """Load-time guard (knob diet 2026-07-21): a subject-generator soft limit
    must sit below its hard cap, or the softer knob is silently switched off.
    Called by sg_constants once the tunables are loaded -- i.e. on every compose,
    every sweep subprocess. Each invariant has a "knob dead" failure mode the
    subject_generator_knob_diet.md analysis surfaced:

    1. span_soft_limit < subject_max_span_diatonic -- else the span-excess
       penalty's excess ceiling is <= 0 and the term never fires.
    2. line_span_soft_target < line_span_safety_ceiling -- else the relaxable
       line-span texture cost never bites before the hard pair reject does.
    3. kopfmotiv_span_{fugue,inv} >= km_leap_floor_diatonic -- else a head
       carrying the mandated characteristic leap (>= the floor) always exceeds
       the span cap, so the enumerated kopfmotiv pool is empty.

    Falsifiable: relaxation_test injects doctored tunables the guard must reject.
    """
    def _int(name: str) -> int:
        assert name in tunables, f"sg_tunables.yaml is missing key {name!r}"
        value: object = tunables[name]
        assert isinstance(value, int) and not isinstance(value, bool), (
            f"sg_tunables.yaml key {name!r} must be an integer, got {value!r}"
        )
        return value

    span_soft_limit: int = _int("span_soft_limit")
    subject_max_span: int = _int("subject_max_span_diatonic")
    assert span_soft_limit < subject_max_span, (
        f"span_soft_limit ({span_soft_limit}) must be below "
        f"subject_max_span_diatonic ({subject_max_span}); at or above the hard "
        f"cap the span-excess penalty can never fire (its excess ceiling is 0). "
        f"Lower span_soft_limit or raise subject_max_span_diatonic."
    )

    line_soft: int = _int("line_span_soft_target")
    line_ceiling: int = _int("line_span_safety_ceiling")
    assert line_soft < line_ceiling, (
        f"line_span_soft_target ({line_soft}) must be below "
        f"line_span_safety_ceiling ({line_ceiling}); otherwise the relaxable "
        f"line-span cost never bites before the hard pair reject, re-creating "
        f"the pre-#0027 hard reject. Lower the target or raise the ceiling."
    )

    leap_floor: int = _int("km_leap_floor_diatonic")
    for span_key in ("kopfmotiv_span_fugue", "kopfmotiv_span_inv"):
        span: int = _int(span_key)
        assert span >= leap_floor, (
            f"{span_key} ({span}) must be >= km_leap_floor_diatonic "
            f"({leap_floor}); a head carrying the mandated characteristic leap "
            f"(>= the floor) would exceed the span cap, so the enumerated "
            f"kopfmotiv pool is empty. Raise {span_key} or lower "
            f"km_leap_floor_diatonic."
        )
