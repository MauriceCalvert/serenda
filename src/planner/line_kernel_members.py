"""The METRIC-CLASS members of a planned surface as plain data (docs/Tier3_Design/figure_memory.md S3.5 `MemberRef`,
S4.3 "What that means musically", S7.5): each member the checker names, keyed by its ARRIVAL -- the two notes
sounding at the grid point that names it, pitch-free, so G's and L's members of one segment compare by key -- with
the checker's own address (the onset its `metric_parallels` fault is reported at, the voice pair) and the four
pitches of the grid pair that names it, as the surface handed in sounds them (L's view is the SOUNDING surface, A.0
R33, so they are the pitches the checker's FAULTS line names).

The walk is the checker's (`grid_verticals_for_pair` on the beat grid, then the subdivision grid; the predicate
`is_metric_parallel_pair`), and so is the identity: one member per (voice pair, arrival), named by the earliest grid
point sampling it, the beat on a tie (`piece_checker_beat_octaves.metric_members`). So that the two never drift, every
pair's members are asserted equal to `find_pair_metric_parallels`' -- onset, voices, and the pitches its detail
spells -- before they are returned: the checker stays the one authority, and this reads the grid pair it names.
"""
from collections.abc import Mapping, Sequence

from checker.piece_checker_beat_octaves import (
    find_pair_metric_parallels,
    grid_verticals_for_pair,
    is_metric_parallel_pair,
)
from checker.piece_checker_render import midi
from common.domain import Note
from common.domain_line_plan import MemberRef
from planner.line_kernel_view import Arrival, line_pairs
from theory.metre import beat_length
from theory.metre_beats import subdivision_length


def spelled(member: MemberRef) -> str:
    """The member's two verticals as the checker's detail spells them: `F5/A#2 -> E5/A2`."""
    a1, b1, a2, b2 = member.pitches
    return f"{midi(a1, b1)} -> {midi(a2, b2)}"


def _pair(*, pa: int, pb: int, a: Sequence[Note], b: Sequence[Note],
          metre: tuple[int, int]) -> dict[Arrival, MemberRef]:
    """One voice pair's members, beat grid first, each named by its earliest grid point (the first held on a tie)."""
    found: dict[Arrival, MemberRef] = {}
    for step in (beat_length(metre=metre), subdivision_length(metre=metre)):
        walk = grid_verticals_for_pair(va=pa, vb=pb, a_notes=list(a), b_notes=list(b), metre=metre, step=step)
        for v, w in zip(walk, walk[1:]):
            key: Arrival = ((w.na.voice, w.na.onset), (w.nb.voice, w.nb.onset))
            if w.t - v.t != step or (key in found and found[key].onset <= w.t) or not is_metric_parallel_pair(
                    a1=v.na.pitch, b1=v.nb.pitch, a2=w.na.pitch, b2=w.nb.pitch):
                continue
            found[key] = MemberRef(onset=w.t, voices=(pa, pb),
                                   pitches=(v.na.pitch, v.nb.pitch, w.na.pitch, w.nb.pitch))
    faults = sorted(find_pair_metric_parallels(list(a), list(b), metre=metre, va=pa, vb=pb), key=lambda f: f.onset)
    mine = sorted(found.values(), key=lambda m: m.onset)
    assert [(f.onset, f.voices) for f in faults] == [(m.onset, m.voices) for m in mine] and all(
        f.detail.endswith(": " + spelled(m)) for f, m in zip(faults, mine)), (
        f"the line kernel's metric-class members of v{pa}/v{pb} ({[(m.onset, spelled(m)) for m in mine]}) are not the "
        f"checker's ({[(f.onset, f.detail) for f in faults]}): the member identity has drifted from "
        f"piece_checker_beat_octaves.metric_members -- re-read it there, never patch it here (L017)")
    return found


def class_members(*, notes: Mapping[int, Sequence[Note]], lines: frozenset[int],
                  metre: tuple[int, int]) -> dict[Arrival, MemberRef]:
    """Every member of every voice pair a line part sits in, on the surface *notes* (part -> notes in time order)."""
    parts: list[int] = sorted(part for part, sounding in notes.items() if sounding)
    return {key: member for pa, pb in line_pairs(parts, lines)
            for key, member in _pair(pa=pa, pb=pb, a=notes[pa], b=notes[pb], metre=metre).items()}
