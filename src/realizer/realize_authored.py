"""Render one figuration span through the VM with an AUTHORED figure recipe (no mine).

The VM's runner primitives (`realize_broken_chord`, ...) are normally driven by a slice's MINED
`MinedFigureRecipe`. A caller that has no corpus slice -- the chromatic-skeleton probe
(`chromatic.panel_render`), whose subject is the harmonic FORMULA and whose figure surface is only
there to make it audible -- still needs to reach the one note-making engine (operator ruling
2026-08-14: migrate the probe to the VM). It authors its own figure params here, which is honest:
there is no slice to measure, so the currency and run length are stated, not mined.

This is the VM's `render_figuration` replacement for the no-mine case: it builds a single-span
`ResolvedPlan` around an authored F.arpeggio recipe and delegates to `realize_span`, so the probe
renders a broken-chord figure over a drawn companion bass -- the same runner+companion join every
device-schedule span uses (T7), not a second engine.
"""
from __future__ import annotations

from dataclasses import replace
from fractions import Fraction

from common.domain import FigurationSpec, HarmonicGrid, Note, Scoring
from realizer.realize_dist import make_dist
from realizer.realize_plan import build_resolved_plan
from realizer.realize_recipe import MinedFigureRecipe, RecipeEvidence
from realizer.realize_seam import empty_carry
from realizer.realize_span import realize_span
from tracer import NULL_TRACER, Tracer

# The probe's authored broken-chord figure. It has no slice, so these are STATED: a semiquaver
# surface (denom 16, the arpeggio idiom's historical grain) and 2-4 chord tones per run. `contour`
# is left unmined -> the runner's default ascending sweep. `_ARPEGGIO_SUBDIVISION` is the grain the
# currency is conditioned onto (S6.4); 16 == the currency, so it is stated once here.
_ARPEGGIO_SUBDIVISION: int = 16
_AUTHORED_ARPEGGIO: MinedFigureRecipe = MinedFigureRecipe(
    name="F.arpeggio", realize="broken_chord", notes_per_run=(2, 4),
    currency=make_dist(weights={16: 100}), currency_censored=None,
    contour=None, direction=None, axis_interval=None,
    evidence=RecipeEvidence(cells=0, pieces=0, runs=0, notes=0, maj=0, min=0, chordtone_pct=0),
)
# The runner-claim family (`realize_plan.vm_figure_bars`): a `pedal`-family span runs F.arpeggio
# (broken_chord) over a drawn companion, which IS figure-over-bass. Naming it here keeps the one
# string the VM claims by out of the caller.
_ARPEGGIO_FAMILY: str = "pedal"


def render_authored_arpeggio_span(
    *, spec: FigurationSpec, scoring: Scoring, bar_length: Fraction,
    metre: tuple[int, int], harmonic_grid: HarmonicGrid, tracer: Tracer = NULL_TRACER,
) -> list[Note]:
    """One span -> spelled Notes: a VM broken-chord figure over a drawn companion bass.

    The span must be DIATONIC to its `from_key` (the chromatic probe groups regions into
    constant-key spans exactly so this holds); a chromatic chord tone the frame key cannot spell
    would trip the runner's chord-tone contract (#0294), the same limit every VM span has.
    """
    claimed = replace(spec, figure_family=_ARPEGGIO_FAMILY)
    resolved = build_resolved_plan(
        figurations=(claimed,), recipes={"F.arpeggio": _AUTHORED_ARPEGGIO},
        base_subdivision=_ARPEGGIO_SUBDIVISION,
    )
    notes, _carry = realize_span(
        spec=claimed, resolved=resolved, scoring=scoring, bar_length=bar_length,
        metre=metre, harmonic_grid=harmonic_grid, carry=empty_carry(), tracer=tracer,
    )
    return notes
