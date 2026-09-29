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
device-schedule span uses (T7), not a second engine. Like every VM pedal span it carries its planned texture
(S1.0 C6): `authored_plan` seats it and draws its holder per bar at the phrase index its one-span plan gives
it (0), so each region of the probe is drawn alone.
"""
from __future__ import annotations

from dataclasses import replace
from fractions import Fraction

from common import voice_layout
from common.constants import FIGURE_FAMILY_PEDAL
from common.constants_texture import OWNER_CAUSE_PEDAL
from common.domain import FigurationSpec, HarmonicGrid, Note, Scoring
from common.domain_span_texture import seated_texture
from common.constants_formation import SIDE_ABOVE, SIDE_BELOW
from common.seat_targets_load import piece_seat_targets
from realizer.companion_state import NO_SEED
from realizer.realize_companion_draw import planned_holders
from realizer.realize_dist import make_dist
from realizer.realize_plan import ResolvedPlan, build_resolved_plan, span_locus
from realizer.realize_recipe import MinedFigureRecipe, RecipeEvidence
from realizer.realize_span import realize_span
from realizer.seam_carry import empty_carry
from register.span_frame import seat_target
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
# The probe's seat targets (docs/Tier3_Design/nvoice_parts.md S3.3), by name: the ear-approved keyboard file the
# spun Forms' presets name too, so the numbers have one home (data/seat_targets/).
_SEAT_TARGETS: str = "ear_approved_2v"
# The runner-claim family is FIGURE_FAMILY_PEDAL (`realize_plan.vm_figure_bars`): a pedal-family span runs
# F.arpeggio (broken_chord) over a drawn companion, which IS figure-over-bass. Claiming it here keeps the
# family out of the caller.


def authored_plan(*, spec: FigurationSpec, scoring: Scoring) -> tuple[FigurationSpec, ResolvedPlan]:
    """*spec* claimed as the probe's one-span pedal plan, and that plan: the pedal family, the VM plan around
    the authored F.arpeggio, and the planned texture -- the runner and the holder seated by the span's rank
    roles, the holder per bar drawn by the planner's own draw (`planned_holders` at `span_locus`) at the
    phrase index the plan gives the span."""
    claimed = replace(spec, figure_family=FIGURE_FAMILY_PEDAL)
    resolved = build_resolved_plan(
        figurations=(claimed,), recipes={"F.arpeggio": _AUTHORED_ARPEGGIO},
        base_subdivision=_ARPEGGIO_SUBDIVISION,
    )
    recipe = resolved.span_recipes[claimed.start_bar]
    seats = piece_seat_targets(name=_SEAT_TARGETS, scoring=scoring)
    # The probe plans no owner schedule: its figure rides the top seat (S10.6 item 35), its principal the
    # formation's beside it, on the side the formation gives (S4.5).
    runner: int = voice_layout.from_scoring(scoring=scoring).top
    principal: int = scoring.formation.principal_of(runner)
    side: str = scoring.formation.partner_side(runner, principal)
    targets = (seat_target(seats=seats, part=runner, above_runner=False),
               seat_target(seats=seats, part=principal, above_runner=side == SIDE_ABOVE))
    locus = span_locus(spec=claimed, phrase_index=recipe.phrase_index, base_subdivision=recipe.base_subdivision)
    return replace(claimed, texture=seated_texture(
        runner=runner, principal=principal, family=FIGURE_FAMILY_PEDAL, runner_target=targets[0],
        principal_target=targets[1], runner_above=side == SIDE_BELOW,
        cause=OWNER_CAUSE_PEDAL, principal_tacet=False, holder_by_bar=planned_holders(locus=locus, bars=claimed.bars),
        phrase_index=recipe.phrase_index, drawn_at_bar=claimed.start_bar)), resolved


def render_authored_arpeggio_span(
    *, spec: FigurationSpec, scoring: Scoring, bar_length: Fraction,
    metre: tuple[int, int], harmonic_grid: HarmonicGrid, tracer: Tracer = NULL_TRACER,
) -> list[Note]:
    """One span -> spelled Notes: a VM broken-chord figure over a drawn companion bass.

    The span must be DIATONIC to its `from_key` (the chromatic probe groups regions into
    constant-key spans exactly so this holds); a chromatic chord tone the frame key cannot spell
    would trip the runner's chord-tone contract (#0294), the same limit every VM span has.
    """
    claimed, resolved = authored_plan(spec=spec, scoring=scoring)
    # NO_SEED and the EMPTY carry: the probe's one-span plan has no span before it, so nothing threads into it
    # (S1.5a) and it closes against nothing (S1.5b).
    notes, _state = realize_span(
        spec=claimed, resolved=resolved, scoring=scoring, bar_length=bar_length, metre=metre,
        harmonic_grid=harmonic_grid, seed=NO_SEED, tracer=tracer,
        carry=empty_carry(voice_count=voice_layout.from_scoring(scoring=scoring).voice_count),
    )
    return notes
