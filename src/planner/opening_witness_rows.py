"""The free opening's witness ROWS and their parsers (docs/Tier3_Design/toccata.md S6c.2, S6d.2): one dataclass and
one validating parser per row family of the mined artefact (`tools/research/mine_toccata_openings.py`), split out of
`planner.opening_witnesses` at the M008 gate. Absolutely defensive: every row by exact key-set equality, every value by
type and range, refused naming the file, the row and the key.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

from common.artefact_gates import count, exact_keys
from common.domain_sweep import LANDINGS, SWEEP_FAMILIES
from planner.opening_witness_fields import parse_bars, parse_counts, parse_metre, parse_share, parse_value

_FREE_LINE_KEYS: frozenset[str] = frozenset({"work", "metre", "bars", "family", "currency", "compass", "apex_at",
                                             "nadir_at", "start_height", "end_height", "scale_runs", "harmony_spans"})
_HANDOVER_KEYS: frozenset[str] = frozenset({"work", "metre", "at_bar", "into", "step", "start_function",
                                            "start_root_degree"})
_ADAGIO_KEYS: frozenset[str] = frozenset({"work", "metre", "bars", "harmony_spans", "struck_per_bar", "struck_sizes",
                                          "support_attacks_per_bar", "runner_onsets_per_bar", "runner_gap",
                                          "inner_value", "runner_apex_at", "runner_start_height"})
_FUNCTIONS: frozenset[str] = frozenset({"tonic", "predominant", "dominant"})
_GAP_KEYS: frozenset[str] = frozenset({"min", "median", "max", "n"})
_INTO_INNER: str = "inner"      # measured, never drawn: a landing on an inner member of the next chord
_DEGREES: frozenset[str] = frozenset({"1", "2", "3", "4", "5", "6", "7"})


@dataclass(frozen=True)
class FreeLineRow:
    work: str
    metre: tuple[int, int]
    bars: int                       # the passage's length in bars
    family: str
    currency: Fraction
    compass: int
    apex_at: float
    nadir_at: float
    start_height: float             # the first note's place in the compass: 0 at the nadir, 1 at the apex
    end_height: float               # the last note's
    scale_runs: tuple[int, ...]
    harmony_spans: int


@dataclass(frozen=True)
class HandoverRow:
    work: str
    metre: tuple[int, int]
    into: str                       # "bass" | "top" | "inner"
    step: int                       # signed semitones from the line's last note to the target
    start_function: str             # the next section's first harmony's function: tonic | predominant | dominant
    start_root_degree: int          # ... and its root, a diatonic degree of the tonic


@dataclass(frozen=True)
class AdagioRow:
    work: str
    metre: tuple[int, int]
    bars: int
    struck_per_bar: tuple[int, ...]
    struck_sizes: tuple[int, ...]
    runner_onsets_per_bar: tuple[int, ...]
    runner_gap_min: int             # the runner's smallest gap above the support's sounding top (semitones)
    runner_gap_max: int             # ... and its largest
    runner_gap_median: int          # ... and its usual: the room a running line needs over the support (S6h.6)
    inner_value: Fraction           # the inner parts' median note value (S6e.4 item 4)
    runner_apex_at: float           # the top line's apex, a share of the span
    runner_start_height: float      # its first note's place in its compass


def free_line_row(raw: object, *, source: str) -> FreeLineRow:
    row = exact_keys(raw=raw, keys=_FREE_LINE_KEYS, source=source)
    assert row["family"] in SWEEP_FAMILIES, f"{source}: family {row['family']!r} is none of {sorted(SWEEP_FAMILIES)}"
    currency = Fraction(str(row["currency"]))
    assert 0 < currency < 1, f"{source}: currency {row['currency']!r} must be a note value under a whole note"
    apex, nadir = parse_share(row["apex_at"], source=f"{source}.apex_at"), parse_share(row["nadir_at"], source=f"{source}.nadir_at")
    assert apex != nadir, f"{source}: apex_at and nadir_at must differ, both {apex}"
    compass: int = count(raw=row["compass"], source=f"{source}.compass")
    assert compass > 0, f"{source}: a free line's compass is positive, got {compass}"
    return FreeLineRow(
        work=str(row["work"]), metre=parse_metre(row["metre"], source=f"{source}.metre"),
        bars=parse_bars(row["bars"], source=f"{source}.bars"), family=str(row["family"]),
        currency=currency, compass=compass, apex_at=apex, nadir_at=nadir,
        start_height=parse_share(row["start_height"], source=f"{source}.start_height"),
        end_height=parse_share(row["end_height"], source=f"{source}.end_height"),
        scale_runs=parse_counts(row["scale_runs"], source=f"{source}.scale_runs"),
        harmony_spans=count(raw=row["harmony_spans"], source=f"{source}.harmony_spans"))


def handover_row(raw: object, *, source: str) -> HandoverRow:
    row = exact_keys(raw=raw, keys=_HANDOVER_KEYS, source=source)
    step = row["step"]
    assert type(step) is int and step != 0, f"{source}: step must be a non-zero int of semitones, got {step!r}"
    assert row["into"] in LANDINGS | {_INTO_INNER}, f"{source}: into {row['into']!r} is none of bass/top/inner"
    degree = str(row["start_root_degree"])
    assert degree in _DEGREES, (
        f"{source}: start_root_degree {degree!r} is not a diatonic degree 1-7 (a chromatic root such as 'b6' needs "
        f"its own root representation before it can be drawn)")
    assert row["start_function"] in _FUNCTIONS, (
        f"{source}: start_function {row['start_function']!r} is none of {sorted(_FUNCTIONS)}")
    return HandoverRow(work=str(row["work"]), metre=parse_metre(row["metre"], source=f"{source}.metre"),
                       into=str(row["into"]), step=step, start_function=str(row["start_function"]),
                       start_root_degree=int(degree))


def adagio_row(raw: object, *, source: str) -> AdagioRow:
    row = exact_keys(raw=raw, keys=_ADAGIO_KEYS, source=source)
    bars: int = parse_bars(row["bars"], source=f"{source}.bars")
    struck = parse_counts(row["struck_per_bar"], source=f"{source}.struck_per_bar")
    sizes = parse_counts(row["struck_sizes"], source=f"{source}.struck_sizes")
    onsets = parse_counts(row["runner_onsets_per_bar"], source=f"{source}.runner_onsets_per_bar")
    assert len(struck) == bars and len(onsets) == bars, (
        f"{source}: struck_per_bar {struck} and runner_onsets_per_bar {onsets} must give one count per bar ({bars})")
    assert len(sizes) == sum(struck) and all(s >= 3 for s in sizes), (
        f"{source}: struck_sizes {sizes} must give one size of at least 3 per struck chord ({sum(struck)})")
    assert all(n >= 1 for n in onsets), f"{source}: the runner runs in every bar, got runner onsets {onsets}"
    gap = exact_keys(raw=row["runner_gap"], keys=_GAP_KEYS, source=f"{source}.runner_gap")
    gap_min: int = count(raw=gap["min"], source=f"{source}.runner_gap.min")
    gap_max: int = count(raw=gap["max"], source=f"{source}.runner_gap.max")
    gap_median: int = count(raw=gap["median"], source=f"{source}.runner_gap.median")
    assert 1 <= gap_min < gap_max, (
        f"{source}: the runner sounds above the support, so its gaps are positive and widen, got {gap_min}-{gap_max}")
    return AdagioRow(work=str(row["work"]), metre=parse_metre(row["metre"], source=f"{source}.metre"), bars=bars,
                     struck_per_bar=struck, struck_sizes=sizes,
                     runner_onsets_per_bar=onsets, runner_gap_min=gap_min, runner_gap_max=gap_max,
                     runner_gap_median=gap_median,
                     inner_value=parse_value(row["inner_value"], source=f"{source}.inner_value"),
                     runner_apex_at=parse_share(row["runner_apex_at"], source=f"{source}.runner_apex_at"),
                     runner_start_height=parse_share(row["runner_start_height"],
                                                     source=f"{source}.runner_start_height"))
