# Degree convention: 1-based (tonic=1). Interval/span units: semitones.
"""Consort admissibility of a DCP subject row -- the Tier-1 STATIC gate.

`consort_admits(row, instruments, mode)` returns the reasons a committed subject
row is unplayable by a consort (empty = admitted), computed WITHOUT composing:
each subject/CS/CS2 line's largest internal leap must fit the consort's strictest
actuator `max_leap`, and its total span must fit the consort's narrowest actuator
compass. An imitative entry can seat any line in any voice (three_part_exposition
migrates the subject through all three), so a line must fit the MOST constraining
instrument -- a sound necessary condition, conservative by construction.

NECESSARY, NOT SUFFICIENT (#0345): this proves a subject INVALID for a consort;
it cannot prove one valid, because two-voice/N-voice DEVELOPABILITY (the episode
fragment x transform x transposition x register solve) is a search result, not a
static property. The subject source uses this to skip certainly-unplayable rows
before the seed draw; the solve still owns the rest.

Intervals and span are octave-invariant (a transposition preserves both), so the
line is realised once in the mode's tonic key at a fixed octave via the
range-tolerant `diatonic_pos_to_midi` (a wide line stays computable, never asserts).
"""
from functools import lru_cache
from pathlib import Path

from common.constants import INSTRUMENTS_DIR
from playability.playability_schema_loader import load_instrument_reach
from theory.harmony_scale import (
    MAJOR_SCALE_ST,
    MINOR_SCALE_ST,
    diatonic_pos_to_midi,
    parse_key,
)

# The mode's tonic key -- any key gives the same intervals/span (transposition
# preserves both); the tonic is the canonical representative.
_TONIC_KEY: dict[str, str] = {"major": "C", "minor": "Cm"}

# The subject/counter-subject lines carried on a row, as (label, degrees-key,
# pitch-levels-key). A 2-voice row carries no cs2; absent lines are skipped.
_LINES: tuple[tuple[str, str, str], ...] = (
    ("subject", "subject_degrees", "subject_pitch_levels"),
    ("cs", "cs_degrees", "cs_pitch_levels"),
    ("cs2", "cs2_degrees", "cs2_pitch_levels"),
)


@lru_cache(maxsize=None)
def _instrument_limits(name: str) -> tuple[int, int]:
    """(strictest actuator max_leap, narrowest actuator compass span) for one
    instrument, in semitones. Memoised: the pool filter queries the same handful
    of instruments across every row of the sweep."""
    reach = load_instrument_reach(INSTRUMENTS_DIR / f"{name}.yaml")
    max_leap: int = min(a.max_leap for a in reach.actuators)
    compass: int = min(a.hi - a.lo for a in reach.actuators)
    return (max_leap, compass)


def _line_semitones(*, degrees: list[int], pitch_levels: list[int], mode: str) -> list[int]:
    """The line as semitone values in the mode's tonic key. Octave-invariant for
    the interval and span reads below, so the fixed base octave is arbitrary."""
    assert mode in _TONIC_KEY, f"unknown mode {mode!r}; expected major or minor"
    root_pc, resolved_mode = parse_key(_TONIC_KEY[mode])
    scale: tuple[int, ...] = MAJOR_SCALE_ST if resolved_mode == "major" else MINOR_SCALE_ST
    base_pos: int = 4 * 7 + (degrees[0] - 1)  # lawcheck: L028 diatonic base position (octave*7 + degree-1), same unit
    return [
        diatonic_pos_to_midi(pos=base_pos + pl, root_pc=root_pc, scale=scale)
        for pl in pitch_levels
    ]


def consort_admits(*, row: dict, instruments: tuple[str, ...], mode: str) -> list[str]:
    """Reasons *row* is unplayable by the consort *instruments* (empty = admitted).

    Tier-1 static gate (necessary, not sufficient -- developability still needs the
    solve): every present subject/CS/CS2 line's largest internal leap must fit the
    consort's strictest actuator `max_leap`, and its span must fit the consort's
    narrowest actuator compass (an imitative entry can seat any line in any voice)."""
    assert instruments, "consort_admits needs a non-empty instrument list"
    max_leap: int = min(_instrument_limits(n)[0] for n in instruments)
    compass: int = min(_instrument_limits(n)[1] for n in instruments)
    reasons: list[str] = []
    for label, degrees_key, levels_key in _LINES:
        if degrees_key not in row:
            continue
        midis: list[int] = _line_semitones(
            degrees=row[degrees_key], pitch_levels=row[levels_key], mode=mode,
        )
        leaps: list[int] = [abs(b - a) for a, b in zip(midis, midis[1:])]
        if leaps and max(leaps) > max_leap:
            reasons.append(
                f"{label} internal leap {max(leaps)}st exceeds consort max_leap {max_leap}st"
            )
        span: int = max(midis) - min(midis)
        if span > compass:
            reasons.append(
                f"{label} span {span}st exceeds narrowest consort compass {compass}st"
            )
    return reasons
