"""The FRAGEN bass tools' pure logic (tools/fortspinnung/episode_bass.py, episode_bass_mine.py; design S8.5.4 W4,
S8.5.14): the local noodle law must REJECT each planted fault and pass a walking bar; the numeral reader names the
right roots; bass_borrows calls chance as chance."""
from __future__ import annotations

import sys
from fractions import Fraction
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools" / "fortspinnung"))
import episode_bass as eb  # noqa: E402
import episode_bass_mine as mine  # noqa: E402
import our_episodes as oe  # noqa: E402

Q = Fraction(1, 8)


def _line(names: str, start: Fraction = Fraction(0)) -> list[oe.N]:
    """Quavers from `start`, one per space-separated pitch name (e.g. 'C3 E3 G3')."""
    out = []
    for i, name in enumerate(names.split()):
        midi = (int(name[-1]) + 1) * 12 + {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}[name[0]] \
            + name[1:-1].count("#") - name[1:-1].count("b")
        out.append(oe.N(start + i * Q, start + (i + 1) * Q, midi, oe.pos_of(name)))
    return out


# Two bars of a walk: seats C3, G2 | A2, E2, leaps every bar, no step-step turn, a 12+ span over four halves.
WALK = "C3 G3 E3 D3 G2 B2 D3 F3 A2 C3 E3 A3 E2 G2 B2 C3"


def _rules(faults: list[str]) -> set[str]:
    return {f.split()[0] for f in faults}


def check_noodle_passes_a_walk() -> None:
    assert eb.noodle_faults(_line(WALK), Fraction(0), Fraction(2)) == []


@pytest.mark.parametrize("names, rule", [
    ("C3 D3 C3 D3 G2 B2 D3 F3 A2 C3 E3 A3 E2 G2 B2 C3", "N2"),      # a-b-a-b
    ("C3 D3 C3 E3 G2 B2 D3 F3 A2 C3 E3 A3 E2 G2 B2 C3", "N2"),      # a-b-a by step left by a step
    ("C3 D3 C3 D3 E3 D3 E3 F3 A2 C3 E3 A3 E2 G2 B2 C3", "N1"),      # step-step turns twice in a bar
    ("C3 C3 E3 D3 G2 B2 D3 F3 A2 C3 E3 A3 E2 G2 B2 C3", "N4"),      # a repeated note
    ("C3 G3 E3 D3 G2 B2 D3 F3 Ab2 B2 E3 A3 E2 G2 B2 C3", "N4"),     # an augmented second Ab-B
    ("C3 D3 E3 D3 E3 F3 E3 F3 A2 C3 E3 A3 E2 G2 B2 C3", "N3"),      # a bar with neither leap nor scale
    ("C3 D3 E3 F3 E3 D3 E3 F3 G3 F3 E3 F3 G3 A3 G3 F3", "N5"),      # four halves inside a sixth
])
def check_noodle_rejects(names: str, rule: str) -> None:
    assert rule in _rules(eb.noodle_faults(_line(names), Fraction(0), Fraction(2)))


@pytest.mark.parametrize("key, numeral, pc", [
    ("C", "I", 0), ("C", "vii", 11), ("G", "V/V", 9), ("Em", "VII", 2), ("Am", "V/v", 11), ("C", "bVI", 8),
    ("Em", "V/bVI", 7), ("Gm", "ii", 9),
])
def check_numeral_root(key: str, numeral: str, pc: int) -> None:
    assert eb.numeral_root(key, numeral) == pc


def check_numeral_root_refuses_a_non_numeral() -> None:
    with pytest.raises(AssertionError):
        eb.numeral_root("C", "Ger6")


def _rows(own: float) -> dict:
    return {p: {"notes": 100, "own": own, "shuffle": [0.08, 0.10, 0.07, 0.09], "foreign": [0.08, 0.09]}
            for p in mine.POPULATIONS}


def check_bass_borrows_at_chance_is_no() -> None:
    assert not mine.bass_borrows(_rows(0.10))["organ_trios"]["borrows"]


def check_bass_borrows_beyond_chance_is_yes() -> None:
    assert mine.bass_borrows(_rows(0.30))["wtc4"]["borrows"]


def check_bass_borrows_refuses_a_missing_population() -> None:
    rows = _rows(0.30)
    del rows["sinfonias"]
    with pytest.raises(AssertionError):
        mine.bass_borrows(rows)
