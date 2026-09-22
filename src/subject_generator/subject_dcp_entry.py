"""Lean per-subject catalogue entry for the DCP sweep.

Replaces the generic subject_writer .yaml in the DCP catalogue path. The generic
writer duplicated the subject (nested block AND flat keys) and persisted the full
CellTables (episode cells, chaining, vertical, summary) -- ~200KB of DERIVATIONS
per subject. Those tables are a deterministic function of the subject + CS +
skeleton (build_cell_tables), so the catalogue does not store them: a consumer
rebuilds them at instantiation. The melodic inversion and the answer DEGREES are
derivations too.

This entry persists only what the search actually found -- the PRIMARY material
(subject, CS, skeleton, key, frame) and the search VERDICTS (which distances it
inverts at and the exchange shift for each, the viable stretto offsets, the
optimal answer) -- a few hundred bytes rather than a few hundred kilobytes.

This module holds the DATA (CatalogueEntry); its YAML serialiser -- `format_entry` and
the `_emit_*` helpers -- lives in subject_dcp_format (split under M008).
"""
from dataclasses import dataclass
from fractions import Fraction

_Offset = tuple[str, float]  # (offset as a Fraction string, quality)


@dataclass(frozen=True)
class CatalogueEntry:
    """The resolved primitives one lean entry emits -- no engine objects, so it
    is trivially constructible in a test or from an existing manifest."""
    metre: tuple[int, int]
    bars: int
    harmonic_rhythm: str
    mode: str
    home_key: str
    seed: int
    opening_degree: int
    subject_degrees: list[int]
    subject_durations: list[Fraction]
    # The unwrapped contour + chromatic colour -- PRIMARY material (degrees wrap
    # mod 7, so a line cannot be realised without its pitch levels).
    subject_pitch_levels: list[int]
    cs_degrees: list[int]
    cs_durations: list[Fraction]
    cs_pitch_levels: list[int]
    subject_alteration: list[int] | None
    cs_alteration: list[int] | None
    kopfmotiv_notes: int
    # The composer's own FORTSPINNUNG boundary (#0496). Stored beside the head so the
    # episode planner spins the split the subject was BUILT with rather than a
    # proportional re-guess; absent from a manifest written before this field existed,
    # where `pair_export.subject_zones` falls back to its heuristic.
    fortspinnung_notes: int
    cs_rhythm_changes: int
    cs_dovetail: int
    # The Roman-numeral skeleton the unit SOLVED over (one numeral per harmonic-rhythm
    # slot) -- real primary material, not the writer's per-bar heuristic annotation.
    harmonic_skeleton: list[str]
    certified_distances: tuple[int, ...]         # diatonic steps (7/9/11)
    shift_by_distance: dict[int, int]            # step-distance -> exchange shift
    stretto_offsets: list[_Offset]
    inversion_stretto_offsets: list[_Offset]
    # The second countersubject (design S8, nvoice_cs2_source.md). Present only on a
    # triple (voice_count 3) entry; all None on a 2-voice entry (byte-identical to before).
    cs2_degrees: list[int] | None = None
    cs2_durations: list[Fraction] | None = None
    cs2_pitch_levels: list[int] | None = None
    cs2_alteration: list[int] | None = None
    # The triple's measured invertible-counterpoint verdict (design S8): per pair, the
    # certified inversion intervals + exchange shifts; and the clean vertical orderings
    # (the "combinations"). None on a 2-voice entry.
    triple_invertibility: list[tuple[str, list[int], dict[int, int]]] | None = None
    triple_clean_orders: list[str] | None = None
