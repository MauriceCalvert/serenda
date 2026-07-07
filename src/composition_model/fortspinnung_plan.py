"""Tower-plan bridge for the FortspinnungModel registry wrapper.

The fortspinnung tower composes a full prelude as a self-contained
``list[PeriodEvent]`` + ``PlanStep`` stream (figuration/fortspinnung/
full_prelude.py), never through ``compose()``. This module is the model
layer's read-only bridge to it: it runs the tower once for a brief and exposes
the derived quantities the registry seams need -- the per-step onsets (from the
pure ``step_spans`` clock, prelude_planner_design.md), the per-step spans, and
the sounded end offset. Nothing here mutates the tower (A009 downward import,
composition_model -> fortspinnung); the run is deterministic per (home, seed)
(A005), so the three seams that call it independently agree.
"""

import math
from dataclasses import dataclass
from fractions import Fraction

from common.constants import ARPEGGIO_IDIOM
from common.domain import ResolvedBrief
from figuration.fortspinnung.events import PeriodEvent
from figuration.fortspinnung.forms_load import load_form
from figuration.fortspinnung.full_prelude import compose_full_prelude
from figuration.fortspinnung.heads import HeadGesture
from figuration.fortspinnung.keys import Key, key_from_name
from figuration.fortspinnung.plan import PlanStep
from figuration.fortspinnung.prelude import step_spans
from theory.metre import bar_length

# The fortspinnung genre's prelude recipes (forms.yaml), BOTH ear-approved
# equals (operator 2026-07-05: "all 3 are nice, i can't say X is better than
# Y"), so the SEED picks the form as well as the head -- seed variety reaches
# the harmonic gait (the per-leg motor), not just the melody (operator ruling:
# surface variety is not real variety). `seed % len(...)` is deterministic
# (A005) and keeps the canonical even seeds (42) on `concert`, so the approved
# fortspinnung_*_42 renders are unchanged. Both forms share the `concert`
# register and the tightening-swap climax leg; final_repeats=1 keeps the
# dominant climax approach short ("a bit long" at 2).
PRELUDE_FORMS: tuple[str, ...] = ("concert", "concert_step")
PRELUDE_FINAL_REPEATS: int = 1
# The recognizable-hook prelude form the `arpeggio` idiom pins (forms.yaml): a
# leaping Vordersatz stated wide on static legs, developed through carrier-swap,
# closed by the dominant-pedal climax. The idiom SUPPLIES the head (a mined
# real-Bach Vordersatz, _HOOK_HEADS) rather than gating one -- the gate's mined
# vocabulary is all even-16ths, i.e. no distinctive rhythm, which is exactly what
# the operator found unmemorable ("just 5 notes with no distinctive rhythm").
ARPEGGIO_FORM: str = "arpeggio"
# The gate-bypass head for a hypothetical non-head-driven form (defensive: no
# shipped form is one today). An inert token for compose_full_prelude's head arg.
_BYPASS_HEAD: HeadGesture = HeadGesture(
    name="arpeggio_fixed_cell", notes=8,
    intervals_raw=(0,) * 7, rhythm=(Fraction(1, 16),) * 8)


# Rhythm normalisation for the mined Vordersatze: the shortest note becomes a 1/16
# (the figuration grid unit), and no note exceeds a 1/4 (a held anchor stays
# distinctive against the 16th runs without turning the harmonic rhythm glacial --
# a mined slow-theme half-note would otherwise stretch one chord across ~2 bars).
_FIG_GRID: Fraction = Fraction(1, 16)
_ANCHOR_CAP: Fraction = Fraction(1, 4)


def _fig_rhythm(raw: tuple[str, ...]) -> tuple[Fraction, ...]:
    """A mined head's rhythm scaled so its SHORTEST note is a 1/16 and its longest
    is capped at a 1/4, preserving the PROFILE -- the ratio pattern, the
    distinctive Vordersatz rhythm -- on the 1/16 grid. A slow vocal/organ theme
    (halves and quarters) becomes a fast keyboard figure (eighths and sixteenths);
    a head already carrying 16ths keeps them. The mined durations are the source
    piece's own note values at its own tempo -- only their RATIOS carry the rhythm."""
    vals = tuple(Fraction(x) for x in raw)
    scale = _FIG_GRID / min(vals)
    return tuple(min(v * scale, _ANCHOR_CAP) for v in vals)


# The target REALISED reach of a Vordersatz on the diatonic ladder, in tenths of a
# degree (~a 7th). The mined contour is scaled by a real factor toward this so a
# narrow source theme reads as a leaping Kopfmotiv and a wide one is not doubled
# into a disjunct octave sprawl -- a per-head reach auto-fitted to the head's range.
# 45 (a ~6th, "tamer" -- operator 2026-07-07) rather than 60: the wide 60 leaps
# clashed with the bass (parallels) and overshot the top register on some hooks.
_HOOK_RANGE_TARGET: int = 45


def _contour_range(intervals_raw: tuple[int, ...]) -> int:
    """The head's intrinsic reach in tenths: max minus min of the cumulative
    contour, including the starting 0 (how far the line travels from its seat)."""
    pos = lo = hi = 0
    for iv in intervals_raw:
        pos += iv
        lo, hi = min(lo, pos), max(hi, pos)
    return hi - lo


def _hook(name: str, intervals_raw: tuple[int, ...], rhythm: tuple[str, ...]) -> HeadGesture:
    """One mined real-Bach-family Vordersatz as a HeadGesture: its rhythm scaled to
    the figuration grid (_fig_rhythm), and its contour scaled by a REAL factor
    AUTO-FITTED to the head's own range (operator 2026-07-07) so every hook realises
    at ~the _HOOK_RANGE_TARGET reach -- a narrow mined theme (small intervals) is
    widened into a leaping Kopfmotiv, a wide one left ~faithful. A real (rational)
    factor lands on the target precisely (an integer gain would over/undershoot to
    the next multiple); only the FINAL per-interval values are rounded to the tenths
    grid, so the contour's internal shape is preserved. ``intervals_raw`` is the
    mined diatonic contour (tenths of a degree); ``rhythm`` the mined note values."""
    r = _fig_rhythm(rhythm)
    reach = _contour_range(intervals_raw)
    scale = Fraction(_HOOK_RANGE_TARGET, reach) if reach else Fraction(1)
    scaled = tuple(round(iv * scale) for iv in intervals_raw)
    return HeadGesture(name=name, notes=len(r), intervals_raw=scaled, rhythm=r)


# The Vordersatz hook candidates (Reddit-feedback build 2026-07-07, v3): distinctive-
# rhythm 7-8 note opening motifs mined from the .note samples of ALL FIVE masters
# (re-mined at length 7-8, one-offs admitted; select-vordersatz-hooks workflow),
# each chosen for a memorable rhythmic PROFILE -- a long anchor among runs, a dotted
# snap, a long-short-short lilt, a tattoo -- the thing the all-16th mined vocabulary
# structurally cannot provide. The `arpeggio` idiom's seed PICKS among these
# (seed % len), so a render auditions each. Every one is a real piece's Vordersatz.
_HOOK_HEADS: tuple[HeadGesture, ...] = (
    # dona_nobis (B-minor Mass Gratias) dropped 2026-07-07: the widest hook, it
    # overshoots the top register at the climax and trips a classic-rider lock
    # parallel -- both fixable (finding for the wide-head range clamp + a
    # ride_figure imperfect seat), deferred with the whole-hog residual.
    _hook("bwv541_rocket", (20, 20, -40, 60, -10, -10, -10),        # Prelude & Fugue in G BWV541 (organ)
          ("1/8", "1/8", "1/8", "1/2", "1/16", "1/16", "1/16", "1/16")),
    # conquering_hero (Judas Maccabaeus) dropped 2026-07-07: operator ear-verdict
    # "doesn't sound nice" (its down-a-5th march voices awkwardly on the arpeggio ladder).
    _hook("st_cecilia", (-40, 10, 50, -20, -10, -10, -20),          # Ode for St Cecilia's Day HWV76
          ("1/4", "1/2", "1/16", "1/16", "1/8", "1/4", "1/4", "1/4")),
    _hook("telemann_tattoo", (-40, 60, -40, 30, -10, -40, 30),      # Canonic Sonata No.1 TWV40:118
          ("1/8", "1/4", "1/16", "1/16", "1/4", "1/16", "1/16", "1/4")),
    _hook("telemann_arrival", (20, -10, 20, -10, 30, -10, -10),     # Fantaisie No.7 TWV33:7
          ("1/16", "1/16", "1/16", "1/16", "1/8", "1/8", "1/2", "1/16")),
    _hook("scarlatti_dactyl", (-30, 50, -20, -30, 50, -20),         # Sonata in C K.49 (L.301)
          ("1/2", "1/8", "1/8", "1/2", "1/8", "1/8", "1/4")),
    _hook("vivaldi_flurry", (-50, 60, -10, 0, -30, -10, -10),       # Concerto for Strings in C RV120, Largo
          ("1/8", "1/16", "1/16", "1/8", "1/8", "1/4", "1/2", "1/4")),
)

# The circle-spin budget: repeats adapt INVERSELY to the Kopf's whole-note length
# (operator 2026-07-07), so a long Vordersatz spins fewer times and a short one
# more. Raised 3/2 -> 3 (operator 2026-07-07: "the fortspinnung ends too quickly,
# it needs to do more rounds"): with the statement now a fixed short prefix
# (LegTexture.accel_at), the extra rounds are all SPINNING, not more statement.
_TARGET_SPIN: Fraction = Fraction(3)


def _arpeggio_repeats(head: HeadGesture) -> int:
    """Circle spins for a hook head, adapted to its length: ``_TARGET_SPIN`` over
    the Kopf's whole-note duration, floored at one. A longer Kopf -> fewer spins."""
    kopf: Fraction = sum(head.rhythm, Fraction(0))
    return max(1, round(_TARGET_SPIN / kopf))


def prelude_form(seed: int, idiom: str | None) -> str:
    """The form this ``(seed, idiom)`` composes: the ``arpeggio`` idiom pins the
    846 form; every other tower idiom (``fortspinnung``) seed-picks the
    ear-approved pool (even -> concert, odd -> concert_step today)."""
    if idiom == ARPEGGIO_IDIOM:
        return ARPEGGIO_FORM
    return PRELUDE_FORMS[seed % len(PRELUDE_FORMS)]


def compose_tower(home: Key, seed: int, idiom: str | None) -> tuple[
    list[PeriodEvent], tuple[PlanStep, ...], HeadGesture, Fraction,
]:
    """The wrapper's one fortspinnung tower call -- kept in ONE place so
    render_tower and emergent_total_bars stay in sync. bass_climax (fix A) +
    applied (fix C) + voiced=False (2-voice, finding 0128: the compose()
    pipeline enforces monophonic voices, so the 846 THREE-voice sustained dyad
    is out of scope until the 2-voice decision is revisited -- the arpeggio form
    grounds its running cell on a held single bass instead); the (seed, idiom)
    picks the FORM (prelude_form). A head-driven form seed-picks its gate head;
    the fixed-cell 846 (arpeggio) form supplies the inert bypass head, its figure
    being fixed by ``moves``."""
    recipe = load_form(prelude_form(seed, idiom))
    # The arpeggio idiom SUPPLIES a mined real-Bach Vordersatz -- the seed picks
    # which, so a render auditions each _HOOK_HEADS candidate; every other tower
    # idiom gate-picks its head (concert/concert_step are head-driven).
    # The arpeggio hook heads are 7-8 notes with held anchors, so each chord spans
    # longer than the 5-note all-16th head the other forms ride; the circle spins
    # adapt to the Kopf length (_arpeggio_repeats) so every hook lands near ~35 bars
    # instead of ballooning with the head. Other idioms keep the shipped 3 spins.
    if idiom == ARPEGGIO_IDIOM:
        head: HeadGesture | None = _HOOK_HEADS[seed % len(_HOOK_HEADS)]
        repeats: int = _arpeggio_repeats(head)
    else:
        head = None if recipe.is_head_driven else _BYPASS_HEAD
        repeats = 3
    return compose_full_prelude(
        home=home, voiced=False, bass_climax=True, applied=True, repeats=repeats,
        form=recipe, final_repeats=PRELUDE_FINAL_REPEATS, seed=seed, head=head,
        # This is the 2-voice compose() path: the block ta-da-DAAH cadence spreads
        # a chord across voice 1 (illegal on the monophonic check), so a pedal form
        # keeps its build but resolves onto the two-note PAC (concert/concert_step
        # have no pedal, so block_cadence=False is a no-op for them).
        block_cadence=False)


@dataclass(frozen=True)
class TowerRender:
    """One deterministic run of the fortspinnung tower for a brief: its events,
    the PlanStep stream, and the per-step timing derived from step_spans (the
    one clock the executor and any window analysis share)."""

    events: list[PeriodEvent]
    plan: tuple[PlanStep, ...]
    onsets: tuple[Fraction, ...]     # whole-note start offset of each PlanStep
    spans: tuple[Fraction, ...]      # whole-note span of each PlanStep
    end: Fraction                    # offset just past the final close


def render_tower(brief: ResolvedBrief) -> TowerRender:
    """Run the tower for ``brief`` (compose_tower) -- the prelude in the brief's
    home key, the (seed, idiom) picking the form AND the head. Deterministic per
    (home, seed, idiom), so plan_spine, build_sections and render_body each call
    it and get the same events, plan and timing; a different seed/idiom is a
    different prelude."""
    events, plan, head, end = compose_tower(
        key_from_name(brief.home_key), brief.seed, brief.idiom)
    spans: tuple[Fraction, ...] = step_spans(plan, head)
    onsets: list[Fraction] = []
    t: Fraction = Fraction(0)
    for s in spans:
        onsets.append(t)
        t += s
    return TowerRender(
        events=events, plan=plan, onsets=tuple(onsets), spans=spans, end=end,
    )


def emergent_total_bars(brief: ResolvedBrief) -> int:
    """The whole-bar count the spun tour occupies (rounded up) -- fortspinnung's
    OWN length, emergent from (home_key, seed). The model self-sizes to this and
    IGNORES any requested total_bars (operator ruling 2026-07-06: fortspinnung
    naturally has N bars; other genres use total_bars). One source: every seam
    (FortspinnungModel.resolve_total_bars, the plan_spine coverage assert) reads
    the same number, so the frame can never diverge from the tour it holds."""
    return math.ceil(render_tower(brief).end / bar_length(metre=brief.metre))
