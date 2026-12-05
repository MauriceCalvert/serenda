"""The piece checker's CHECK GROUPS: each group, the fault kinds it can emit, and the run that emits them.

`check_piece` used to run every group on every call and leave the caller to filter the faults it reads. The
weave's candidate gate reads seven hard kinds and was asked for thirty (a measured 12,660 `check_piece` calls
and 132 of 200 seconds on one fugue, sampled 2026-12-05), so the checker now runs only the groups whose declared
kinds meet the kinds wanted (`run_groups`). A group's result is the same whether it runs alone or beside the
others: no group reads another's faults, save the ground check that gates the literal-repeat read, which is one
group for that reason.

The declaration is checked on every run, whatever is wanted: a group that emits a kind it did not declare is
refused by name, so a wrong declaration cannot silently drop a fault from a narrowed read.
"""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from fractions import Fraction

from checker.pair_scope import PairScope
from checker.piece_checker_beat_octaves import _check_beat_octaves, _check_metric_parallels
from checker.piece_checker_chromatic import _check_chromatic_warrant, _check_cross_relations
from checker.piece_checker_crossing import voice_crossing_faults, voice_unison_faults
from checker.piece_checker_dissonance import _check_strong_beat_dissonance
from checker.piece_checker_exposed_seconds import _check_exposed_seconds
from checker.piece_checker_exposed_sustain import exposed_second_over_sustain
from checker.piece_checker_faults import PieceFault, PieceSpan
from checker.piece_checker_final import check_final_sonority
from checker.piece_checker_geometry import _check_ranges
from checker.piece_checker_ground import check_ground
from checker.piece_checker_handoffs import handoff_faults
from checker.piece_checker_harmony import check_chord_stated, check_rooted_arrivals
from checker.piece_checker_parallel_seconds import parallel_seconds
from checker.piece_checker_parallels import _check_parallel_perfects
from checker.piece_checker_parts import part_faults
from checker.piece_checker_pitch_field import check_pitch_field
from checker.piece_checker_proximity import _check_masked_resolutions
from checker.piece_checker_repeat_runs import check_repeat_runs
from checker.piece_checker_repetition import _check_literal_repeats, _check_repetition_invariant
from checker.piece_checker_sonority import Members
from checker.piece_checker_spans import _check_span_boundaries
from checker.piece_checker_struck_second import unresolved_struck_second
from common.constants_piece import PIECE_FAULT_KINDS
from common.domain import HarmonicGrid, Note
from common.domain_ground import PlannedGround
from common.domain_presence import PresenceRest

Span = tuple[Fraction, Fraction]


@dataclass(frozen=True)
class CheckInputs:
    """Everything `check_piece` was given, plus the two readings of the notes every group shares."""
    notes: list[Note]
    metre: tuple[int, int]
    by_voice: dict[int, list[Note]]
    members: Members
    pairs: PairScope
    spans: list[PieceSpan] | None = None
    voice_ranges: dict[int, tuple[int, int]] | None = None
    harmonic_grid: HarmonicGrid | None = None
    cadence_onsets: tuple[Fraction, ...] | None = None
    retrieved_spans: tuple[Span, ...] = ()
    free_tail_spans: tuple[Span, ...] = ()
    check_span_boundary: bool = True
    open_strings: dict[int, frozenset[int]] | None = None
    runner_by_bar: dict[int, int] | None = None
    presence_rests: tuple[PresenceRest, ...] = ()
    rotation_owners: dict[int, int] | None = None
    ground: PlannedGround | None = None


@dataclass(frozen=True)
class CheckGroup:
    """One check: the kinds it can emit and the run that emits them over *CheckInputs*."""
    name: str
    kinds: frozenset[str]
    run: Callable[[CheckInputs], list[PieceFault]]


def _ground_and_literal(c: CheckInputs) -> list[PieceFault]:
    """The ground check and the literal-repeat read it gates (a mismatched ground is read as no ground)."""
    ground_faults: list[PieceFault] = check_ground(ground=c.ground, notes=c.notes)
    return ground_faults + _check_literal_repeats(
        by_voice=c.by_voice, metre=c.metre, open_strings=c.open_strings,
        ground=None if ground_faults else c.ground)


def _grid(run: Callable[[CheckInputs, HarmonicGrid], list[PieceFault]]) -> Callable[[CheckInputs], list[PieceFault]]:
    """*run* where the piece carries a harmonic grid; the chromatic and chord checks are skipped without one."""
    return lambda c: [] if c.harmonic_grid is None else run(c, c.harmonic_grid)


def _group(name: str, kinds: str, run: Callable[[CheckInputs], list[PieceFault]]) -> CheckGroup:
    return CheckGroup(name=name, kinds=frozenset(kinds.split()), run=run)


def _line_groups() -> tuple[CheckGroup, ...]:
    """The groups that read each voice as its line, one against another, or against the repeat laws."""
    return (
        _group("ranges", "range", lambda c: _check_ranges(
            by_voice=c.by_voice, voice_ranges=c.voice_ranges, pairs=c.pairs, members=c.members)),
        _group("ground", "ground_mismatch literal_repeat", _ground_and_literal),
        _group("repetition_invariant", "bar_shape_repeat", lambda c: _check_repetition_invariant(
            by_voice=c.by_voice, metre=c.metre, runner_by_bar=c.runner_by_bar)),
        _group("parallel_perfects", "parallel_perfect", lambda c: _check_parallel_perfects(by_voice=c.by_voice)),
        _group("beat_octaves", "beat_octaves", lambda c: _check_beat_octaves(by_voice=c.by_voice, metre=c.metre)),
        _group("metric_parallels", "metric_parallels",
               lambda c: _check_metric_parallels(by_voice=c.by_voice, metre=c.metre)),
        _group("strong_beat_dissonance", "unprepared_dissonance", lambda c: _check_strong_beat_dissonance(
            by_voice=c.by_voice, metre=c.metre, retrieved_spans=c.retrieved_spans)),
        _group("exposed_seconds", "exposed_second", lambda c: _check_exposed_seconds(
            by_voice=c.by_voice, metre=c.metre, members=c.members)),
        _group("masked_resolutions", "masked_resolution", lambda c: _check_masked_resolutions(
            by_voice=c.by_voice, free_tail_spans=c.free_tail_spans, retrieved_spans=c.retrieved_spans)),
        _group("exposed_sustain", "exposed_second_over_sustain", lambda c: exposed_second_over_sustain(
            notes=c.notes, metre=c.metre, retrieved_spans=c.retrieved_spans)),
        _group("struck_second", "unresolved_struck_second", lambda c: unresolved_struck_second(
            notes=c.notes, retrieved_spans=c.retrieved_spans)),
        _group("parallel_seconds", "parallel_seconds", lambda c: parallel_seconds(
            notes=c.notes, retrieved_spans=c.retrieved_spans)),
        _group("pitch_field", "monotone_pitch_field", lambda c: check_pitch_field(notes=c.notes, metre=c.metre)),
        _group("repeat_runs", "dead_repeat unseated_repeat", lambda c: check_repeat_runs(
            notes=c.notes, metre=c.metre, open_strings=c.open_strings)),
        _group("final_sonority", "final_sonority", lambda c: check_final_sonority(notes=c.notes)),
    )


def _surface_groups() -> tuple[CheckGroup, ...]:
    """The span, harmony, crossing, part and hand-off groups."""
    return (
        _group("span_boundaries", "span_boundary", lambda c: [] if c.spans is None or not c.check_span_boundary
               else _check_span_boundaries(notes=c.notes, spans=c.spans, metre=c.metre)),
        _group("chromatic_warrant", "unwarranted_chromatic", _grid(lambda c, g: _check_chromatic_warrant(
            by_voice=c.by_voice, harmonic_grid=g, retrieved_spans=c.retrieved_spans, members=c.members))),
        _group("cross_relations", "cross_relation", _grid(lambda c, g: _check_cross_relations(
            by_voice=c.by_voice, harmonic_grid=g, metre=c.metre, members=c.members))),
        _group("chord_stated", "chord_not_stated", _grid(lambda c, g: check_chord_stated(
            notes=c.notes, grid=g, metre=c.metre, retrieved_spans=c.retrieved_spans))),
        _group("rooted_arrivals", "unrooted_arrival", _grid(lambda c, g: check_rooted_arrivals(
            notes=c.notes, grid=g, cadences=c.cadence_onsets if c.cadence_onsets is not None else (),
            retrieved_spans=c.retrieved_spans))),
        _group("voice_crossing", "voice_crossing", lambda c: voice_crossing_faults(
            by_voice=c.by_voice, metre=c.metre, spans=c.spans, pairs=c.pairs, members=c.members)),
        _group("voice_unison", "voice_unison", lambda c: voice_unison_faults(
            by_voice=c.by_voice, metre=c.metre, spans=c.spans, pairs=c.pairs, members=c.members)),
        _group("parts", "part_fusion part_collision", lambda c: part_faults(
            notes=c.notes, metre=c.metre, pairs=c.pairs, spans=c.spans)),
        _group("handoffs", "unmarked_handoff part_never_leads", lambda c: handoff_faults(
            notes=c.notes, metre=c.metre, rests=c.presence_rests, owners=c.rotation_owners or {})),
    )


GROUPS: tuple[CheckGroup, ...] = _line_groups() + _surface_groups()
assert frozenset().union(*(g.kinds for g in GROUPS)) <= PIECE_FAULT_KINDS, (
    f"check groups declare kinds outside PIECE_FAULT_KINDS: "
    f"{sorted(frozenset().union(*(g.kinds for g in GROUPS)) - PIECE_FAULT_KINDS)}")


def run_groups(*, inputs: CheckInputs, kinds: frozenset[str] | None) -> list[PieceFault]:
    """The faults of every group that can emit a kind in *kinds* (None: every group), in group order.

    A group's faults are returned whole, so a wanted kind comes back exactly as a full run reports it, beside the
    group's other kinds. A fault of a kind the group did not declare is refused by name."""
    faults: list[PieceFault] = []
    for group in GROUPS:
        if kinds is not None and kinds.isdisjoint(group.kinds):
            continue
        found: list[PieceFault] = group.run(inputs)
        undeclared: set[str] = {f.kind for f in found} - group.kinds
        assert not undeclared, (
            f"check group {group.name!r} emitted {sorted(undeclared)}, which it does not declare "
            f"({sorted(group.kinds)}): add the kind to the group in checker/piece_checker_groups.py")
        faults.extend(found)
    return faults
