"""The BREATH REPORT: how long a piece's motion runs unbroken, measured on the final surface in TIME at the brief's
tempo -- a pure measurement in mode `report`, never a fault tier and never gating (the BR design S7.3, adopting the
ceiling census's verdict, `output/nvoice_parts/br/ceiling/verdict.md` S3.2; docs/Tier4_Specs/breath_report.md).

His rule (2026-10-01) is stated in time: "after 30 seconds of continuous motion, start looking for a place to place a
breath". `check_piece` holds no tempo, so this is no checker kind: the driver calls it beside the final gate with the
brief's `tempo_bpm` (the one clock; `theory.tempo_seconds.seconds_of` is the one crossing into seconds) and prints its
one line in the .trace, and `tools/research/breath_census.py` runs it over a Q1 root. A piece that never breathes is reported,
never refused: a breath count would be the metric target BR refused.

A STRETCH is the time between two interruptions (`checker.breath_report_stops`: a runner rest of a quaver or more, a
general hold of a felt beat, an articulated arrival), from the piece's start to its LAST ATTACK (the final chord's
onset: the final hold is the end, not a breath). Every stretch past `BREATH_AFTER_SECONDS` is listed with its excess,
one past `BREATH_CEILING_SECONDS` flagged. A PLANNED breath (stage BR's phrase breath) that no interruption marks
between its landing and its barline is reported MISSED. No genre is labelled one arc: that declaration is his to give
(the BR design S12 Q3, undecided), so every genre is reported alike.
"""
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from fractions import Fraction
from common.ticks import Ticks

from checker.breath_report_arrival import Sounding
from checker.breath_report_stops import Interval, interruptions
from common.constants_breath import BREATH_AFTER_SECONDS, BREATH_CEILING_SECONDS
from common.domain import Note
from theory.metre import bar_and_beat, bar_length
from theory.tempo_notation import felt_beat_length
from theory.tempo_seconds import seconds_of

# The report's mode, the word `planner.texture_preset_handoffs` marks a report-only measure with: it never gates.
BREATH_REPORT_MODE: str = "report"
_CROTCHET: Fraction = Fraction(1, 4)
# A stretch past the census's report-only ceiling is flagged on its listing.
_OVER: str = f", OVER {BREATH_CEILING_SECONDS} s"

Planned = tuple[int, Fraction, Fraction]           # a planned breath: (its bar, its landing, its barline)


@dataclass(frozen=True)
class Stretch:
    """One stretch of unbroken motion: where it starts and how long it runs (whole notes), and its seconds."""
    start: Fraction
    length: Fraction
    seconds: Fraction


@dataclass(frozen=True)
class BreathReport:
    """A piece's stretches in time order at *tempo_bpm* in *metre*; how many breaths were planned, and the bars of
    those no interruption marks."""
    metre: tuple[int, int]
    tempo_bpm: int
    stretches: tuple[Stretch, ...]
    planned: int
    missed: tuple[int, ...]


def surface_of(notes: Iterable[Note]) -> dict[int, tuple[Sounding, ...]]:
    """The surface the report reads: voice -> its notes as (onset, duration, pitch), in (onset, pitch) order."""
    voices: dict[int, list[Sounding]] = {}
    for n in notes:
        voices.setdefault(n.voice, []).append((n.onset, n.duration, n.pitch))
    return {v: tuple(sorted(s, key=lambda x: (x[0], x[2]))) for v, s in sorted(voices.items())}


def measure_breath(*, surface: Mapping[int, Sequence[Sounding]], metre: tuple[int, int], tempo_bpm: int,
                   runner_by_bar: Mapping[int, int] | None, planned: Sequence[Planned]) -> BreathReport:
    """The breath report of *surface* (`surface_of`) at *tempo_bpm*: *runner_by_bar* is the plan's runner per bar
    (None where the plan seats none), *planned* the plan's phrase breaths."""
    assert surface and all(notes and all(isinstance(o, (Fraction, Ticks)) and isinstance(d, (Fraction, Ticks)) and d > 0
                                         for o, d, _p in notes) for notes in surface.values()), (
        "measure_breath: every voice of the surface needs notes with exact Fraction onsets and positive Fraction "
        "durations (whole notes): build it with `surface_of` from the piece's notes, or from a .note's exact columns")
    end = max(o for notes in surface.values() for o, _d, _p in notes)
    assert all(0 <= landing < barline <= end for _bar, landing, barline in planned), (
        f"measure_breath: a planned breath {list(planned)} lies outside the piece [0, {end}] or lands at or after its "
        f"barline: pass the plan's own breaths (bar, landing, barline) of this piece")
    assert runner_by_bar is None or set(runner_by_bar.values()) <= set(surface), (
        f"measure_breath: the plan's runners {sorted(set((runner_by_bar or {}).values()))} are not all voices of the "
        f"surface {sorted(surface)}: pass the runner per bar of the piece the notes are")
    stops = interruptions(surface=surface, metre=metre, felt=felt_beat_length(metre), runner_by_bar=runner_by_bar)
    missed = tuple(bar for bar, landing, barline in planned if not any(a < barline and b > landing for a, b in stops))
    return BreathReport(metre=metre, tempo_bpm=tempo_bpm, stretches=_stretches(stops=stops, end=end,
                                                                               tempo_bpm=tempo_bpm),
                        planned=len(planned), missed=missed)


def _stretches(*, stops: list[Interval], end: Fraction, tempo_bpm: int) -> tuple[Stretch, ...]:
    """The stretches between the merged *stops*, from 0 to the last attack *end*."""
    out: list[Stretch] = []
    cur = Fraction(0)
    for lo, hi in [*(s for s in stops if s[0] < end), (end, end)]:
        if lo > cur:
            out.append(Stretch(start=cur, length=lo - cur, seconds=seconds_of(duration=lo - cur, tempo_bpm=tempo_bpm)))
        cur = max(cur, hi)
    return tuple(out)


def breath_report_line(report: BreathReport) -> str:
    """The report's one .trace line (D003): the longest stretch in seconds, bars and crotchets and where it falls;
    every stretch past 30 s with its excess, flagged past the 65 s ceiling; the planned breaths and those missed."""
    longest = max(report.stretches, key=lambda s: s.length)
    bars, crotchets = longest.length / bar_length(report.metre), longest.length / _CROTCHET
    past = [f"{_where(s, report.metre)} {float(s.seconds):.1f} s (+{float(s.seconds - BREATH_AFTER_SECONDS):.1f} s"
            f"{_OVER if s.seconds > BREATH_CEILING_SECONDS else ''})"
            for s in report.stretches if s.seconds > BREATH_AFTER_SECONDS]
    missed = " ".join(f"b{bar}" for bar in report.missed) or "none"
    return (f"Breath report ({BREATH_REPORT_MODE}, never gating): q={report.tempo_bpm}; {len(report.stretches)} "
            f"stretches; longest {float(longest.seconds):.1f} s = {float(bars):.1f} bars = {float(crotchets):.1f} "
            f"crotchets, {_where(longest, report.metre)}; past {BREATH_AFTER_SECONDS} s: {' | '.join(past) or 'none'}; "
            f"planned breaths {report.planned}, missed {missed}")


def _where(stretch: Stretch, metre: tuple[int, int]) -> str:
    """Where *stretch* falls, `b<bar>.<beat>-b<bar>.<beat>` (1-based, the metre's own beat units)."""
    ends = [bar_and_beat(stretch.start, metre), bar_and_beat(stretch.start + stretch.length, metre)]
    return "-".join(f"b{bar}.{float(beat):g}" for bar, beat in ends)
