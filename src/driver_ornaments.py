"""Bind score ornamentation to the shared plan and checker."""

from bisect import bisect_right
from collections.abc import Callable
from fractions import Fraction

from checker.fault_cost import hard
from checker.pair_scope import formation_scope
from checker.piece_checker import check_piece
from checker.piece_checker_faults import PieceSpan
from common.domain import FormalPlan, Note, ResolvedBrief, Scoring
from planner.keyboard_ornament_placement import Placement, place_keyboard_ornaments
from tracer import Tracer
from weave.weave_rest_window import clip_window

_PROTECTED_SPANS = ("entry@", "cadence@")


def _admission(
    *, scoring: Scoring, metre: tuple[int, int], spans: list[PieceSpan], plan: FormalPlan, woven: bool,
) -> Callable[[list[Note], Placement], bool]:
    pairs = formation_scope(scoring.formation)
    compass = scoring.voice_compass()
    strings = scoring.voice_open_strings()
    bar = Fraction(*metre)

    def errors(notes: list[Note]) -> set[tuple[str, Fraction, tuple[int, ...]]]:
        faults = check_piece(notes=notes, metre=metre, spans=spans, voice_ranges=compass, pairs=pairs,
                             open_strings=strings, check_span_boundary=False,
                             harmonic_grid=None if woven else plan.harmonic_grid)
        return {(fault.kind, fault.onset, tuple(fault.voices)) for fault in hard(faults)}

    def admits(notes: list[Note], entry: Placement) -> bool:
        host = entry.host
        window = clip_window(notes, (host.onset, host.onset + host.duration), bar)
        decorated = [attack for note in window for attack in (entry.attacks if note is host else (note,))]
        decorated.sort(key=lambda note: (note.onset, note.voice, note.pitch))
        return not errors(decorated) - errors(window)

    return admits


def apply_score_ornaments(
    *, notes: list[Note], brief: ResolvedBrief, scoring: Scoring, plan: FormalPlan, spans: list[PieceSpan],
    phrases: list[tuple[Fraction, Fraction, bool]], woven: bool, tracer: Tracer,
) -> list[Note]:
    if brief.ornamentation == "plain":
        return notes
    starts = [lo for lo, _hi, _cadential in phrases]
    protected = [(span.start, span.end) for span in spans if span.name.startswith(_PROTECTED_SPANS)]
    protected.extend((group.start, group.end) for group in plan.metric_groupings)
    coupled = {voice for pair in plan.crossing_exempt_pairs for voice in pair}
    grid = plan.harmonic_grid

    def eligible(host: Note) -> bool:
        index = bisect_right(grid.starts, host.onset) - 1
        if index < 0 or host.onset >= grid.slots[index].end or host.voice in coupled:
            return False
        ground = plan.ground
        if ground is not None and host.voice == ground.voice and ground.overlaps(host.onset, host.duration):
            return False
        return not any(lo < host.onset + host.duration and host.onset < hi for lo, hi in protected)

    decorated, entries = place_keyboard_ornaments(
        notes, grid, scoring.voice_capabilities(), rate=brief.ornamentation, bar=plan.bar_length,
        tempo_bpm=brief.ornament_tempo_bpm(score_tempo_bpm=brief.tempo_bpm), eligible=eligible,
        phrase_at=lambda onset: bisect_right(starts, onset) - 1,
        admits=_admission(scoring=scoring, metre=brief.metre, spans=spans, plan=plan, woven=woven),
    )
    tracer.trace_decision(f"Optional ornaments: {brief.ornamentation}, {len(entries)} placed")
    for entry in entries:
        tracer.trace_decision(f"Optional ornament: {entry.figure}, part {entry.host.voice}, onset {entry.host.onset}")
    return decorated
