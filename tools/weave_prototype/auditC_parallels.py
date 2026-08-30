"""Independent parallels auditor for out_woven_C.json.

Law (parallels dimension only):
  Per voice pair, at successive moments where both voices sound and at least one
  attacks, two successive same-perfect-class sonorities (P8-class = 0 semis mod 12;
  P5-class = 7 semis mod 12 AND diatonic-5th letter distance) with BOTH voices
  changing pitch = violation. One voice stationary, class change, or an intervening
  rest in either voice (chain reset) = legal. Hidden/direct perfects legal.
"""
from __future__ import annotations

import json
from fractions import Fraction
from typing import Optional

SRC = (
    "C:/Users/Momo/AppData/Local/Temp/claude/"
    "D--projects-Barok-barok-source-serenda/"
    "797074b0-6ede-4077-b7bc-3c7bdca9e646/scratchpad/weave/out_woven_C.json"
)

BAR = Fraction(3, 4)
LETTER_INDEX = {"C": 0, "D": 1, "E": 2, "F": 3, "G": 4, "A": 5, "B": 6}


class Note:
    __slots__ = ("onset", "dur", "name", "midi", "voice", "prov")

    def __init__(self, row: list) -> None:
        self.onset = Fraction(row[0])
        self.dur = Fraction(row[1])
        self.name = str(row[2])
        self.midi = int(row[3])
        self.voice = int(row[4])
        self.prov = str(row[5])

    @property
    def end(self) -> Fraction:
        return self.onset + self.dur

    @property
    def letter(self) -> str:
        return self.name[0]


def sounding(notes: list[Note], t: Fraction) -> Optional[Note]:
    """Note of this voice sounding at t (half-open [onset, end))."""
    hit = None
    for n in notes:
        if n.onset > t:
            break
        if n.onset <= t < n.end:
            hit = n
    return hit


def continuous(notes: list[Note], t1: Fraction, t2: Fraction) -> bool:
    """True iff the voice sounds without any rest over [t1, t2]."""
    cur = sounding(notes, t1)
    if cur is None:
        return False
    end = cur.end
    while end < t2:
        nxt = sounding(notes, end)
        if nxt is None:
            return False
        assert nxt.end > end, "no progress in continuity walk"
        end = nxt.end
    return True


def perfect_class(a: Note, b: Note) -> Optional[str]:
    """'P8' (0 mod 12), 'P5' (7 mod 12 AND letter-fifth), else None."""
    lo, hi = (a, b) if a.midi <= b.midi else (b, a)
    semis = (hi.midi - lo.midi) % 12
    if semis == 0:
        return "P8"
    if semis == 7:
        letter_dist = (LETTER_INDEX[hi.letter] - LETTER_INDEX[lo.letter]) % 7
        if letter_dist == 4:
            return "P5"
    return None


def bar_of(t: Fraction) -> int:
    return int(t // BAR) + 1  # 1-based


def beat_in_bar(t: Fraction) -> Fraction:
    return (t - (t // BAR) * BAR) / Fraction(1, 16)  # in sixteenths, 0-based


def main() -> None:
    with open(SRC, encoding="utf-8") as fh:
        data = json.load(fh)
    all_notes = [Note(r) for r in data["notes"]]
    by_voice: dict[int, list[Note]] = {0: [], 1: [], 2: []}
    for n in all_notes:
        by_voice[n.voice].append(n)
    for v in by_voice:
        by_voice[v].sort(key=lambda n: n.onset)
        # sanity: no overlaps within a voice
        for a, b in zip(by_voice[v], by_voice[v][1:]):
            assert a.end <= b.onset, f"overlap in voice {v} at {a.onset}"

    violations = []
    moment_counts = {}
    for va, vb in ((0, 1), (0, 2), (1, 2)):
        na, nb = by_voice[va], by_voice[vb]
        onsets = sorted({n.onset for n in na} | {n.onset for n in nb})
        moments = []
        for t in onsets:
            sa, sb = sounding(na, t), sounding(nb, t)
            if sa is None or sb is None:
                continue
            if sa.onset != t and sb.onset != t:
                continue  # neither attacks
            moments.append((t, sa, sb))
        moment_counts[(va, vb)] = len(moments)
        for (t1, a1, b1), (t2, a2, b2) in zip(moments, moments[1:]):
            c1 = perfect_class(a1, b1)
            c2 = perfect_class(a2, b2)
            if c1 is None or c2 is None or c1 != c2:
                continue
            if a1.midi == a2.midi or b1.midi == b2.midi:
                continue  # a stationary voice legalises it
            if not continuous(na, t1, t2) or not continuous(nb, t1, t2):
                continue  # rest reset
            violations.append(
                {
                    "pair": f"v{va}-v{vb}",
                    "class": c1,
                    "t1": str(t1),
                    "t2": str(t2),
                    "bar1": bar_of(t1),
                    "beat1_16ths": str(beat_in_bar(t1)),
                    "bar2": bar_of(t2),
                    "beat2_16ths": str(beat_in_bar(t2)),
                    "from": f"{a1.name}({a1.midi})/{b1.name}({b1.midi})",
                    "to": f"{a2.name}({a2.midi})/{b2.name}({b2.midi})",
                    "prov1": [a1.prov, b1.prov],
                    "prov2": [a2.prov, b2.prov],
                }
            )

    print(json.dumps({"moment_counts": {f"v{a}-v{b}": c for (a, b), c in moment_counts.items()},
                      "violation_count": len(violations),
                      "violations": violations}, indent=1))


if __name__ == "__main__":
    main()
