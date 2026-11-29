"""Build the per-frame `_readme.csv` index of the committed DCP subject library.

The committed store `data/counterpoint/subjects/<frame>/` holds the sweep's
manifest (`subject_prizes.yaml`) beside the rendered demos. This module writes, in the
same directory, a `_readme.csv` -- one row per LIBRARY row: the `subjects:` span in its
ranked order (the rows a compose draws), then every prize not listed there -- with
`prize` / `listed` flags naming the span, summarising each subject's shape and its
double-counterpoint capabilities at a glance, so the library is browsable without
opening the YAML. (It indexed the prizes alone while non-prize rows carried no stem;
every row is named since 2026-09-15, and a prize-less frame then indexed nothing.)

Purely derived from the manifest, no engine import: it runs both at promotion
time (subject_dcp_promote) and standalone (tools/dcp/dcp_subject_readme.py). The `faults`
column is the listener-fault ledger (subject_faults, subject_quality_first.md P8) counted
LIVE from the row's own subject line, so a frame that predates the stored `faults` is
indexed as truly as a new one; tools/dcp/dcp_rerank_manifest.py reports any row whose stored
judgement a live recount no longer gives.
"""
import csv
from fractions import Fraction
from pathlib import Path

import yaml

from subject_generator.subject_dcp_frame import PRIZES_MANIFEST
from subject_generator.subject_faults import subject_faults

# The index filename written beside the manifest and prize demos.
README_CSV_NAME: str = "_readme.csv"

# CSV precision for the (already-rounded) stretto-richness and grail-quality
# figures, matching the manifest's own (subject_dcp_report_survivor._MANIFEST_PRECISION).
_RICHNESS_PRECISION: int = 2

# Decimal places for a note value expressed as a fraction of a whole note. Six covers
# the coarsest non-dyadic value the grid admits (a triplet, denominator 12 -> 0.083333)
# while dyadic values (1/16 = 0.0625) stay exact.
_DURATION_DECIMALS: int = 6

# Diatonic step-distances (0-based intervals): a 3rd spans 2 scale steps, a 5th
# spans 4. A leap is classified by its diatonic step-distance between consecutive
# pitch levels: `leap3` = a 3rd or 4th (>= a 3rd, < a 5th), `leap5` = a 5th or wider.
_THIRD_STEPS: int = 2
_FIFTH_STEPS: int = 4

# Column order, verbatim, of the emitted `_readme.csv` header.
_COLUMNS: tuple[str, ...] = (
    "name", "prize", "listed", "notes", "csnotes", "ambitus", "leap3", "leap5",
    "shortest", "longest", "inv8", "inv10", "inv12",
    "strettos", "stretto_richness", "grail_quality", "inversions", "faults",
)


def _diatonic_leaps(pitch_levels: list[int]) -> tuple[int, int]:
    """Count melodic leaps by diatonic step-distance between consecutive pitch
    levels: (`leap3` = a 3rd up to but not a 5th, `leap5` = a 5th or wider)."""
    leap3: int = 0
    leap5: int = 0
    for prev, cur in zip(pitch_levels, pitch_levels[1:]):
        step: int = abs(cur - prev)
        if step >= _FIFTH_STEPS:
            leap5 += 1
        elif step >= _THIRD_STEPS:
            leap3 += 1
    return leap3, leap5


def _duration_span(durations: list[str]) -> tuple[Fraction, Fraction]:
    """The (shortest, longest) note value across *durations*, as whole-note
    fractions -- the raw manifest strings ('1/16', '3/16', '1')."""
    assert durations, "a voice with no durations cannot be summarised"
    values: list[Fraction] = [Fraction(d) for d in durations]
    return min(values), max(values)


def _whole_note_decimal(value: Fraction) -> float:
    """A note value as a DECIMAL of a whole note (1/16 -> 0.0625). Emitted instead of
    the '1/16' fraction string because a spreadsheet reads 'm/d' as a date; rounded
    to cover the coarsest non-dyadic values (triplets) without float noise."""
    return round(float(value), _DURATION_DECIMALS)


def _row_for_prize(prize: dict, *, is_prize: bool, listed: bool) -> dict[str, object]:
    """One `_readme.csv` row summarising a single manifest row, flagged by the spans it sits
    in (*is_prize*: the prize span; *listed*: the ranked `subjects:` span). A compose draws from
    BOTH spans since #0497, so `listed` records where the row was ranked, not its reachability. The
    stem names the row. A sweep names every row at its rank at every manifest rewrite
    (subject_dcp_output.rank_stems, 2026-09-29), so a killed run's record is named too; only a
    LEGACY manifest, written before the rewrite named its rows, has unnamed rows, and one falls
    back to its identity (`<mode>_<seed>`, not unique within a seed) so that manifest can still
    be indexed."""
    stem = prize.get("stem") or f"{prize['home_mode']}_{prize['seed']}"
    subject_degrees: list = prize["subject_degrees"]
    subject_durations: list[str] = prize["subject_durations"]
    subject_levels: list[int] = prize["subject_pitch_levels"]
    cs_degrees: list = prize["cs_degrees"]
    cs_durations: list[str] = prize["cs_durations"]
    assert subject_levels, f"{stem}: subject has no pitch levels"
    leap3, leap5 = _diatonic_leaps(subject_levels)
    # Shortest/longest span BOTH voices: the liveliest and slowest note anywhere
    # in the combination (a slow countersubject sets the longest even when the
    # subject runs in sixteenths).
    shortest, longest = _duration_span(subject_durations + cs_durations)
    invertible: set[int] = {int(x) for x in (prize.get("invertible_at") or [])}
    return {
        "name": stem,
        "prize": int(is_prize),
        "listed": int(listed),
        "notes": len(subject_degrees),
        "csnotes": len(cs_degrees),
        "ambitus": max(subject_levels) - min(subject_levels),
        "leap3": leap3,
        "leap5": leap5,
        "shortest": _whole_note_decimal(shortest),
        "longest": _whole_note_decimal(longest),
        "inv8": int(8 in invertible),
        "inv10": int(10 in invertible),
        "inv12": int(12 in invertible),
        "strettos": len(prize.get("stretto_offsets") or []),
        "stretto_richness": round(
            float(prize.get("stretto_richness", 0.0)), _RICHNESS_PRECISION),
        "grail_quality": round(
            float(prize.get("grail_quality", 0.0)), _RICHNESS_PRECISION),
        "inversions": len(prize.get("inversion_stretto_offsets") or []),
        # The listener-fault ledger's ids for the subject line, space-separated; empty when fault-free.
        "faults": " ".join(subject_faults(pitch_levels=subject_levels, alteration=prize.get("subject_alteration"))),
    }


def _identity(row: dict) -> tuple:
    """What makes two manifest rows the same library row: the pair's lines, not the stem (a
    legacy manifest's rows carry none, and the prize and subjects spans repeat a row verbatim)."""
    return (row.get("home_mode"), row.get("seed"),
            tuple(row["subject_degrees"]), tuple(row["subject_durations"]),
            tuple(row["cs_degrees"]), tuple(row["cs_durations"]))


def build_rows(manifest: dict) -> list[dict[str, object]]:
    """Every library row of *manifest*, as a `_readme.csv` row: the `subjects:` span in its
    ranked order, then each prize not listed there, in prize order -- one row per library row,
    flagged `prize` and `listed`. An empty manifest (no subjects, no prizes) yields a
    header-only index, not an error."""
    subjects: list = manifest.get("subjects") or []
    prizes: list = manifest.get("prizes") or []
    prize_ids: set[tuple] = {_identity(p) for p in prizes}
    listed_ids: set[tuple] = {_identity(s) for s in subjects}
    ordered: list[dict] = list(subjects) + [p for p in prizes if _identity(p) not in listed_ids]
    return [_row_for_prize(r, is_prize=_identity(r) in prize_ids, listed=_identity(r) in listed_ids)
            for r in ordered]


def write_frame_readme(*, frame_dir: Path) -> int:
    """Read *frame_dir*/`subject_prizes.yaml`, write *frame_dir*/`_readme.csv` (one
    row per library row), and return the row count. LF-terminated to match the repo's
    normalised text blobs."""
    manifest_path: Path = frame_dir / PRIZES_MANIFEST
    assert manifest_path.is_file(), (
        f"no manifest to index at {manifest_path} -- promote the frame first"
    )
    manifest: dict = yaml.safe_load(manifest_path.read_text(encoding="utf-8"))
    rows: list[dict[str, object]] = build_rows(manifest)
    with (frame_dir / README_CSV_NAME).open(
        "w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=_COLUMNS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    return len(rows)
