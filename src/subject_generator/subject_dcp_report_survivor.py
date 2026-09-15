"""Per-survivor emission for the DCP sweep manifest (subject_dcp_report).

Split from subject_dcp_report under M008: one survivor's manifest block -- the
interval-name capability label, the per-distance inversion shifts, and the
viable stretto offsets -- is emitted here; the report module owns the header,
the prize span and the file write. Hand-emitted ASCII/LF lines in the compact
style of subject_writer_yaml.
"""
from fractions import Fraction

from subject_generator.subject_dcp_certify import INTERVAL_NUMBER
from subject_generator.subject_dcp_provenance import emit_gesture
from subject_generator.subject_dcp_search import DcpSubjectResult

# Decimal places for overlap / quality / richness figures in the manifest --
# two-place human-readable, matching subject_writer_yaml's quality precision.
_MANIFEST_PRECISION: int = 2
# Subject-interest (head memorability) is emitted at 4 dp. It no longer orders the rank
# (retired 2026-09-15: product A draws its heads on corpus class shares, so a head score
# says nothing there); the field and its plumbing retire with the joint path.
_INTEREST_PRECISION: int = 4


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


def _emit_cs2(*, lines: list[str], result: DcpSubjectResult) -> None:
    """The second-countersubject block of a TRIPLE row (design S8, nvoice_cs2_source.md
    sec 5): the realisable CS2 line (degrees + durations + pitch levels + chromatic
    alteration), its rhythmic life, and the three pairs' RECOMPUTED invertibility profiles.
    Emitted only when the pair carries a cs2 -- a 2-voice row emits nothing, byte-identical
    to before. The cs2_* lines mirror the cs_* keys pair_from_survivor already reads, so a
    triple round-trips to .mid/.note/.yaml without re-solving. The invertibility block is
    RECOMPUTED here (the two CS2-pair profiles are not stamped on the pair, design S8 sec
    4.3 recompute option) and is informational -- the render path recomputes it itself."""
    pair = result.pair
    if pair.cs2_degrees is None:
        return
    assert pair.cs2_durations is not None and pair.cs2_pitch_levels is not None
    from midi.triple_demo import PAIR_NAMES
    _w = lines.append
    _w(f"    cs2_degrees: {list(pair.cs2_degrees)}")
    _w(f"    cs2_durations: {[str(d) for d in pair.cs2_durations]}")
    _w(f"    cs2_pitch_levels: {list(pair.cs2_pitch_levels)}")
    if pair.cs2_alteration is not None:
        _w(f"    cs2_alteration: {list(pair.cs2_alteration)}")
    _w(f"    cs2_dovetail: {result.cs2_dovetail}")
    _w(f"    cs2_rhythm_changes: {result.cs2_rhythm_changes}")
    # The three pairs' invertibility profiles are carried on the result (computed once at
    # evaluate_pair time), not recomputed here on every manifest rewrite.
    profiles = result.triple_profiles
    assert profiles is not None, (
        "a triple survivor (cs2 present) must carry triple_profiles -- evaluate_pair computes "
        "it once at evaluate time; a result built without it cannot be emitted"
    )
    _w("    triple_invertible_at:")
    for key in ((0, 1), (0, 2), (1, 2)):
        prof = profiles[key]
        shift_str: str = ", ".join(f"{d}: {prof.shift_by_distance[d]}" for d in prof.distances)
        _w(f"      - {{pair: '{PAIR_NAMES[key]}', intervals: {list(prof.distances)}, "
           f"shifts: {{{shift_str}}}}}")


def emit_survivor(*, lines: list[str], result: DcpSubjectResult, stem: str) -> None:
    """One ranked survivor's manifest block. The block carries the REALISABLE lines --
    pitch levels (the unwrapped contour; degrees wrap mod 7 and cannot be realised
    alone), the chromatic alterations when any, and the head length -- so any row can
    be rendered to .mid without re-solving its unit (tools/dcp_render_entry.py)."""
    pair = result.pair
    _w = lines.append
    # An empty stem marks an UN-FINALIZED manifest -- the sweep's in-progress rewrite, which a
    # killed run leaves behind. The final write names every survivor (write_top_n) and
    # tools/dcp_finalize_manifest.py names a killed run's rows, so no promoted row is null.
    _w(f"  - stem: {stem if stem else 'null'}")
    _w(f"    seed: {result.seed}")
    # A DCP subject carries a MODE, not a key -- its contour lives in the pitch levels,
    # keyless; the composer realises it to the brief's key. The row records the mode so
    # the draw and the dedup are mode-aware (a minor and a major subject of the same
    # degree-contour are DISTINCT subjects, not duplicates).
    _w(f"    home_mode: {result.brief.mode}")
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
    _emit_cs2(lines=lines, result=result)
    # The second-entry verdict (stage D): every survivor is answer_clean by construction (the
    # sweep refuses the rest), so this is True on a re-swept frame; a pre-D manifest omits it and
    # the render recomputes it. Carried so the render/exposition reads rather than recomputes.
    _w(f"    answer_clean: {pair.answer_clean}")
    _w(f"    kopfmotiv_notes: {pair.zones.kopfmotiv_end}")
    emit_gesture(lines=lines, pair=pair)   # a composed subject's recipe; absent on a joint row
    # The Roman-numeral skeleton the unit SOLVED over -- primary material (the
    # CatalogueEntry .yaml persists it), carried on the row so the manifest is a
    # LOSSLESS render source for the lean entry, not only the .mid/.note/.pdf.
    _w(f"    harmonic_skeleton: {list(result.skeleton)}")
    _w(f"    cs_dovetail: {result.cs_dovetail}")
    _w(f"    cs_rhythm_changes: {result.cs_rhythm_changes}")
    # The subject-quality figures: the self- and mirror-stretto richness (grail_quality
    # is the weaker of the two, the within-class rank key) and the head memorability
    # (reported, no longer ranked). inversion_richness is also the lossless partner of
    # stretto_richness for reconstructing grail_quality.
    _w(f"    stretto_richness: {round(result.richness, _MANIFEST_PRECISION)}")
    _w(f"    inversion_richness: {round(result.inversion_richness, _MANIFEST_PRECISION)}")
    _w(f"    grail_quality: {round(result.grail_quality, _MANIFEST_PRECISION)}")
    _w(f"    subject_interest: {round(result.subject_interest, _INTEREST_PRECISION)}")
    _emit_offsets(lines=lines, result=result)
