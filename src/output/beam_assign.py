"""A3 -- per-level beam roles and beamlets (notation_output.md S3.6).

Within a primary group the eighth beam runs unbroken (level 1: begin ...
continue ... end) while the SIXTEENTH beam breaks at every beat (level 2:
an end/begin pair across the boundary, a `continue` at level 1) -- the state
a single beam_role string cannot carry, and exactly what MusicXML's
`<beam number="k">` and LilyPond's stem beam counts require. A lone
sub-beat sixteenth gets a beamlet HOOK pointing into its own beat.
"""

from fractions import Fraction

from output.bar_geometry import BarGeometry
from output.beam_units import level_step
from output.layout_types import BeamLevel
from output.rhythm_split import FLAGS, symbol_for
from output.score_types import NotatedNote


def _flags(note: NotatedNote) -> int:
    return FLAGS[symbol_for(note.duration)[0]]


def _level_runs(
    notes: tuple[NotatedNote, ...],
    members: list[int],
    level: int,
    geometry: BarGeometry,
) -> list[list[int]]:
    """Maximal runs carrying beam *level*: contiguous in time, inside one
    level-cell (the per-beat secondary subdivision)."""
    step: Fraction = level_step(geometry.metre, level)
    runs: list[list[int]] = []
    for i in members:
        if _flags(notes[i]) < level:
            continue
        cell: Fraction = geometry.offset_in_bar(notes[i].onset) // step
        if runs:
            prev: int = runs[-1][-1]
            contiguous: bool = (
                notes[prev].onset + notes[prev].duration == notes[i].onset
            )
            same_cell: bool = (
                geometry.offset_in_bar(notes[prev].onset) // step == cell
                and notes[prev].bar == notes[i].bar
            )
            if contiguous and same_cell:
                runs[-1].append(i)
                continue
        runs.append([i])
    return runs


def _hook(notes, members: list[int], i: int, level: int, geometry) -> str:
    """A one-note level run is a beamlet; it points INTO its own beat: a
    preceding group neighbour in the same level-cell pulls it backward."""
    step: Fraction = level_step(geometry.metre, level)
    pos: int = members.index(i)
    if pos > 0:
        prev: int = members[pos - 1]
        same_cell: bool = (
            notes[prev].bar == notes[i].bar
            and geometry.offset_in_bar(notes[prev].onset) // step
            == geometry.offset_in_bar(notes[i].onset) // step
        )
        if same_cell and notes[prev].onset + notes[prev].duration == notes[i].onset:
            return "backward-hook"
    return "forward-hook"


def assign_beams(
    *,
    notes: tuple[NotatedNote, ...],
    group_of: list[int | None],
    member_of: list[int | None],
    geometry: BarGeometry,
) -> list[tuple[BeamLevel, ...]]:
    """beam_levels per note; chord members and rests carry none."""
    levels: list[list[BeamLevel]] = [[] for _ in notes]
    members_by_group: dict[int, list[int]] = {}
    for i, g in enumerate(group_of):
        if g is not None and member_of[i] is None and not notes[i].is_rest:
            members_by_group.setdefault(g, []).append(i)
    for members in members_by_group.values():
        for pos, i in enumerate(members):
            role: str = "begin" if pos == 0 else (
                "end" if pos == len(members) - 1 else "continue"
            )
            levels[i].append(BeamLevel(level=1, role=role))
        for level in (2, 3, 4):
            if all(_flags(notes[i]) < level for i in members):
                continue
            for run in _level_runs(notes, members, level, geometry):
                if len(run) == 1:
                    levels[run[0]].append(BeamLevel(
                        level=level,
                        role=_hook(notes, members, run[0], level, geometry),
                    ))
                    continue
                for pos, i in enumerate(run):
                    role = "begin" if pos == 0 else (
                        "end" if pos == len(run) - 1 else "continue"
                    )
                    levels[i].append(BeamLevel(level=level, role=role))
    return [tuple(lv) for lv in levels]
