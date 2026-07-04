"""Resolve pass: proto slots -> HarmonicSlots.

Each _Proto becomes a HarmonicSlot with chord pcs, raised pcs and a numeral.
A diatonic degree-5 D slot is upgraded to the true dominant when it resolves
down a fifth into a T slot (B2: the leading tone exists where the dominant
functions). Hoisted out of harmonic_planner (M008); the force-detection and
the chord selection are split into keyword-only helpers so the loop stays
under the M008 function cap.
"""

from common.domain import HarmonicSlot
from planner.harmonic_planner_functions import _load_function_table
from planner.harmonic_planner_proto import _Proto
from theory.grid_harmony import (
    dominant_triad_pcs,
    natural_scale_pcs,
    raised_from_chord,
    triad_pcs,
)
from theory.harmony import parse_key


def _should_force_dominant(
    *,
    proto: _Proto,
    protos: list[_Proto],
    i: int,
    table: dict[str, dict[int, tuple[str, str]]],
    function: str,
) -> bool:
    """True when a diatonic degree-5 D slot resolves down a fifth into a
    T slot -- the leading tone exists where the dominant functions (B2).

    A slot already flagged force_dominant stays forced; a secondary
    dominant, a non-D function, a non-fifth degree, or a last slot never
    upgrades."""
    p: _Proto = proto
    if (
        p.force_dominant
        or p.secondary_target is not None
        or function != "D"
        or p.root_degree != 5
        or i + 1 >= len(protos)
    ):
        return p.force_dominant
    nxt: _Proto = protos[i + 1]
    nxt_mode: str = parse_key(key=nxt.local_key)[1]
    nxt_function: str = table[nxt_mode][nxt.root_degree][1]
    root_pc: int = natural_scale_pcs(key=p.local_key)[p.root_degree - 1]
    nxt_root_pc: int = natural_scale_pcs(
        key=nxt.local_key,
    )[nxt.root_degree - 1]
    return nxt_function == "T" and nxt_root_pc == (root_pc + 5) % 12


def _resolve_chord(
    *,
    proto: _Proto,
    force: bool,
    numeral: str,
    function: str,
) -> tuple[frozenset[int], str, str, int]:
    """The slot's (chord pcs, numeral, function, root pc) by branch:
    secondary dominant, forced dominant, or plain diatonic triad. The
    diatonic branch keeps the table function and numeral (numeral_override
    substituting the numeral where present)."""
    p: _Proto = proto
    if p.secondary_target is not None:
        chord: frozenset[int] = dominant_triad_pcs(key=p.secondary_target)
        assert p.numeral_override is not None, (
            "secondary dominant slot needs a numeral override"
        )
        root_pc: int = (parse_key(key=p.secondary_target)[0] + 7) % 12
        return chord, p.numeral_override, "D", root_pc
    if force:
        chord = dominant_triad_pcs(key=p.local_key)
        root_pc = (parse_key(key=p.local_key)[0] + 7) % 12
        return chord, "V", "D", root_pc
    chord = triad_pcs(key=p.local_key, root_degree=p.root_degree)
    out_numeral: str = numeral
    if p.numeral_override is not None:
        out_numeral = p.numeral_override
    root_pc = natural_scale_pcs(key=p.local_key)[p.root_degree - 1]
    return chord, out_numeral, function, root_pc


def _resolve(protos: list[_Proto]) -> list[HarmonicSlot]:
    """Proto slots -> HarmonicSlots with chord pcs, raised pcs, numerals.

    A diatonic degree-5 D slot is upgraded to the true dominant when it
    resolves down a fifth into a T slot (B2: the leading tone exists
    where the dominant functions)."""
    table: dict[str, dict[int, tuple[str, str]]] = _load_function_table()
    slots: list[HarmonicSlot] = []
    for i, p in enumerate(protos):
        mode: str = parse_key(key=p.local_key)[1]
        numeral, function = table[mode][p.root_degree]
        force: bool = _should_force_dominant(
            proto=p, protos=protos, i=i, table=table, function=function,
        )
        chord, numeral, function, root_pc = _resolve_chord(
            proto=p, force=force, numeral=numeral, function=function,
        )
        slots.append(HarmonicSlot(
            start=p.start,
            end=p.end,
            local_key=p.local_key,
            function=function,
            numeral=numeral,
            root_pc=root_pc,
            chord_pcs=chord,
            raised_natural_pcs=raised_from_chord(
                chord_pcs=chord, local_key=p.local_key,
            ),
            is_dominant_prep=p.is_dominant_prep,
        ))
    return slots
