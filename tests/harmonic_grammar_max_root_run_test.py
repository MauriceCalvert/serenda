"""The body walk's ``max_root_run`` cap (operator 2026-08-16).

The device-schedule body renders one invariant cell per chord, re-seated to the chord root each
bar, so a repeated root is a literally identical BAR. The harmonic walk therefore takes a cap on
the longest run of one root: the shared default 2 keeps Bach's first-class prolongation (two bars
on a root, never three), and the prelude body passes 1 so the harmony moves every bar and the
surface cannot restate an identical bar.

Every check ships the construction it must reject (E007). The rejecting fixture for the cap-1
checks is the default cap of 2, which is proven here to produce adjacent repeats -- so forbidding
them at cap 1 is not vacuous.
"""
import random

from planner.harmonic_grammar import TONIC_CLOSE, plan_grammar_progression
from planner.phrase_plan import plan_phrased_body

_SEEDS: tuple[int, ...] = tuple(range(1000, 1024))
_HOME: list[tuple[int, str]] = [(1, "C")]
_MODULATING: list[tuple[int, str]] = [(1, "C"), (13, "G"), (21, "C")]


def _prog(*, seed: int, max_root_run: int, bars: int = 24, key: str = "C") -> tuple[int, ...]:
    return plan_grammar_progression(
        bars=bars, key=key, rng=random.Random(seed), max_root_run=max_root_run)


def _has_adjacent_repeat(degrees: tuple[int, ...]) -> bool:
    return any(a == b for a, b in zip(degrees, degrees[1:]))


def _has_triple(degrees: tuple[int, ...]) -> bool:
    return any(degrees[i] == degrees[i + 1] == degrees[i + 2] for i in range(len(degrees) - 2))


def check_cap_one_forbids_every_adjacent_repeat() -> None:
    """At ``max_root_run=1`` no two adjacent bars share a root, over every seed. REJECTED by the
    old walk, which had no immediate-repeat block and let `same -> same` (Bach's 0.184) through."""
    for seed in _SEEDS:
        degrees = _prog(seed=seed, max_root_run=1)
        assert not _has_adjacent_repeat(degrees), (
            f"seed {seed}: cap 1 admitted an identical adjacent root: {degrees}")


def check_the_default_cap_of_two_makes_the_cap_one_check_non_vacuous() -> None:
    """The default walk DOES prolong a root across two bars (else the cap-1 check forbids nothing).
    At least one seed must show an adjacent repeat under cap 2, and NO seed may state three in a
    row -- the default is unchanged from the pre-knob `_closing_a_loop` behaviour."""
    seen_repeat = False
    for seed in _SEEDS:
        degrees = _prog(seed=seed, max_root_run=2)
        assert not _has_triple(degrees), (
            f"seed {seed}: cap 2 stated one root three times running: {degrees}")
        seen_repeat = seen_repeat or _has_adjacent_repeat(degrees)
    assert seen_repeat, (
        "no seed prolonged a root under the default cap of 2 -- the cap-1 check would be vacuous, "
        "so this harness cannot prove the cap does anything")


def check_the_prelude_body_takes_no_identical_adjacent_chord() -> None:
    """The whole-body contract through `plan_phrased_body` (the device-schedule body planner) at
    cap 1: over home and modulating journeys, no two adjacent body bars share a root. REJECTED by
    passing the default cap of 2, which the check above proves prolongs."""
    for seed in _SEEDS:
        for journey in (_HOME, _MODULATING):
            roots, _phrases = plan_phrased_body(
                start_bar=2, bars=27, key_journey=journey, rng=random.Random(seed),
                terminal_close=TONIC_CLOSE, max_root_run=1)
            assert not _has_adjacent_repeat(roots), (
                f"seed {seed}, journey {journey}: body has an identical adjacent chord: {roots}")
