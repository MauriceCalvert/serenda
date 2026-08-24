"""R016 span-boundary check and D012 severity assignment for the piece checker.

A note must lie wholly within one span, and each fault kind is tiered
error/warning (the cadence-scoped kinds -- unprepared dissonance, masked
resolution, exposed second over a sustain -- being contextual on cadence spans).
Split out of piece_checker (M008); re-exported from checker.piece_checker.
"""

from fractions import Fraction

from common.constants import (
    PIECE_CADENCE_SCOPED_KINDS,
    PIECE_CADENCE_SPAN_PREFIX,
    PIECE_ERROR_KINDS,
    PIECE_WARNING_KINDS,
)
from common.domain import Note

from checker.piece_checker_faults import PieceFault, PieceSpan
from checker.piece_checker_render import at, window


def _check_span_boundaries(
    notes: list[Note],
    spans: list[PieceSpan],
    metre: tuple[int, int],
) -> list[PieceFault]:
    assert len(spans) > 0, "check_piece: empty span list"
    ordered: list[PieceSpan] = sorted(spans, key=lambda s: s.start)
    for s in ordered:
        assert s.start < s.end, (
            f"check_piece: span {s.name!r} has start {s.start} >= end {s.end}"
        )
    for s1, s2 in zip(ordered, ordered[1:]):
        assert s1.end <= s2.start, (
            f"check_piece: spans {s1.name!r} and {s2.name!r} overlap"
        )

    faults: list[PieceFault] = []
    for n in notes:
        span: PieceSpan | None = None
        for s in ordered:
            if s.start <= n.onset < s.end:
                span = s
                break
        if span is None:
            faults.append(PieceFault(
                kind="span_boundary",
                onset=n.onset,
                voices=(n.voice,),
                detail=(
                    f"a note at {at(onset=n.onset, metre=metre)} falls outside every "
                    f"span (R016: a note on or after its span's end is dropped)"
                ),
            ))
            continue
        if n.onset + n.duration > span.end:
            faults.append(PieceFault(
                kind="span_boundary",
                onset=n.onset,
                voices=(n.voice,),
                detail=(
                    f"a note sounding "
                    f"{window(start=n.onset, end=n.onset + n.duration, metre=metre)} "
                    f"crosses the end of span {span.name!r} at "
                    f"{at(onset=span.end, metre=metre)} (R016: truncate to the boundary)"
                ),
            ))
    return faults


def _assign_severities(
    faults: list[PieceFault],
    spans: list[PieceSpan] | None,
) -> list[PieceFault]:
    """D012 tiers (v1_3_plan item 10): errors gate, warnings inform.

    The CADENCE-SCOPED kinds (PIECE_CADENCE_SCOPED_KINDS -- unprepared_dissonance,
    masked_resolution, exposed_second_over_sustain) are contextual: an error inside a
    cadence span (Fux-strict preparation/resolution is REQUIRED at authentic cadences),
    a warning elsewhere. Without span context (partial fixtures, the entry gate, the
    context-free two-voice gates) there are no cadence bars, so every cadence-scoped flag
    is a warning. D012 forbids applying a Fux-strict rule uniformly across all phrase
    positions."""
    cadence_windows: list[tuple[Fraction, Fraction]] = [
        (s.start, s.end)
        for s in (spans or [])
        if s.name.startswith(PIECE_CADENCE_SPAN_PREFIX)
    ]

    def severity_for(f: PieceFault) -> str:
        if f.kind in PIECE_ERROR_KINDS:
            return "error"
        if f.kind in PIECE_WARNING_KINDS:
            return "warning"
        assert f.kind in PIECE_CADENCE_SCOPED_KINDS, (
            f"no severity rule for fault kind {f.kind!r}"
        )
        for start, end in cadence_windows:
            if start <= f.onset < end:
                return "error"
        return "warning"

    return [
        PieceFault(
            kind=f.kind, onset=f.onset, voices=f.voices,
            detail=f.detail, severity=severity_for(f),
        )
        for f in faults
    ]
