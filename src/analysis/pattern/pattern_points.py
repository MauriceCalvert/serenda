"""The ONSETS and POINTS a chord-placement study reads (docs/Tier3_Design/scarlatti_grips/studies/W4-01_placement_design.md).

An ONSET is one staff's notes struck at one tick: every distinct pitch (a same-pitch duplicate collapses, keeping its
longest release; a zero-gate row is dropped), so inner voices are in it. It is a CHORD onset when it holds two or
more distinct pitches, LOCKSTEP when they share one release (W2-01's class A). Its LINE pitch is the staff's
convention (the upper staff's top, the lower staff's bottom: `analysis.keyboard_grips`), and its LEVEL is that pitch's
scale step in the LOCAL key in force -- the experts' (`tScoreChord.key_pc` / `key_minor`, the last label at or before
the tick) -- octave included; a chromatic pitch takes the step below and is flagged. A restatement in another key is
then a whole-step translation of levels.

A POINT is one onset as `(tick, staff, level)`: the pattern discoverer matches material on points, so the onset's
other pitches -- what a chord adds -- never decide a match, and chord status stays the measured variable.

Pure: the reader (`tools/research/scarlatti_chord_placement.py`) owns the database.
"""
from __future__ import annotations

from bisect import bisect_right
from dataclasses import dataclass
from fractions import Fraction

import numpy as np

from theory.harmony_scale import MAJOR_SCALE_ST, MINOR_SCALE_ST, diatonic_pos_of_midi

UPPER: int = 0
LOWER: int = 1
NoteRow = tuple[int, int, int, int, int, Fraction]      # (staff, tick, release, midi, bar, beat)
KeyRow = tuple[int, int, bool]                           # (at_tick, key_pc, key_minor), in label order


@dataclass(frozen=True)
class Onset:
    """One staff's notes at one tick: distinct pitches ascending with their releases, the bar and beat (`tNote`), the
    line pitch, its local diatonic level, and whether the line pitch is chromatic in that key."""
    staff: int
    tick: int
    bar: int
    beat: Fraction
    pitches: tuple[int, ...]
    releases: tuple[int, ...]
    line: int
    level: int
    chromatic: bool

    @property
    def chord(self) -> bool:
        return len(self.pitches) >= 2

    @property
    def lockstep(self) -> bool:
        return self.chord and len(set(self.releases)) == 1


def level(*, midi: int, key_pc: int, minor: bool) -> tuple[int, bool]:
    """(the scale position of *midi* in the key, whether it is chromatic there -- then the step below's)."""
    scale: tuple[int, ...] = MINOR_SCALE_ST if minor else MAJOR_SCALE_ST
    pos: int | None = diatonic_pos_of_midi(midi=midi, root_pc=key_pc, scale=scale)
    if pos is not None:
        return pos, False
    below: int | None = diatonic_pos_of_midi(midi=midi - 1, root_pc=key_pc, scale=scale)
    assert below is not None, f"MIDI {midi}: neither it nor the semitone below is a degree of {key_pc} {scale}"
    return below, True


def onsets(*, notes: list[NoteRow], keys: list[KeyRow]) -> tuple[Onset, ...]:
    """Every onset of the movement, in (tick, staff) order (module docstring)."""
    assert keys and keys[0][0] <= min(n[1] for n in notes), "the experts' labels must open the movement"
    at: list[int] = [k[0] for k in keys]
    groups: dict[tuple[int, int], dict[int, tuple[int, int, Fraction]]] = {}
    for staff, tick, release, midi, bar, beat in notes:
        if release <= tick:
            continue
        held = groups.setdefault((tick, staff), {})
        old = held.get(midi)
        held[midi] = (max(release, old[0]) if old else release, bar, beat)
    out: list[Onset] = []
    for (tick, staff), held in sorted(groups.items()):
        pitches: tuple[int, ...] = tuple(sorted(held))
        line: int = pitches[-1] if staff == UPPER else pitches[0]
        _at, key_pc, minor = keys[bisect_right(at, tick) - 1]
        lv, chrom = level(midi=line, key_pc=key_pc, minor=minor)
        _rel, bar, beat = held[line]
        out.append(Onset(staff=staff, tick=tick, bar=bar, beat=beat, pitches=pitches,
                         releases=tuple(held[p][0] for p in pitches), line=line, level=lv, chromatic=chrom))
    return tuple(out)


def points(found: tuple[Onset, ...]) -> np.ndarray:
    """The onsets as `(tick, staff, level)` rows, in the onsets' order (so row i is onset i)."""
    return np.array([(o.tick, o.staff, o.level) for o in found], dtype=np.int64).reshape(-1, 3)
