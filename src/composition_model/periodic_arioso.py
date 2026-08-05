"""Planner-side surface draw for the cantabile arioso idiom (idiom: arioso).

The arioso rides the PeriodicModel circle-of-fifths continuous spine; this module
owns the one thing that spine does not: the per-piece arioso SURFACE plan, drawn in
the planner (A005: RNG here, never in the executor) and stamped on every span so
render_arioso reconstructs the surface from primitive fields.

The arioso's head cell is SUBJECT material, so it MUST come from the subject generator
(operator LAW 2026-07-13, rescoped 2026-08-04 to subject material only -- a figuration
FIGURE cell is mined from its slice instead, `composition_model.device_schedule_cells`;
this path is unaffected): `generate_pair` draws the pair, `cell_from_subject_pair`
reduces its kopfmotiv to a GestureCell, and its intervals/durations ride the span's
GaitVariant -- NEVER choose_head (the mined pool the minuet melody-core uses, which
violates the law).
See docs/Tier3_Design/arioso_prelude.md S3.
"""

from dataclasses import replace
from fractions import Fraction

from common.constants import GAIT_REGISTER_OFFSETS
from common.domain import (
    AriosoPlan,
    FigurationSpec,
    GaitVariant,
    GeneratedSubjectPair,
    Scoring,
)
from figuration.melody_core.head_from_subject import cell_from_subject_pair
from figuration.melody_core.melody_skeleton import head_reach, melody_register_band
from figuration.melody_core.melody_skeleton_contour import plan_register_trajectory
from planner.progression_planner import plan_figuration_progression
from rng import RngSource

# The per-bar rhythm-class draw pool (arioso_prelude.md S4.1): the singing SUSTAIN
# dominates; MELISMA sprays a decorative burst; SIGH carries a strong-beat
# appoggiatura. Weighted so the surface stays cantabile (sustain-led), not busy.
_ARIOSO_CLASS_POOL: tuple[str, ...] = (
    "sustain", "sustain", "sustain", "sustain", "sustain",
    "melisma", "melisma", "sigh", "sigh",
)
# Gentle minor-friendly per-bar root cycles that wander inside each key area (the
# circle spine modulates BETWEEN areas; tonicise_key_seams adds the V->I at each
# seam). Each opens on 1 (plan_figuration_progression asserts it). Deliberately
# un-busy: the slow harmonic character comes from tempo 66 + one chord per bar. ONE
# is drawn per piece off content_rng (seed_must_vary_everything, operator 2026-07-20),
# so two ariosos differ in HARMONY -- every sung chord-tone landing changes with the
# seed -- not only the drawn contour. A varying harmony also breaks the accidental
# mirror symmetry a fixed cycle let a symmetric contour fall into (the D006 palindrome
# that aborted some seeds). Index 0 is the historical wander.
_ARIOSO_SLOW_CYCLES: tuple[tuple[int, ...], ...] = (
    (1, 4, 6, 2, 5, 1, 4, 5),   # the historical minor-friendly wander
    (1, 6, 4, 2, 5, 1, 2, 5),   # a softer submediant opening
    (1, 4, 5, 6, 2, 5, 1, 4),   # rise into the cadential fifth, then relax
    (1, 2, 6, 4, 5, 1, 4, 5),   # a step-up opening over a lingering close
)
# The accompaniment voicing candidate count (render_arioso maps the rank onto legal
# chord-tone assignments, so every rank yields a valid voicing -- no illegal draw).
_ARIOSO_VOICING_RANKS: int = 4
# The arioso draws its melodic contour from the DIRECTIONAL shapes only (a phrase
# that rises across its span, or falls). The symmetric shapes (arch/valley) are
# excluded: a slow anchor+landing cantabile line over a mirror-symmetric register
# trajectory reads back the same forwards and backwards (an exact pitch palindrome),
# which D006 rightly forbids and which aborted some seeds. A monotonic contour makes
# the first bar's pitch differ from the last's, so the line always has a sense of
# travel by construction (seed_must_vary_everything crash fix, operator 2026-07-20).
_ARIOSO_CONTOURS: tuple[str, ...] = ("rising", "falling")
# The singing tessitura the melody contour is clamped INTO: harpsichord4 shares one
# wide range across four voices, so the melody must stay HIGH (a soprano/alto singing
# band) to leave a clear register gap for the bass (~C3) and two inner voices between.
# Without this clamp the contour swing can drop the line into the accompaniment.
_ARIOSO_MELODY_FLOOR: int = 69   # A4  -- keep the line (even at its head-descent dips)
_ARIOSO_MELODY_CEIL: int = 83    # B5  -- clear above the inner voices; near the RH ceiling


def _draw_bar_class(*, content_rng: RngSource, opening: bool) -> str:
    """One bar's rhythm class. The OPENING bar is a clean SUSTAIN so the piece
    announces its singing line before any burst or sigh."""
    if opening:
        return "sustain"
    return content_rng.choice(_ARIOSO_CLASS_POOL)


def draw_arioso_spans(
    *,
    figurations: list[FigurationSpec],
    pair: GeneratedSubjectPair,
    scoring: Scoring,
    total_bars: int,
    content_rng: RngSource,
    uniform_melisma: bool = False,
) -> list[FigurationSpec]:
    """Stamp the arioso surface on every body span: the subject-generator head cell,
    the global singing/bass register trajectories, the per-bar rhythm-class schedule,
    and a lingering slow root cycle. Deterministic given the seed (A005).

    `uniform_melisma` (surface_algebra.md S7.3): a surface sub-genre whose RHYTHM is not the
    cantabile (a siciliano's dotted_compound) owns its own per-bar cell lengths, so the pitch
    deployment must match its onset count -- the ONE class that adapts to any onset count is
    melisma. When set, every bar is melisma-class, decoupling pitch from the rhythm plane; the
    cantabile arioso keeps its drawn sustain/melisma/sigh schedule (whose cells match the classes)."""
    cell = cell_from_subject_pair(pair)
    slow_cycle: tuple[int, ...] = content_rng.choice(_ARIOSO_SLOW_CYCLES)
    contour: str = content_rng.choice(_ARIOSO_CONTOURS)
    register_offset: int = content_rng.choice(GAIT_REGISTER_OFFSETS)
    mel_inst = scoring.assignments[0]
    bass_inst = scoring.assignments[len(scoring.assignments) - 1]
    head_up, head_down = head_reach(intervals=cell.intervals)
    born_lo, born_hi = melody_register_band(
        sounding_low=mel_inst.sounding_low, sounding_high=mel_inst.sounding_high,
        head_up=head_up, head_down=head_down,
    )
    # Clamp the born-in-compass band INTO the arioso singing tessitura so the contour
    # never drops the line into the accompaniment (harpsichord4 shares one wide range).
    mel_lo: int = max(born_lo, _ARIOSO_MELODY_FLOOR)
    mel_hi: int = min(born_hi, _ARIOSO_MELODY_CEIL)
    assert mel_lo < mel_hi, (
        f"the arioso singing tessitura [{_ARIOSO_MELODY_FLOOR}, {_ARIOSO_MELODY_CEIL}] "
        f"does not fit the melody instrument's born-in-compass band [{born_lo}, "
        f"{born_hi}]; widen the tessitura or check the consort range"
    )
    mel_targets: tuple[int, ...] = plan_register_trajectory(
        contour=contour, register_offset=register_offset, n=total_bars,
        lo=mel_lo, hi=mel_hi,
    )
    bass_targets: tuple[int, ...] = plan_register_trajectory(
        contour=contour, register_offset=register_offset, n=total_bars,
        lo=bass_inst.planning_low(), hi=bass_inst.planning_high(),
    )
    variant: GaitVariant = GaitVariant(
        motif_rank=0, secondary_rank=0, rhythm_plan_rank=0, cadence_rank=0,
        peak_fraction=Fraction(1, 2), peak_steps=0, head_name="arioso",
        head_intervals=cell.intervals, head_durations=cell.durations,
        contour=contour, register_offset=register_offset,
        register_targets=mel_targets, bass_targets=bass_targets, density=0,
    )
    bar_class: tuple[str, ...] = (
        ("melisma",) * total_bars if uniform_melisma
        else tuple(
            _draw_bar_class(content_rng=content_rng, opening=(b == 0))
            for b in range(total_bars)
        )
    )
    plan: AriosoPlan = AriosoPlan(
        bar_class=bar_class,
        voicing_rank=content_rng.randrange(_ARIOSO_VOICING_RANKS),
    )
    return [
        replace(
            fg, lead_voice=0, gait_variant=variant, arioso_plan=plan,
            # The grammar walks the interior now (campaign step 3); `slow_cycle` was the
            # per-piece harmonic-variety draw it replaces. The arioso's slow character comes
            # from tempo 66 and one chord per bar, which A4 measured as Bach's own rate, so
            # nothing about the pacing changes -- only what the roots do inside it.
            progression=plan_figuration_progression(
                span_bars=fg.bars, cycle=slow_cycle, rng=content_rng, key=fg.from_key,
            ),
        )
        for fg in figurations
    ]
