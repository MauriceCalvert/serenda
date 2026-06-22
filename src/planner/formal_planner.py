"""FormalPlan assembler — brief + subject pair in, validated plan out.

Orchestrates key_planner -> arc_planner -> cadence_planner ->
entry_planner -> episode_planner and runs the runtime invariant
checks mirroring validation/formal_plan.als (coverage, non-overlap,
stretto-iff-delay, cadence spans, last-cadence-PAC, voice coverage).
Spec: docs/Tier4_Specs/planner.md.
"""

import logging
import math
import random
from fractions import Fraction

from common.constants import (
    CADENCE_TEMPLATES_PATH,
    SEED_FORM_BARS_SALT,
    SEED_FORM_JITTER_SALT,
    SEED_FORM_TIER2_SALT,
    SEED_FORM_VARIES_VOICE_ORDER,
)
from common.domain import (
    CadenceSpec,
    DramaturgicArc,
    EntrySpec,
    EpisodeSpec,
    FigurationSpec,
    FormalPlan,
    GeneratedSubjectPair,
    HarmonicGrid,
    ResolvedBrief,
    Scoring,
)
from episode.episode_planner import plan_episodes
from planner import arc_planner, cadence_planner, entry_planner
from planner.harmonic_planner import plan_harmonic_grid
from planner.key_planner import allocate_key_bars, key_at_bar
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
GENRE_DEFAULT_BARS: dict[str, int] = {
    "invention": 34,
    "fugue_2":   48,
    "full":      34,
    "prelude":   34,
}
GENRE_MIN_BARS: dict[str, int] = {
    "invention": 12,
    "fugue_2":   20,
    "full":      12,
    "prelude":   12,
}
# Seed-drawn bar counts (v1.3 item 1, OD-1 tier 1): the genre's
# breathing room. An explicit total_bars (brief/CLI) overrides.
GENRE_BARS_RANGE: dict[str, tuple[int, int]] = {
    "invention": (30, 40),
    "fugue_2":   (44, 52),
    "full":      (30, 40),
    "prelude":   (30, 40),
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

    entry_voice_order: list[int] | None = None
    if SEED_FORM_VARIES_VOICE_ORDER:
        # Tier-2 seed knob (OD-1: wired but frozen at default False).
        entry_voice_order = random.Random(
            brief.seed + SEED_FORM_TIER2_SALT,
        ).choice([[0, 1], [1, 0]])

    key_journey: list[tuple[int, str]] = allocate_key_bars(
        keys=brief.subject_key_path,
        total_bars=bars,
        jitter_rng=jitter_rng,
    )
    get_tracer().trace_decision(
        f"L1 SeedForm: bars={bars} "
        f"journey={'-'.join(brief.subject_key_path)} "
        f"jitter={'on' if jitter_rng is not None else 'off'}"
    )
    arc: DramaturgicArc = arc_planner.plan_arc(
        total_bars=bars,
        curve_name=tension_curve,
        scoring=scoring,
    )
    cadences: list[CadenceSpec] = cadence_planner.plan_cadences(
        key_journey=key_journey,
        arc=arc,
        total_bars=bars,
        metre=brief.metre,
        scoring=scoring,
        templates_path=CADENCE_TEMPLATES_PATH,
        inversion_interval=brief.inversion_distances[0],
    )
    bl: Fraction = bar_length(metre=brief.metre)

    entries: list[EntrySpec] = []
    episodes: list[EpisodeSpec] = []
    figurations: list[FigurationSpec] = []

    if brief.composition_model == "figuration":
        # The prelude path (prelude_probe.md §4): no subject, no entries,
        # no skeleton-sequenced episodes. Figuration spans cover every
        # non-cadence bar from bar 1; the body is realised over the
        # progression-driven grid. The pair is never generated or consulted.
        figurations = _figuration_spans(
            cadences=cadences, key_journey=key_journey, total_bars=bars,
        )
        validate_figuration_invariants(
            figurations=figurations, cadences=cadences, total_bars=bars,
        )
        harmonic_grid: HarmonicGrid = plan_harmonic_grid(
            key_journey=key_journey,
            cadences=cadences,
            entries=entries,
            episodes=episodes,
            total_bars=bars,
            metre=brief.metre,
            figurations=figurations,
        )
    else:
        assert pair is not None, "the imitative model needs a subject pair"
        entries = entry_planner.plan_entries(
            key_journey=key_journey,
            cadences=cadences,
            arc=arc,
            pair=pair,
            voice_count=brief.voice_count,
            total_bars=bars,
            scoring=scoring,
            entry_voice_order=entry_voice_order,
            anacrusis=brief.anacrusis,
        )
        episodes = plan_episodes(
            entries=entries,
            cadences=cadences,
            key_journey=key_journey,
            pair=pair,
            voice_count=brief.voice_count,
            total_bars=bars,
            arc=arc,
            scoring=scoring,
            scope=brief.scope,
        )
        validate_plan_invariants(
            entries=entries,
            episodes=episodes,
            cadences=cadences,
            total_bars=bars,
            voice_count=brief.voice_count,
        )
        harmonic_grid = plan_harmonic_grid(
            key_journey=key_journey,
            cadences=cadences,
            entries=entries,
            episodes=episodes,
            total_bars=bars,
            metre=brief.metre,
            pair=pair,
        )

    formal_plan: FormalPlan = FormalPlan(
        genre=genre,
        voice_count=brief.voice_count,
        total_bars=bars,
        bar_length=bl,
        entries=entries,
        episodes=episodes,
        cadences=cadences,
        arc=arc,
        harmonic_grid=harmonic_grid,
        coverage_validated=True,
        figurations=figurations,
    )
    get_tracer().trace_decision(
        f"L1 KeyJourney: " + " ".join(f"{k}@{b}" for b, k in key_journey)
    )
    for s in harmonic_grid.slots:
        bar_no: int = int(s.start / bl) + 1
        beat_tag: str = "" if s.start % bl == 0 else ".5"
        prep_tag: str = " prep" if s.is_dominant_prep else ""
        get_tracer().trace_decision(
            f"L2h Harmony bar {bar_no}{beat_tag} {s.local_key} "
            f"{s.numeral} {s.function}{prep_tag}"
        )
    return formal_plan


# ---------------------------------------------------------------------------
# Runtime invariants — mirror of validation/formal_plan.als
# ---------------------------------------------------------------------------


def _entry_range(e: EntrySpec) -> range:
    return range(e.bar, e.bar + e.entry_bars)


def _episode_range(ep: EpisodeSpec) -> range:
    return range(ep.start_bar, ep.start_bar + ep.bars)


def _cadence_range(c: CadenceSpec) -> range:
    return range(c.bar - c.bars + 1, c.bar + 1)


def _validate_cadence_invariants(cadences: list[CadenceSpec]) -> None:
    """Cadence kind/span consistency and last-cadence-PAC — the part of
    the formal-plan invariants every composition_model shares (a piece
    of any model must close with a final PAC)."""
    for c in cadences:
        if c.cadence_type in ("PAC", "IAC", "DC") and c.bars != 2:
            raise ValueError(
                f"{c.cadence_type} at bar {c.bar} spans {c.bars} bars "
                f"(formal_plan.als PAC_IAC_DC_SpanTwo)"
            )
        if c.cadence_type == "HC" and c.bars not in (1, 2):
            raise ValueError(
                f"HC at bar {c.bar} spans {c.bars} bars "
                f"(formal_plan.als HCSpanOneOrTwo)"
            )
    if not cadences:
        raise ValueError("plan has no cadences (formal_plan.als wf_plan)")
    last: CadenceSpec = max(cadences, key=lambda c: c.bar)
    if last.cadence_type != "PAC":
        raise ValueError(
            f"last cadence at bar {last.bar} is {last.cadence_type}, not PAC "
            f"(formal_plan.als LastCadenceIsPAC)"
        )


def validate_plan_invariants(
    entries: list[EntrySpec],
    episodes: list[EpisodeSpec],
    cadences: list[CadenceSpec],
    total_bars: int,
    voice_count: int,
) -> None:
    """Raise ValueError on any violated formal_plan.als invariant."""
    # Coverage map: bar -> owning sections.
    owners: dict[int, list[str]] = {b: [] for b in range(1, total_bars + 1)}
    for e in entries:
        for b in _entry_range(e):
            assert 1 <= b <= total_bars, f"entry bar {b} out of bounds"
            owners[b].append(f"Entry@{e.bar}")
    for ep in episodes:
        for b in _episode_range(ep):
            assert 1 <= b <= total_bars, f"episode bar {b} out of bounds"
            owners[b].append(f"Episode@{ep.start_bar}")
    for c in cadences:
        for b in _cadence_range(c):
            assert 1 <= b <= total_bars, f"cadence bar {b} out of bounds"
            owners[b].append(f"Cadence@{c.bar}")

    gaps: list[int] = [b for b, o in owners.items() if len(o) == 0]
    if gaps:
        raise ValueError(f"Coverage gaps at bars {gaps} (formal_plan.als NoGaps)")
    overlaps: list[str] = [
        f"bar {b}: {' + '.join(o)}" for b, o in owners.items() if len(o) > 1
    ]
    if overlaps:
        raise ValueError(
            "Section overlaps (formal_plan.als no_cross_overlap): "
            + "; ".join(overlaps)
        )

    # Stretto iff delay.
    for e in entries:
        if (e.treatment == "stretto") != (e.delay is not None):
            raise ValueError(
                f"Entry at bar {e.bar}: treatment {e.treatment!r} with "
                f"delay {e.delay!r} (formal_plan.als StrettoIffDelay)"
            )

    _validate_cadence_invariants(cadences=cadences)

    # Voice coverage and index validity.
    leads: set[int] = {e.lead_voice for e in entries}
    for v in range(voice_count):
        if v not in leads:
            raise ValueError(
                f"voice {v} never leads an entry (formal_plan.als AllVoicesCovered)"
            )
    for e in entries:
        if not 0 <= e.lead_voice < voice_count:
            raise ValueError(f"entry lead_voice {e.lead_voice} out of range")
    for ep in episodes:
        if not 0 <= ep.lead_voice < voice_count:
            raise ValueError(f"episode lead_voice {ep.lead_voice} out of range")
    if len(entries) < voice_count:
        raise ValueError(
            f"{len(entries)} entries < {voice_count} voices "
            f"(formal_plan.als EntryCountAtLeastVoices)"
        )


# ---------------------------------------------------------------------------
# Figuration model (prelude) — placement and invariants
# ---------------------------------------------------------------------------


def _figuration_spans(
    cadences: list[CadenceSpec],
    key_journey: list[tuple[int, str]],
    total_bars: int,
) -> list[FigurationSpec]:
    """The figuration body: maximal runs of non-cadence bars, split at
    key-journey boundaries so each span sounds in ONE local key
    (prelude_probe.md §4.3). Covers every non-cadence bar from bar 1;
    the cadence stamps own the rest. The upper voice (0) figures, the
    lower (1) supports the bass."""
    cadence_bars: set[int] = set()
    for c in cadences:
        for b in range(c.bar - c.bars + 1, c.bar + 1):
            cadence_bars.add(b)

    spans: list[FigurationSpec] = []
    start: int | None = None
    span_key: str | None = None
    for bar in range(1, total_bars + 1):
        if bar in cadence_bars:
            if start is not None:
                spans.append(FigurationSpec(
                    start_bar=start, bars=bar - start,
                    from_key=span_key, lead_voice=0,
                ))
                start = None
            continue
        key: str = key_at_bar(key_journey=key_journey, bar=bar)
        if start is None:
            start, span_key = bar, key
        elif key != span_key:
            spans.append(FigurationSpec(
                start_bar=start, bars=bar - start,
                from_key=span_key, lead_voice=0,
            ))
            start, span_key = bar, key
    if start is not None:
        spans.append(FigurationSpec(
            start_bar=start, bars=total_bars + 1 - start,
            from_key=span_key, lead_voice=0,
        ))
    return spans


def validate_figuration_invariants(
    figurations: list[FigurationSpec],
    cadences: list[CadenceSpec],
    total_bars: int,
) -> None:
    """The figuration model's invariant set (prelude_probe.md §4.2):
    coverage / non-overlap / last-cadence-PAC. The entry-coverage family
    (every voice leads an entry, entries >= voice_count, stretto-iff-delay)
    is dropped — it is false for a prelude by design."""
    owners: dict[int, list[str]] = {b: [] for b in range(1, total_bars + 1)}
    for fg in figurations:
        assert fg.bars >= 1, f"figuration span at bar {fg.start_bar} has no bars"
        for b in range(fg.start_bar, fg.start_bar + fg.bars):
            assert 1 <= b <= total_bars, f"figuration bar {b} out of bounds"
            owners[b].append(f"Figuration@{fg.start_bar}")
    for c in cadences:
        for b in range(c.bar - c.bars + 1, c.bar + 1):
            assert 1 <= b <= total_bars, f"cadence bar {b} out of bounds"
            owners[b].append(f"Cadence@{c.bar}")

    gaps: list[int] = [b for b, o in owners.items() if len(o) == 0]
    if gaps:
        raise ValueError(
            f"Figuration coverage gaps at bars {gaps} (formal_plan.als NoGaps)"
        )
    overlaps: list[str] = [
        f"bar {b}: {' + '.join(o)}" for b, o in owners.items() if len(o) > 1
    ]
    if overlaps:
        raise ValueError(
            "Figuration section overlaps (formal_plan.als no_cross_overlap): "
            + "; ".join(overlaps)
        )

    _validate_cadence_invariants(cadences=cadences)
