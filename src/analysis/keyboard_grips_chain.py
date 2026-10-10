"""A hand's grip CHAIN and its per-movement ROW (docs/Tier3_Design/scarlatti_grips/design.md S6.3-S6.4): the walk the
miner counts and the grip planner draws, one definition (L017); split from `analysis.keyboard_grips_table` (M008).

- A movement's CHAIN is its observable bars whose eligible-onset signature was ever chorded in the metre (a non-empty
  `subsets` entry). Walked in order, a chain bar is a STAY trial after a grip bar and an ENTER trial after a plain one;
  the walk starts plain, so the first chain bar enters. A bar off the chain is skipped and the state carries across
  it, as the planner walks a piece's body bars.
- A PASSAGE is a maximal run of chain-consecutive grip bars; its CLASS (upper) is its grips' majority among third,
  sixth, octave and other (a fifth is `other`: the passage classes are the built ones), a tie going to the earlier of
  that order.
- A ROW is [chain_bars, stay_n, stay_hits, enter_n, enter_hits], and upper adds its passages' class counts [third,
  sixth, octave]. Beside it (G3d.2): its LONGEST passage, and its RESTRIKES -- the chain bars striking at least
  `RESTRIKE_MIN_GRIPS` grips, and how many of those strike every one on one line pitch (the lower staff's bass). A movement is excluded, and counted by reason, when its rate per counted eligible onset is under
  the floor (`near_chordless`: operator ruling R3, 2026-10-09, chord-using sonatas only), when its stay is unobserved
  (`unobserved_stay`: no grip bar is followed by another chain bar), or (upper) when every passage is of an unbuilt
  class (`no_built_class`).
"""
from __future__ import annotations

from collections import Counter
from fractions import Fraction

from analysis.keyboard_grips import GripBar, HandGrips
from common.grip_classes import OTHER, RESTRIKE_MIN_GRIPS

PASSAGE_CLASSES: tuple[str, ...] = ("third", "sixth", "octave", OTHER)
# R3 (operator 2026-10-09): a hand's row is drawn only from the sonatas whose rate in that hand is at least this,
# per counted eligible onset -- design S11.2's "near-chordless" line.
_RATE_FLOOR: float = 0.05


def rate(hand: HandGrips) -> float:
    """The hand's grips per counted eligible onset (0 without one)."""
    return hand.grips / hand.eligible if hand.eligible else 0.0


def chord_using(hand: HandGrips) -> bool:
    """R3: does the hand grip at least the floor's share of its counted eligible onsets?"""
    return rate(hand) >= _RATE_FLOOR


def chain(hand: HandGrips, chorded: set[tuple[Fraction, ...]]) -> list[GripBar]:
    """The hand's chain bars, in order."""
    return [b for b in hand.bars if b.observable and b.signature in chorded]


def passages(bars: list[GripBar]) -> list[list[GripBar]]:
    """The maximal runs of chain-consecutive grip bars."""
    runs: list[list[GripBar]] = [[]]
    for b in bars:
        if b.gripped:
            runs[-1].append(b)
            continue
        runs.append([])
    return [r for r in runs if r]


def longest(hand: HandGrips, chorded: set[tuple[Fraction, ...]]) -> int:
    """The hand's longest passage on its chain, in chain bars (0 without a grip bar)."""
    return max((len(r) for r in passages(chain(hand, chorded))), default=0)


def restrikes(hand: HandGrips, chorded: set[tuple[Fraction, ...]]) -> tuple[int, int]:
    """(chain bars striking at least `RESTRIKE_MIN_GRIPS` grips, how many of them strike all on one line pitch)."""
    struck: list[set[int]] = [{dict(b.line)[b.signature[i]] for i in b.gripped}
                              for b in chain(hand, chorded) if len(b.gripped) >= RESTRIKE_MIN_GRIPS]
    return len(struck), sum(len(pitches) == 1 for pitches in struck)


def passage_class(run: list[GripBar]) -> str:
    """The run's majority class among `PASSAGE_CLASSES` (module docstring)."""
    votes: Counter[str] = Counter(c if c in PASSAGE_CLASSES else OTHER for b in run for c in b.classes)
    return max(PASSAGE_CLASSES, key=lambda c: (votes[c], -PASSAGE_CLASSES.index(c)))


def row(hand: HandGrips, chorded: set[tuple[Fraction, ...]], *, upper: bool) -> tuple[list[int] | None, str]:
    """The movement's row, or None with the reason it is excluded (`""` when kept)."""
    bars: list[GripBar] = chain(hand, chorded)
    states: list[bool] = [False] + [bool(b.gripped) for b in bars]
    stays: list[bool] = [now for before, now in zip(states, states[1:]) if before]
    enters: list[bool] = [now for before, now in zip(states, states[1:]) if not before]
    classes: Counter[str] = Counter(passage_class(r) for r in passages(bars))
    built: list[int] = [classes[c] for c in PASSAGE_CLASSES[:-1]] if upper else []
    reasons: tuple[tuple[bool, str], ...] = (
        (not chord_using(hand), "near_chordless"),
        (not stays, "unobserved_stay"),
        (upper and not any(built), "no_built_class"))
    excluded: list[str] = [reason for hit, reason in reasons if hit]
    if excluded:
        return None, excluded[0]
    return [len(bars), len(stays), sum(stays), len(enters), sum(enters), *built], ""
