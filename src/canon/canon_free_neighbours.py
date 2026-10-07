# Degree convention: 1-based. Duration convention: whole-note units.

"""The FIXED lines a free line is solved against, resampled onto its grid (`canon.canon_free_line`).

Lifted out of `canon.canon_bass` when the free bass became one of three producers of a free line (the accompanied
canon's bass, trio_continuo's walking bass and support -- deleted 2026-10-07 -- and now the partite's walks,
docs/Tier3_Design/trio_continuo.md S3): each fixed line
becomes a `FrozenNeighbour` -- its sounding diatonic position at each onset of the free grid, in the SOLVE's key
frame.

A fixed note is placed at the frame position whose pitch is NEAREST its own, a tie going to the lower position. On a
diatonic note (every canonic voice, which is the only input the accompanied canon ever gives) that is the exact
position the old degree search found, so the canon's bass is unchanged; on a chromatic one -- a modulating duetto's
lead sounding F# under a C frame -- it is the natural the grid raises (internal spelling is sharp-only, so a
non-diatonic pc is a raised natural, #0360).
"""
from fractions import Fraction

from episode.solver_types import FrozenNeighbour
from weave.weave_note import Placed

_DEGREES_PER_OCTAVE: int = 7
_OCTAVES: int = 12            # every MIDI octave: the nearest-position search is exhaustive, never merely wide
_MAX_CHROMATIC_GAP: int = 1   # a sounding pitch lies on its frame position or one semitone above/below it


def by_voice(fixed: list[Placed]) -> dict[int, list[Placed]]:
    """The fixed lines' notes per voice, each in onset order."""
    out: dict[int, list[Placed]] = {}
    for p in fixed:
        out.setdefault(p.voice, []).append(p)
    return {v: sorted(ns, key=lambda x: x.onset) for v, ns in out.items()}


def nearest_pos(*, pm, midi: int) -> int:
    """The diatonic position of the frame *pm* whose pitch is nearest *midi*, the lower on a tie."""
    pos: int = min(range(_OCTAVES * _DEGREES_PER_OCTAVE), key=lambda q: (abs(pm(q) - midi), q))
    assert abs(pm(pos) - midi) <= _MAX_CHROMATIC_GAP, (
        f"midi {midi} lies {abs(pm(pos) - midi)} semitones from every position of the solve's key frame; a sounding "
        f"pitch is a frame degree or one raised/lowered by a semitone -- the frame key is wrong for this span")
    return pos


def active(sorted_notes: list[Placed], onset: Fraction) -> Placed:
    """The note of a voice sounding at `onset` (the last one starting at or before it)."""
    cur: Placed | None = None
    for p in sorted_notes:
        if p.onset > onset:
            break
        cur = p
    assert cur is not None, f"voice silent at {onset}; the free line must enter within the texture"
    return cur


def neighbours(
    *, fixed: list[Placed], onsets: list[Fraction], base0: int, pm, below: frozenset[int],
) -> tuple[FrozenNeighbour, ...]:
    """Each fixed voice resampled onto the free grid as a FrozenNeighbour (its sounding diatonic position at each
    onset; `reg_off` carries the true register gap to the free line's anchor *base0*). Every voice is ABOVE the free
    line but the voices named in *below*: none under the accompanied canon's bass; the tune under a partite walk set
    over it."""
    lines: dict[int, list[Placed]] = by_voice(fixed)
    out: list[FrozenNeighbour] = []
    for voice in sorted(lines):
        positions: list[int] = [nearest_pos(pm=pm, midi=active(lines[voice], o).pitch) for o in onsets]
        out.append(FrozenNeighbour(
            degrees=tuple((p % _DEGREES_PER_OCTAVE) + 1 for p in positions),
            pitch_levels=tuple(p - positions[0] for p in positions),
            opening_degree=(positions[0] % _DEGREES_PER_OCTAVE) + 1,
            is_above=voice not in below, reg_off=positions[0] - base0))
    return tuple(out)
