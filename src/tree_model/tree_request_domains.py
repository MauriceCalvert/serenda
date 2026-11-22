"""Intersect authored structural choice domains with caller restrictions."""
from fractions import Fraction as F
from typing import Iterator, Mapping

from .loader import weighted
from .tree_frame import Frame
from .tree_values import TreeRequest, exact, ranked, require

def structure_orders(request: TreeRequest, name: str, variant: Mapping, limit: int) -> dict[str, tuple]:
    keys = ["metre", "tempo", *sorted(variant["vars"])]
    values = [variant["metres"], variant["tempi"], *(variant["vars"][key]["values"] for key in keys[2:])]
    domains = {}
    for key, rows in zip(keys, values, strict=True):
        domain = weighted(rows, f"{name}/{key}", limit)
        restriction = request.metre if key == "metre" else request.tempo if key == "tempo" else None
        narrowed = [pair for pair in domain if restriction is None or pair[0] == restriction]
        require(narrowed, f"{name}/{key}", f"requested {restriction!r} outside {domain!r}", "infeasible")
        domains[key] = tuple(ranked(request.seed, name, key, narrowed))
    return domains


def structure_domains(request: TreeRequest, name: str, variant: Mapping, limit: int) -> Iterator[dict]:
    domains = structure_orders(request, name, variant, limit)
    keys = tuple(domains)

    def choose(index: int, env: dict) -> Iterator[dict]:
        if index == len(keys):
            yield env
            return
        key = keys[index]
        for option in domains[key]:
            kind = variant["vars"][key]["type"] if key in variant["vars"] else ""
            value = exact(option) if kind in ("time", "ratio") else option
            yield from choose(index + 1, env | {key: value})
    yield from choose(0, {"home": request.home})


def bounded(request: TreeRequest, root: Frame, bar: F, tempo: int) -> bool:
    bars, seconds = root.end / bar, root.end * 240 / tempo  # lawcheck: L028 Convert whole-note duration at quarter-note BPM.
    checks = ((request.min_bars, bars, request.max_bars),
              (request.min_seconds, seconds, request.max_seconds))
    return bars.denominator == 1 and all((lo is None or lo <= value) and (hi is None or value <= hi)
                                         for lo, value, hi in checks)
