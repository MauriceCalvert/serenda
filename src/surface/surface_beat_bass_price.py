"""The WARNING price of one `beat_bass` note (G3d.2p, `docs/Tier3_Design/scarlatti_grips/design_g3d2.md` S4.3; operator
ruling G-3): how many arrivals of the checker's `beat_octaves` (W4) and `metric_parallels` the note decides against
the lead, read through the checker's own pair finders (`checker.piece_checker_beat_octaves.find_pair_beat_octaves`,
`find_pair_metric_parallels`: the authorities the seats already share, L017), never a copy.

An arrival at t2 compares t2's vertical with the vertical one grid step earlier (a beat or a subdivision), so the
WINDOW is the note and the two bass notes before it (under a bar of 16ths the note sounding a beat earlier is two
back), against the lead notes overlapping it; the note's units are the distinct arrival onsets inside its own
[onset, end) -- each arrival is decided by the bass note sounding there, so a span's total is the sum over its notes,
and an arrival two kinds name counts once. Positions are read in their own beat's frame (`GaitBassBeat.pos_midi`),
the pitches the search's own naturals.
"""
from __future__ import annotations

from checker.piece_checker_beat_octaves import find_pair_beat_octaves, find_pair_metric_parallels
from common.domain import Note
from gait.gait_bass import GaitBassBeat
from gait.gait_bass_priced import Price, State

from surface.surface_types import RawNote

_BACK: int = 2          # the previous bass notes a window reaches (one grid step under a bar of 16ths)


def _bass(beat: GaitBassBeat, pos: int) -> Note:
    return Note(pitch=beat.pos_midi(pos), onset=beat.onset, duration=beat.duration, voice=1, degree=1)


def warning_units(*, lead: list[RawNote], beats: list[GaitBassBeat], metre: tuple[int, int]) -> Price:
    """The price `gait.gait_bass_priced.priced_line` reads: (beat k, the two previous positions, position p) -> the
    units p decides (module docstring), memoised on its arguments."""
    cache: dict[tuple[int, State, int], int] = {}

    def price(k: int, state: State, p: int) -> int:
        if (k, state, p) not in cache:
            back: list[int | None] = [state[1], state[0]][:min(_BACK, k)]
            prior: list[Note] = []
            for i, pos in enumerate(back, start=1):
                if pos is None:
                    break
                prior.insert(0, _bass(beats[k - i], pos))
            bass: list[Note] = [*prior, _bass(beats[k], p)]
            lo, on, end = bass[0].onset, beats[k].onset, beats[k].onset + beats[k].duration
            melody: list[Note] = [Note(pitch=e[2], onset=e[0], duration=e[1], voice=0, degree=1) for e in lead
                                  if e[0] < end and e[0] + e[1] > lo]
            faults = (find_pair_beat_octaves(melody, bass, metre=metre)
                      + find_pair_metric_parallels(melody, bass, metre=metre))
            cache[(k, state, p)] = len({f.onset for f in faults if on <= f.onset < end})
        return cache[(k, state, p)]

    return price

