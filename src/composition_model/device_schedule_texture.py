"""Which TEXTURE a descending-fifths sequence span wears, decided by harmonic necessity.

Split out of device_schedule_model (M008). The model authors the FORM (which devices, in
what order, over how many bars); this module answers a question the form cannot: given the
grid the form produced, can the authored idiom actually sound it? Operator 2026-07-20:
"both idioms, automatically choosing the appropriate one" -- so the choice is a function of
the harmony, not a knob (D016), and it is made once, on the frozen grid, before render.
"""
from __future__ import annotations

import dataclasses
from fractions import Fraction

from common.constants import FIGURE_FAMILY_PARALLEL, FIGURE_FAMILY_SUSPENSION
from common.domain import FigurationSpec, HarmonicGrid
from theory.grid_harmony import slot_at
from theory.metre import bar_length as _bar_length
from tracer import Tracer

# The sequence texture upgraded (from parallel 6ths to a held-support suspension) when the span carries
# an applied-dominant V/V -- the locked shadow cannot sound the raised leading tone (see base_recipes).
SEQUENCE_DEFAULT_FAMILY: str = FIGURE_FAMILY_PARALLEL
SEQUENCE_APPLIED_FAMILY: str = FIGURE_FAMILY_SUSPENSION


def auto_texture_sequences(
    *, figurations: list[FigurationSpec], harmonic_grid: HarmonicGrid,
    metre: tuple[int, int], tracer: Tracer,
) -> list[FigurationSpec]:
    """Choose each descending-fifths SEQUENCE span's texture by harmonic necessity (operator 2026-07-20:
    "both idioms, automatically choosing the appropriate one"). The parallel-sixth idiom (spun_parallel,
    the authored default -- the corpus highlight for descending fifths) is KEPT unless the span carries
    an applied-dominant V/V, in which case it UPGRADES to a held-support suspension: the LOCKED
    parallel-sixth shadow cannot sound the raised leading tone without a false relation (R014), and the
    held support also lands the corpus 4-3/7-6 chain exactly where the applied dominant's 7th wants it.
    A span with no V/V keeps the parallel sixths. Deterministic (grid-driven); only spun_parallel spans
    are eligible -- trade (dialogue peer) and modulate (gesture support) already keep off the leading
    tone, so they carry a V/V without the upgrade."""
    bl: Fraction = _bar_length(metre=metre)
    out: list[FigurationSpec] = []
    for spec in figurations:
        if spec.figure_family != SEQUENCE_DEFAULT_FAMILY:
            out.append(spec)
            continue
        has_vv: bool = any(
            slot_at(grid=harmonic_grid, onset=(bar - 1) * bl).numeral == "V/V"
            for bar in range(spec.start_bar, spec.start_bar + spec.bars)
        )
        if not has_vv:
            out.append(spec)
            continue
        out.append(dataclasses.replace(spec, figure_family=SEQUENCE_APPLIED_FAMILY))
        tracer.trace_decision(
            f"L2s texture: sequence bars {spec.start_bar}-{spec.start_bar + spec.bars - 1} carries a "
            f"V/V -> spun_suspension (a held support carries the applied dominant; parallel 6ths cannot)"
        )
    return out
