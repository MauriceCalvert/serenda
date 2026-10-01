"""The PLANNER's figure ENTRY programme (docs/Tier3_Design/praeludium_figure_entry.md): for every whole spun bar of a
voice-led texture, which chord member the running figure opens on and which leash-admitted octave it sits in,
chosen over the piece so the figure crosses each barline by the smallest move.

The rotation opens every bar on its third at the register trajectory's octave, so a figure that restates one cell
per chord crosses the barline wherever the chord's third happens to sit: over 20 motion preludes of the corpus the
figure crosses by at most 2 semitones on 51% of barlines and by 8 or more on 16%; ours did 21% and 40%. A pattern
prelude arpeggiates a VOICE-LED chord line, and this is that line's entry.

The programme sees each bar as its CANDIDATES alone -- the raw figure (relief applied, no snap, no weave) each
admitted entry would build, computed by the caller on the realizer's own geometry -- and chooses by a dynamic
programme whose state is the last TWO bars' entries:

  * the COST is the barline moves between consecutive bars (the last raw note to the next bar's first); the third
    over the fifth and the trajectory's octave over a shifted one are tie-breaks, at 1 : 0.01 : 0.001;
  * a FIFTH never follows a fifth across a barline: the ear-approved prototype forbade it, after the fifth opening's
    runs brought the faults Bob named in the reads that stopped the first attempt;
  * no entry may close a HARD literal loop over the last three bars' raw figures (the checker's own scanner): the
    entry that steps across every barline can restate the bar before it;
  * a FREE bar (one a phrase breath frees, stage BR: `planner.spun_runner_entry.free_bars`) joins nothing across its
    barline: no barline move, no fifth-after-fifth, no loop window there -- its tie-breaks alone choose.

Deterministic (A005): integer costs, ties to the earlier candidate in the caller's order.
"""
from dataclasses import dataclass

from checker.repetition import find_loops_in_notes
from common.domain_figure_entry import FigureEntry
from common.domain_note import Note

# The member an upper figure opens on unless the plan chooses otherwise (`realizer.spun_cell`'s third); every other
# member pays the member tie-break.
_THIRD: int = 2
_FIFTH: int = 4
# The cost weights, one barline semitone against the two tie-breaks (1 : 0.01 : 0.001, the prototype's own).
_BARLINE_WEIGHT: int = 1000
_MEMBER_TIE: int = 10
_SHIFT_TIE: int = 1
# The literal-loop window: this bar and the two before it.
_LOOP_BARS: int = 3

_State = tuple[int | None, int]                 # (the previous bar's candidate index, this bar's)
_Layer = dict[_State, tuple[int, _State | None]]  # state -> (cost so far, the previous bar's state it extends)


@dataclass(frozen=True)
class EntryBar:
    """One whole spun bar the plan chooses for: its absolute bar and every admitted entry with the raw figure it
    builds, sorted by onset, in the caller's candidate order (the tie order). A *free* bar enters after a phrase
    breath (stage BR, `planner.spun_runner_entry.free_bars`): its barline is an UNPRICED transition -- no barline
    move, no fifth-after-fifth, no loop window across it -- "a resting hand repositions free"."""
    bar: int
    candidates: tuple[tuple[FigureEntry, tuple[Note, ...]], ...]
    free: bool = False

    def __post_init__(self) -> None:
        assert self.candidates and all(notes for _e, notes in self.candidates), (
            f"bar {self.bar}: the entry plan was handed no candidate, or a candidate with no note -- the caller "
            f"admits the trajectory's own octave, whose figure the render builds; fix the candidate geometry")


def plan_figure_entries(*, bars: list[EntryBar], metre: tuple[int, int]) -> dict[int, FigureEntry]:
    """The chosen entry of every bar in *bars* (ascending absolute bars), keyed by bar."""
    assert bars and all(a.bar < b.bar for a, b in zip(bars, bars[1:])), (
        f"the entry plan reads bars in ascending order, one row each; got {[b.bar for b in bars]}")
    layers: list[_Layer] = [{(None, k): (_tie(entry), None) for k, (entry, _n) in enumerate(bars[0].candidates)}]
    for i in range(1, len(bars)):
        layers.append(_next_layer(bars=bars, i=i, prior=layers[-1], metre=metre))
    state: _State = min(layers[-1], key=lambda s: layers[-1][s][0])
    path: list[int] = [state[1]]
    for layer in reversed(layers[1:]):
        state = layer[state][1]
        path.append(state[1])
    return {row.bar: row.candidates[k][0] for row, k in zip(bars, reversed(path))}


def _next_layer(*, bars: list[EntryBar], i: int, prior: _Layer, metre: tuple[int, int]) -> _Layer:
    """Bar *i*'s states: every candidate extending every state of the bar before, where the two bars' barline and
    the loop window over up to three joined bars admit it; each state keeps its cheapest extension. A free bar's
    barline joins nothing: it is priced, and admits, as a gap -- and so the bar after it never reads back across
    it (its loop window starts at the free bar: the figure before the breath no longer sounds into it)."""
    here, before = bars[i], bars[i - 1]
    joined: bool = here.bar == before.bar + 1 and not here.free
    deeper: bool = joined and not before.free and i >= 2 and before.bar == bars[i - 2].bar + 1
    layer: _Layer = {}
    for (pp, p), (c0, _b) in prior.items():
        p_entry, p_notes = before.candidates[p]
        earlier: tuple[tuple[Note, ...], ...] = (
            ((bars[i - 2].candidates[pp][1],) if deeper and pp is not None else ()) + ((p_notes,) if joined else ()))
        for k, (entry, notes) in enumerate(here.candidates):
            if joined and entry.member == _FIFTH and p_entry.member == _FIFTH:
                continue
            if earlier and _loops(window=(*earlier, notes), metre=metre):
                continue
            c: int = c0 + (_BARLINE_WEIGHT * abs(notes[0].pitch - p_notes[-1].pitch) if joined else 0) + _tie(entry)
            if (p, k) not in layer or c < layer[(p, k)][0]:
                layer[(p, k)] = (c, (pp, p))
    assert layer, (
        f"bar {here.bar}: every entry either follows a fifth with a fifth or closes a literal loop over the last "
        f"{_LOOP_BARS} bars -- the figure has no voice-led entry here; the cell and the harmony leave it none")
    return layer


def _tie(entry: FigureEntry) -> int:
    return (0 if entry.member == _THIRD else _MEMBER_TIE) + (_SHIFT_TIE if entry.shift else 0)


def _loops(*, window: tuple[tuple[Note, ...], ...], metre: tuple[int, int]) -> bool:
    """Whether these consecutive bars' raw figures hold a HARD literal loop (`checker.repetition`'s own scanner)."""
    return bool(find_loops_in_notes([n for bar in window for n in bar], metre, hard=True))
