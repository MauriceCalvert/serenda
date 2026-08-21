"""Per-subject DCP summary prepended to the subject's .stats.txt.

The generic subject_writer .stats.txt carries cell-table statistics only; for
the DCP catalogue the whole point of a subject is WHICH inversions and strettos
it supports, so the tool prepends this human-readable block (operator ruling
2026-07-20: the .stats.txt was silent about octave/tenth/twelfth success and
valid strettos). Built from the DcpSubjectResult -- the certification and the
viable stretto offsets already computed -- so no re-solve. ASCII, LF.
"""
from fractions import Fraction
from pathlib import Path

from subject_generator.subject_dcp_search import DcpSubjectResult

# Percent scale for the stretto overlap figure (1 - offset/span, >= 50% by
# construction) and the quality decimal places.
_PERCENT: int = 100
_QUALITY_PRECISION: int = 2
_RULE: str = "=" * 44


def _capability(result: DcpSubjectResult, prefix: str, distance: int) -> str:
    """One capability line: the aligned label *prefix*, then YES with the CS
    exchange shift a deployment layer transposes by, or `no`."""
    cert = result.certification
    if distance not in cert.certified_distances:
        return f"  {prefix}no"
    return f"  {prefix}YES (CS exchange shift {cert.shift_at(distance)} diatonic steps)"


def _stretto_lines(*, offsets, span: Fraction, label: str) -> list[str]:
    """One labelled stretto block: the header *label*, then a line per viable delay,
    or a single `<label>: none`. Shared by the self-stretto and the mirror stretto."""
    if not offsets:
        return [f"{label}: none"]
    lines: list[str] = [f"{label}:"]
    for r in offsets:
        overlap: int = round(float(1 - r.offset / span) * _PERCENT)
        quality: float = round(float(r.quality), _QUALITY_PRECISION)
        lines.append(
            f"  - entry delay {r.offset} whole-note(s): "
            f"overlap {overlap}%, quality {quality}"
        )
    return lines


def dcp_summary_lines(result: DcpSubjectResult) -> list[str]:
    """The human-readable DCP capability + stretto + CS-rhythm block. Reports BOTH
    strettos: vs a delayed copy of itself, and the MIRROR stretto vs its melodic
    inversion -- a grail subject supports both."""
    span: Fraction = sum(result.pair.subject_durations, Fraction(0))
    return [
        _RULE,
        "Double counterpoint -- this subject is invertible at:",
        _capability(result, "octave  (8):  ", 7),
        _capability(result, "tenth   (10): ", 9),
        _capability(result, "twelfth (12): ", 11),
        *_stretto_lines(offsets=result.stretto_offsets, span=span,
                        label="Valid strettos vs self (overlap >= 50%)"),
        *_stretto_lines(offsets=result.inversion_stretto_offsets, span=span,
                        label="Valid strettos vs inversion (the mirror stretto)"),
        f"Countersubject rhythm: {result.cs_rhythm_changes} rhythm changes, "
        f"dovetail {result.cs_dovetail} (higher = livelier, more interlocked)",
        _RULE,
        "",
    ]


def prepend_dcp_summary(*, result: DcpSubjectResult, stats_path: Path) -> None:
    """Prepend the DCP summary to the subject's .stats.txt (already written by
    write_stats). Read-modify-write; tolerates a missing file (writes the block
    alone) so it also serves a stats-refresh over an existing catalogue."""
    block: str = "\n".join(dcp_summary_lines(result=result)) + "\n"
    existing: str = (
        stats_path.read_text(encoding="ascii") if stats_path.exists() else ""
    )
    stats_path.write_text(block + existing, encoding="ascii")
