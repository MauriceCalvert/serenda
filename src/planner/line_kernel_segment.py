"""L's segment, prepared once before the solve (docs/Tier3_Design/figure_memory.md S4.3).

Everything here is pitch-independent of L or fixed by G:
- the units the checker's walks find on G's surface (`line_kernel_view`), each CHARGED to the latest line
  layer among its notes (S4.3 "Instances": an instance is charged to its latest second-voice onset), with
  its notes as SLOTS -- a fixed note's pitch (>= 0), or `~j` for line layer j (< 0) -- so an edge
  substitutes the candidate pitches into units found once. Every pitch a unit's test reads is a SOUNDING one
  (A.0 R33): the fixed notes as the caller spelled them, G's note at its `sounds`, and a departure at its natural
  pitch, which it sounds because it is spelling-neutral;
- `need`: the last layer whose units read each layer, which is how long L must remember a departure there
  (S4.3 "The state": the history notes, stated exactly);
- the candidates PRUNED to those at least as clean as G's note on every state-free protection (S4.3
  "Candidates, pruned (exact)"), the apex (item 7) included, G's note first -- and to the SPELLING-NEUTRAL departures
  (`spelling_neutral` on the caller's `Layer.spelling`, A.0 R33b: this pruning is the filter's one home), none where
  the speller could re-spell around G's own note;
- per candidate its natural pitch (`midis`: the planned note, and the onset-local protections' reading) and its
  sounding one (`sounds`: what the units read);
- G's edge keys under G's state, the window flags, and the quality tones G states per window (item 6);
- for the provenance (`line_kernel_probe`, `line_kernel_cures`): each layer's apex test, every relational unit
  READING each layer with its kind, and each class arrival's grid pairs by arrival.
"""
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass

from common.domain import Note
from planner.line_kernel import Layer, where
from planner.line_kernel_types import EDGE_KEYS, FREE_KEYS, Mark, no_worse, spelling_neutral
from planner.line_kernel_part_units import line_marks
from planner.line_kernel_view import Arrival, NoteId, Pitches, Unit, surface, surface_units
from planner.line_kernel_windows import window_facts, windows

# One unit as the solve reads it: its slots and its test.
Check = tuple[tuple[int, ...], Callable[[Pitches], bool]]
# One relational unit as the provenance reads it: its kind (the protection it is), its slots and its test.
Reading = tuple[str, tuple[int, ...], Callable[[Pitches], bool]]


@dataclass(frozen=True)
class Prepared:
    """One segment, ready to solve; every tuple is per layer. `g_sounds` is G's sounding pitch."""
    layers: tuple[Layer, ...]
    g_sounds: tuple[int, ...]
    cands: tuple[tuple[int, ...], ...]
    midis: tuple[Mapping[int, int], ...]
    sounds: tuple[Mapping[int, int], ...]
    g_edge: tuple[tuple[Mark, ...], ...]
    opens: tuple[bool, ...]
    closes: tuple[bool, ...]
    wants: tuple[frozenset[int], ...]
    units: tuple[tuple[Check, ...], ...]
    arrivals: tuple[tuple[tuple[Check, ...], ...], ...]
    need: tuple[int, ...]
    constant: int
    allows: tuple[Callable[[int], bool], ...]
    reads: tuple[tuple[Reading, ...], ...]
    arrival_of: Mapping[Arrival, tuple[Check, ...]]


def _slots(notes: Sequence[Note], index: Mapping[NoteId, int]) -> tuple[int, ...]:
    return tuple(~index[(n.voice, n.onset)] if (n.voice, n.onset) in index else n.pitch for n in notes)


def _charge(groups: Sequence[Sequence[Unit]], index: Mapping[NoteId, int], count: int
            ) -> tuple[list[list[tuple[Check, ...]]], list[int], int]:
    """Each group of units charged to its latest line layer, `need` raised over its layers. A group no
    line note forms is the same on every line: its members are counted once, as the constant."""
    charged: list[list[tuple[Check, ...]]] = [[] for _ in range(count)]
    need: list[int] = list(range(count))
    constant: int = 0
    for group in groups:
        checks: tuple[Check, ...] = tuple((_slots(unit.notes, index), unit.test) for unit in group)
        lines: set[int] = {~s for slots, _test in checks for s in slots if s < 0}
        if not lines:
            constant += any(test(slots) for slots, test in checks)
            continue
        charged[max(lines)].append(checks)
        for j in lines:
            need[j] = max(need[j], max(lines))
    return charged, need, constant


def _reads(units: Sequence[Unit], index: Mapping[NoteId, int], count: int) -> tuple[tuple[Reading, ...], ...]:
    """Per layer, every relational unit one of whose notes it is, with its kind."""
    reads: list[list[Reading]] = [[] for _ in range(count)]
    for unit in units:
        slots: tuple[int, ...] = _slots(unit.notes, index)
        for j in {~s for s in slots if s < 0}:
            reads[j].append((unit.kind, slots, unit.test))
    return tuple(tuple(row) for row in reads)


def _pruned(layer: Layer, allows: Callable[[int], bool]) -> tuple[int, ...]:
    """G's note, then every SPELLING-NEUTRAL departure at least as clean on every state-free protection (FM S4.3;
    A.0 R33b, `spelling_neutral` on the caller's `Layer.spelling`) -- none where the speller could re-spell around G's
    own note: L keeps it there."""
    if layer.held or layer.adapter is None:
        return (layer.pick,)
    adapter = layer.adapter
    ref: tuple[Mark, ...] = adapter.free_marks(onset=layer.onset, pos=layer.pick)
    assert all(mark.name in FREE_KEYS for mark in ref), f"free keys {[m.name for m in ref]} outside {sorted(FREE_KEYS)}"
    cands: tuple[int, ...] = adapter.candidates(onset=layer.onset)
    assert layer.pick in cands and adapter.midi(onset=layer.onset, pos=layer.pick) == layer.midi, (
        f"layer at {layer.place.onset}: G's note {layer.pick} is not the family's own candidate at its pitch")
    return (layer.pick, *(c for c in cands if c != layer.pick
                          and spelling_neutral(spelling=layer.spelling, g=layer.midi,
                                               midi=adapter.midi(onset=layer.onset, pos=c))
                          and allows(adapter.midi(onset=layer.onset, pos=c))
                          and no_worse(mine=adapter.free_marks(onset=layer.onset, pos=c), ref=ref)))


def _pitches(layer: Layer, cands: tuple[int, ...]) -> dict[int, int]:
    midis: dict[int, int] = ({layer.pick: layer.midi} if layer.adapter is None
                             else {c: layer.adapter.midi(onset=layer.onset, pos=c) for c in cands})
    assert len(set(midis.values())) == len(midis), f"layer at {layer.place.onset}: two candidates share a pitch"
    return midis


def _g_edge(layer: Layer) -> tuple[Mark, ...]:
    if layer.adapter is None:
        return ()
    marks: tuple[Mark, ...] = layer.adapter.edge_marks(onset=layer.onset, state=layer.state, pos=layer.pick)
    assert all(mark.name in EDGE_KEYS for mark in marks), (
        f"edge keys {[m.name for m in marks]} outside {sorted(EDGE_KEYS)}")
    return marks


def prepare(*, layers: Sequence[Layer], fixed: Mapping[int, Sequence[Note]], metre: tuple[int, int]) -> Prepared:
    """One segment's pitch-independent structure, read on G's SOUNDING surface by the checker's walks: *fixed* is
    the notes in view as they sound, and every layer carries G's sounding pitch (A.0 R33)."""
    assert layers, "a segment with no onset has no line to plan"
    assert all(lay.sounds is not None and lay.spelling is not None for lay in layers), (
        f"L judges the SOUNDING surface (A.0 R33), and G's note at "
        f"{[where(lay.place) for lay in layers if lay.sounds is None or lay.spelling is None][:3]} has no sounding "
        f"pitch or speller facts: spell G's surface (the span's joint spelling) into each layer's `sounds`, and its "
        f"first pass into its `spelling` (A.0 R33b), before the solve")
    groups: list[list[int]] = windows(layers)
    index: dict[NoteId, int] = {(lay.place.part, lay.place.onset): j for j, lay in enumerate(layers)}
    notes: dict[int, list[Note]] = surface(layers=layers, fixed=fixed, midis=[lay.sounds for lay in layers])
    units, keyed = surface_units(notes=notes, lines=frozenset(p for p, _o in index), marks=line_marks(layers),
                                 metre=metre)
    by_arrival: dict[Arrival, list[Unit]] = {}
    for key, unit in keyed:
        by_arrival.setdefault(key, []).append(unit)
    relational, need_u, _fixed = _charge([[unit] for unit in units], index, len(layers))
    arrivals, need_a, constant = _charge(list(by_arrival.values()), index, len(layers))
    allows, wants = window_facts(layers, groups)
    cands: tuple[tuple[int, ...], ...] = tuple(_pruned(lay, allows[j]) for j, lay in enumerate(layers))
    firsts, lasts = {g[0] for g in groups}, {g[-1] for g in groups}
    midis: tuple[dict[int, int], ...] = tuple(_pitches(lay, cands[j]) for j, lay in enumerate(layers))
    # Each candidate's SOUNDING pitch: G's note as its span's spelling sounds it, a departure its natural pitch (it is
    # spelling-neutral, `_pruned`).
    return Prepared(layers=tuple(layers), g_sounds=tuple(lay.sounds for lay in layers), cands=cands, midis=midis,
                    sounds=tuple({c: lay.sounds if c == lay.pick else m for c, m in midis[j].items()}
                                 for j, lay in enumerate(layers)),
                    g_edge=tuple(_g_edge(lay) for lay in layers),
                    opens=tuple(j in firsts for j in range(len(layers))),
                    closes=tuple(j in lasts for j in range(len(layers))), wants=tuple(wants),
                    units=tuple(tuple(group[0] for group in row) for row in relational),
                    arrivals=tuple(tuple(row) for row in arrivals),
                    need=tuple(max(u, a) for u, a in zip(need_u, need_a)), constant=constant, allows=tuple(allows),
                    reads=_reads(units, index, len(layers)),
                    arrival_of={key: tuple((_slots(u.notes, index), u.test) for u in group)
                                for key, group in by_arrival.items()})
