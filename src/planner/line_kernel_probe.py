"""One MOVE of L's line, judged as L's solve judges it (docs/Tier3_Design/figure_memory.md S3.5 `Residual`, S4.3,
S7.5): the provenance's probe (`line_kernel_cures`), which names why a member L keeps stands.

A move puts ONE line note of L's line on another candidate its family's hard filters admit, every other note as L
planned it. It is judged by exactly the tests L's solve applies, on the line it makes (its SOUNDING pitches, A.0 R33),
and named by the first it fails in `LINE_BLOCKS`' order:
- `spelling`: the move is not spelling-neutral (`spelling_neutral`, A.0 R33b: the speller could re-spell the
  candidate, G's note or a neighbour), so it is no departure: the solve's pruning;
- the state-free keys against G's note (c1, c2, the prefix's state-free keys, the lane, the owed root) and the apex
  (item 7): the solve's pruning;
- the edge keys (`prefix`) under the ranker state the move leaves, at the moved note and at every later one until the
  state rejoins L's: the solve's edges;
- the quality tones G states in the window (item 6);
- every relational unit reading the moved note (D013, items 8-12) that forms an instance reading a departure;
- the domain D_d, where one is given (A.0 R23): more departures in reach at a transition than d.

A move that passes every test is a `trade`: L's objective declined it, so it costs at least as many members (at as
many, at least as many changes) as L, which is ASSERTED -- a move that lowered L's objective would refute L's
optimality, or this probe's reading of L's tests (L030).
"""
from collections.abc import Callable, Hashable, Sequence
from dataclasses import dataclass

from common.constants_piece import PIECE_OCTAVE_SEMITONES
from common.constants_texture import LINE_BLOCKS
from planner.line_kernel import Layer, where
from planner.line_kernel_edge import Carried, carry, class_charge, ranker
from planner.line_kernel_segment import Prepared
from planner.line_kernel_types import no_worse, spelling_neutral


@dataclass(frozen=True)
class Solved:
    """L's line as the probe reads it: its position, natural pitch and SOUNDING pitch per layer, the ranker state each
    layer was judged under, the layers where it departs from G, and its CLASS total (the constant members included)."""
    picks: tuple[int, ...]
    midis: tuple[int, ...]
    sounds: tuple[int, ...]
    entry: tuple[Hashable | None, ...]
    departed: frozenset[int]
    members: int


def solved(*, prep: Prepared, picks: Sequence[int], midis: Sequence[int], members: int) -> Solved:
    """L's line with the ranker state at each layer, threaded as the solve threads it (`ranker`, `advance`), and each
    pick's sounding pitch (`Prepared.sounds`)."""
    entry: list[Hashable | None] = []
    after: Hashable | None = None
    for m, pick in enumerate(picks):
        entry.append(ranker(prep, m, after))
        layer: Layer = prep.layers[m]
        after = None if layer.adapter is None else layer.adapter.advance(state=entry[-1], onset=layer.onset, pos=pick)
    return Solved(picks=tuple(picks), midis=tuple(midis), entry=tuple(entry), members=members,
                  sounds=tuple(prep.sounds[m][pick] for m, pick in enumerate(picks)),
                  departed=frozenset(m for m, pick in enumerate(picks) if pick != prep.layers[m].pick))


def movable(layer: Layer) -> bool:
    """Whether L may move the layer's note: not a fixed layer, and not the note a fixed shadow's octave joins."""
    return layer.adapter is not None and not layer.held


def heard(prep: Prepared, j: int, pos: int) -> int:
    """The pitch layer *j*'s note SOUNDS at position *pos*: G's note at its `sounds`, any other at its natural pitch
    (a spelling-neutral move sounds it; any other the probe names `spelling` first)."""
    layer: Layer = prep.layers[j]
    return layer.sounds if pos == layer.pick else layer.adapter.midi(onset=layer.onset, pos=pos)


def moved(line: Solved, j: int, pitch: int) -> Callable[[int], int]:
    """A slot's SOUNDING pitch on the line with layer *j* moved to *pitch*."""
    return lambda s: s if s >= 0 else pitch if ~s == j else line.sounds[~s]


def _free(prep: Prepared, j: int, pos: int, pitch: int) -> set[str]:
    """The pruning's refusals: a move the speller could re-spell around (`spelling`, A.0 R33b), the state-free keys
    worse than G's note's, key by key, and the apex."""
    layer: Layer = prep.layers[j]
    ref, mine = (layer.adapter.free_marks(onset=layer.onset, pos=p) for p in (layer.pick, pos))
    assert [m.name for m in mine] == [r.name for r in ref], f"{where(layer.place)}: the free keys are not one row"
    worse: set[str] = {m.name for m, r in zip(mine, ref) if not no_worse(mine=(m,), ref=(r,))}
    neutral: bool = spelling_neutral(spelling=layer.spelling, g=layer.midi, midi=pitch)
    return worse | ({"apex"} if not prep.allows[j](pitch) else set()) | (set() if neutral else {"spelling"})


def _edge_worse(prep: Prepared, line: Solved, j: int, pos: int) -> bool:
    """Whether an edge key is worse than G's, at the moved note or at a later one until the state rejoins L's."""
    layer: Layer = prep.layers[j]
    if not no_worse(mine=layer.adapter.edge_marks(onset=layer.onset, state=line.entry[j], pos=pos), ref=prep.g_edge[j]):
        return True
    after: Hashable | None = layer.adapter.advance(state=line.entry[j], onset=layer.onset, pos=pos)
    for k in range(j + 1, len(prep.layers)):
        state: Hashable | None = ranker(prep, k, after)
        if state == line.entry[k]:
            return False
        lay: Layer = prep.layers[k]
        if not no_worse(mine=lay.adapter.edge_marks(onset=lay.onset, state=state, pos=line.picks[k]),
                        ref=prep.g_edge[k]):
            return True
        after = lay.adapter.advance(state=state, onset=lay.onset, pos=line.picks[k])
    return False


def _short(prep: Prepared, line: Solved, j: int, pitch: int) -> bool:
    """Item 6: the moved note's window closes short of a quality tone G states there."""
    lo, hi = j, j
    while not prep.opens[lo]:
        lo -= 1
    while not prep.closes[hi]:
        hi += 1
    pcs: set[int] = {(pitch if k == j else line.midis[k]) % PIECE_OCTAVE_SEMITONES  # lawcheck: L028 midi -> pitch class
                     for k in range(lo, hi + 1)}
    return not prep.wants[j] <= pcs


def _outside(prep: Prepared, picks: Sequence[int], midis: Sequence[int], domain: int) -> bool:
    """The domain D_d: a transition of the moved line reads more than *domain* departures."""
    carried: Carried = ()
    for m, pick in enumerate(picks):
        departs: bool = pick != prep.layers[m].pick
        if len(carried) + departs > domain:
            return True
        carried = carry(prep, m, carried, departs, midis[m])
    return False


def named(prep: Prepared, line: Solved, j: int, pos: int, domain: int | None) -> str:
    """The first test the line with layer *j* moved to *pos* fails, in `LINE_BLOCKS`' order; `trade` if none."""
    pitch: int = prep.layers[j].adapter.midi(onset=prep.layers[j].onset, pos=pos)
    departed: frozenset[int] = line.departed - {j} if pos == prep.layers[j].pick else line.departed | {j}
    at: Callable[[int], int] = moved(line, j, heard(prep, j, pos))
    picks = (*line.picks[:j], pos, *line.picks[j + 1:])
    midis = (*line.midis[:j], pitch, *line.midis[j + 1:])
    names: set[str] = _free(prep, j, pos, pitch) | {kind for kind, slots, test in prep.reads[j] if any(
        s < 0 and ~s in departed for s in slots) and test(tuple(at(s) for s in slots))}
    names |= ({"prefix"} if _edge_worse(prep, line, j, pos) else set()) | (
        {"quality"} if _short(prep, line, j, pitch) else set())
    names |= {"domain"} if domain is not None and _outside(prep, picks, midis, domain) else set()
    if names:
        return min(names, key=LINE_BLOCKS.index)
    members: int = prep.constant + sum(class_charge(prep.arrivals[m], at) for m in range(len(prep.layers)))
    assert (members, len(departed)) >= (line.members, len(line.departed)), (
        f"L's provenance: moving {where(prep.layers[j].place)} to {pitch} passes every protection and leaves "
        f"{members} members over {len(departed)} changes, below L's {line.members} over {len(line.departed)} -- L is "
        f"not optimal, or the probe misreads its tests (L030: refused, never repaired)")
    return "trade"
