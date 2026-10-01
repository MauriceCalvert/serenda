"""The line plan's KERNEL: the contract a line family implements, G over it, and the per-layer ordinal.

docs/Tier3_Design/figure_memory.md (FM) S4.1 "The kernel", S4.2 (G), S4.3 (L, whose protections name
the closed set in `line_kernel_types`) and S4.5 (M3 reuses it). The kernel is PART-AGNOSTIC: it takes
no FigurationSpec and imports no `realizer.spun_*` or `composition_model` module (tests/line_kernel_test.py
holds it to that, with fixtures it must reject). A family reaches it only through its ADAPTER (`LineAdapter`):
its pitch-independent onsets, its candidates after its hard filters, its ranker under a state, its
own D013 veto for G, and its protection keys -- the state-free keys (which prune L's candidates) and
the edge keys (the safety-prefix keys that read the previous note, tested on each transition).

G (`greedy_line`) is today's greedy choice restated: at each onset the first candidate in the family's
order, under G's own state, that the family's veto passes. L is `line_kernel_solve.plan_line`.
"""
from __future__ import annotations

from collections.abc import Hashable, Sequence
from dataclasses import dataclass
from fractions import Fraction
from typing import Any, Protocol

from planner.line_kernel_types import Mark, Place, Spelling


class LineAdapter(Protocol):
    """A line family as the kernel reads it (FM S4.1, S6). The window, the onset context and the ranker
    state are the family's own; the state is hashable (L keys its nodes on it)."""

    def onsets(self, *, window: Any) -> tuple[Fraction, ...]:
        """The window's onsets in time order, pitch-independent, so G and L share them."""

    def onset(self, *, window: Any, j: int, onsets: tuple[Fraction, ...]) -> Any:
        """The family's per-onset context for onset *j* of the window."""

    def place(self, *, onset: Any) -> Place:
        """The onset's pitch-independent place."""

    def candidates(self, *, onset: Any) -> tuple[int, ...]:
        """The positions the family's hard filters admit (band or chord-tone octaves, compass, own side)."""

    def midi(self, *, onset: Any, pos: int) -> int:
        """A position's natural MIDI pitch at the onset."""

    def ordered(self, *, onset: Any, state: Hashable) -> tuple[int, ...]:
        """Every candidate, ranked under *state*. A position's ordinal is its index here."""

    def start(self, *, window: Any, state: Hashable | None) -> Hashable:
        """The ranker state at the window's first onset. *state* None is a span's first window: reset."""

    def advance(self, *, state: Hashable, onset: Any, pos: int) -> Hashable:
        """The ranker state after *pos* sounds at the onset."""

    def free_marks(self, *, onset: Any, pos: int) -> tuple[Mark, ...]:
        """The candidate's state-free protection keys (names in FREE_KEYS)."""

    def edge_marks(self, *, onset: Any, state: Hashable, pos: int) -> tuple[Mark, ...]:
        """The candidate's safety-prefix keys that read the previous note (names in EDGE_KEYS)."""

    def vetoed(self, *, onset: Any, picks: tuple[tuple[Any, int], ...], pos: int) -> bool:
        """G's veto, the family's own seeded D013; *picks* are the span's earlier (onset, position)."""


@dataclass(frozen=True, eq=False)
class Layer:
    """One onset of a segment's chain with G's choice at it (FM S4.3: L's layers are G's onsets).
    `adapter` is None on a FIXED layer (a suspension or shadow note, never recomputed); `held` keeps the
    layer at G's note (a fixed layer, or the note a fixed shadow's octave joins); `resets` marks a span's
    first onset, where the ranker state resets; `state` is G's ranker state at the onset and `rank` its
    choice's index in the family's order under it. `midi` is G's NATURAL pitch; `sounds` is the pitch G's
    note SOUNDS in its span's joint spelling, which L's view reads (A.0 R33), and `spelling` what that speller can
    re-spell around the onset, which L's departures must leave alone (`Spelling`, A.0 R33b) -- both None until the
    caller spells G's surface, and L refuses a layer it cannot hear (`line_kernel_segment.prepare`). `breath` marks a
    layer held because it is a phrase breath's fixed point (`planner.phrase_breath_held.held_layers`, stage BR), so a
    residual it bars is named `breath`, not `fixed` (`line_kernel_cures.blocked_by`)."""
    adapter: LineAdapter | None
    window: Any
    onset: Any
    place: Place
    pick: int
    midi: int
    sounds: int | None
    spelling: Spelling | None
    state: Hashable | None
    rank: int
    resets: bool
    held: bool
    breath: bool = False


def where(place: Place) -> str:
    """The address an L030 refusal names (FM S4.2, S4.3)."""
    return f"second_voice v{place.part} bar {place.bar} onset {place.onset}"


def greedy_line(*, adapter: LineAdapter, windows: Sequence[Any]) -> tuple[Layer, ...]:
    """G over ONE span (FM S4.2): the ranker state resets at the span's first window and threads window to
    window; at each onset G takes the first candidate in the family's order that the family's veto passes.
    No clean candidate refuses (L030; today's #0278 assert), naming the onset."""
    assert windows, "greedy_line: a span with no chord window has no line to plan"
    layers: list[Layer] = []
    state: Hashable | None = None
    for window in windows:
        state = adapter.start(window=window, state=state)
        times: tuple[Fraction, ...] = adapter.onsets(window=window)
        assert times, f"greedy_line: a chord window with no onset ({window!r}) -- its family planned no note there"
        for j in range(len(times)):
            onset: Any = adapter.onset(window=window, j=j, onsets=times)
            place: Place = adapter.place(onset=onset)
            ranked: tuple[int, ...] = adapter.ordered(onset=onset, state=state)
            picks: tuple[tuple[Any, int], ...] = tuple((layer.onset, layer.pick) for layer in layers)
            rank: int | None = next((i for i, pos in enumerate(ranked)
                                     if not adapter.vetoed(onset=onset, picks=picks, pos=pos)), None)
            assert rank is not None, (
                f"G: every one of the {len(ranked)} ranked candidates is vetoed at {where(place)} -- the window "
                f"has no parallel-free choice; widen the family's candidates or re-seat it (L030, #0278)")
            pos: int = ranked[rank]
            layers.append(Layer(adapter=adapter, window=window, onset=onset, place=place, pick=pos,
                                midi=adapter.midi(onset=onset, pos=pos), sounds=None, spelling=None, state=state,
                                rank=rank, resets=not layers, held=False))
            state = adapter.advance(state=state, onset=onset, pos=pos)
    return tuple(layers)


def fixed_layer(*, place: Place, pick: int, midi: int) -> Layer:
    """A one-candidate layer holding G's note where L never recomputes (FM S4.3 "Fixed layers"), unspelled."""
    return Layer(adapter=None, window=None, onset=None, place=place, pick=pick, midi=midi, sounds=None, spelling=None,
                 state=None, rank=0, resets=True, held=True)


def ordinals(keys: Sequence[tuple[int, int]]) -> tuple[int, ...]:
    """The per-layer ordinal (FM S4.3, objective 3): each node's (parent's ordinal, its choice's rank in
    the family's full order) dense-ranked. Lexicographic in time, so two nodes' ordinals compare their
    lines at the first onset where they differ, each ranked under its own line's state."""
    assert len(set(keys)) == len(keys), "ordinals: two nodes share a parent and a rank, so they are one node"
    order: dict[tuple[int, int], int] = {key: i for i, key in enumerate(sorted(keys))}
    return tuple(order[key] for key in keys)
