"""Per-survivor emission for the DCP sweep manifest (subject_dcp_report).

Split from subject_dcp_report under M008: one survivor's manifest block -- the
interval-name capability label, the per-distance inversion shifts, and the
viable stretto offsets -- is emitted here; the report module owns the header,
the prize span and the file write. Hand-emitted ASCII/LF lines in the compact
style of subject_writer_yaml.
"""
from fractions import Fraction

from subject_generator.subject_dcp_certify import INTERVAL_NUMBER
from subject_generator.subject_dcp_search import DcpSubjectResult

# Decimal places for overlap / quality / richness figures in the manifest --
# two-place human-readable, matching subject_writer_yaml's quality precision.
_MANIFEST_PRECISION: int = 2


def _interval_numbers(certified: tuple[int, ...]) -> list[int]:
    """Certified diatonic-step distances as their interval names (8/10/12)."""
    return [INTERVAL_NUMBER[d] for d in certified]


def _emit_inversion_shifts(*, lines: list[str], result: DcpSubjectResult) -> None:
    """Per CERTIFIED distance, the exchange shift (diatonic steps) a deployment
    layer transposes the CS by to realise that inversion -- the machine-readable
    counterpart of `invertible_at` (counterpoint.certify.exchange_shift; a whole
    octave = 7 steps may be added freely to re-seat for register)."""
    _w = lines.append
    cert = result.certification
    certified: tuple[int, ...] = cert.certified_distances
    if not certified:
        _w("    inversion_shifts: []")
        return
    _w("    inversion_shifts:")
    for d in certified:
        _w(f"      - {{distance: {INTERVAL_NUMBER[d]}, "
           f"diatonic_shift: {cert.shift_at(d)}}}")


def _emit_offset_block(
    *, lines: list[str], header: str, offsets, span: Fraction,
) -> None:
    """One `<header>:` block of viable stretto offsets (offset, overlap, quality),
    or `<header>: []` when there are none. Shared by the self- and mirror-stretto
    blocks so they format identically."""
    _w = lines.append
    if not offsets:
        _w(f"    {header}: []")
        return
    _w(f"    {header}:")
    for r in offsets:
        overlap: float = round(float(1 - r.offset / span), _MANIFEST_PRECISION)
        quality: float = round(float(r.quality), _MANIFEST_PRECISION)
        _w(f"      - {{offset: '{r.offset}', overlap: {overlap}, "
           f"quality: {quality}}}")


def _emit_offsets(*, lines: list[str], result: DcpSubjectResult) -> None:
    """The self-stretto and the mirror (inversion) stretto blocks. A grail subject
    carries both; either may be empty for a non-grail survivor."""
    span: Fraction = sum(result.pair.subject_durations, Fraction(0))
    _emit_offset_block(lines=lines, header="stretto_offsets",
                       offsets=result.stretto_offsets, span=span)
    _emit_offset_block(lines=lines, header="inversion_stretto_offsets",
                       offsets=result.inversion_stretto_offsets, span=span)


def emit_survivor(*, lines: list[str], result: DcpSubjectResult, stem: str) -> None:
    """One ranked survivor's manifest block. The block carries the REALISABLE lines --
    pitch levels (the unwrapped contour; degrees wrap mod 7 and cannot be realised
    alone), the chromatic alterations when any, and the head length -- so any row can
    be rendered to .mid without re-solving its unit (tools/dcp_render_entry.py)."""
    pair = result.pair
    _w = lines.append
    # An empty stem marks a survivor beyond the --n write cap: it is in the
    # manifest (the search found it) but no demo files were written.
    _w(f"  - stem: {stem if stem else 'null'}")
    _w(f"    seed: {result.seed}")
    _w(f"    home_key: {pair.home_key}")
    _w(f"    invertible_at: {_interval_numbers(result.certification.certified_distances)}")
    _emit_inversion_shifts(lines=lines, result=result)
    _w(f"    subject_degrees: {list(pair.subject_degrees)}")
    _w(f"    subject_durations: {[str(d) for d in pair.subject_durations]}")
    _w(f"    subject_pitch_levels: {list(pair.subject_pitch_levels)}")
    _w(f"    cs_degrees: {list(pair.cs1_degrees)}")
    _w(f"    cs_durations: {[str(d) for d in pair.cs1_durations]}")
    _w(f"    cs_pitch_levels: {list(pair.cs1_pitch_levels)}")
    if pair.subject_alteration is not None:
        _w(f"    subject_alteration: {list(pair.subject_alteration)}")
    if pair.cs1_alteration is not None:
        _w(f"    cs_alteration: {list(pair.cs1_alteration)}")
    _w(f"    kopfmotiv_notes: {pair.zones.kopfmotiv_end}")
    _w(f"    cs_dovetail: {result.cs_dovetail}")
    _w(f"    cs_rhythm_changes: {result.cs_rhythm_changes}")
    _w(f"    stretto_richness: {round(result.richness, _MANIFEST_PRECISION)}")
    _emit_offsets(lines=lines, result=result)
