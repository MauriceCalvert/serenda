"""figure_memory_f1_texture -- F1's statistics over single units and the whole movement
(docs/Tier3_Design/figure_memory.md sec 2.1 F1), harvested from
output/nvoice_parts/m1/understand/corpus_carry_probe.py:180-217; `tally` adds them to the pair statistics
(`figure_memory_f1_pairs`).
  mean struck pitches  the mean |S_u| over the sounding units;
  travel               |L_u[-1] - L_u[0]| where the runner sounds;
  opening over bass    (L_u[0] - the lowest pitch ANOTHER actuator strikes at the unit's start) mod 12, classed
                       third {3,4} / sixth {8,9} / fifth_or_octave {0,7} / other; a unit whose other actuators
                       strike nothing at its start is skipped and counted;
  centre move          |the runner's mean struck pitch in u+1 - in u| where it sounds in both;
  literal repeats      per actuator, every pair of distinct units with equal non-empty sorted (onset key, pitch)
                       content, durations ignored (Duration is an IOI); the runner's pairs apart, and those >= 2
                       units apart; and on the merged texture, units with equal `content`.
"""
from __future__ import annotations

from collections import Counter, defaultdict
from itertools import combinations

from figure_memory_f1_pairs import content, pair_tally, runner_line
from figure_memory_f1_units import Tally, Units, pitches
from nvoice_settings import PITCH_CLASSES

OVER_BASS = ("third", "sixth", "fifth_or_octave", "other", "skipped")
_OVER_BASS_CLASS = {3: "third", 4: "third", 8: "sixth", 9: "sixth",     # probe :189-191
                    0: "fifth_or_octave", 7: "fifth_or_octave"}
_FAR = 2    # a literal repeat "far" is at least this many units apart (probe :208)


def _over_bass(u: Units, i: int, line: list[int]) -> str:
    down = [midi for a, midi, key in u.members[i] if key == 0 and a != u.runner]
    return _OVER_BASS_CLASS.get((line[0] - min(down)) % PITCH_CLASSES, "other") if down else "skipped"


def _repeats(u: Units, t: Tally) -> None:
    for actuator in sorted({a for struck in u.members.values() for a, _m, _k in struck}):
        groups: defaultdict[tuple[tuple[int, int], ...], list[int]] = defaultdict(list)
        for i, struck in u.members.items():
            groups[tuple(sorted((key, midi) for a, midi, key in struck if a == actuator))].append(i)
        pairs = [(i, j) for bar_content, units in groups.items() if bar_content for i, j in combinations(units, 2)]
        runs = actuator == u.runner
        t.counts.update({"literal_pairs": len(pairs), "runner_pairs": len(pairs) * runs,
                         "runner_far": sum(j - i >= _FAR for i, j in pairs) * runs})
    t.counts["merged_pairs"] += sum(n * (n - 1) // 2 for n in Counter(content(s) for s in u.members.values()).values())


def unit_tally(u: Units, t: Tally) -> None:
    """Every single-unit statistic into `t` (module docstring)."""
    s, line = pitches(u), runner_line(u)
    t.counts.update({"units": len(s), "card": sum(len(p) for p in s.values()), "outside": u.outside})
    t.lists["travel"].extend(abs(ln[-1] - ln[0]) for ln in line.values() if ln)
    t.counts.update(f"open:{_over_bass(u, i, line[i])}" for i in s if line[i])
    runs = {i: [midi for a, midi, _k in u.members[i] if a == u.runner] for i in s}
    centre = {i: sum(ms) / len(ms) for i, ms in runs.items() if ms}
    t.lists["centre"].extend(abs(centre[i + 1] - centre[i]) for i in sorted(centre) if i + 1 in centre)
    _repeats(u, t)


def tally(u: Units) -> Tally:
    """Statistics 1-9 of one movement read in one unit."""
    t = Tally()
    pair_tally(u, t)
    unit_tally(u, t)
    return t
