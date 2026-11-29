"""mine_spun_cost_lines -- the per-LINE reads `mine_spun_cost_rates` counts (its DEFINITIONS): every term's count over
one Bach line read as the second voice against the other, and its opportunities (`n_moves`, `n_vertical`,
`n_chord_vertical`, `n_barred`). The predicates (`mine_spun_cost_reads`) are the solve's own (`planner.spun_line_tiers`,
`spun_line_rock`, `realizer.spun_vertical.clears_the_figure`), restated on two corpus lines.
"""
from __future__ import annotations

from collections import Counter
from fractions import Fraction

from checker.piece_checker_parallels import is_parallel_perfect_pair
from common.domain import Note
from mine_spun_cost_reads import OCTAVE as _OCTAVE
from mine_spun_cost_reads import at, parallel_dissonance, rocks, rubs, short, sign, stepped

_TRITONE: int = 6
_DIATONIC: int = 7
# The move-size table's last row: every move of this many diatonic steps or more (two octaves).
SIZE_CAP: int = 14
_PERFECT: frozenset[int] = frozenset({0, 7})
_IMPERFECT: frozenset[int] = frozenset({3, 4, 8, 9})
_CHORD_ROLE: str = "chord"

Roles = dict[tuple[int, Fraction, int], str]


def line_counts(line: list[Note], other: list[Note], bar: Fraction, roles: Roles) -> Counter[str]:
    """Every term's count over one line against the other, and its opportunities."""
    found: Counter[str] = Counter()
    for note in line:
        gap = short(note, other, bar)
        if gap is None:
            continue
        found["n_barred"] += 1
        found["clear"] += gap
        found["rub"] += rubs(note, other)
    attacks = {n.onset: k for k, n in enumerate(other)}
    for i in range(1, len(line)):
        found.update(_move_counts(line, other, i))
        found.update(_vertical_counts(line, other, i, roles, attacks))
    return found


def _move_counts(line: list[Note], other: list[Note], i: int) -> Counter[str]:
    """The move into note *i*: its size, `repeat`, `tritone`, `persist`, `contrary`, `pdiss`, `seesaw`."""
    found: Counter[str] = Counter()
    prev, cur = line[i - 1], line[i]
    move = cur.pitch - prev.pitch
    found["n_moves"] += 1
    found[f"size_{min(round(abs(move) * _DIATONIC / _OCTAVE), SIZE_CAP)}"] += 1
    found["repeat"] += move == 0
    found["tritone"] += move != 0 and abs(move) % _OCTAVE == _TRITONE
    before = line[i - 1].pitch - line[i - 2].pitch if i >= 2 else 0
    found["persist"] += before != 0 and move != 0 and sign(before) != sign(move)
    found["contrary"] += _other_dir(other, prev, cur) == 0 or sign(move) != -_other_dir(other, prev, cur)
    found["pdiss"] += parallel_dissonance(prev=prev, cur=cur, other=other)
    found["seesaw"] += rocks(line, i)
    return found


def _other_dir(other: list[Note], prev: Note, cur: Note) -> int:
    """The other voice's motion between the notes sounding at *prev*'s and *cur*'s onsets (0: one is silent)."""
    was, now = at(other, prev.onset), at(other, cur.onset)
    return 0 if was is None or now is None else sign(now.pitch - was.pitch)


def _vertical_counts(line: list[Note], other: list[Note], i: int, roles: Roles,
                     attacks: dict[Fraction, int]) -> Counter[str]:
    """Note *i* against the other voice sounding at its attack: `diss` / `perf` on a chord-role note; `hidden` and
    `attack` where both voices attack together."""
    found: Counter[str] = Counter()
    prev, cur = line[i - 1], line[i]
    now = at(other, cur.onset)
    if now is None:
        return found
    found["n_vertical"] += 1
    ic = abs(now.pitch - cur.pitch) % _OCTAVE
    dissonant = ic not in _PERFECT and ic not in _IMPERFECT
    if roles.get((cur.voice, cur.onset, cur.pitch)) == _CHORD_ROLE:
        found["n_chord_vertical"] += 1
        found["diss"] += dissonant
        found["perf"] += ic in _PERFECT
    k = attacks.get(cur.onset)
    if k is None:
        return found
    move = cur.pitch - prev.pitch
    struck_prev = at(other, prev.onset)
    parallel = struck_prev is not None and is_parallel_perfect_pair(prev.pitch, struck_prev.pitch, cur.pitch, now.pitch)
    found["hidden"] += ic in _PERFECT and move != 0 and sign(move) == _other_dir(other, prev, cur) and not parallel
    found["attack"] += dissonant and not stepped(line, i) and not stepped(other, k)
    return found
