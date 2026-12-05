"""Key journey bar allocation and key arithmetic utilities.

The KEYS of the journey come from the resolved brief
(ResolvedBrief.subject_key_path -- single source of truth, L017);
this module owns only their placement in time. Spec:
docs/Tier4_Specs/key_planner.md.
"""

import logging
from collections.abc import Mapping

from common.constants import KEY_PC, PITCH_CLASS_NAMES_MIXED
from planner.key_planner_arrival_jitter import (
    MIN_KEY_AREA_BARS,
    NO_AREA_EXTRAS,
    jittered_journey,
)
from planner.key_planner_journey_shape import HISTORICAL_SHAPE, JourneyShape, base_journey
from rng import RngSource
from theory.grid_harmony import natural_scale_pcs, triad_pcs
from theory.harmony import parse_key

_MINOR_THIRD: int = 3
_MAJOR_THIRD: int = 4
_PERFECT_FIFTH: int = 7

_logger: logging.Logger = logging.getLogger(__name__)

# The shortest body a key journey is allocated over: as MIN_ARC_BARS (the capriccio's 3 + 4 bars, toccata.md S6e.2); a
# sanity floor, every other Form's own floor keeps it above this.
MIN_JOURNEY_BARS: int = 7


def merged_keys(*, keys: list[str]) -> list[str]:
    """*keys* with consecutive duplicates collapsed -- the journey's real areas.

    The resolver's octave-answer exposition repeats the tonic, and two adjacent entries naming
    the same key are ONE area however they were written. Every reader of the journey's SHAPE
    counts areas after this merge, so it is one function rather than the same loop twice."""
    merged: list[str] = [keys[0]]
    for key in keys[1:]:
        if key != merged[-1]:
            merged.append(key)
    return merged


def arrival_count(*, keys: list[str]) -> int:
    """How many ARRIVALS this key path makes: its merged areas less the opening tonic, which is
    where the piece starts rather than somewhere it arrives."""
    return len(merged_keys(keys=keys)) - 1


def allocate_key_bars(
    keys: list[str],
    total_bars: int,
    jitter_rng: "RngSource | None" = None,
    min_area_bars: int = MIN_KEY_AREA_BARS,
    last_area_min_bars: int = MIN_KEY_AREA_BARS,
    first_arrival_min_bar: int = 1,
    shape: JourneyShape = HISTORICAL_SHAPE,
    area_extra_bars: Mapping[int, int] = NO_AREA_EXTRAS,
    any_area_extra_bars: int = 0,
    rigid_gap_bars: int = 0,
    rigid_run_gaps: int = 0,
) -> list[tuple[int, str]]:
    """Anchor a key list to bars: (bar, key) pairs, sorted, first = (1, keys[0]).

    Consecutive duplicate keys are merged first (the resolver's
    octave-answer exposition repeats the tonic). Proportions per
    *shape*: by default the spec's first area ~35% of the piece and the
    tonic return at ~80%; the imitative model passes its slice's measured
    station shares (ruling (b), 2026-09-23). Middle areas divide the
    remainder equally.

    jitter_rng (v1.3 item 1, OD-1 tier 1): when given, every arrival
    after the first shifts by a draw in [-2, +2], then the journey is
    re-clamped to stay strictly ascending with at least
    MIN_KEY_AREA_BARS per area -- the proportions become a centre, not
    a stamp.

    The four bounds are the CALLER's (fingerprints W1): the imitative
    development needs every arrival to be establishable by a subject
    statement preceded by an episode, the tonic return to hold the
    return statement, its link, the peroration and the dominant
    preparation, and the far point's area to hold the pile the
    exhibition ledger owes there (`area_extra_bars`, the O3 fix), and
    SOME area the room of the walk's shortest sequence panel, the draw
    repeated until one does (`any_area_extra_bars`, S4g.2). Their
    defaults are the historical behaviour, so every other model's
    journey is unchanged.
    """
    assert total_bars >= MIN_JOURNEY_BARS, (
        f"total_bars {total_bars} < minimum {MIN_JOURNEY_BARS}"
    )
    assert len(keys) >= 1, "empty key journey"

    merged: list[str] = merged_keys(keys=keys)

    if len(merged) == 1:
        return [(1, merged[0])]

    journey: list[tuple[int, str]] = base_journey(
        merged=merged, total_bars=total_bars, shape=shape)

    if jitter_rng is not None:
        journey = jittered_journey(
            journey=journey, total_bars=total_bars, jitter_rng=jitter_rng,
            min_area_bars=min_area_bars, last_area_min_bars=last_area_min_bars,
            first_arrival_min_bar=first_arrival_min_bar,
            area_extra_bars=area_extra_bars,
            any_area_extra_bars=any_area_extra_bars,
            rigid_gap_bars=rigid_gap_bars, rigid_run_gaps=rigid_run_gaps,
        )

    for (b1, _), (b2, _) in zip(journey, journey[1:]):
        assert b1 < b2, f"Key journey bars not ascending: {journey}"
    for b, _ in journey:
        assert 1 <= b <= total_bars, f"Key journey bar {b} outside [1, {total_bars}]"
    _logger.debug("key journey: %s", journey)
    return journey


def key_at_bar(key_journey: list[tuple[int, str]], bar: int) -> str:
    """The key active at *bar*: last journey entry with bar <= *bar*."""
    assert len(key_journey) >= 1, "empty key journey"
    assert key_journey[0][0] <= bar, (
        f"bar {bar} precedes the first key area (bar {key_journey[0][0]})"
    )
    current: str = key_journey[0][1]
    for b, k in key_journey:
        if b <= bar:
            current = k
        else:
            break
    return current


# ---------------------------------------------------------------------------
# Key arithmetic
# ---------------------------------------------------------------------------


def _name_for(pc: int, minor: bool) -> str:
    name: str = PITCH_CLASS_NAMES_MIXED[pc % 12]
    return f"{name}m" if minor else name


def key_above(*, key: str, interval: int, minor: bool) -> str:
    """The key whose tonic lies *interval* semitones above *key*'s, in the mode *minor* names."""
    return _name_for(pc=parse_key(key=key)[0] + interval, minor=minor)


def is_major(key: str) -> bool:
    """True if the key is major."""
    return parse_key(key=key)[1] == "major"


def tonic_midi_class(key: str) -> int:
    """Chromatic pitch class (0-11) of the tonic."""
    return parse_key(key=key)[0]


def dominant(key: str) -> str:
    """The dominant key (fifth above), same mode."""
    pc, mode = parse_key(key=key)
    return _name_for(pc=pc + 7, minor=mode == "minor")


def degree_key(key: str, degree: int) -> str | None:
    """The key whose tonic is *degree* of *key*, in the mode of that degree's diatonic triad -- the key an
    applied dominant on that degree tonicises -- or None for a diminished triad, which is no key."""
    scale: tuple[int, ...] = natural_scale_pcs(key=key)
    root: int = scale[degree - 1]
    triad: frozenset[int] = triad_pcs(key=key, root_degree=degree)
    if (root + _MAJOR_THIRD) % 12 in triad:  # lawcheck: L028 pitch-class wrap
        return _name_for(pc=root, minor=False)
    if (root + _MINOR_THIRD) % 12 in triad and (root + _PERFECT_FIFTH) % 12 in triad:  # lawcheck: L028 pitch-class wrap
        return _name_for(pc=root, minor=True)
    return None


def subdominant(key: str) -> str:
    """The subdominant key (fifth below), same mode."""
    pc, mode = parse_key(key=key)
    return _name_for(pc=pc + 5, minor=mode == "minor")


def relative(key: str) -> str:
    """The relative key (shared signature, opposite mode)."""
    pc, mode = parse_key(key=key)
    if mode == "major":
        return _name_for(pc=pc + 9, minor=True)
    return _name_for(pc=pc + 3, minor=False)


def supertonic_minor(key: str) -> str:
    """The minor key on scale degree 2 of a major key."""
    pc, mode = parse_key(key=key)
    assert mode == "major", f"supertonic_minor is defined on major keys, got {key!r}"
    return _name_for(pc=pc + 2, minor=True)


assert set(PITCH_CLASS_NAMES_MIXED) <= set(KEY_PC), "key spelling table out of sync"
