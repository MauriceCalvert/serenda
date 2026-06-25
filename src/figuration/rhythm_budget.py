"""Computed figuration rhythm — the D005/A002 engine wiring (finding #0073).

The figuration voices' rhythms are COMPUTED per bar from a musical budget and
realised through the SAME partition engine the subject generator uses
(rhythm_enum.enumerate_rhythm_patterns), NOT selected from a predefined table of
bar patterns. The retired FIGURATION_FIGURE_RHYTHMS (soprano) and bass-rhythm
constants were the same D005 violation in two coats ("compute patterns from
budget, don't predefine variants" — operator, 2026-06-22/23). Reusing the
subject generator's engine is required by A002 (same engine for all transforms)
and A007 (DRY), not merely convenient.

Two budgets, one engine:
  - the SOPRANO (lead) gets a note count rising with the arc and on a driving
    harmony; it holds its figure across a stretch, so the count moves slowly;
  - the BASS (complement) gets an INVERSE band — active where the soprano
    sustains, sustained where it runs — and the renderer picks the band member
    most rhythmically complementary to the realised soprano.

Determinism (A005): every choice is an argmin over a TOTAL ordering key (metric
fit, then variety / complementarity, then the pattern itself) — no RNG, so two
renders of the same plan are byte-identical through the engraving boundary.
"""

import logging
from fractions import Fraction

from common.constants import (
    FIGURATION_BASS_BAND_RADIUS,
    FIGURATION_BASS_COMPLEMENT_TOTAL,
    FIGURATION_BASS_DRIVE_BONUS,
    FIGURATION_BASS_MIN_DURATION,
    FIGURATION_SOPRANO_DENSITY_CALM,
    FIGURATION_SOPRANO_DENSITY_PEAK,
    FIGURATION_SOPRANO_MIN_DURATION,
)
from subject_generator.metre import is_strong_beat_onset
from subject_generator.rhythm_enum import (
    enumerate_rhythm_patterns,
    score_rhythmic_complementarity,
)
from subject_generator.sg_constants import VALID_DURATIONS

logger: logging.Logger = logging.getLogger(__name__)

# Figure-trading walk oscillation (finding #0072). When the bass leads, the slow
# upper walk takes the figure's complement every bar; on a flat stretch (constant
# figure count and harmony) the band would freeze and the walk's rhythm stall
# (the #0073 guard, now on the walk voice). A small deterministic period-3
# oscillation of the band centre (-1, 0, +1 by bar index) keeps the slow line a
# MOVING melodic line — never the same rhythm three bars running — while staying
# the figure's inverse-density complement in spirit. Module-private: only this
# budget reads it.
_TRADE_WALK_OSCILLATION: tuple[int, ...] = (0, 1, -1)

# The coarsest value the engine can emit: a bar cannot be filled by fewer than
# ceil(bar_length / _LONGEST) attacks, so every note count is floored to it (a
# "fully sustained" bar is this many tied-feeling long notes, since
# VALID_DURATIONS has no whole-note — the renderer coalesces equal pitches).
_LONGEST: Fraction = max(VALID_DURATIONS)


def _min_attacks(bar_length: Fraction) -> int:
    """Fewest attacks that can tile *bar_length* from VALID_DURATIONS."""
    n: Fraction = bar_length / _LONGEST
    floor_n: int = n.numerator // n.denominator
    return max(1, floor_n + (1 if n != floor_n else 0))


def _max_attacks(bar_length: Fraction, min_duration: Fraction) -> int:
    """Most attacks: the bar paved in the floor value."""
    n: Fraction = bar_length / min_duration
    return n.numerator // n.denominator


def _clamp(value: int, lo: int, hi: int) -> int:
    return max(lo, min(hi, value))


def _metric_fit(
    pattern: list[Fraction], zone_onset: Fraction, metre: tuple[int, int],
) -> Fraction:
    """Total duration landing on STRONG beats — a baroque figure anchors its
    longer notes on the beat, so a higher metric fit reads as more idiomatic.
    Used as the primary deterministic preference among equal-count patterns."""
    onset: Fraction = zone_onset
    total: Fraction = Fraction(0)
    for dur in pattern:
        if is_strong_beat_onset(onset=onset, metre=metre):
            total += dur
        onset += dur
    return total


def _enumerate(
    bar_length: Fraction,
    metre: tuple[int, int],
    zone_onset: Fraction,
    count_range: tuple[int, int],
    min_duration: Fraction,
) -> list[list[Fraction]]:
    """All metre-aligned, run-free duration partitions of the bar whose attack
    count is in *count_range*, widening the range outward until non-empty (a
    pathological metre / floor can leave an exact count unfillable). Asserts
    rather than returning empty — a bar must have a rhythm."""
    lo, hi = count_range
    floor_n: int = _min_attacks(bar_length=bar_length)
    ceil_n: int = _max_attacks(bar_length=bar_length, min_duration=min_duration)
    for widen in range(0, ceil_n + 1):
        wide: tuple[int, int] = (
            max(floor_n, lo - widen), min(ceil_n, hi + widen),
        )
        patterns: list[list[Fraction]] = enumerate_rhythm_patterns(
            zone_duration=bar_length, metre=metre, zone_onset=zone_onset,
            zone="fortspinnung", bl=bar_length,
            note_count_range=wide, min_duration=min_duration,
            max_orderings=None, filter_duration_runs=True,
        )
        if patterns:
            return patterns
    assert False, (
        f"no figuration rhythm fills a {bar_length}-bar at any attack count in "
        f"[{floor_n}, {ceil_n}] (floor {min_duration}) — VALID_DURATIONS cannot "
        f"tile this metre"
    )


def harmonic_tension(root_pc: int, tonic_pc: int) -> int:
    """The chord root's circle-of-fifths distance (0..6) from the tonic — a
    per-bar harmonic-tension scalar (I=0, V & IV=1, ... vii=5). It sweeps across
    the descending-fifths progression, so it varies bar to bar even while the
    soprano holds one figure, and drives the bass density (#0073: "the harmonic
    rhythm sizes the run") — the signal that keeps the bass rhythm from freezing
    into an unvaried stretch under a held soprano."""
    steps: int = ((root_pc - tonic_pc) * 7) % 12
    return min(steps, 12 - steps)


def soprano_note_count(
    arc_pos: Fraction,
    metre: tuple[int, int],
    bar_length: Fraction,
) -> int:
    """The soprano figure's target attack count this bar: density (notes per
    beat) rising linearly with *arc_pos* in [0, 1] from the calm trough to the
    crest, times the beat count, clamped to what the bar can hold. The LEAD
    follows the ARC alone (a figure held across a stretch, thickening toward the
    cadence) — the harmony's bar-to-bar churn drives the BASS, not the lead."""
    beats: int = metre[0]
    density: Fraction = (
        FIGURATION_SOPRANO_DENSITY_CALM
        + (FIGURATION_SOPRANO_DENSITY_PEAK - FIGURATION_SOPRANO_DENSITY_CALM)
        * arc_pos
    )
    count: int = round(density * beats)
    return _clamp(
        count,
        _min_attacks(bar_length=bar_length),
        _max_attacks(bar_length=bar_length, min_duration=FIGURATION_SOPRANO_MIN_DURATION),
    )


def bass_note_band(
    soprano_count: int,
    drive: bool,
    tension: int,
    contour_steps: int,
    metre: tuple[int, int],
    bar_length: Fraction,
    variety_index: int | None = None,
) -> tuple[int, int]:
    """The bass's attack-count band: a shared activity total minus the soprano's
    count (so a running soprano leaves the bass sustaining and a sustaining
    soprano lets the bass run) PLUS the bar's harmonic *tension* (so the rhythm
    turns over with the harmony, not only as the soprano's complement), bumped on
    a drive bar and floored so the band is wide enough to WALK to the next anchor
    (*contour_steps* diatonic steps). Returned as centre +/- the band radius,
    clamped to the bar.

    *variety_index* (finding #0072): when the figure leads from the bass the slow
    upper walk takes this band every bar; a flat stretch would freeze it. Passing
    the bar index applies a small period-3 oscillation to the centre so adjacent
    bars never share a count (hence never the same partition) — the slow line
    keeps moving. None (the soprano-led default and every other caller) leaves the
    band untouched, so the engraved bytes are unchanged."""
    beats: int = metre[0]
    floor_n: int = _min_attacks(bar_length=bar_length)
    ceil_n: int = _max_attacks(bar_length=bar_length, min_duration=FIGURATION_BASS_MIN_DURATION)
    total: int = round(FIGURATION_BASS_COMPLEMENT_TOTAL * beats)
    centre: int = total - soprano_count + tension
    if drive:
        centre += FIGURATION_BASS_DRIVE_BONUS
    if variety_index is not None:
        centre += _TRADE_WALK_OSCILLATION[variety_index % len(_TRADE_WALK_OSCILLATION)]
    centre = max(centre, contour_steps + 1)
    centre = _clamp(centre, floor_n, ceil_n)
    return (
        _clamp(centre - FIGURATION_BASS_BAND_RADIUS, floor_n, ceil_n),
        _clamp(centre + FIGURATION_BASS_BAND_RADIUS, floor_n, ceil_n),
    )


def choose_soprano_rhythm(
    bar_length: Fraction,
    metre: tuple[int, int],
    zone_onset: Fraction,
    count: int,
) -> list[Fraction]:
    """The soprano figure rhythm: the run-free partition of *count* attacks whose
    longer notes best anchor the strong beats (metric fit), tie-broken toward
    fewer distinct values (a coherent figure, not a jagged one) then the
    pattern itself (a stable total order — A005)."""
    patterns: list[list[Fraction]] = _enumerate(
        bar_length=bar_length, metre=metre, zone_onset=zone_onset,
        count_range=(count, count), min_duration=FIGURATION_SOPRANO_MIN_DURATION,
    )
    return sorted(
        patterns,
        key=lambda p: (-_metric_fit(p, zone_onset, metre), len(set(p)), p),
    )[0]


def choose_bass_rhythm(
    bar_length: Fraction,
    metre: tuple[int, int],
    zone_onset: Fraction,
    band: tuple[int, int],
    soprano_durations: list[Fraction],
    variety_index: int | None = None,
) -> list[Fraction]:
    """The bass rhythm: of the band's run-free partitions, the one whose onsets
    fall most often BETWEEN the soprano's (the complement — it moves where the
    soprano rests), tie-broken by metric fit then the pattern itself (A005).

    *variety_index* (finding #0072): when the figure leads from the bass, the
    SLOW upper walk takes this complement bar after bar; on a flat stretch
    (constant figure count and harmony) the pure argmax would lock onto one
    pattern and the walk's rhythm would freeze (the #0073 stall, now assessed on
    the walk voice). Passing the bar's index ROTATES the choice among the
    partitions that tie at the BEST (complementarity, metric-fit) — never trading
    away complementarity, only the final pattern tiebreak — so consecutive bars
    differ when a tie exists. None (the soprano-led default and every other
    caller) keeps the historical single argmin, so the engraved bytes are
    unchanged."""
    patterns: list[list[Fraction]] = _enumerate(
        bar_length=bar_length, metre=metre, zone_onset=zone_onset,
        count_range=band, min_duration=FIGURATION_BASS_MIN_DURATION,
    )
    ranked: list[list[Fraction]] = sorted(
        patterns,
        key=lambda p: (
            -score_rhythmic_complementarity(
                fixed_durations=[soprano_durations],
                cs_durations=p, zone_onset=zone_onset,
            ),
            -_metric_fit(p, zone_onset, metre),
            p,
        ),
    )
    if variety_index is None:
        return ranked[0]
    # Rotate within the best-tier prefix: the partitions sharing the top
    # (complementarity, metric-fit). The pattern tiebreak orders the prefix
    # stably, so indexing it by the bar is deterministic (A005).
    best_key: tuple[Fraction, Fraction] = (
        score_rhythmic_complementarity(
            fixed_durations=[soprano_durations],
            cs_durations=ranked[0], zone_onset=zone_onset,
        ),
        _metric_fit(ranked[0], zone_onset, metre),
    )
    prefix: list[list[Fraction]] = [
        p for p in ranked
        if (
            score_rhythmic_complementarity(
                fixed_durations=[soprano_durations],
                cs_durations=p, zone_onset=zone_onset,
            ),
            _metric_fit(p, zone_onset, metre),
        ) == best_key
    ]
    return prefix[variety_index % len(prefix)]
