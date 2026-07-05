"""Plan-derived section grid, phrase bounds, and seam verticals for the driver.

Split out of ``driver`` (M008 size). ``_plan_sections`` turns a ``FormalPlan`` into
the checker's ``PieceSection`` list; ``_phrase_bounds`` partitions the piece into
exact Fraction phrase spans; the seam helpers read the sounded vertical at a section
boundary (#0008 seam contract). ``driver`` re-imports every name below so callers
resolve them unchanged. Pure move: the bodies are byte-for-byte the historic
``driver`` definitions.
"""
from fractions import Fraction

from checker.piece_checker import (
    PieceSection,
    _note_sounding_at,
    _pair_common_offsets,
)
from common.domain import (
    EntrySpec,
    FormalPlan,
    Note,
)


def _plan_sections(plan: FormalPlan) -> list[PieceSection]:
    bl: Fraction = plan.bar_length
    sections: list[PieceSection] = []
    exposition_count: int = plan.voice_count
    by_bar: list[EntrySpec] = sorted(plan.entries, key=lambda e: e.bar)
    for idx, e in enumerate(by_bar):
        # Development/peroration entries led by the LOWER voice invert
        # the registers intentionally (the CS anchors below the lead's
        # subject -- invertible counterpoint, L004): the crossing check
        # stays silent there. Exposition entries keep normal order.
        sections.append(PieceSection(
            name=f"entry@{e.bar}",
            start=(e.bar - 1) * bl,
            end=(e.bar - 1 + e.entry_bars) * bl,
            crossing_exempt=(
                idx >= exposition_count and e.lead_voice == 1
            ),
        ))
    for ep in plan.episodes:
        sections.append(PieceSection(
            name=f"episode@{ep.start_bar}",
            start=(ep.start_bar - 1) * bl,
            end=(ep.start_bar - 1 + ep.bars) * bl,
        ))
    for fg in plan.figurations:
        sections.append(PieceSection(
            name=f"figuration@{fg.start_bar}",
            start=(fg.start_bar - 1) * bl,
            end=(fg.start_bar - 1 + fg.bars) * bl,
        ))
    for c in plan.cadences:
        sections.append(PieceSection(
            name=f"cadence@{c.bar}",
            start=(c.bar - c.bars) * bl,
            end=c.bar * bl,
        ))
    return sorted(sections, key=lambda s: s.start)


def _phrase_bounds(
    sections: list[PieceSection],
    total_whole: Fraction,
) -> list[tuple[Fraction, Fraction, bool]]:
    """Partition [0, total_whole) into contiguous phrases at section starts, as
    EXACT (start, end, is_cadential) Fraction spans. A span is cadential when a
    cadence section opens within it. The Fraction core shared by
    `_humanisation_phrases` (the float-stamped humanisation grid) and the
    contrapuntal-function schedule (which needs exact onsets to align its phrase
    rows with the renderer's rep onsets, A007)."""
    starts: list[Fraction] = sorted(
        {s.start for s in sections} | {Fraction(0)})
    cadence_starts: set[Fraction] = {
        s.start for s in sections if s.name.startswith("cadence")}
    bounds: list[Fraction] = [b for b in starts if b < total_whole]
    bounds.append(total_whole)
    spans: list[tuple[Fraction, Fraction, bool]] = []
    for lo, hi in zip(bounds, bounds[1:]):
        is_cadential: bool = any(lo <= cs < hi for cs in cadence_starts)
        spans.append((lo, hi, is_cadential))
    if not spans:
        return [(Fraction(0), total_whole, True)]
    return spans


def _by_voice_sorted(notes: list[Note]) -> dict[int, list[Note]]:
    """Per-voice onset-sorted note lists, one entry per voice present."""
    out: dict[int, list[Note]] = {}
    for v in sorted({n.voice for n in notes}):
        out[v] = sorted((n for n in notes if n.voice == v), key=lambda n: n.onset)
    return out


def _seam_vertical_at(
    by_voice: dict[int, list[Note]],
    pick: int,
) -> dict[int, int] | None:
    """The sounded vertical of EVERY present voice at the common offset
    *pick* selects from the OUTER pair's shared offsets (#0008 seam
    contract). pick=-1 = the last such offset, 0 = the first. The outer
    pair anchors the offset (it is the widest, always-present frame the
    D013 walk compares across the boundary); interior voices are sampled
    too when they sound there. For the two-voice texture the outer pair is
    {0, 1} and the result is byte-identical to the old pair-only form."""
    voices: list[int] = sorted(by_voice)
    if len(voices) < 2:
        return None
    a: list[Note] = by_voice[voices[0]]
    b: list[Note] = by_voice[voices[-1]]
    if not a or not b:
        return None
    offsets: list[Fraction] = _pair_common_offsets(a_notes=a, b_notes=b)
    if not offsets:
        return None
    t: Fraction = offsets[pick]
    seam: dict[int, int] = {}
    for v in voices:
        nv: Note | None = _note_sounding_at(vnotes=by_voice[v], position=t)
        if nv is not None:
            seam[v] = nv.pitch
    # The outer pair sounds at a shared offset by construction.
    assert voices[0] in seam and voices[-1] in seam
    return seam


def _last_vertical_before(
    notes: list[Note],
    boundary: Fraction,
) -> dict[int, int] | None:
    """The sounded vertical at the LAST common offset before *boundary*
    (#0008 seam contract): the frame the D013 walk compares with the next
    section's opening."""
    return _seam_vertical_at(
        by_voice=_by_voice_sorted([n for n in notes if n.onset < boundary]),
        pick=-1,
    )


def _first_vertical_within(
    notes: list[Note],
    start: Fraction,
    end: Fraction,
) -> dict[int, int] | None:
    """The sounded vertical at the FIRST common offset inside [start, end)
    -- the adjacent stamp's opening as the D013 walk sees it (#0008 seam
    contract)."""
    return _seam_vertical_at(
        by_voice=_by_voice_sorted([n for n in notes if start <= n.onset < end]),
        pick=0,
    )
