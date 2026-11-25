"""The praeludium's drawn BASS (design_c3.md S6.4; design C, `output/nvoice_parts/bass/design_c.md`): the per-piece
leaping-bass grammar, resolved in the planner and carried to the executor.

A fixed-division piece's bass (2/4, 3/4, 4/4, and 9/8 by the operator's floor ruling of 2026-11-25; 6/8 and 12/8 stay
under the hull floor) no longer strikes BWV 850's leap a beat:
the planner draws a HULL of `HULL_BLEND_K` Bach bass models (every keyboard prelude-type movement whose bass runs
slower than a running figure, mined by `tools/mine_leapbass_bar_rhythm.py`), weighted by bounded simplex weights, then
per RUN of contiguous leaping-bass bars ONE model, each bar one of its units -- its onsets on the 16th grid, each with
its `detached` flag and its CONTOUR, the move in semitones from the model's previous bass onset -- the previous bar's
rhythm restated at the model's own rate. The draw is the planner's (A005, `planner.leapbass_rhythm`); the executor
reads the result off the `FigurationSpec` as plain domain data and never imports the planner (A009), exactly as
`common.peer_grammar.PeerBarGrammar`.

`bars[b - 1]` is 1-based bar b's drawn unit; `bar_unit(b)` reads it and refuses a bar no run covers (a bar outside
every run is never drawn, so its empty unit could not be told from a Bach bar whose bass holds).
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
class BassRun:
    """One run of contiguous leaping-bass bars: its first bar (1-based), its length, and the ONE hull model it draws."""

    start: int
    bars: int
    model: str

    def __post_init__(self) -> None:
        assert type(self.start) is int and self.start >= 1 and type(self.bars) is int and self.bars >= 1, (
            f"a bass run starts at a bar >= 1 and lasts >= 1 bar, got start={self.start!r} bars={self.bars!r}")
        model_work(self.model)


@dataclass(frozen=True)
class LeapBassGrammar:
    """One piece's drawn bass: the hull's models and weights, each bar's drawn unit (`bar_slots` 16ths), and the runs
    that drew them (disjoint, in bar order, each one hull model's)."""

    models: tuple[str, ...]
    weights: tuple[float, ...]
    bars: tuple[tuple[BassOnset, ...], ...]
    bar_slots: int
    runs: tuple[BassRun, ...]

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
        assert self.runs, "a leaping-bass grammar draws at least one run"
        ends: int = 0
        for run in self.runs:
            assert run.model in self.models, f"the run at bar {run.start} draws {run.model}, not a hull model {self.models}"
            assert run.start > ends and run.start + run.bars - 1 <= len(self.bars), (
                f"the runs must be disjoint, in bar order, inside the {len(self.bars)} drawn bars; got {self.runs}")
            ends = run.start + run.bars - 1

    def bar_unit(self, bar: int) -> tuple[BassOnset, ...]:
        """1-based *bar*'s drawn unit; a bar no run covers is a planner fault, never an empty bar."""
        assert any(r.start <= bar < r.start + r.bars for r in self.runs), (
            f"bar {bar} was not drawn: the leaping-bass grammar's runs cover bars "
            f"{[(r.start, r.start + r.bars - 1) for r in self.runs]}; a leaping-bass span outside every run means "
            f"`planner.leapbass_rhythm.bass_runs` and the spans disagree")
        return self.bars[bar - 1]
