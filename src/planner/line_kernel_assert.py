"""L's FINAL ASSERT (docs/Tier3_Design/figure_memory.md S4.3 "The final assert"): before a segment is
stored, its finished line, in SOUNDING pitches (A.0 R33: what the checker and a listener read), is read whole three
ways, by the checker's own detectors and by a fresh walk, never by the solve's incremental bookkeeping:
1. `find_pair_parallels` names no parallel G's line lacks (G adds none beyond the seeds' own, by its
   seeded veto, change 3);
2. `find_pair_metric_parallels` counts exactly the plan's CLASS total;
3. every relational instance, recomputed on the whole line, is one of G's.

A disagreement refuses (L030), naming the walk and the onset. It is never corrected.
"""
from collections.abc import Mapping, Sequence

from checker.piece_checker_beat_octaves import find_pair_metric_parallels
from checker.piece_checker_faults import PieceFault
from checker.piece_checker_parallels import find_pair_parallels
from common.domain import Note
from planner.line_kernel import Layer
from planner.line_kernel_part_units import LineMarks, line_marks
from planner.line_kernel_view import Instance, instances, line_pairs, surface


def assert_line(*, layers: Sequence[Layer], fixed: Mapping[int, Sequence[Note]], metre: tuple[int, int],
                sounds: Sequence[int], members: int) -> None:
    """Refuse a planned line (*sounds*, the pitch it sounds per layer) the three whole-line reads disagree with, against
    G's line as it sounds (each layer's `sounds`) and the *fixed* notes as they sound."""
    g: dict[int, list[Note]] = surface(layers=layers, fixed=fixed, midis=[layer.sounds for layer in layers])
    planned: dict[int, list[Note]] = surface(layers=layers, fixed=fixed, midis=sounds)
    lines: frozenset[int] = frozenset(layer.place.part for layer in layers)
    count: int = 0
    for pa, pb in line_pairs(sorted(p for p, notes in planned.items() if notes), lines):
        extra: set[PieceFault] = (set(find_pair_parallels(planned[pa], planned[pb], pa, pb))
                                  - set(find_pair_parallels(g[pa], g[pb], pa, pb)))
        first: PieceFault | None = min(extra, key=lambda f: f.onset, default=None)
        assert first is None, (
            f"L's final assert: find_pair_parallels names '{first.detail}' at onset {first.onset}, voices "
            f"{first.voices}, which G's line does not carry -- refused, never corrected (L030)")
        count += len(find_pair_metric_parallels(planned[pa], planned[pb], metre=metre, va=pa, vb=pb))
    assert count == members, (
        f"L's final assert: find_pair_metric_parallels counts {count} metric-class members on the planned "
        f"line where the plan's CLASS total is {members} -- refused, never corrected (L030)")
    marks: LineMarks = line_marks(layers)
    lacks: frozenset[Instance] = (instances(notes=planned, lines=lines, marks=marks, metre=metre)
                                  - instances(notes=g, lines=lines, marks=marks, metre=metre))
    worst: Instance | None = min(lacks, key=lambda inst: max(note[1] for note in inst[1]), default=None)
    assert worst is None, (
        f"L's final assert: the whole-line walk finds a '{worst[0]}' instance at onset "
        f"{max(note[1] for note in worst[1])} (part, onset, pitch: {worst[1]}) that G does not carry -- "
        f"refused, never corrected (L030)")
