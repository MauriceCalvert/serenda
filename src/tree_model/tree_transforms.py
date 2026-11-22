"""Pure transforms of immutable motif material."""
from dataclasses import replace
from typing import Mapping

from .loader import mapping
from .material import Motif
from .tree_values import exact, require


def sliced(motif: Motif, arg: tuple, address: str) -> Motif:
    first, count = arg
    require(0 <= first and 0 < count and first + count <= len(motif.cells), address,
            "slice exceeds source attacks", "infeasible")
    selected = motif.cells[first:first + count]
    origin = selected[0].onset
    return replace(motif, cells=tuple(replace(cell, onset=cell.onset - origin) for cell in selected))


def transposed(motif: Motif, arg: int, address: str) -> Motif:
    require(type(arg) is int, address, "transpose_steps needs an integer")
    return replace(motif, anchor_shift=motif.anchor_shift + arg)


def inverted(motif: Motif, arg: int, address: str) -> Motif:
    require(type(arg) is int, address, "invert_about needs an integer")
    return replace(motif, cells=tuple(replace(cell, degree=2 * arg - cell.degree,
                                             alteration=-cell.alteration) for cell in motif.cells))


def scaled(motif: Motif, arg: object, address: str) -> Motif:
    ratio = exact(arg)
    require(ratio > 0, address, "scale_time needs a positive ratio")
    return replace(motif, cells=tuple(replace(cell, onset=cell.onset * ratio,
                                             duration=cell.duration * ratio) for cell in motif.cells))


def adjusted(motif: Motif, arg: Mapping, address: str) -> Motif:
    mapping(arg, "index degree_delta time_delta", address)
    chosen = arg["index"]
    require(type(chosen) is int and 0 <= chosen < len(motif.cells), address,
            "adjust_attack exceeds source attacks", "infeasible")
    require(type(arg["degree_delta"]) is int, address, "degree_delta needs an integer")
    cell = motif.cells[chosen]
    shifted = replace(cell, degree=cell.degree + arg["degree_delta"],
                      onset=cell.onset + exact(arg["time_delta"]))
    return replace(motif, cells=(*motif.cells[:chosen], shifted, *motif.cells[chosen + 1:]))


_STEPS = {"slice": sliced, "transpose_steps": transposed, "invert_about": inverted,
          "scale_time": scaled, "adjust_attack": adjusted}


def transform(motif: Motif, steps: tuple, address: str, *, carry: bool = False) -> tuple[Motif, str]:
    projection = "literal"
    for index, step in enumerate(steps):
        require(isinstance(step, Mapping) and len(step) == 1, address, "invalid transform")
        op, arg = next(iter(step.items()))
        if op == "project_on_harmony":
            require(carry and index == len(steps) - 1 and arg in ("literal", "chord_tones", "directed"), address,
                    "projection is permitted only at the end of carry_figure")
            projection = arg
            continue
        require(op in _STEPS, address, f"unknown transform {op}")
        motif = _STEPS[op](motif, arg, address)
    onsets = tuple(cell.onset for cell in motif.cells)
    require(onsets[0] >= 0 and onsets == tuple(sorted(set(onsets))), address,
            "transform creates unordered attacks", "infeasible")
    return motif, projection
