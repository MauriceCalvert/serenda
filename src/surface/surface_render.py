"""render_surface -- ONE recipe-driven dispatch, replacing nine bespoke render_body renderers (S3).

The whole point of the surface algebra: a sub-genre's note surface is a CONFIGURATION of shared
primitives (a `SurfaceRecipe`), not a per-genre renderer. `render_surface` selects one primitive from
each family table by the recipe's keys (A001 declarative dispatch), threads them -- register frame ->
rhythm -> lead -> accompaniment -> the construction contracts (S6) -> the grip family (G3d) -> the shared `spell_and_emit` tail
(A007) -> the born-in-compass net -- and returns the span's Notes, the SAME `list[Note]` contract the
per-span render helpers already honour (so it slots straight into a model's span loop). Pure and
deterministic (A005/A008): every choice was drawn in the planner and carried on the spec.

PRECONDITIONS BELONG TO THE PRIMITIVES (#0372). The dispatch asserts nothing about the spec's head
or its `AriosoPlan`: four of the five families read neither, so a blanket demand for both refused
recipes that never touch them. Each primitive that CONSUMES one asserts it where it is read, naming
the missing draw -- and none is ever defaulted, because a default head is a fallback.
"""
from __future__ import annotations

import logging
from dataclasses import replace
from fractions import Fraction

from common.domain import AriosoPlan, FigurationSpec, GaitVariant, HarmonicGrid, Note, Scoring
from common.constants_cadence import ORNAMENT_TURN
from common.domain_presence import PRESENCE_CAUSE_THINNING, PresenceRest
from common.range_guard import assert_in_range
from emission.emit import spell_and_emit
from output.ornament_realise import realise_turn
from theory.gestures import GestureSeed
from tracer import NULL_TRACER, Tracer

from surface.surface_accompany import ACCOMPANY
from surface.surface_contract import (
    assert_accompaniment_chord_tones, assert_lead_in_band, introduced_parallels,
)
from surface.surface_deploy import DEPLOY
from surface.surface_frame import register_layout
from surface.surface_grip import GRIP
from surface.surface_rhythm import RHYTHM
from surface.surface_types import RawNote, RawVoices, SurfaceRecipe
from surface.surface_voicing import VOICER

_LOG = logging.getLogger(__name__)


def _select(*, table: dict, key: str, family: str):
    """Dispatch a family primitive by name, asserting it is bound (A001/L021 -- a fix-naming error,
    never a silent default)."""
    assert key in table, (
        f"surface {family} {key!r} has no primitive (bound: {sorted(table)}); add it to the {family} "
        f"table if a new note-maker is genuinely needed (surface_algebra.md S4)"
    )
    return table[key]


def _head_seed(*, variant: GaitVariant | None) -> GestureSeed | None:
    """The planner-drawn head gesture, or None when the planner drew NO head (`head_name`'s own ""
    sentinel, domain_plan.py). It never invents one: a default head would be a fallback (#0372), and
    a deployment that SINGS a head refuses a missing one at its own boundary (surface_deploy)."""
    if variant is None or not variant.head_name:
        return None
    assert variant.head_intervals, (
        f"GaitVariant head {variant.head_name!r} is NAMED but carries no head_intervals -- a head with "
        f"no shape. The planner that names a head must carry its intervals (D020: thematic material "
        f"comes from the subject generator), or leave head_name empty to declare that it drew none"
    )
    return GestureSeed(
        name=variant.head_name, intervals=variant.head_intervals, durations=variant.head_durations,
    )


def render_surface(
    *, recipe: SurfaceRecipe, spec: FigurationSpec, scoring: Scoring, bar_length: Fraction,
    metre: tuple[int, int], harmonic_grid: HarmonicGrid, tracer: Tracer = NULL_TRACER,
    placed: list[Note] = (), departure: int | None = None,
    presence_rests: tuple[PresenceRest, ...] = (), following: list[Note] = (),
) -> list[Note]:
    """Render one surface span from its recipe. Same contract as render_arioso/render_gait: list[Note].
    `placed` is the piece rendered before this span (the seam context, S4.4): a producer may veto its
    first note against the previous span's tail (#0122). The melody-first producers ignore it.
    `following` is the cadence stamp that begins where the span ends, as the cadence stage will sound it (empty
    where none does): `beat_bass` continues its loop refusal into it (#528).
    `departure` is the first lead pitch of the cadence stamp that follows the span (a plan-time fact; None
    where none follows): the deployment may aim its last bar at it (`sequence_head` does)."""
    # The head and the AriosoPlan are the inputs only SOME families read (#0372): register,
    # accompaniment and voicing read neither, and four of the five rhythms read no plan. So the
    # dispatch requires NEITHER -- it passes what the planner drew, and each consuming primitive
    # asserts its own input, so a recipe is refused by the primitive that actually needs what is
    # missing rather than by a blanket precondition four families never earned.
    head: GestureSeed | None = _head_seed(variant=spec.gait_variant)
    frame = _select(table=register_layout, key=recipe.register, family="register")(
        spec=spec, scoring=scoring, bar_length=bar_length, metre=metre, harmonic_grid=harmonic_grid,
    )
    plan: AriosoPlan | None = spec.arioso_plan
    rhythm = _select(table=RHYTHM, key=recipe.rhythm, family="rhythm")(
        span=spec, frame=frame, metre=metre, bl=bar_length, plan=plan,
    )
    lead = _select(table=DEPLOY, key=recipe.deployment, family="deployment")(
        cell=head, frame=frame, rhythm=rhythm, grid=harmonic_grid, span=spec, plan=plan, metre=metre,
        departure=departure,
    )
    lead = _silent_windows(lead=lead, part=frame.lead_voice, rests=presence_rests)
    voicer = _select(table=VOICER, key=recipe.voicing, family="voicing")
    accompaniment = _select(table=ACCOMPANY, key=recipe.accompaniment, family="accompaniment")
    rests = tuple(rest for rest in presence_rests if rest.cause == PRESENCE_CAUSE_THINNING
                  and rest.part in frame.acc_voices)
    if rests:
        assert recipe.accompaniment == "beat_bass", "the accompaniment must support planned thinning"
    # The moving bass alone reads the stamp that follows the span: its loop refusal continues the bass stream into it.
    lower: RawVoices = accompaniment(
        lead=lead, span=spec, frame=frame, grid=harmonic_grid, ranges=frame.ranges, voicer=voicer,
        placed=placed, **({'rests': rests} if rests else {}),
        **({'following': list(following)} if recipe.accompaniment == "beat_bass" else {}),
    )
    assert_lead_in_band(lead=lead, frame=frame)
    assert_accompaniment_chord_tones(lower=lower, grid=harmonic_grid)
    # The sixth family (G3d, scarlatti_grips/design.md S6.7): the grip tones each part strikes with its line notes,
    # handed to the tail apart from the lines; `none` strikes none, so the tail is the chordless one byte for byte.
    grips: RawVoices = _select(table=GRIP, key=recipe.grip, family="grip")(
        lead=lead, lower=lower, span=spec, frame=frame, grid=harmonic_grid, scoring=scoring, departure=departure,
        tracer=tracer,
    )
    raw: RawVoices = {frame.lead_voice: list(lead)}
    for voice, notes in lower.items():
        raw[voice] = list(notes)
    notes = spell_and_emit(raw=raw, harmonic_grid=harmonic_grid, grips=grips)
    for turn in spec.figure_plan.turn_bars if spec.figure_plan is not None else ():
        if spec.start_bar - 1 <= turn < spec.start_bar - 1 + spec.bars:
            notes = _with_turn(notes=notes, at=turn * bar_length, part=frame.lead_voice,
                               scoring=scoring, grid=harmonic_grid)
    last_bar: int = spec.start_bar + spec.bars - 1
    assert_in_range(notes=notes, scoring=scoring, where=f"surface {recipe.rhythm} bars {spec.start_bar}-{last_bar}")
    for fault in introduced_parallels(lead=lead, lower=lower, lead_voice=frame.lead_voice):
        _LOG.warning("surface within-span parallel at onset %s: %s", fault.onset, fault.detail)
    tracer.trace_decision(
        f"L2s surface bars {spec.start_bar}-{last_bar} in {spec.from_key}: "
        f"register={recipe.register} rhythm={recipe.rhythm} deploy={recipe.deployment} "
        f"accompany={recipe.accompaniment} voicing={recipe.voicing}"
    )
    # Stamp the span's own key so the speller reads the frame off the note (0179).
    return [replace(n, local_key=spec.from_key) for n in notes]


def _silent_windows(*, lead: list[RawNote], part: int, rests: tuple[PresenceRest, ...]) -> list[RawNote]:
    """Execute attack-aligned silence before the accompaniment reads the lead."""
    for rest in rests:
        if rest.part != part:
            continue
        assert not any(onset < rest.start < onset + duration for onset, duration, _, _ in lead), (
            f"presence rest at {rest.start} must start at an attack boundary on part {part}")
        lead = [event for event in lead if not rest.start <= event[0] < rest.end]
    return lead


def _with_turn(*, notes: list[Note], at: Fraction, part: int, scoring: Scoring, grid: HarmonicGrid) -> list[Note]:
    """Attest the planned sign against the same pitches the ornament emitter will sound."""
    target = [n for n in notes if n.onset == at and n.voice == part]
    assert len(target) == 1 and target[0].ornament is None, f"return turn at {at} needs an ungripped attack"
    note = target[0]
    sounded = realise_turn(note, grid)
    assert_in_range(notes=sounded, scoring=scoring, where=f"return turn at {at}")
    assert all(n.pitch > other.pitch for n in sounded for other in notes
               if other.voice != part and other.onset < n.onset + n.duration
               and n.onset < other.onset + other.duration), f"return turn at {at} crosses the accompaniment"
    return [replace(n, ornament=ORNAMENT_TURN) if n is note else n for n in notes]
