"""FormalPlan assembler — brief + subject pair in, validated plan out.

Builds the model-agnostic spine (key_planner -> arc_planner ->
cadence_planner) then hands off to the composition_model strategy
(registry dispatch on brief.composition_model, genre_pluralism.md §11):
the model builds its own sections, runs its invariant subset
(planner.plan_invariants, mirroring validation/formal_plan.als), and
builds the harmonic grid over them. Spec: docs/Tier4_Specs/planner.md.
"""

import logging
import random
from fractions import Fraction

from common.constants import (
    CADENCE_TEMPLATES_PATH,
    SEED_CADENCE_VARIANT_SALT,
    SEED_CONTENT_VARIANT_SALT,
    SEED_FORM_BARS_SALT,
    SEED_FORM_JITTER_SALT,
)
from common.domain import (
    CadenceSpec,
    DramaturgicArc,
    FormalPlan,
    GeneratedSubjectPair,
    ResolvedBrief,
    Scoring,
)
from composition_model import PlanSections, get_model
# Re-exported for external callers and the figuration_test fixtures, which
# import the invariant validators from formal_planner (their historical home).
from planner.plan_invariants import (  # noqa: F401
    validate_cadence_invariants,
    validate_figuration_invariants,
    validate_plan_invariants,
    validate_variation_invariants,
)
from planner import arc_planner
from subject_generator.metre import bar_length
from tracer import get_tracer

_logger: logging.Logger = logging.getLogger(__name__)

# v1_plan ruling 2: one 2-voice invention, ~30-40 bars. 34 sits mid-range.
# `full` is the gesture-audition test genre (invention-shaped): it
# admits every head gesture so the operator can hear each one. Its bar
# geometry mirrors invention.
# `prelude` is the figuration probe genre (prelude_probe.md). Its bar
# geometry mirrors `full` so a prelude and a full invention can be
# auditioned on the same brief/seed with form as the only variable.
# `minuet` is the periodic (binary-form) probe genre (periodic_probe.md).
# Its bar geometry is EVEN so the binary midpoint splits two symmetric
# halves; the range step is 4 (whole 4-bar phrase units), all even.
# `chaconne` is the variation/ground genre (variation_probe.md). Its bar
# geometry is a MULTIPLE OF THE GROUND LENGTH (4) so whole ground cycles tile
# the body exactly, the final cycle handing its closing two bars to the PAC;
# 32 bars = seven full ground statements plus the cadential lead-in.
GENRE_DEFAULT_BARS: dict[str, int] = {
    "invention": 34,
    "fugue_2":   48,
    "full":      34,
    "prelude":   34,
    "minuet":    16,
    "chaconne":  32,
    "sinfonia":  34,
}
GENRE_MIN_BARS: dict[str, int] = {
    "invention": 12,
    "fugue_2":   20,
    "full":      12,
    "prelude":   12,
    "minuet":    8,
    "chaconne":  8,
    "sinfonia":  12,
}
# Seed-drawn bar counts (v1.3 item 1, OD-1 tier 1): the genre's
# breathing room. An explicit total_bars (brief/CLI) overrides.
GENRE_BARS_RANGE: dict[str, tuple[int, int]] = {
    "invention": (30, 40),
    "fugue_2":   (44, 52),
    "full":      (30, 40),
    "prelude":   (30, 40),
    "minuet":    (16, 16),
    "chaconne":  (32, 32),
    "sinfonia":  (30, 40),
}


def default_total_bars(genre: str) -> int:
    assert genre in GENRE_DEFAULT_BARS, (
        f"No default bar count for genre {genre!r}; known: "
        f"{sorted(GENRE_DEFAULT_BARS)}"
    )
    return GENRE_DEFAULT_BARS[genre]


def plan(
    brief: ResolvedBrief,
    pair: GeneratedSubjectPair | None,
    scoring: Scoring,
    tension_curve: str,
    total_bars: int | None = None,
) -> FormalPlan:
    """Produce a complete, coverage-validated FormalPlan.

    tension_curve: a named template from tension_curves.yaml — the
    brief field if present, else the affect's default_tension_curve
    (resolution happens in the driver; this function takes the
    resolved name).
    """
    genre: str = brief.genre
    assert genre in GENRE_MIN_BARS, f"Unknown genre {genre!r}"
    jitter_rng: random.Random | None = None
    if total_bars is not None:
        # Explicit bars (brief/CLI) pin the geometry: no seed form.
        bars: int = total_bars
    else:
        # Seed-aware form (v1.3 item 1, OD-1 tier 1; A005: RNG in the
        # planner, determinism in the executor — same seed, same form).
        lo, hi = GENRE_BARS_RANGE[genre]
        bars = random.Random(brief.seed + SEED_FORM_BARS_SALT).randint(lo, hi)
        jitter_rng = random.Random(brief.seed + SEED_FORM_JITTER_SALT)
    if bars < GENRE_MIN_BARS[genre]:
        raise ValueError(
            f"total_bars {bars} below the {genre} minimum {GENRE_MIN_BARS[genre]}"
        )
    if len(scoring.assignments) != brief.voice_count:
        raise ValueError(
            f"scoring has {len(scoring.assignments)} assignments for "
            f"{brief.voice_count} voices"
        )

    arc: DramaturgicArc = arc_planner.plan_arc(
        total_bars=bars,
        curve_name=tension_curve,
        scoring=scoring,
    )
    # The Form-axis grammar owns its spine (the key journey + cadence plan)
    # and its sections (genre_pluralism.md §11; registry dispatch, not a
    # branch). The default spine is the shared allocate+plan_cadences; the
    # periodic model overrides it for binary I→V ‖ V→I motion.
    model = get_model(brief.composition_model)
    # The cadence variant stream (A005: RNG in the planner). Seeded from the
    # brief so a piece's cadence choices are reproducible, and salted so the
    # stream is decorrelated from the form draws. Pinned bars or seed-form
    # both get a live cadence stream — the variety is independent of seed-form.
    cadence_rng: random.Random = random.Random(brief.seed + SEED_CADENCE_VARIANT_SALT)
    key_journey: list[tuple[int, str]]
    cadences: list[CadenceSpec]
    key_journey, cadences = model.plan_spine(
        brief=brief,
        total_bars=bars,
        jitter_rng=jitter_rng,
        arc=arc,
        scoring=scoring,
        metre=brief.metre,
        templates_path=CADENCE_TEMPLATES_PATH,
        inversion_interval=brief.inversion_distances[0],
        cadence_rng=cadence_rng,
    )
    get_tracer().trace_decision(
        f"L1 SeedForm: bars={bars} "
        f"journey={'-'.join(brief.subject_key_path)} "
        f"jitter={'on' if jitter_rng is not None else 'off'}"
    )
    bl: Fraction = bar_length(metre=brief.metre)

    # The surface-content variety stream (A005: RNG in the planner), salted to
    # decorrelate it from the form and cadence streams. The periodic model draws
    # its per-piece gait melody variant from this; other models ignore it.
    content_rng: random.Random = random.Random(
        brief.seed + SEED_CONTENT_VARIANT_SALT
    )
    sections: PlanSections = model.build_sections(
        brief=brief,
        pair=pair,
        scoring=scoring,
        arc=arc,
        cadences=cadences,
        key_journey=key_journey,
        total_bars=bars,
        content_rng=content_rng,
    )

    formal_plan: FormalPlan = FormalPlan(
        genre=genre,
        voice_count=brief.voice_count,
        total_bars=bars,
        bar_length=bl,
        entries=sections.entries,
        episodes=sections.episodes,
        cadences=cadences,
        arc=arc,
        harmonic_grid=sections.harmonic_grid,
        coverage_validated=True,
        figurations=sections.figurations,
    )
    get_tracer().trace_decision(
        f"L1 KeyJourney: " + " ".join(f"{k}@{b}" for b, k in key_journey)
    )
    for s in sections.harmonic_grid.slots:
        bar_no: int = int(s.start / bl) + 1
        beat_tag: str = "" if s.start % bl == 0 else ".5"
        prep_tag: str = " prep" if s.is_dominant_prep else ""
        get_tracer().trace_decision(
            f"L2h Harmony bar {bar_no}{beat_tag} {s.local_key} "
            f"{s.numeral} {s.function}{prep_tag}"
        )
    return formal_plan
