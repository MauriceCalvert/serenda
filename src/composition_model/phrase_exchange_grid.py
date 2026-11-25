"""The WINDOWS of a phrase-exchange plan and the harmonic grid they sound (`docs/Tier3_Design/intrada/_readme.md` S6):
one slot per window, its chord the window's root degree in the phrase's key (the true dominant where the degree is
5, so a minor key sounds its leading tone), stated with the naturals it raises. Where the slice rules a major final,
the held tonic that ends the piece is a major triad in either mode (the Picardy third)."""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

from common.domain import HarmonicSlot
from composition_model.phrase_exchange_plan import PlannedPhrase
from composition_model.phrase_exchange_records import Row
from theory.grid_harmony import alterations_from_chord, dominant_triad_pcs, natural_scale_pcs, triad_pcs
from theory.harmony_scale import parse_key

_DOMINANT = 5
_FUNCTIONS = {1: "T", 3: "T", 6: "T", 2: "PD", 4: "PD", 5: "D", 7: "D"}
_NUMERALS = ("I", "II", "III", "IV", "V", "VI", "VII")
_MAJOR_THIRD, _OCTAVE = 4, 12
_MAJOR_TRIAD = (0, 4, 7)


@dataclass(frozen=True)
class Window:
    start: Fraction
    end: Fraction
    phrase: int                     # index into the plan's phrases
    row: Row
    cell: str                       # the carrier's cell, "" for none
    slot: HarmonicSlot
    degree: int


def chord_for(*, key: str, degree: int, picardy: bool = False) -> frozenset[int]:
    if picardy:
        tonic = tonic_pc(key)
        return frozenset((tonic + step) % _OCTAVE for step in _MAJOR_TRIAD)  # lawcheck: L028 pitch-class fold
    return dominant_triad_pcs(key=key) if degree == _DOMINANT else triad_pcs(key=key, root_degree=degree)


def _slot(*, key: str, degree: int, start: Fraction, end: Fraction, picardy: bool) -> HarmonicSlot:
    chord = chord_for(key=key, degree=degree, picardy=picardy)
    root = natural_scale_pcs(key=key)[degree - 1]
    major = (root + _MAJOR_THIRD) % _OCTAVE in chord  # lawcheck: L028 pitch-class fold
    numeral = _NUMERALS[degree - 1] if major else _NUMERALS[degree - 1].lower()
    return HarmonicSlot(start=start, end=end, local_key=key, function=_FUNCTIONS[degree], numeral=numeral,
                        root_pc=root, chord_pcs=chord,
                        raised_natural_pcs=alterations_from_chord(chord_pcs=chord, local_key=key), is_dominant_prep=False)


def _final_tonic(phrases: tuple[PlannedPhrase, ...], index: int, row: int, final_major: bool) -> bool:
    """Whether this window is the piece's last held tonic, made major by the slice's final third."""
    return final_major and index == len(phrases) - 1 and all(d == 1 for d in phrases[index].degrees[row:])


def windows_of(*, phrases: tuple[PlannedPhrase, ...], window: Fraction, final_major: bool) -> tuple[Window, ...]:
    out: list[Window] = []
    clock = Fraction(0)
    for index, p in enumerate(phrases):
        for row, (kind_row, cell, degree) in enumerate(zip(p.kind.rows, p.cells, p.degrees, strict=True)):
            slot = _slot(key=p.key, degree=degree, start=clock, end=clock + window,
                         picardy=_final_tonic(phrases, index, row, final_major))
            out.append(Window(start=clock, end=clock + window, phrase=index, row=kind_row, cell=cell, degree=degree,
                              slot=slot))
            clock += window
    return tuple(out)


def tonic_pc(key: str) -> int:
    return parse_key(key=key)[0]
