"""Guard a mode-balanced key journey (operator ruling 2026-08-21).

The home mode must DOMINATE: excursions to the OPPOSITE mode (major<->minor)
are a strict minority. A same-mode key move (C major -> G major) is not a mode
excursion; only a change of mode is.

Bound measured on canonical.db (15 inventions, operator 2026-08-21): non-home-
mode bar fraction mean 0.255, median 0.238, MAX 0.44; 0/15 reach 0.50. A route
whose opposite-mode bars exceed Bach's ceiling is refused at the draw, never
repaired at source. This module owns only the CAP; the invention route drawer
(`imitative.imitative_journey.draw_route`) composes candidate routes and keeps only
the ones `keeps_home_mode_dominant` admits, throwing if none does (no-fallback).

The fraction is estimated from the journey's Roman-numeral labels using the
SAME proportional placement the executor applies (`base_journey`) under the SAME
`JourneyShape` the caller hands the executor -- the spec's first area ~35% and
tonic return ~80% by default, the slice's measured station shares for the
imitative model (ruling (b), 2026-09-23) -- middle areas dividing the remainder
equally. A guard estimating one shape while the piece is placed by another would
cap bars the piece never sounds. The placement is scale-free in fractions, so a
reference length suffices.
"""
from planner.key_journey_resolver import ROMAN_OFFSETS
from planner.key_planner_journey_shape import HISTORICAL_SHAPE, JourneyShape, base_journey

# canonical.db, 15 inventions (operator 2026-08-21): non-home-mode bar fraction
# MAX 0.44, median 0.238. The home mode leads; excursions cap at Bach's ceiling.
MODE_EXCURSION_BAR_FRACTION_MAX: float = 0.44
# A MINOR home visits the major only briefly (operator 2026-11-28: "all minor key plans must visit major keys only
# briefly", a plaintive piece must stay very minor): a tighter ceiling than Bach's, for every genre.
MINOR_HOME_EXCURSION_BAR_FRACTION_MAX: float = 0.20

# Fractions are scale-free; a long reference length makes the proportional
# rounding in `base_journey` negligible.
_REFERENCE_BARS: int = 1000


def non_home_mode_bar_fraction(
    *, journey_labels: list[str], home_mode: str, shape: JourneyShape = HISTORICAL_SHAPE,
) -> float:
    """The fraction of the journey's bars that live in the OPPOSITE mode.

    `journey_labels` is the full Roman-numeral itinerary (exposition + development
    + closing tonic), each label a key of `ROMAN_OFFSETS`. `home_mode` is the
    piece's own mode ('major' | 'minor'). `shape` is the placement the executor
    will apply to this journey."""
    assert home_mode in ("major", "minor"), (
        f"home_mode must be 'major' or 'minor'; got {home_mode!r}"
    )
    assert journey_labels, "journey_labels must not be empty"
    for label in journey_labels:
        assert label in ROMAN_OFFSETS, (
            f"unknown Roman numeral label {label!r}; known: {sorted(ROMAN_OFFSETS)}"
        )

    merged: list[str] = [journey_labels[0]]
    for label in journey_labels[1:]:
        if label != merged[-1]:
            merged.append(label)

    spans: list[tuple[int, str]] = base_journey(
        merged=merged, total_bars=_REFERENCE_BARS, shape=shape,
    )
    starts: list[int] = [bar for bar, _ in spans]
    ends: list[int] = starts[1:] + [_REFERENCE_BARS + 1]
    excursion_bars: int = sum(
        ends[i] - starts[i]
        for i, (_, label) in enumerate(spans)
        if ROMAN_OFFSETS[label][1] != home_mode
    )
    return excursion_bars / _REFERENCE_BARS


def keeps_home_mode_dominant(
    *, journey_labels: list[str], home_mode: str, shape: JourneyShape = HISTORICAL_SHAPE,
) -> bool:
    """True iff the opposite-mode bars stay within Bach's measured ceiling. The one admissibility
    test every route drawer applies (imitative.imitative_journey.draw_route): the cap is the
    ruling; how a route is composed is the drawer's concern, not this guard's."""
    fraction: float = non_home_mode_bar_fraction(
        journey_labels=journey_labels, home_mode=home_mode, shape=shape,
    )
    ceiling: float = MINOR_HOME_EXCURSION_BAR_FRACTION_MAX if home_mode == "minor" else MODE_EXCURSION_BAR_FRACTION_MAX
    return fraction <= ceiling
