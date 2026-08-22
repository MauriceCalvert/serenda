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
"""
from dataclasses import dataclass
from fractions import Fraction

from subject_generator.subject_dcp_answer import OptimalAnswer, optimal_answer
from subject_generator.subject_dcp_certify import INTERVAL_NUMBER

# Two-place human-readable quality/overlap, matching the manifest and the CSV.
_PRECISION: int = 2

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
    cs_rhythm_changes: int
    cs_dovetail: int
    # The Roman-numeral skeleton the unit SOLVED over (one numeral per harmonic-rhythm
    # slot) -- real primary material, not the writer's per-bar heuristic annotation.
    harmonic_skeleton: list[str]
    certified_distances: tuple[int, ...]         # diatonic steps (7/9/11)
    shift_by_distance: dict[int, int]            # step-distance -> exchange shift
    stretto_offsets: list[_Offset]
    inversion_stretto_offsets: list[_Offset]


def _durs(durations: list[Fraction]) -> list[str]:
    return [str(d) for d in durations]


def _emit_offsets(*, lines: list[str], header: str, offsets: list[_Offset]) -> None:
    _w = lines.append
    if not offsets:
        _w(f"{header}: []")
        return
    _w(f"{header}:")
    for offset, quality in offsets:
        _w(f"  - {{offset: '{offset}', quality: {round(quality, _PRECISION)}}}")


def _emit_answer(*, lines: list[str], entry: CatalogueEntry) -> None:
    """The optimal fugal answer (subject_dcp_answer): real by default, tonal on a
    head-dominant subject, with the tonal mutations."""
    answer: OptimalAnswer = optimal_answer(
        subject_degrees=entry.subject_degrees,
        subject_durations=entry.subject_durations,
        opening_degree=entry.opening_degree, home_key=entry.home_key,
    )
    _w = lines.append
    _w("answer:")
    _w(f"  optimal: {answer.optimal}")
    _w(f"  degrees: {list(answer.degrees)}")
    _w(f"  mutations: {[list(m) for m in answer.mutations]}")
    _w(f"  alternative: {answer.alternative}")


def _emit_invertibility(*, lines: list[str], entry: CatalogueEntry) -> None:
    """The harmonic skeleton and the DCP verdict: which distances it inverts at
    and the exchange shift for each."""
    _w = lines.append
    _w(f"harmonic_skeleton: {entry.harmonic_skeleton}")
    _w(f"invertible_at: {[INTERVAL_NUMBER[d] for d in entry.certified_distances]}")
    _w("inversion_shifts:")
    for d in entry.certified_distances:
        _w(f"  - {{distance: {INTERVAL_NUMBER[d]}, "
           f"diatonic_shift: {entry.shift_by_distance[d]}}}")


def format_entry(entry: CatalogueEntry) -> str:
    """The lean catalogue YAML for one subject, ASCII/LF. Primary material +
    search verdicts only; the derived cell/chaining/vertical tables and the
    answer degrees are rebuilt at instantiation, not persisted."""
    lines: list[str] = []
    _w = lines.append
    _w(f"# DCP catalogue entry -- seed {entry.seed}, {entry.home_key}. Derived "
       f"tables (cells/chaining/vertical) are rebuilt at instantiation.")
    _w(f"frame: {{metre: {list(entry.metre)}, bars: {entry.bars}, "
       f"harmonic_rhythm: {entry.harmonic_rhythm}, mode: {entry.mode}}}")
    _w(f"home_key: {entry.home_key}")
    _w(f"seed: {entry.seed}")
    _w("")
    _w("subject:")
    _w(f"  degrees: {list(entry.subject_degrees)}")
    _w(f"  durations: {_durs(entry.subject_durations)}")
    _w(f"  pitch_levels: {list(entry.subject_pitch_levels)}")
    if entry.subject_alteration is not None:
        _w(f"  alteration: {list(entry.subject_alteration)}")
    _w(f"  kopfmotiv_notes: {entry.kopfmotiv_notes}")
    _w("counter_subject:")
    _w(f"  degrees: {list(entry.cs_degrees)}")
    _w(f"  durations: {_durs(entry.cs_durations)}")
    _w(f"  pitch_levels: {list(entry.cs_pitch_levels)}")
    if entry.cs_alteration is not None:
        _w(f"  alteration: {list(entry.cs_alteration)}")
    _w(f"  rhythm: {{changes: {entry.cs_rhythm_changes}, "
       f"dovetail: {entry.cs_dovetail}}}")
    _w("")
    _emit_answer(lines=lines, entry=entry)
    _w("")
    _emit_invertibility(lines=lines, entry=entry)
    _emit_offsets(lines=lines, header="stretto_offsets",
                  offsets=entry.stretto_offsets)
    _emit_offsets(lines=lines, header="inversion_stretto_offsets",
                  offsets=entry.inversion_stretto_offsets)
    return "\n".join(lines) + "\n"
