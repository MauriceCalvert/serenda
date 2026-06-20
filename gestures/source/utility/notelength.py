from fractions import Fraction
from typing import NamedTuple

class NoteLength(NamedTuple):
    duration: float
    fraction: Fraction
    size: str
    name: str
    note: str
    rest: str
    dots: int
    num: int | None
    numbase: int | None

    @property
    def dur(self) -> str:
        base = self.fraction / sum(Fraction(1, 2**i) for i in range(self.dots + 1))
        return str(base.denominator)

    @property
    def tuplet(self) -> str:
        return f' num="{self.num}" numbase="{self.numbase}"' if self.num else ''

def generate_note_lengths() -> tuple[NoteLength, ...]:
    base_durations = {
        Fraction(1, 64): ("Sixty-fourth", "Hemidemisemiquaver", "𝅘𝅥𝅱", "𝅁"),
        Fraction(1, 32): ("Thirty-second", "Demisemiquaver", "𝅘𝅥𝅰", "𝅀"),
        Fraction(1, 16): ("Sixteenth", "Semiquaver", "𝅘𝅥𝅯", "𝄿"),
        Fraction(1, 8): ("Eighth", "Quaver", "𝅘𝅥𝅮", "𝄾"),
        Fraction(1, 4): ("Quarter", "Crotchet", "𝅘𝅥", "𝄽"),
        Fraction(1, 2): ("Half", "Minim", "𝅗𝅥", "𝄼"),
        Fraction(1, 1): ("Whole", "Semibreve", "𝅝", "𝄻"),
    }
    results: list[NoteLength] = []

    def dotted_frac(base: Fraction, dots: int) -> Fraction:
        return base * sum(Fraction(1, 2**i) for i in range(dots + 1))
    for frac, (size, name, note, rest) in base_durations.items():
        base_duration = float(frac)
        results.append(NoteLength(base_duration, frac, size, name, note, rest, 0, None, None))
        dotted1_frac = dotted_frac(frac, 1)
        results.append(NoteLength(float(dotted1_frac), dotted1_frac, f"Dotted {size}", f"Dotted {name}", note + ".", rest + ".", 1, None, None))
        dotted2_frac = dotted_frac(frac, 2)
        results.append(NoteLength(float(dotted2_frac), dotted2_frac, f"Double Dotted {size}", f"Double Dotted {name}", note + "..", rest + "..", 2, None, None))
    for frac, (size, name, note, _) in list(base_durations.items())[:-1]:
        triplet_frac = frac * Fraction(2, 3)
        triplet_note = note + "₃"
        results.append(NoteLength(float(triplet_frac), triplet_frac, f"{size} Triplet", f"{name} Triplet", triplet_note, "", 0, 3, 2))
    return tuple(sorted(results, key=lambda x: x.fraction))
note_lengths = generate_note_lengths()

def note_length(value: float) -> NoteLength:
    for nl in note_lengths:
        if abs(float(nl.fraction) - value) < 1e-8:
            return nl
    return min(note_lengths, key=lambda n: abs(n.duration - value))

def decompose_duration(target: Fraction) -> list[NoteLength]:
    """Decompose a duration into MEI-compatible tied NoteLengths."""
    remaining = target
    result = []
    for nl in reversed(note_lengths):
        if nl.num or nl.dots > 2:
            continue  # skip complex tuplets or triple dots
        if nl.fraction <= remaining:
            result.append(nl)
            remaining -= nl.fraction
            if remaining <= 0:
                break
    return result
