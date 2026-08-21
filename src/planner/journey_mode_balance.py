"""Draw and guard a mode-balanced key journey (operator ruling 2026-08-21).

The home mode must DOMINATE: excursions to the OPPOSITE mode (major<->minor)
are a strict minority. A same-mode key move (C major -> G major) is not a mode
excursion; only a change of mode is.

Bound measured on canonical.db (15 inventions, operator 2026-08-21): non-home-
mode bar fraction mean 0.255, median 0.238, MAX 0.44; 0/15 reach 0.50. A drawn
route whose opposite-mode bars exceed Bach's ceiling is refused at the draw
(the planner redraws / throws), never repaired at source.

The fraction is estimated from the journey's Roman-numeral labels using the
SAME proportional placement the executor applies (`base_journey`): first area
~35%, tonic return ~80%, middle areas dividing the remainder equally. The
placement is scale-free in fractions, so a reference length suffices.
"""
import itertools
import random

from planner.key_journey_resolver import ROMAN_OFFSETS
from planner.key_planner_journey_shape import base_journey

# canonical.db, 15 inventions (operator 2026-08-21): non-home-mode bar fraction
# MAX 0.44, median 0.238. The home mode leads; excursions cap at Bach's ceiling.
MODE_EXCURSION_BAR_FRACTION_MAX: float = 0.44

# Fractions are scale-free; a long reference length makes the proportional
# rounding in `base_journey` negligible.
_REFERENCE_BARS: int = 1000

# The development ROUTE is a seed choice: the full genre pool, or any one-shorter
# order-preserving subset (v1.3 item 1, OD-1 tier 1). Two seeds stop travelling
# the same road. Below this length there is no subset to vary.
_MIN_ROUTE_FOR_VARIANTS: int = 3


def non_home_mode_bar_fraction(*, journey_labels: list[str], home_mode: str) -> float:
    """The fraction of the journey's bars that live in the OPPOSITE mode.

    `journey_labels` is the full Roman-numeral itinerary (exposition + development
    + closing tonic), each label a key of `ROMAN_OFFSETS`. `home_mode` is the
    piece's own mode ('major' | 'minor')."""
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
        merged=merged, total_bars=_REFERENCE_BARS,
    )
    starts: list[int] = [bar for bar, _ in spans]
    ends: list[int] = starts[1:] + [_REFERENCE_BARS + 1]
    excursion_bars: int = sum(
        ends[i] - starts[i]
        for i, (_, label) in enumerate(spans)
        if ROMAN_OFFSETS[label][1] != home_mode
    )
    return excursion_bars / _REFERENCE_BARS


def keeps_home_mode_dominant(*, journey_labels: list[str], home_mode: str) -> bool:
    """True iff the opposite-mode bars stay within Bach's measured ceiling."""
    fraction: float = non_home_mode_bar_fraction(
        journey_labels=journey_labels, home_mode=home_mode,
    )
    return fraction <= MODE_EXCURSION_BAR_FRACTION_MAX


def draw_mode_balanced_route(
    *,
    exposition_labels: list[str],
    dev_journey: list[str],
    tonic: str,
    home_mode: str,
    seed: int,
    salt: int,
) -> list[str]:
    """Compose the full journey `exposition + development + closing tonic`, seed-
    choosing the development route only among options that keep the home mode
    dominant.

    The route is the full pool or a one-shorter order-preserving subset; a subset
    that drops the home-mode areas can strand the piece in the OPPOSITE mode
    (prize_C_7_21: dropping V from [V, vi, ii] left C major in Am/Dm for 51% of
    its bars). If no option qualifies, the genre's own journey is inherently
    mode-minority -- throw, never fall back (no-fallback law)."""

    def full(dev: list[str]) -> list[str]:
        return exposition_labels + list(dev) + [tonic]

    if len(dev_journey) >= _MIN_ROUTE_FOR_VARIANTS:
        variants: list[list[str]] = [list(dev_journey)]
        for combo in itertools.combinations(
            range(len(dev_journey)), len(dev_journey) - 1,
        ):
            variants.append([dev_journey[i] for i in combo])
        admissible: list[list[str]] = [
            v for v in variants
            if keeps_home_mode_dominant(journey_labels=full(v), home_mode=home_mode)
        ]
        assert admissible, (
            f"no development-journey variant keeps the {home_mode} home mode "
            f"dominant (opposite-mode bars <= {MODE_EXCURSION_BAR_FRACTION_MAX:.2f}); "
            f"the genre's development journey is inherently mode-minority: {dev_journey}"
        )
        dev_journey = random.Random(seed + salt).choice(admissible)

    journey: list[str] = full(dev_journey)
    assert keeps_home_mode_dominant(journey_labels=journey, home_mode=home_mode), (
        f"drawn journey strands the {home_mode} home mode in the minority "
        f"(opposite-mode bars > {MODE_EXCURSION_BAR_FRACTION_MAX:.2f}): {journey}"
    )
    return journey
