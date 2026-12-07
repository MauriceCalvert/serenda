"""Beam units and group construction (notation_output.md S3.6, A003).

The metre-keyed beam tables ARE the data; group construction is the ONE
shared authority both A2 (group-uniform stem direction) and A3 (per-level
roles) read, so neither forks the other's grouping (A007 -- the fix for the
A2-needs-A3's-groups ordering knot: the grouping is hoisted, not re-derived).

4/4 beams half-bar primary groups (the mid-bar break is sacred); 3/4 beams
the melodic group -- ONE unit of six (a 3+3 grouping is excluded: it reads
as 6/8, the exact signal the 3/4-vs-6/8 distinction exists to carry);
compound metres beam per dotted-quarter beat.
"""

from fractions import Fraction

from output.bar_geometry import BarGeometry
from output.rhythm_split import FLAGS, beat_length, symbol_for
from output.score_types import NotatedNote

# Primary (eighth-beam) span start offsets within the bar, per metre.
_PRIMARY_STARTS: dict[tuple[int, int], tuple[Fraction, ...]] = {
    (4, 4): (Fraction(0), Fraction(1, 2)),
    (3, 4): (Fraction(0),),
    (3, 2): (Fraction(0),),
    (6, 4): (Fraction(0), Fraction(3, 4)),
    (2, 4): (Fraction(0),),
    (2, 2): (Fraction(0), Fraction(1, 2)),
    (3, 8): (Fraction(0),),
    (6, 8): (Fraction(0), Fraction(3, 8)),
    (9, 8): (Fraction(0), Fraction(3, 8), Fraction(3, 4)),
    (12, 8): tuple(Fraction(3 * k, 8) for k in range(4)),
    (12, 16): tuple(Fraction(3 * k, 16) for k in range(4)),
}

# Secondary (sixteenth) beam break step within a primary group.
_SECONDARY_STEP: dict[tuple[int, int], Fraction] = {
    (4, 4): Fraction(1, 4), (3, 4): Fraction(1, 4), (2, 4): Fraction(1, 4),
    (2, 2): Fraction(1, 2), (3, 8): Fraction(3, 8), (6, 8): Fraction(3, 8),
    (9, 8): Fraction(3, 8), (12, 8): Fraction(3, 8),
    (12, 16): Fraction(3, 16),
    (3, 2): Fraction(1, 2), (6, 4): Fraction(3, 4),
}


def level_step(metre: tuple[int, int], level: int) -> Fraction:
    """Break step for secondary beam levels, including 64th-note ornaments."""
    assert level in (2, 3, 4), f"beam level {level} has no break step"
    step: Fraction | None = _SECONDARY_STEP.get(metre)
    assert step is not None, (
        f"metre {metre} has no beam-unit row -- add it to "
        f"beam_units._SECONDARY_STEP (A003)"
    )
    return step if level == 2 else min(step, Fraction(1, 2 ** level))


def primary_span(metre: tuple[int, int], offset_in_bar: Fraction) -> Fraction:
    """The start offset of the primary beam span containing *offset_in_bar*."""
    starts = _PRIMARY_STARTS.get(metre)
    assert starts is not None, (
        f"metre {metre} has no beam-unit row -- add it to "
        f"beam_units._PRIMARY_STARTS (A003)"
    )
    return max(s for s in starts if s <= offset_in_bar)


def beamable(note: NotatedNote) -> bool:
    return not note.is_rest and FLAGS[symbol_for(note.duration)[0]] >= 1


def build_groups(
    *,
    notes: tuple[NotatedNote, ...],
    member_of: list[int | None],
    geometry: BarGeometry,
) -> list[int | None]:
    """beam_group id per note (None = unbeamed). Chord members take their
    head's group. A rest interrupts a group unless beamable notes flank it
    within the same beat (urtext beams over a short internal rest); a lone
    beamable note stays unbeamed (never a one-note beam)."""
    group_of: list[int | None] = [None] * len(notes)
    beat: Fraction = beat_length(geometry.metre)
    runs: list[list[int]] = []
    for voice in sorted({n.voice for n in notes}):
        sounding: list[int] = [
            i for i, n in enumerate(notes)
            if n.voice == voice and not n.is_rest and member_of[i] is None
        ]
        current: list[int] = []
        for i in sounding:
            if not beamable(notes[i]):
                runs.append(current)
                current = []
                continue
            if current and _joins(notes[current[-1]], notes[i], geometry, beat):
                current.append(i)
            else:
                runs.append(current)
                current = [i]
        runs.append(current)
    next_id: int = 0
    for run in runs:
        if len(run) < 2:
            continue
        for i in run:
            group_of[i] = next_id
        next_id += 1
    for i, head in enumerate(member_of):
        if head is not None:
            group_of[i] = group_of[head]
    return group_of


def _joins(p: NotatedNote, n: NotatedNote, geometry: BarGeometry, beat: Fraction) -> bool:
    """May *n* extend a beam run ending on *p*? Same bar and primary span,
    and either rhythmically contiguous or separated only by rests within one
    beat (the sounding-note case cannot arise between them: the caller closes
    the run at every non-beamable sounding note)."""
    if p.bar != n.bar:
        return False
    p_off: Fraction = geometry.offset_in_bar(p.onset)
    n_off: Fraction = geometry.offset_in_bar(n.onset)
    if primary_span(geometry.metre, p_off) != primary_span(geometry.metre, n_off):
        return False
    if p.onset + p.duration == n.onset:
        return True
    return p_off // beat == n_off // beat
