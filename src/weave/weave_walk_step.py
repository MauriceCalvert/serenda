# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""The walk's notes AS NOTES and its spelling check (docs/Tier3_Design/fortspinnung/design_fortspinnung.md S8.13.9
R3, S8.14.3).

- ``as_placed``: the walk as the episode's placed notes (the WALK role).
- ``unmoved``: the engine's spelling of the runs and the walk together moves no note (R3) -- the verify's assert.
- ``prev_bass``: the foundation's last note before the episode, the line's context (the lead-in's join reads it).
"""
from collections.abc import Sequence
from fractions import Fraction

from common.domain import Note
from theory.grid_harmony import degree_of_pc
from weave.weave_alteration import sounded
from weave.weave_note import Placed
from weave.weave_walk_frame import Frame
from weave.weave_walk_seat import POSITIONS, BassNote, pitch_of

WALK_ROLE: str = "walk"


def as_placed(fr: Frame, line: Sequence[BassNote]) -> list[Placed]:
    return [Placed(pitch=n.pitch, onset=n.onset, duration=n.duration, voice=fr.foundation,
                   degree=degree_of_pc(pc=n.pitch % 12, key=fr.cx.key), role=WALK_ROLE, prov=f"walk.{i}",  # lawcheck: L028 a pitch class
                   local_key=fr.cx.key) for i, n in enumerate(line)]


def unmoved(fr: Frame, runs: list[Placed], line: Sequence[BassNote], uppers: Sequence[Note]) -> bool:
    """The engine's spelling of the runs and *line* together moves no note (R3): every walk note sounds where the walk
    put it and every run note as the runs alone sound it (*uppers*) -- the cross-voice suppression may not reach."""
    heard = sounded(block=runs + as_placed(fr, line), grid=fr.plan.harmonic_grid)
    if [p.pitch for p in heard if p.role == WALK_ROLE] != [n.pitch for n in line]:
        return False
    alone: dict[tuple[int, Fraction], int] = {(n.voice, n.onset): n.pitch for n in uppers}
    return all(alone[(p.voice, p.onset)] == p.pitch for p in heard if p.role != WALK_ROLE)


def prev_bass(fr: Frame) -> list[BassNote]:
    """The foundation's last note before the episode as a walk note, or nothing where it is not on the scale."""
    prior: list[Note] = [n for n in fr.before if n.voice == fr.foundation]
    if not prior:
        return []
    n: Note = max(prior, key=lambda m: m.onset)
    pos: int | None = next((p for p in range(POSITIONS) if pitch_of(fr, p, n.onset) == n.pitch), None)
    return [] if pos is None else [BassNote(pos, n.pitch, n.onset, n.duration)]
