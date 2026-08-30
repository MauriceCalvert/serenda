"""Pitch / key / metre model for the weave prototype.

Diatonic-first: a note is a spelled pitch (letter, alteration, octave) realized
from (degree, pitch_level) in a local key. All durations/onsets are Fractions in
whole-note units. Deterministic throughout; no RNG anywhere.
"""
from __future__ import annotations

from dataclasses import dataclass, replace
from fractions import Fraction
from typing import Dict, List, Optional, Sequence, Tuple

LETTERS = "CDEFGAB"
NATURAL_SEMIS = [0, 2, 4, 5, 7, 9, 11]
MAJ_PATTERN = [0, 2, 4, 5, 7, 9, 11]
MIN_PATTERN = [0, 2, 3, 5, 7, 8, 10]  # natural minor; ficta is explicit


@dataclass(frozen=True)
class Key:
    tonic_letter: int  # 0..6 = C..B
    tonic_alt: int
    mode: str  # 'maj' | 'min'

    def pattern(self) -> List[int]:
        return MAJ_PATTERN if self.mode == "maj" else MIN_PATTERN

    def degree_letter(self, degree: int) -> int:
        assert 1 <= degree <= 7, degree
        return (self.tonic_letter + degree - 1) % 7

    def degree_alt(self, degree: int) -> int:
        assert 1 <= degree <= 7, degree
        tonic_semi = NATURAL_SEMIS[self.tonic_letter] + self.tonic_alt
        want = (tonic_semi + self.pattern()[degree - 1]) % 12
        letter = self.degree_letter(degree)
        alt = (want - NATURAL_SEMIS[letter]) % 12
        if alt > 6:
            alt -= 12
        assert -2 <= alt <= 2, (self, degree, alt)
        return alt

    def name(self) -> str:
        alt = {0: "", 1: "#", -1: "b"}[self.tonic_alt]
        return LETTERS[self.tonic_letter] + alt + ("" if self.mode == "maj" else "m")


A_MINOR = Key(5, 0, "min")
C_MAJOR = Key(0, 0, "maj")
D_MINOR = Key(1, 0, "min")
E_MINOR = Key(2, 0, "min")
G_MAJOR = Key(4, 0, "maj")
B_MINOR = Key(6, 0, "min")


@dataclass(frozen=True)
class SP:
    """Spelled pitch. d7 = absolute diatonic index (octave*7 + letter); C4 = d7 28."""
    letter: int
    alt: int
    octave: int

    @property
    def d7(self) -> int:
        return self.octave * 7 + self.letter

    @property
    def midi(self) -> int:
        return 12 * (self.octave + 1) + NATURAL_SEMIS[self.letter] + self.alt

    def name(self) -> str:
        alt = {0: "", 1: "#", -1: "b", 2: "x", -2: "bb"}[self.alt]
        return f"{LETTERS[self.letter]}{alt}{self.octave}"


def sp_from_d7(d7: int, alt: int) -> SP:
    return SP(d7 % 7, alt, d7 // 7)


@dataclass(frozen=True)
class Note:
    voice: int
    on: Fraction
    dur: Fraction
    sp: SP
    prov: str  # provenance: operator chain that produced this note

    @property
    def off(self) -> Fraction:
        return self.on + self.dur


@dataclass(frozen=True)
class Line:
    """Abstract line: 1-based degrees, durations (whole-note units), pitch levels."""
    degrees: Tuple[int, ...]
    durs: Tuple[Fraction, ...]
    pls: Tuple[int, ...]
    name: str

    def __post_init__(self) -> None:
        assert len(self.degrees) == len(self.durs) == len(self.pls), self.name
        for d, pl in zip(self.degrees, self.pls):
            ref_d, ref_pl = self.degrees[0], self.pls[0]
            assert (d - ref_d) % 7 == (pl - ref_pl) % 7, (self.name, d, pl)

    @property
    def total(self) -> Fraction:
        return sum(self.durs, Fraction(0))

    def transposed(self, steps: int) -> "Line":
        degs = tuple((d - 1 + steps) % 7 + 1 for d in self.degrees)
        return Line(degs, self.durs, self.pls, f"{self.name}@{steps:+d}")


def realize(line: Line, key: Key, seat_d7: int, voice: int, start: Fraction,
            prov: str, ficta: Optional[Dict[int, int]] = None,
            drop_head: int = 0, drop_tail: int = 0) -> List[Note]:
    """Place a line: seat_d7 is the absolute diatonic index of the pl=0 reference.

    drop_head/drop_tail rest that many notes off the ends (temporal subset);
    dropped heads leave their time as silence (onsets of kept notes unchanged).
    """
    assert 0 <= drop_head and 0 <= drop_tail, (drop_head, drop_tail)
    notes: List[Note] = []
    t = start
    n = len(line.degrees)
    for i in range(n):
        deg, dur, pl = line.degrees[i], line.durs[i], line.pls[i]
        if drop_head <= i < n - drop_tail:
            d7 = seat_d7 + pl
            letter = key.degree_letter(deg)
            assert d7 % 7 == letter, (line.name, i, d7, letter, key.name())
            alt = key.degree_alt(deg)
            if ficta and i in ficta:
                alt += ficta[i]
            notes.append(Note(voice, t, dur, SP(letter, alt, d7 // 7), f"{prov}.n{i}"))
        t += dur
    return notes


@dataclass(frozen=True)
class Metre:
    num: int
    den: int
    grid: Fraction  # finest scan grid, whole-note units

    @property
    def bar(self) -> Fraction:
        return Fraction(self.num, self.den)

    def strength(self, t: Fraction) -> int:
        """3 = bar start, 2 = mid-bar (duple bars), 1 = beat, 0 = subdivision."""
        pos = t % self.bar
        if pos == 0:
            return 3
        if self.num % 2 == 0 and pos == self.bar / 2:
            return 2
        beat = Fraction(3, 8) if (self.num, self.den) == (6, 8) else Fraction(1, self.den)
        if pos % beat == 0:
            return 1
        return 0

    def bar_index(self, t: Fraction) -> int:
        return int(t // self.bar)


M44 = Metre(4, 4, Fraction(1, 16))
M34 = Metre(3, 4, Fraction(1, 16))
M68 = Metre(6, 8, Fraction(1, 16))


def merge_ties(notes: Sequence[Note]) -> List[Note]:
    """Merge same-voice same-pitch abutting notes marked tie via prov '+tie'. Not
    used for detection: generation emits sustains as single long notes already."""
    return list(notes)


def shift_notes(notes: Sequence[Note], dt: Fraction) -> List[Note]:
    return [replace(n, on=n.on + dt) for n in notes]


def surface_sorted(notes: Sequence[Note]) -> List[Note]:
    out = sorted(notes, key=lambda n: (n.on, n.voice, n.sp.midi))
    seen: Dict[Tuple[int, Fraction], Note] = {}
    for n in out:
        key = (n.voice, n.on)
        assert key not in seen, f"voice {n.voice} double attack at {n.on}: {seen[key].sp.name()} vs {n.sp.name()}"
        seen[key] = n
        assert n.dur > 0, n
    # no overlap within a voice
    by_voice: Dict[int, List[Note]] = {}
    for n in out:
        by_voice.setdefault(n.voice, []).append(n)
    for v, ns in by_voice.items():
        for a, b in zip(ns, ns[1:]):
            assert a.off <= b.on, f"voice {v} overlap: {a.sp.name()}@{a.on} runs into {b.sp.name()}@{b.on}"
    return out
