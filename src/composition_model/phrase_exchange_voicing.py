"""The OTHER parts' pitches at one attack (`docs/Tier3_Design/intrada/_readme.md` S6.3): every non-carrying part takes
a chord tone of the window, chosen jointly with the parts already fixed there (the carrier, its third, the bass).
The checker's warnings are prices here, never vetoes (CLAUDE.md, Out of the rut): parts out of order, a gap wider
than an octave, a doubled leading tone, a missing third, parallel perfects, and the size of every move. Exhaustive
over the window's few chord tones: the exact best, no search state carried on."""
from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations, product

from common.domain import HarmonicSlot
from composition_model.phrase_exchange_pitch import parallel, pitches

_REACH = 9                          # semitones a part may move to a new chord tone
_COST = {"order": 14, "under_bass": 30, "unison": 4, "gap": 3, "leading": 8, "third": 5, "parallel": 10,
         "leap": 3, "hold": -2, "pull": 0.2}
_LEAP, _GAP, _OCTAVE, _MAJOR_THIRD, _MINOR_THIRD = 7, 12, 12, 4, 3


@dataclass(frozen=True)
class Voice:
    part: int
    rank: int                       # 0 = highest of the formation's order
    low: int
    high: int
    prev: int | None                # the part's last pitch
    hold: bool                      # it may keep sounding its last pitch
    home: int                       # its home register, which every choice is drawn back toward


def _candidates(v: Voice, slot: HarmonicSlot, centre: int) -> list[int]:
    tones = pitches(slot.chord_pcs, v.low, v.high)
    assert tones, f"part {v.part} has no chord tone of {slot.numeral} in {slot.local_key} inside {v.low}..{v.high}"
    anchor = v.prev if v.prev is not None else centre
    near = [p for p in tones if abs(p - anchor) <= _REACH]
    return near or [min(tones, key=lambda p: abs(p - anchor))]


def _cost(chosen: dict[int, int], fixed: dict[int, int], ranks: dict[int, int], prev: dict[int, int | None],
          voices: dict[int, Voice], slot: HarmonicSlot, bass: int) -> float:
    sound = {**fixed, **chosen}
    cost = 0.0
    leading = (slot.root_pc + _MAJOR_THIRD) % _OCTAVE if slot.function == "D" else None  # lawcheck: L028 pitch-class fold
    for a, b in combinations(sound, 2):
        hi, lo = (a, b) if ranks[a] < ranks[b] else (b, a)
        cost += _COST["order"] * (sound[hi] < sound[lo]) + _COST["unison"] * (sound[hi] == sound[lo])
        cost += _COST["parallel"] * parallel(prev.get(hi), sound[hi], prev.get(lo), sound[lo])
        cost += _COST["leading"] * (leading is not None and sound[a] % _OCTAVE == sound[b] % _OCTAVE == leading)  # lawcheck: L028 pitch-class fold
    uppers = sorted((p for part, p in sound.items() if p != bass or part in chosen), reverse=True)
    cost += _COST["gap"] * sum(1 for x, y in zip(uppers, uppers[1:]) if x - y > _GAP)
    thirds = {(slot.root_pc + i) % _OCTAVE for i in (_MINOR_THIRD, _MAJOR_THIRD)} & slot.chord_pcs  # lawcheck: L028 pitch-class fold
    cost += _COST["third"] * (not thirds & {p % _OCTAVE for p in sound.values()})  # lawcheck: L028 pitch-class fold
    for part, p in chosen.items():
        v = voices[part]
        cost += _COST["under_bass"] * (p < bass) + _COST["pull"] * abs(p - v.home)
        if v.prev is not None:
            cost += abs(p - v.prev) / 2 + _COST["leap"] * (abs(p - v.prev) > _LEAP) + _COST["hold"] * (v.hold and p == v.prev)
    return cost


def voice_others(*, voices: list[Voice], fixed: dict[int, int], ranks: dict[int, int], prev: dict[int, int | None],
                 slot: HarmonicSlot, bass: int, centres: dict[int, int]) -> dict[int, int]:
    """The best chord tone for every part in *voices*, given the *fixed* parts' pitches at this attack."""
    by_part = {v.part: v for v in voices}
    pools = [_candidates(v, slot, centres[v.part]) for v in voices]
    best = min((dict(zip(by_part, combo, strict=True)) for combo in product(*pools)),
               key=lambda chosen: (_cost(chosen, fixed, ranks, prev, by_part, slot, bass), tuple(chosen.values())))
    return best
