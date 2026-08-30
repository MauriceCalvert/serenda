"""Build the per-frame `_readme.csv` index of the committed DCP subject library.

The committed store `data/counterpoint/subjects/<frame>/` holds the sweep's
manifest (`subject_prizes.yaml`) beside the rendered PRIZE demos. This module writes,
in the same directory, a `_readme.csv` -- one row per prize (the named, rendered
subjects; non-prize `subjects` rows carry no stem) -- summarising each subject's
shape and its double-counterpoint capabilities at a glance, so the library is
browsable without opening the YAML.

Purely derived from the manifest, no engine import: it runs both at promotion
time (subject_dcp_promote) and standalone (tools/dcp_subject_readme.py).
"""
import csv
from fractions import Fraction
from pathlib import Path

import yaml

from subject_generator.subject_dcp_frame import PRIZES_MANIFEST

# The index filename written beside the manifest and prize demos.
README_CSV_NAME: str = "_readme.csv"

# CSV precision for the (already-rounded) stretto-richness and grail-quality
# figures, matching the manifest's own (subject_dcp_report_survivor._MANIFEST_PRECISION).
_RICHNESS_PRECISION: int = 2
# Subject-interest at the granularity the survivor rank orders on (the manifest's
# subject_dcp_report_survivor._INTEREST_PRECISION), so the CSV distinguishes heads
# the ranking distinguished rather than a 2-dp-collapsed tie.
_INTEREST_PRECISION: int = 4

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
    "name", "notes", "csnotes", "ambitus", "leap3", "leap5",
    "shortest", "longest", "inv8", "inv10", "inv12",
    "strettos", "stretto_richness", "grail_quality", "inversions",
    "subject_interest",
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


def _row_for_prize(prize: dict) -> dict[str, object]:
    """One `_readme.csv` row summarising a single prize row of the manifest. The stem
    names the rendered demo; a live sweep's prize rows are not stem-named until the end
    (write_top_n assigns stems), so an unnamed prize falls back to its identity
    (`<mode>_<seed>`) -- the CSV can then be written alongside EVERY manifest rewrite,
    matching the manifest's own killed-run durability."""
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
        "subject_interest": round(
            float(prize.get("subject_interest", 0.0)), _INTEREST_PRECISION),
    }


def build_rows(manifest: dict) -> list[dict[str, object]]:
    """Every prize of *manifest*, as a `_readme.csv` row, in manifest (ranked)
    order. A prize-less frame (empty grail stratum) is legitimate -- it yields a
    header-only index, not an error."""
    prizes: list = manifest.get("prizes", [])
    return [_row_for_prize(p) for p in prizes]


def write_frame_readme(*, frame_dir: Path) -> int:
    """Read *frame_dir*/`subject_prizes.yaml`, write *frame_dir*/`_readme.csv` (one
    row per prize), and return the row count. LF-terminated to match the repo's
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
