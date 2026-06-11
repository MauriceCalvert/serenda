"""Key journey bar allocation and key arithmetic utilities.

The KEYS of the journey come from the resolved brief
(ResolvedBrief.subject_key_path — single source of truth, L017);
this module owns only their placement in time. Spec:
docs/Tier4_Specs/key_planner.md.
"""

import logging
import random

from subject_generator.harmony import KEY_PC, parse_key

_logger: logging.Logger = logging.getLogger(__name__)

_PC_TO_NAME: dict[int, str] = {
    0: "C", 1: "C#", 2: "D", 3: "Eb", 4: "E", 5: "F",
    6: "F#", 7: "G", 8: "Ab", 9: "A", 10: "Bb", 11: "B",
}

MIN_JOURNEY_BARS: int = 8


MIN_KEY_AREA_BARS: int = 3
ARRIVAL_JITTER_MAX: int = 2


def allocate_key_bars(
    keys: list[str],
    total_bars: int,
    jitter_rng: "random.Random | None" = None,
) -> list[tuple[int, str]]:
    """Anchor a key list to bars: (bar, key) pairs, sorted, first = (1, keys[0]).

    Consecutive duplicate keys are merged first (the resolver's
    octave-answer exposition repeats the tonic). Proportions per the
    spec: first area ~35% of the piece, the tonic return begins at
    ~80%, middle areas divide the remainder equally.

    jitter_rng (v1.3 item 1, OD-1 tier 1): when given, every arrival
    after the first shifts by a draw in [-2, +2], then the journey is
    re-clamped to stay strictly ascending with at least
    MIN_KEY_AREA_BARS per area — the proportions become a centre, not
    a stamp.
    """
    assert total_bars >= MIN_JOURNEY_BARS, (
        f"total_bars {total_bars} < minimum {MIN_JOURNEY_BARS}"
    )
    assert len(keys) >= 1, "empty key journey"

    merged: list[str] = [keys[0]]
    for k in keys[1:]:
        if k != merged[-1]:
            merged.append(k)

    n: int = len(merged)
    if n == 1:
        return [(1, merged[0])]
    if n == 2:
        second: int = round(total_bars * 0.35) + 1
        journey: list[tuple[int, str]] = [(1, merged[0]), (second, merged[1])]
    else:
        first_end: int = round(total_bars * 0.35)      # last bar of area 0
        return_bar: int = round(total_bars * 0.80)     # first bar of final area
        n_middle: int = n - 2
        middle_span: int = return_bar - 1 - first_end
        assert middle_span >= n_middle, (
            f"Cannot fit {n_middle} middle key areas into {middle_span} bars "
            f"(total_bars={total_bars}, journey={merged})"
        )
        journey = [(1, merged[0])]
        for i in range(n_middle):
            bar: int = first_end + 1 + (i * middle_span) // n_middle
            journey.append((bar, merged[i + 1]))
        journey.append((return_bar, merged[-1]))

    if jitter_rng is not None:
        jittered: list[tuple[int, str]] = [journey[0]]
        for b, k in journey[1:]:
            jittered.append((
                b + jitter_rng.randint(-ARRIVAL_JITTER_MAX, ARRIVAL_JITTER_MAX),
                k,
            ))
        # Re-clamp: strictly ascending, MIN_KEY_AREA_BARS per area,
        # the last area keeps at least MIN_KEY_AREA_BARS before the end.
        clamped: list[tuple[int, str]] = [jittered[0]]
        for idx, (b, k) in enumerate(jittered[1:], start=1):
            remaining: int = len(jittered) - 1 - idx
            lo: int = clamped[-1][0] + MIN_KEY_AREA_BARS
            hi: int = total_bars - MIN_KEY_AREA_BARS * (remaining + 1) + 1
            clamped.append((max(lo, min(b, hi)), k))
        journey = clamped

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
    name: str = _PC_TO_NAME[pc % 12]
    return f"{name}m" if minor else name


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


assert set(_PC_TO_NAME.values()) <= set(KEY_PC), "key spelling table out of sync"
