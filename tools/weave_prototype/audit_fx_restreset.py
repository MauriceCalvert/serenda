"""Independent parallels auditor for out_woven_A.json.

Law audited (parallels ONLY):
  Between any voice pair, at successive moments where both voices sound and at
  least one attacks, two successive sonorities in the SAME perfect class
  (P5-class = diatonic 5th AND 7 semitones mod 12; P8-class = 0 semis mod 12)
  with BOTH voices changing pitch between them = violation.
  Different classes in succession, or one voice pitch-stationary, are legal.
  A rest in either voice between the two moments resets the chain.
  Hidden/direct perfects are LEGAL (not checked).
"""
from __future__ import annotations

import json
from fractions import Fraction
from pathlib import Path
from typing import Optional

HERE = Path(__file__).parent
SURFACE = HERE / "fixture_restreset.json"

LETTER_INDEX = {"C": 0, "D": 1, "E": 2, "F": 3, "G": 4, "A": 5, "B": 6}


class Note:
    __slots__ = ("onset", "dur", "end", "name", "midi", "voice", "prov")

    def __init__(self, row: list) -> None:
        onset_s, dur_s, name, midi, voice, prov = row
        self.onset = Fraction(onset_s)
        self.dur = Fraction(dur_s)
        self.end = self.onset + self.dur
        self.name = str(name)
        self.midi = int(midi)
        self.voice = int(voice)
        self.prov = str(prov)
        assert self.dur > 0, f"non-positive duration: {row}"


def letter_of(name: str) -> int:
    letter = name[0].upper()
    assert letter in LETTER_INDEX, f"bad spelled name: {name}"
    return LETTER_INDEX[letter]


def load() -> dict[int, list[Note]]:
    data = json.loads(SURFACE.read_text(encoding="utf-8"))
    voices: dict[int, list[Note]] = {}
    for row in data["notes"]:
        n = Note(row)
        voices.setdefault(n.voice, []).append(n)
    for v, notes in voices.items():
        notes.sort(key=lambda n: n.onset)
        # monophony sanity: no two notes in one voice overlap
        for a, b in zip(notes, notes[1:]):
            assert a.end <= b.onset, f"voice {v} overlap: {a.prov} vs {b.prov}"
    return voices


def sounding_at(notes: list[Note], t: Fraction) -> Optional[Note]:
    """Note sounding at time t (half-open [onset, end))."""
    # linear scan is fine at this size
    for n in notes:
        if n.onset <= t < n.end:
            return n
        if n.onset > t:
            break
    return None


def continuous(notes: list[Note], t1: Fraction, t2: Fraction) -> bool:
    """True iff the voice sounds without any gap over [t1, t2]."""
    cover = t1
    for n in notes:
        if n.end <= cover:
            continue
        if n.onset > cover:
            return False  # gap starting at `cover`
        cover = n.end
        if cover >= t2:
            return True
    return cover >= t2


def perfect_class(lo: Note, hi: Note) -> Optional[str]:
    """'P8' if 0 semis mod 12; 'P5' if 7 semis mod 12 AND diatonic 5th; else None."""
    semis = abs(hi.midi - lo.midi) % 12
    if semis == 0:
        return "P8"
    if semis == 7:
        lsize = (letter_of(hi.name) - letter_of(lo.name)) % 7
        if hi.midi < lo.midi:
            lsize = (letter_of(lo.name) - letter_of(hi.name)) % 7
        if lsize == 4:  # letter distance of a fifth (C..G)
            return "P5"
    return None


def bar_pos(t: Fraction) -> str:
    bar = int(t) + 1  # 4/4, whole-note units: bar length 1
    pos = t - int(t)
    return f"bar {bar}, beat {1 + pos * 4}"


def main() -> None:
    voices = load()
    assert set(voices) == {0, 1, 2}, f"unexpected voices: {sorted(voices)}"

    violations: list[dict] = []

    for va, vb in ((0, 1), (0, 2), (1, 2)):
        na, nb = voices[va], voices[vb]
        # moments: both sound, at least one attacks
        attack_times = sorted({n.onset for n in na} | {n.onset for n in nb})
        moments: list[tuple[Fraction, Note, Note, bool]] = []
        for t in attack_times:
            a = sounding_at(na, t)
            b = sounding_at(nb, t)
            if a is None or b is None:
                continue
            attacks = (a.onset == t) or (b.onset == t)
            if not attacks:
                continue
            moments.append((t, a, b, attacks))

        prev: Optional[tuple[Fraction, Note, Note, Optional[str]]] = None
        for t, a, b, _ in moments:
            cls = perfect_class(a, b)
            if prev is not None:
                t1, a1, b1, cls1 = prev
                chain_ok = continuous(na, t1, t) and continuous(nb, t1, t)
                if (
                    chain_ok
                    and cls1 is not None
                    and cls is not None
                    and cls1 == cls
                    and a1.midi != a.midi
                    and b1.midi != b.midi
                ):
                    violations.append(
                        {
                            "pair": f"v{va}/v{vb}",
                            "class": cls,
                            "from": {
                                "at": str(t1),
                                "where": bar_pos(t1),
                                f"v{va}": f"{a1.name}({a1.midi})",
                                f"v{vb}": f"{b1.name}({b1.midi})",
                                "prov": [a1.prov, b1.prov],
                            },
                            "to": {
                                "at": str(t),
                                "where": bar_pos(t),
                                f"v{va}": f"{a.name}({a.midi})",
                                f"v{vb}": f"{b.name}({b.midi})",
                                "prov": [a.prov, b.prov],
                            },
                        }
                    )
            prev = (t, a, b, cls)

    print(json.dumps({"violation_count": len(violations), "violations": violations}, indent=1))


if __name__ == "__main__":
    main()
