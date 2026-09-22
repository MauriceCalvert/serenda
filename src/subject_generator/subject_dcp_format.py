# Degree convention: 1-based (tonic=1, leading tone=7)

"""Serialise a CatalogueEntry to the lean DCP catalogue YAML.

Split from subject_dcp_entry under M008 (the data class stays there; its formatter --
the `_emit_*` helpers and `format_entry` -- lives here). ASCII/LF, primary material +
search verdicts only; the derived cell/chaining/vertical tables and the answer degrees
are rebuilt at instantiation, not persisted.
"""
from __future__ import annotations

from typing import TYPE_CHECKING

from subject_generator.subject_dcp_answer import OptimalAnswer, optimal_answer
from subject_generator.subject_dcp_certify import INTERVAL_NUMBER

if TYPE_CHECKING:
    from fractions import Fraction

    from subject_generator.subject_dcp_entry import CatalogueEntry, _Offset

# Two-place human-readable quality/overlap, matching the manifest and the CSV.
_PRECISION: int = 2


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
        subject_pitch_levels=entry.subject_pitch_levels,
        subject_durations=entry.subject_durations, home_key=entry.home_key,
        # The row's own head, as the compose path answers it (subject_dcp_render); the default
        # two-note head wrote a demo answer that disagreed with the one the piece sounds.
        head_len=entry.kopfmotiv_notes,
    )
    _w = lines.append
    _w("answer:")
    _w(f"  optimal: {answer.optimal}")
    _w(f"  degrees: {list(answer.degrees)}")
    _w(f"  mutations: {[list(m) for m in answer.mutations]}")
    _w(f"  alternative: {answer.alternative}")


def _emit_counter_subject_2(*, lines: list[str], entry: CatalogueEntry) -> None:
    """The second countersubject block (design S8) -- present only on a triple entry."""
    if entry.cs2_degrees is None:
        return
    assert entry.cs2_durations is not None and entry.cs2_pitch_levels is not None
    _w = lines.append
    _w("counter_subject_2:")
    _w(f"  degrees: {list(entry.cs2_degrees)}")
    _w(f"  durations: {_durs(entry.cs2_durations)}")
    _w(f"  pitch_levels: {list(entry.cs2_pitch_levels)}")
    if entry.cs2_alteration is not None:
        _w(f"  alteration: {list(entry.cs2_alteration)}")


def _emit_invertibility(*, lines: list[str], entry: CatalogueEntry) -> None:
    """The harmonic skeleton and the invertibility verdict. For a 2-voice entry: the
    S/CS1 distances + exchange shifts. For a triple (design S8): each pair's certified
    intervals + shifts, and the clean vertical orderings (the combinations)."""
    _w = lines.append
    _w(f"harmonic_skeleton: {entry.harmonic_skeleton}")
    if entry.triple_invertibility is not None:
        _w("triple_counterpoint:")
        _w(f"  clean_orderings: {entry.triple_clean_orders}")
        _w("  pair_invertible_at:")
        for name, intervals, shifts in entry.triple_invertibility:
            shift_str = ", ".join(f"{d}: {s}" for d, s in sorted(shifts.items()))
            _w(f"    {name}: {{intervals: {intervals}, shifts: {{{shift_str}}}}}")
        return
    _w(f"invertible_at: {[INTERVAL_NUMBER[d] for d in entry.certified_distances]}")
    _w("inversion_shifts:")
    for d in entry.certified_distances:
        _w(f"  - {{distance: {INTERVAL_NUMBER[d]}, "
           f"diatonic_shift: {entry.shift_by_distance[d]}}}")


def _emit_subject(*, lines: list[str], entry: CatalogueEntry) -> None:
    """The subject block: its realisable line plus BOTH zone boundaries.

    Split out of `format_entry` when `fortspinnung_notes` joined it and took the function one
    statement over the M008 cap -- the block is one thing (a subject and how it is zoned), so it
    is a seam rather than a slice. The two boundaries travel together for a reason: storing the
    head alone left the spin boundary to be re-guessed at `round(n * 0.7)` on the way back in, and
    the episode planner then spun a proportion instead of the split the composer built (#0496)."""
    _w = lines.append
    _w("subject:")
    _w(f"  degrees: {list(entry.subject_degrees)}")
    _w(f"  durations: {_durs(entry.subject_durations)}")
    _w(f"  pitch_levels: {list(entry.subject_pitch_levels)}")
    if entry.subject_alteration is not None:
        _w(f"  alteration: {list(entry.subject_alteration)}")
    _w(f"  kopfmotiv_notes: {entry.kopfmotiv_notes}")
    _w(f"  fortspinnung_notes: {entry.fortspinnung_notes}")


def format_entry(entry: CatalogueEntry) -> str:
    """The lean catalogue YAML for one subject, ASCII/LF. Primary material + search
    verdicts only; the derived tables and the answer degrees are rebuilt, not persisted."""
    lines: list[str] = []
    _w = lines.append
    _w(f"# DCP catalogue entry -- seed {entry.seed}, {entry.home_key}. Derived "
       f"tables (cells/chaining/vertical) are rebuilt at instantiation.")
    _w(f"frame: {{metre: {list(entry.metre)}, bars: {entry.bars}, "
       f"harmonic_rhythm: {entry.harmonic_rhythm}, mode: {entry.mode}}}")
    _w(f"home_key: {entry.home_key}")
    _w(f"seed: {entry.seed}")
    _w("")
    _emit_subject(lines=lines, entry=entry)
    _w("counter_subject:")
    _w(f"  degrees: {list(entry.cs_degrees)}")
    _w(f"  durations: {_durs(entry.cs_durations)}")
    _w(f"  pitch_levels: {list(entry.cs_pitch_levels)}")
    if entry.cs_alteration is not None:
        _w(f"  alteration: {list(entry.cs_alteration)}")
    _w(f"  rhythm: {{changes: {entry.cs_rhythm_changes}, "
       f"dovetail: {entry.cs_dovetail}}}")
    _emit_counter_subject_2(lines=lines, entry=entry)
    _w("")
    _emit_answer(lines=lines, entry=entry)
    _w("")
    _emit_invertibility(lines=lines, entry=entry)
    _emit_offsets(lines=lines, header="stretto_offsets", offsets=entry.stretto_offsets)
    _emit_offsets(lines=lines, header="inversion_stretto_offsets",
                  offsets=entry.inversion_stretto_offsets)
    return "\n".join(lines) + "\n"
