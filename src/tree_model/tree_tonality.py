"""Finite tonal paths, pitch domains and cadential degree motion."""
from dataclasses import dataclass
from fractions import Fraction as F


from .loader import mapping
from .tree_values import require

LETTERS = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
SCALES = {"major": (0, 2, 4, 5, 7, 9, 11), "minor": (0, 2, 3, 5, 7, 8, 10)}
DEGREES = ("I", "II", "III", "IV", "V", "VI", "VII")
OCTAVE = 12
MIDI_MAX = 127


@dataclass(frozen=True)
class Key:
    tonic: int
    mode: str

    def pitch(self, degree: int) -> int:
        octave, offset = divmod(degree - 1, len(DEGREES))
        return self.tonic + octave * OCTAVE + SCALES[self.mode][offset]


def key_of(home: str) -> Key:
    require(home and home[0] in LETTERS, "request/home", f"invalid key {home}")
    tail = home[1:]
    minor = tail.endswith("m")
    accidental = tail[:-1] if minor else tail
    require(accidental in ("", "#", "b"), "request/home", f"invalid key {home}")
    return Key((LETTERS[home[0]] + accidental.count("#") - accidental.count("b")) % OCTAVE,
               "minor" if minor else "major")


def area(home: Key, value: object) -> Key:
    if value == "home" or isinstance(value, str) and key_of(value) == home:
        return home
    mapping(value, "steps mode", "key_area")
    require(type(value["steps"]) is int and value["mode"] in SCALES, "key_area", "invalid displacement")
    return Key(home.pitch(value["steps"] + 1) % OCTAVE, value["mode"])


@dataclass(frozen=True)
class Slot:
    start: F
    end: F
    key: Key
    numeral: str

    def chord(self) -> tuple[int, ...]:
        token = self.numeral
        accidental = token[0] if token[0] in "#b" else ""
        symbol = token[len(accidental):].rstrip("o+7")
        require(symbol.upper() in DEGREES, "harmony", f"unsupported numeral {token}")
        root = self.key.pitch(DEGREES.index(symbol.upper()) + 1) + (accidental == "#") - (accidental == "b")
        major = symbol.isupper()
        third = 4 if major else 3
        fifth = 6 if "o" in token else 8 if "+" in token else 7
        members = (root, root + third, root + fifth)
        return tuple(pitch % OCTAVE for pitch in (*members, root + 10) if pitch != root + 10 or token.endswith("7"))


def covering(harmony: tuple[Slot, ...], at: F, end: F) -> tuple[Slot, ...]:
    slots = tuple(slot for slot in harmony if slot.start < end and at < slot.end)
    return slots if slots and slots[0].start <= at and slots[-1].end >= end else ()


def pitches(pc: int, band: tuple[int, int]) -> tuple[int, ...]:
    return tuple(p for p in range(band[0], band[1] + 1) if p % OCTAVE == pc % OCTAVE)


def scale_pitches(key: Key, band: tuple[int, int]) -> tuple[tuple[int, int], ...]:
    return tuple((degree, pitch) for degree in range(-len(DEGREES), MIDI_MAX)
                 if band[0] <= (pitch := key.pitch(degree)) <= band[1])


def chordal(slot: Slot, band: tuple[int, int], *, root: bool) -> tuple[int, ...]:
    members = slot.chord()
    selected = members[:1] if root else members
    return tuple(sorted({pitch for pc in selected for pitch in pitches(pc, band)}))
