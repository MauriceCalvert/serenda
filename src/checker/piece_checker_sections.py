"""R016 section-boundary check and D012 severity assignment for the piece checker.

A note must lie wholly within one section, and each fault kind is tiered
error/warning (unprepared dissonance being contextual on cadence sections).
Split out of piece_checker (M008); re-exported from checker.piece_checker.
"""

from fractions import Fraction

from common.constants import PIECE_ERROR_KINDS, PIECE_WARNING_KINDS
from common.domain import Note

from checker.piece_checker_faults import PieceFault, PieceSection


def _check_section_boundaries(
    notes: list[Note],
    sections: list[PieceSection],
) -> list[PieceFault]:
    assert len(sections) > 0, "check_piece: empty section list"
    ordered: list[PieceSection] = sorted(sections, key=lambda s: s.start)
    for s in ordered:
        assert s.start < s.end, (
            f"check_piece: section {s.name!r} has start {s.start} >= end {s.end}"
        )
    for s1, s2 in zip(ordered, ordered[1:]):
        assert s1.end <= s2.start, (
            f"check_piece: sections {s1.name!r} and {s2.name!r} overlap"
        )

    faults: list[PieceFault] = []
    for n in notes:
        section: PieceSection | None = None
        for s in ordered:
            if s.start <= n.onset < s.end:
                section = s
                break
        if section is None:
            faults.append(PieceFault(
                kind="section_boundary",
                onset=n.onset,
                voices=(n.voice,),
                detail=(
                    f"onset {n.onset} falls outside every section "
                    f"(R016: a note on or after its section's end is dropped)"
                ),
            ))
            continue
        if n.onset + n.duration > section.end:
            faults.append(PieceFault(
                kind="section_boundary",
                onset=n.onset,
                voices=(n.voice,),
                detail=(
                    f"note {n.onset}+{n.duration} crosses end {section.end} of "
                    f"section {section.name!r} (R016: truncate to the boundary)"
                ),
            ))
    return faults


def _assign_severities(
    faults: list[PieceFault],
    sections: list[PieceSection] | None,
) -> list[PieceFault]:
    """D012 tiers (v1_3_plan item 10): errors gate, warnings inform.

    unprepared_dissonance is contextual: an error inside a cadence
    section (dissonance preparation is REQUIRED at authentic
    cadences), a warning elsewhere. Without section context (partial
    fixtures, the entry gate) there are no cadence bars, so all
    dissonance flags are warnings."""
    cadence_windows: list[tuple[Fraction, Fraction]] = [
        (s.start, s.end)
        for s in (sections or [])
        if s.name.startswith("cadence")
    ]

    def severity_for(f: PieceFault) -> str:
        if f.kind in PIECE_ERROR_KINDS:
            return "error"
        if f.kind in PIECE_WARNING_KINDS:
            return "warning"
        assert f.kind == "unprepared_dissonance", (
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
