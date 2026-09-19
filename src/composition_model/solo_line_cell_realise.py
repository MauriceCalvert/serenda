"""Drawing one CELL's notes (S4d, `docs/Tier3_Design/cello_prelude.md` section 12).

`solo_line_cell_weights` says what every realisation of a shape between two notes is worth, in total;
this module draws one of them. The cell is constrained at BOTH ends -- the seam before it chose its
first note, the chain after it chose its last, and the bar says which of its two anchors this cell is the
one to sound -- so the draw is the same exact conditioned sampling the rest of this Form uses: a backward
pass inside the cell gives, per slot and state, the weight of finishing the cell as asked, and the forward
draw takes each note in proportion to its own weight times that.

Positions are diatonic steps from the bar's anchor to its roof throughout, and the state carries the same
two-bit MASK the transfer pass carries, so a cell asked to sound the bass, or to reach the roof, or both,
draws only from realisations that do. Nothing here reads a model piece, a template or a Bach tile.
"""
from __future__ import annotations

import functools

from composition_model.solo_line_cell_tables import CellTables
from composition_model.solo_line_cell_weights import (MASKS, NEITHER, shape_total, tone_weight,
                                                      touching)
from composition_model.solo_line_draw import pick
from composition_model.solo_line_shape import Shape
from rng import RngSource


def realise(*, tables: CellTables, shape: Shape, height: int, root_offset: int, first: int, last: int,
            mask: int, rng: RngSource,
            avoid: tuple[int, ...] | None = None) -> tuple[int, ...]:
    """One realisation of `shape` from position `first` to position `last`, drawn in proportion to weight.

    `mask` picks which of the four masses to draw from: the realisations that sound the bar's bass along
    the way, or reach its roof, or both, or neither. `avoid` is one realisation this cell may not be --
    the cell before it, where the law forbids a repeat -- and it is removed EXACTLY: the weight of
    finishing along it is subtracted from whichever option continues along it, so every other realisation
    keeps its own share and nothing is retried."""
    assert mask in MASKS, f"a cell asked for mask {mask}, not one of {MASKS}"
    onward = reaching(tables, shape, height, root_offset, last, mask)
    barred = _barred(tables=tables, shape=shape, root_offset=root_offset, avoid=avoid, last=last)
    bit = touching(first, NEITHER, height)
    assert surviving(tables=tables, shape=shape, height=height, root_offset=root_offset, first=first,
                     last=last, mask=mask, avoid=avoid) > 0, (
        f"no realisation of {shape.profile} joins position {first} to {last} inside 0..{height} while "
        f"leaving the bar in mask {mask}; the chain offered an unreachable pair")
    found = [first]
    on_barred = bool(barred) and avoid[0] == first
    for slot, token in enumerate(shape.profile):
        here = found[-1]
        live = []
        for size, share in tables.size_table(token):
            landing = here + size
            if not 0 <= landing <= height:
                continue
            gain = share * tone_weight(tables=tables, token=token, position=landing,
                                       root_offset=root_offset)
            weight = gain * onward[slot + 1][(landing, touching(landing, bit, height))]
            if on_barred and landing == avoid[slot + 1]:
                weight -= gain * barred[slot + 1]
            if weight > 0:
                live.append((weight, landing))
        assert live, f"the backward pass promised a realisation the forward draw cannot continue at slot {slot}"
        found.append(pick(options=live, rng=rng))
        on_barred = on_barred and found[-1] == avoid[slot + 1]
        bit = touching(found[-1], bit, height)
    assert found[-1] == last and bit == mask, (
        f"a realisation ended at {found[-1]} in mask {bit}, not at {last} in {mask}")
    assert avoid is None or tuple(found) != tuple(avoid), "the barred realisation was drawn anyway"
    return tuple(found)


def _barred(*, tables: CellTables, shape: Shape, root_offset: int, avoid: tuple[int, ...] | None,
            last: int) -> tuple[float, ...]:
    """Per slot, the weight of finishing the BARRED realisation from there -- empty when there is none,
    or when it is not a realisation of this shape between these two seats and so weighs nothing here."""
    if avoid is None or len(avoid) != shape.slots or avoid[-1] != last:
        return ()
    steps = [b - a for a, b in zip(avoid, avoid[1:])]
    if any(size not in dict(tables.size_table(token)) for token, size in zip(shape.profile, steps)):
        return ()
    out = [1.0]
    for token, size, landing in zip(reversed(shape.profile), reversed(steps), reversed(avoid[1:])):
        out.insert(0, out[0] * dict(tables.size_table(token))[size]
                   * tone_weight(tables=tables, token=token, position=landing, root_offset=root_offset))
    return tuple(out)


def surviving(*, tables: CellTables, shape: Shape, height: int, root_offset: int, first: int,
              last: int, mask: int, avoid: tuple[int, ...] | None) -> float:
    """`shape_matrices`' own entry for this pair and mask, LESS the one realisation the law forbids --
    in the units `shape_matrices` uses, so a draw can weigh a shape by what it has left to write.

    The subtraction happens ONCE, in `reaching`'s own units, and the difference is scaled afterwards.
    That is the whole point of this function: the realiser gates on `reaching` minus the barred path,
    while a caller that scaled each term by the shape's total first and subtracted the two scaled
    numbers could disagree with it by a rounding residue -- and it did. A three-token step shape joins
    two positions exactly ONE way (a step token has no freedom: one diatonic step, in its own
    direction), so when that one way is the barred one the true weight is exactly zero; scaled
    separately it came out ~1e-19, the draw took the seat, and the realiser then refused the cell the
    draw had promised it. Both sides read this, so they cannot disagree."""
    if not 0 <= first <= height or not 0 <= last <= height:
        return 0.0
    total = shape_total(tables, shape, height, root_offset)
    if total <= 0:
        return 0.0
    onward = reaching(tables, shape, height, root_offset, last, mask)
    barred = _barred(tables=tables, shape=shape, root_offset=root_offset, avoid=avoid, last=last)
    kept = onward[0][(first, touching(first, NEITHER, height))] - (
        barred[0] if barred and avoid is not None and avoid[0] == first else 0.0)
    if kept <= 0:
        return 0.0
    return tables.opening[(first + root_offset) % 7] * kept / total  # lawcheck: L028 degree wrap


@functools.lru_cache(maxsize=None)
def reaching(tables: CellTables, shape: Shape, height: int, root_offset: int, last: int,
             target: int) -> tuple[dict[tuple[int, int], float], ...]:
    """Per slot, the weight of finishing the cell at `last` in mask `target` from each state."""
    assert 0 <= last <= height, f"a cell ending at {last} outside 0..{height}"
    out: list[dict[tuple[int, int], float]] = [
        {(p, bit): 1.0 if (p, bit) == (last, target) else 0.0
         for p in range(height + 1) for bit in MASKS}]
    for slot in range(len(shape.profile) - 1, -1, -1):
        ahead, token = out[0], shape.profile[slot]
        out.insert(0, {
            (p, bit): sum(share * tone_weight(tables=tables, token=token, position=p + size,
                                              root_offset=root_offset)
                          * ahead[(p + size, touching(p + size, bit, height))]
                          for size, share in tables.size_table(token) if 0 <= p + size <= height)
            for p in range(height + 1) for bit in MASKS})
    return tuple(out)
