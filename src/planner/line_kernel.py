"""The line plan's KERNEL: the contract a line family implements, and G over it.

docs/Tier3_Design/figure_memory.md (FM) S4.1 "The kernel" and S4.2 (G). The kernel is PART-AGNOSTIC: it takes no
FigurationSpec and imports no `realizer.spun_*` or `composition_model` module (tests/line_kernel_test.py holds it to
that, with fixtures it must reject). A family reaches it only through its ADAPTER (`LineAdapter`): its
pitch-independent onsets, its candidates after its hard filters, its ranker under a state, its hard veto and its
FAULT test for G.

G (`greedy_line`) is today's greedy choice restated: at each onset the first candidate in the family's order, under G's
own state, that the family's veto passes and that writes no warning-kind fault (`faulted`: a D013, a metric member);
where every unvetoed candidate writes one, the first of them (out of the rut, 2026-10-07: a checker WARNING is a cost,
here a rank, never a refusal). (L, the priced line solve over G that this kernel also served, was DELETED
2026-10-07 -- survey_2026-10-07_constraints S4, his answer 8: one departure in the whole Q1.)
"""
from __future__ import annotations

from collections.abc import Hashable, Sequence
from dataclasses import dataclass
from fractions import Fraction
from typing import Any, Protocol

from planner.line_kernel_types import Place


class LineAdapter(Protocol):
    """A line family as the kernel reads it (FM S4.1, S6). The window, the onset context and the ranker
    state are the family's own."""

    def onsets(self, *, window: Any) -> tuple[Fraction, ...]:
        """The window's onsets in time order, pitch-independent."""

    def onset(self, *, window: Any, j: int, onsets: tuple[Fraction, ...]) -> Any:
        """The family's per-onset context for onset *j* of the window."""

    def place(self, *, onset: Any) -> Place:
        """The onset's pitch-independent place."""

    def candidates(self, *, onset: Any) -> tuple[int, ...]:
        """The positions the family's hard filters admit (band or chord-tone octaves, compass, own side)."""

    def midi(self, *, onset: Any, pos: int) -> int:
        """A position's natural MIDI pitch at the onset."""

    def ordered(self, *, onset: Any, state: Hashable) -> tuple[int, ...]:
        """Every candidate, ranked under *state*."""

    def start(self, *, window: Any, state: Hashable | None) -> Hashable:
        """The ranker state at the window's first onset. *state* None is a span's first window: reset."""

    def advance(self, *, state: Hashable, onset: Any, pos: int) -> Hashable:
        """The ranker state after *pos* sounds at the onset."""

    def vetoed(self, *, onset: Any, picks: tuple[tuple[Any, int], ...], pos: int) -> bool:
        """G's HARD veto (a breath's role rules); *picks* are the span's earlier (onset, position)."""

    def faulted(self, *, onset: Any, picks: tuple[tuple[Any, int], ...], pos: int) -> bool:
        """Whether *pos* writes a checker WARNING kind the family reads (its own seeded D013, a carried breath note's
        metric member): ranked after every clean candidate, never refused."""


@dataclass(frozen=True, eq=False)
class Layer:
    """One onset of G's walk with G's choice at it: the family's adapter, the window and the onset context, its
    pitch-independent place, the chosen position and its natural MIDI pitch, and G's ranker state at the onset."""
    adapter: LineAdapter
    window: Any
    onset: Any
    place: Place
    pick: int
    midi: int
    state: Hashable


def where(place: Place) -> str:
    """The address an L030 refusal names (FM S4.2)."""
    return f"second_voice v{place.part} bar {place.bar} onset {place.onset}"


def greedy_line(*, adapter: LineAdapter, windows: Sequence[Any]) -> tuple[Layer, ...]:
    """G over ONE span (FM S4.2): the ranker state resets at the span's first window and threads window to
    window; at each onset G takes the first candidate in the family's order that the family's veto passes and that
    writes no fault, else the first the veto passes. A veto on every candidate refuses (L030), naming the onset."""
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
            open_: list[int] = [p for p in ranked if not adapter.vetoed(onset=onset, picks=picks, pos=p)]
            assert open_, (
                f"G: every one of the {len(ranked)} ranked candidates is vetoed at {where(place)} -- the breath's "
                f"roles leave the window no choice; widen the family's candidates or re-seat it (L030, #0278)")
            pos: int = next((p for p in open_ if not adapter.faulted(onset=onset, picks=picks, pos=p)), open_[0])
            layers.append(Layer(adapter=adapter, window=window, onset=onset, place=place, pick=pos,
                                midi=adapter.midi(onset=onset, pos=pos), state=state))
            state = adapter.advance(state=state, onset=onset, pos=pos)
    return tuple(layers)
