"""Kopfmotiv candidate scoring: transform-utility total and melodic quality.

Split out of ``objective`` (M008 module-size). ``score_kopfmotiv`` computes the
per-candidate transform-utility score by combining the transform counts
(imported from ``objective_transform_counts``) with a melodic-quality score via
the viewpoint registry. ``_score_melodic_quality`` and its component helpers
carry the seven equally-weighted melodic components.
"""

from fractions import Fraction

from common.domain import ResolvedBrief
from theory.sg_constants import (
    CHORD_TONES,
)
from subject_generator.km_types import KopfmotivCandidate
from subject_generator.kopfmotiv_viewpoints import (
    RawComponents,
    profile_for_genre,
    weighted_total,
)
from subject_generator.objective_transform_counts import (
    CANONICAL_KEYS,
    compute_fragmentation_score,
    count_clean_inversion_keys,
    count_clean_stretto_offsets,
    count_transposable_levels,
)


def score_kopfmotiv(
    degrees: tuple[int, ...],
    pitch_levels: tuple[int, ...],
    brief: ResolvedBrief,
    harmonic_slots: list[str],
    durations: list[Fraction],
    answer_degrees: tuple[int, ...],
    answer_durations: list[Fraction],
    span_limit: int,
) -> KopfmotivCandidate:
    """Compute the full transform-utility score for a Kopfmotiv candidate."""
    genre_type: str = _derive_genre_type(brief=brief)

    n_stretto: int = count_clean_stretto_offsets(
        degrees=degrees,
        durations=durations,
        answer_degrees=answer_degrees,
        answer_durations=answer_durations,
        metre=brief.metre,
    )
    km_stretto_offset: Fraction = sum(durations, Fraction(0))
    n_inv: int = count_clean_inversion_keys(
        degrees=degrees,
        durations=durations,
        stretto_offset=km_stretto_offset,
        metre=brief.metre,
    )
    n_trans: int = count_transposable_levels(
        degrees=degrees,
        durations=durations,
        metre=brief.metre,
    )
    frag: int = compute_fragmentation_score(
        degrees=degrees,
        durations=durations,
        mode=brief.mode,
        metre=brief.metre,
    )

    # `min_characteristic_leap_semitones` was passed here and never read in the body --
    # a dead argument, dropped rather than left to imply the affect's leap floor reaches
    # this score. The floor that DOES bite is the interest gate's, in kopfmotiv_filters.
    melodic: float = _score_melodic_quality(
        degrees=degrees,
        pitch_levels=pitch_levels,
        span_limit=span_limit,
        mode=brief.mode,
        contour=brief.contour,
    )

    # The viewpoint registry owns normalisation + weighting.  Each viewpoint
    # maps a RawComponents field into [0, 1] and the genre profile weight-sums
    # them in the registry's declaration order (stretto, inversion,
    # fragmentation, sequence, melodic) -- the same order, and the same
    # denominators (note count for stretto, len(CANONICAL_KEYS) for inversion,
    # 5 for sequence, 1 for fragmentation), so the weighted total is identical.
    raw: RawComponents = RawComponents(
        n_clean_stretto_offsets=n_stretto,
        n_clean_inversion_keys=n_inv,
        n_transposable_levels=n_trans,
        fragmentation_score=frag,
        melodic_score=melodic,
        n_degrees=len(degrees),
        n_inversion_keys=len(CANONICAL_KEYS),
    )
    total_score: float = weighted_total(
        raw=raw,
        profile=profile_for_genre(genre_type=genre_type),
    )

    return KopfmotivCandidate(
        degrees=degrees,
        durations=tuple(durations),
        pitch_levels=pitch_levels,
        stretto_offset=km_stretto_offset,
        score=total_score,
        n_clean_stretto_offsets=n_stretto,
        n_clean_inversion_keys=n_inv,
        n_transposable_levels=n_trans,
        fragmentation_score=frag,
        melodic_score=melodic,
    )


def _contour_alignment(
    contour: str, levels: tuple[int, ...], n: int,
) -> float:
    """Soft-match score of the realised line against the intended *contour*
    (A001: early-return dispatch, not a registry-shaped if/elif chain)."""
    if contour == "arch":
        has_internal_peak: bool = any(
            levels[i] > levels[0] and levels[i] > levels[-1]
            for i in range(1, n - 1)
        ) if n >= 3 else False
        return 1.0 if has_internal_peak else 0.3
    if contour == "ascending":
        return 1.0 if levels[-1] > levels[0] else 0.3
    if contour == "descending":
        return 1.0 if levels[-1] < levels[0] else 0.3
    return 0.5


def _interval_variety(levels: tuple[int, ...], n: int) -> float:
    """Distinct absolute interval SIZES / (n - 1).

    The mod-7 fold this used to apply (`min(raw, 7 - raw)`) existed only to undo the
    octave wrap of the degree representation; on pitch levels there is no wrap to undo
    and folding would actively lie -- it maps an octave onto a unison and a seventh onto
    a second, which for a figure are the opposite of the same interval."""
    intervals: set[int] = set()
    for i in range(n - 1):
        intervals.add(abs(levels[i + 1] - levels[i]))
    return len(intervals) / (n - 1)


def _contour_change_ratio(levels: tuple[int, ...], n: int) -> float:
    """Direction reversals / max possible reversals (also absorbs the old
    direction-change requirement)."""
    signs: list[int] = []
    for i in range(1, n):
        diff: int = levels[i] - levels[i - 1]
        if diff > 0:
            signs.append(1)
        elif diff < 0:
            signs.append(-1)
    changes: int = 0
    prev_sign: int | None = None
    for s in signs:
        if prev_sign is not None and s != prev_sign:
            changes += 1
        prev_sign = s
    max_changes: int = max(1, len(signs) - 1)
    return changes / max_changes


def _max_leap_norm(levels: tuple[int, ...], n: int) -> float:
    """Largest raw (unwrapped) leap normalised so a fourth (3 steps) = 1.0."""
    max_leap: int = 0
    for i in range(n - 1):
        max_leap = max(max_leap, abs(levels[i + 1] - levels[i]))
    return min(1.0, max_leap / 3)


def _score_melodic_quality(
    degrees: tuple[int, ...],
    pitch_levels: tuple[int, ...],
    span_limit: int,
    mode: str,
    contour: str,
) -> float:
    """Score melodic interest of a head in [0, 1].

    Seven components equally weighted -- absorbs the taste preferences
    that were previously hard gates in _passes_degree_filters:

    From original scoring:
    1. Span: (max - min) / span_limit.
    2. Interval variety: distinct absolute intervals / (n - 1).
    3. Contour changes: direction reversals / max possible.
    4. Characteristic leap: largest interval / affect floor.
    5. Contour alignment: soft match against affect contour.

    Migrated from hard filters:
    6. Tonic economy: penalises tonic saturation (was KM_TONIC_MAX_COUNT).
    7. Closing strength: rewards closing on I/V chord tones (was closing_set gate).

    **The two representations are not interchangeable, and 1-5 read PITCH LEVELS.**
    ``degrees`` are wrapped (``((d - 1 + iv) % 7) + 1``); ``pitch_levels`` are the
    cumulative, unwrapped line -- and the CELL the caller finally builds is made of
    pitch-level differences (`spun_cell._cell_of`). Components 1-5 are pitch-SHAPE
    questions (how wide, which intervals, which direction, how far it leaps, what
    contour) and were measuring the wrapped representation, which cannot answer any of
    them: it capped every span at 6 against a span_limit of 9, folded a seventh onto a
    second, and read a DESCENDING fifth from the tonic as ASCENDING. Worse, it scored a
    rising fourth and a falling fifth IDENTICALLY -- they wrap to the same degrees -- so
    the choice between them fell through to enumeration order, and every generated
    prelude figure opened by dropping a fifth for no musical reason.

    The formulas and their constants are unchanged: `span_limit` was always documented
    as a diatonic-STEP span and `_max_leap_norm` as a "raw (unwrapped)" leap, so this
    passes them the representation they were written for.

    Components 6 and 7 stay on ``degrees``: tonic economy and closing strength are
    harmonic-FUNCTION questions, and a scale degree is exactly the right frame for both.
    """
    n: int = len(degrees)
    if n < 2:
        return 0.0
    assert len(pitch_levels) == n, (
        f"degrees and pitch_levels describe the same head and must agree in length; "
        f"got {n} degrees against {len(pitch_levels)} levels")

    # 1. Span
    span: int = max(pitch_levels) - min(pitch_levels)
    norm_span: float = min(1.0, span / max(1, span_limit))

    # 2. Interval variety
    norm_variety: float = _interval_variety(levels=pitch_levels, n=n)

    # 3. Contour changes (also absorbs the old direction-change requirement)
    norm_contour: float = _contour_change_ratio(levels=pitch_levels, n=n)

    # 4. Characteristic leap bonus (raw interval, no wrapping)
    norm_leap: float = _max_leap_norm(levels=pitch_levels, n=n)

    # 5. Contour alignment
    norm_contour_align: float = _contour_alignment(
        contour=contour, levels=pitch_levels, n=n,
    )

    # 6. Tonic economy (migrated from hard KM_TONIC_MAX_COUNT gate)
    tonic_count: int = sum(1 for d in degrees if d == 1)
    norm_tonic: float = 1.0 - (tonic_count / n)

    # 7. Closing strength (migrated from hard closing_set gate)
    closing_tones: frozenset[int] = (
        CHORD_TONES["I"] | CHORD_TONES["V"] if mode == "major"
        else CHORD_TONES["i"] | CHORD_TONES["v"]
    )
    norm_closing: float = 1.0 if degrees[-1] in closing_tones else 0.3

    return (
        norm_span + norm_variety + norm_contour + norm_leap
        + norm_contour_align + norm_tonic + norm_closing
    ) / 7


def _derive_genre_type(brief: ResolvedBrief) -> str:
    """Derive genre type from brief.stretto."""
    if brief.stretto in ("required", "expected"):
        return "fugue"
    return "invention"
