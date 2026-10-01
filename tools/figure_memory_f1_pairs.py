"""figure_memory_f1_pairs -- F1's statistics over ADJACENT units (u, u+1) and the (u, u+4) control
(docs/Tier3_Design/figure_memory.md sec 2.1 F1): the probe's `strands`, `retention`, `shape`, `content` and pair
loop, harvested from output/nvoice_parts/m1/understand/corpus_carry_probe.py:106-179.

Over a pair, both units sounding, S_u their distinct struck pitches ascending and L_u the runner's line (its
highest pitch per onset key, in key order):
  chord change      the pitch-class sets differ;
  rank strands      only where |S_u| = |S_u+1|: the sorted pitches paired rank by rank, each |delta| classed
                    hold 0 / step 1-2 / third 3-4 / fourth_fifth 5-7 / large 8+. The pair is VOICE-LED when every
                    rank moves <= 2; its lowest rank is the bass strand, and its upper ranks are voice-led apart;
  nearest strands   every p in S_u to its nearest q in S_u+1, the same classes;
  common pcs kept   of the pitch classes both units strike, those struck at one same MIDI pitch in both;
  pattern           literal (the same onset-key and pitch content), shape_same (the same onset keys and ranks
                    over other pitches; `transposed` when the content moves by one constant, counted in both),
                    else different;
  running line      barline |L_u+1[0] - L_u[-1]| and opening |L_u+1[0] - L_u[0]|, where both lines sound.
The control reads the strands and the common pcs over (u, u+4) only.
"""
from __future__ import annotations

from typing import Sequence

from figure_memory_f1_units import Struck, Tally, Units, pitches
from nvoice_settings import PITCH_CLASSES

CLASSES = ("hold", "step", "third", "fourth_fifth", "large")
PATTERNS = ("literal", "shape_same", "transposed", "different")
STEP = 2                     # a step's ceiling in semitones: voice-led, opening and barline "<= 2" (probe :57, :135)
_CEILINGS = (0, STEP, 4, 7)  # CLASSES[i] reaches up to _CEILINGS[i] semitones; beyond the last is large (probe :53-63)
CONTROL = 4                  # the control pair's distance in units (probe :146)


def klass(d: int) -> str:
    return CLASSES[sum(abs(d) > ceiling for ceiling in _CEILINGS)]


def rank_moves(a: Sequence[int], c: Sequence[int]) -> list[int] | None:
    return [y - x for x, y in zip(a, c)] if len(a) == len(c) else None


def nearest_moves(a: Sequence[int], c: Sequence[int]) -> list[int]:
    return [min(abs(q - p) for q in c) for p in a]


def content(struck: Sequence[Struck]) -> tuple[tuple[int, tuple[int, ...]], ...]:
    """Per onset key, ascending, the distinct pitches struck there (probe :113-117)."""
    groups: dict[int, set[int]] = {}
    for _a, midi, key in struck:
        groups.setdefault(key, set()).add(midi)
    return tuple((key, tuple(sorted(ms))) for key, ms in sorted(groups.items()))


def pattern_of(s1: Sequence[Struck], s2: Sequence[Struck], p1: Sequence[int], p2: Sequence[int]) -> str:
    """literal / transposed / shape_same / different (probe :106-111, :166-176); p1, p2 are S_u and S_u+1."""
    c1, c2 = content(s1), content(s2)
    if c1 == c2:
        return "literal"
    r1, r2 = {m: i for i, m in enumerate(p1)}, {m: i for i, m in enumerate(p2)}
    if [(k, [r1[m] for m in ms]) for k, ms in c1] != [(k, [r2[m] for m in ms]) for k, ms in c2]:
        return "different"
    moves = {y - x for (_k, a), (_j, b) in zip(c1, c2) for x, y in zip(a, b)}
    return "transposed" if len(moves) == 1 else "shape_same"


def runner_line(u: Units) -> dict[int, list[int]]:
    """L_u: the runner's highest pitch per onset key, in key order; empty where the runner is silent (probe :92-98)."""
    out: dict[int, list[int]] = {}
    for i, struck in u.members.items():
        tops = {key: midi for a, midi, key in sorted(struck, key=lambda s: s[1]) if a == u.runner}
        out[i] = [tops[key] for key in sorted(tops)]
    return out


def _strands(t: Tally, suffix: str, a: Sequence[int], c: Sequence[int]) -> list[int] | None:
    t.counts.update(f"near{suffix}:{klass(d)}" for d in nearest_moves(a, c))
    ds = rank_moves(a, c)
    t.counts.update(f"rank{suffix}:{klass(d)}" for d in ds or ())
    t.counts.update({f"kept{suffix}": len({m % PITCH_CLASSES for m in set(a) & set(c)}),
                     f"common{suffix}": len({m % PITCH_CLASSES for m in a} & {m % PITCH_CLASSES for m in c})})
    return ds


def _pair(t: Tally, u: Units, s: dict[int, list[int]], line: dict[int, list[int]], b: int) -> None:
    a, c = s[b], s[b + 1]
    change = {m % PITCH_CLASSES for m in a} != {m % PITCH_CLASSES for m in c}
    ds = _strands(t, "", a, c)
    t.counts.update({"pairs": 1, "chord_change": change})
    if ds is not None:
        led = all(abs(d) <= STEP for d in ds)
        t.counts.update({"equal_card": 1, "voice_led": led, "equal_card_change": change,
                         "voice_led_change": change and led,
                         "upper_vl": all(abs(d) <= STEP for d in ds[1:]), f"bass:{klass(ds[0])}": 1})
        t.counts.update(f"rank_change:{klass(d)}" for d in (ds if change else ()))
    pattern = pattern_of(u.members[b], u.members[b + 1], a, c)
    t.counts[f"pattern:{pattern}"] += 1
    t.counts["pattern:shape_same"] += pattern == "transposed"    # a transposed copy is shape_same too (probe :169-174)
    if line[b] and line[b + 1]:
        t.lists["barline"].append(abs(line[b + 1][0] - line[b][-1]))
        t.lists["opening"].append(abs(line[b + 1][0] - line[b][0]))


def pair_tally(u: Units, t: Tally) -> None:
    """Every adjacent pair's statistics and every (u, u+4) control into `t` (probe :145-179)."""
    s, line = pitches(u), runner_line(u)
    for b in sorted(s):
        if b + CONTROL in s:
            _strands(t, "_b4", s[b], s[b + CONTROL])
        if b + 1 in s:
            _pair(t, u, s, line, b)
