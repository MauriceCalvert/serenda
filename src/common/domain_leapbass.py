"""The praeludium's drawn BASS (design_c3.md S6.4): the per-piece leaping-bass grammar, resolved in the
planner and carried to the executor.

BUILT, NOT ENABLED (stage M1w): Bob refused both blind preview reads of the drawn bass (D_7, G_4, 2026-10-01: a
bar-by-bar patchwork of three models' rhythms; contours re-fitted into see-saws), so no compose stamps this grammar
and every praeludium keeps BWV 850's one leap a beat; it stays, tested, for the bass's redesign (one model per span
with its consecutive bars).

As designed, a fixed-division piece's bass would no longer strike 850's leap a beat: the planner draws a HULL of
`HULL_BLEND_K` Bach bass models (every keyboard prelude-type movement whose bass runs slower than a running
figure, mined by `tools/mine_leapbass_bar_rhythm.py`), weighted by bounded simplex weights, then per bar ONE
of the models' bar units: its onsets on the 16th grid, each with its `detached` flag and its CONTOUR, the
move in semitones from the model's previous bass onset. The draw is the planner's (A005,
`planner.leapbass_rhythm`); the executor reads the result off the `FigurationSpec` as plain domain data and
never imports the planner (A009), exactly as `common.peer_grammar.PeerBarGrammar`.

`bars[b - 1]` is 1-based bar b's drawn unit; `bar_unit(b)` reads it and refuses a bar the planner never drew.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

from common.constants_planner_axes import HULL_BLEND_K, HULL_MAX_WEIGHT, RATE_SUM_TOLERANCE


def model_work(name: str) -> str:
    """The catalogue number of a mined bass model named `<GROUP>:<BWV>.<ordinal>` (e.g. "PRAE:929.1")."""
    group, sep, rest = name.partition(":")
    work, dot, ordinal = rest.partition(".")
    assert group and sep and work.isdigit() and dot and ordinal.isdigit(), (
        f"a leaping-bass model is named <GROUP>:<BWV>.<ordinal>, got {name!r}; re-mine with "
        f"tools/mine_leapbass_bar_rhythm.py")
    return work


@dataclass(frozen=True)
class BassOnset:
    """One bass onset of a mined bar: its 16th slot from the unit's start, whether Bach released it before
    the next bass onset (a stated rest; a doubtful length is never detached), and its move in semitones from
    the previous bass onset (None at the model movement's first note)."""

    slot: int
    detached: bool
    move: int | None

    def __post_init__(self) -> None:
        assert type(self.slot) is int and self.slot >= 0, f"BassOnset.slot must be a 16th index >= 0, got {self.slot!r}"
        assert type(self.detached) is bool, f"BassOnset.detached must be a bool, got {self.detached!r}"
        assert self.move is None or type(self.move) is int, (
            f"BassOnset.move must be semitones (int) or None, got {self.move!r}")


@dataclass(frozen=True)
class LeapBassGrammar:
    """One piece's drawn bass: the hull's models and weights, and each bar's drawn unit (`bar_slots` 16ths)."""

    models: tuple[str, ...]
    weights: tuple[float, ...]
    bars: tuple[tuple[BassOnset, ...], ...]
    bar_slots: int

    def __post_init__(self) -> None:
        assert len(self.models) == len(self.weights) >= HULL_BLEND_K, (
            f"a leaping-bass hull is at least {HULL_BLEND_K} models, one weight each; got {self.models} / "
            f"{self.weights}")
        assert len(set(self.models)) == len(self.models), f"the hull repeats a model: {self.models}"
        assert len({model_work(m) for m in self.models}) >= 2, (
            f"the hull's models {self.models} are one work's: a hull spans at least two (the quote gate)")
        assert all(0.0 < w <= HULL_MAX_WEIGHT for w in self.weights), (
            f"every hull weight lies in (0, HULL_MAX_WEIGHT {HULL_MAX_WEIGHT}], got {self.weights}")
        assert abs(math.fsum(self.weights) - 1.0) <= RATE_SUM_TOLERANCE, f"the hull weights sum to 1: {self.weights}"
        assert type(self.bar_slots) is int and self.bar_slots > 0, f"bar_slots must be > 0, got {self.bar_slots!r}"
        assert self.bars, "a leaping-bass grammar draws at least one bar"
        for bar, unit in enumerate(self.bars, start=1):
            slots = [o.slot for o in unit]
            assert slots == sorted(set(slots)) and all(s < self.bar_slots for s in slots), (
                f"bar {bar}'s drawn unit must strike ascending distinct slots under {self.bar_slots}, got {slots}")

    def bar_unit(self, bar: int) -> tuple[BassOnset, ...]:
        """1-based *bar*'s drawn unit; a bar outside the draw is a planner fault, never an empty bar."""
        assert 1 <= bar <= len(self.bars), (
            f"bar {bar} was not drawn: the leaping-bass grammar covers bars 1-{len(self.bars)}; stamp it with the "
            f"piece's total_bars")
        return self.bars[bar - 1]
