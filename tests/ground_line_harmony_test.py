"""The chords a ground-line slice's harmony rules derive from a bass path (`composition_model.ground_line_harmony`,
chaconne/_readme.md S8.2).

The expected chords are the classical harmonisations worked by hand in S8.2: the theme bass and the chromatic
lament in minor. The slices are found by their `ground.yaml` (M010); each one's rules must give these chords, and a
doctored rule must move them (the falsifiable half).
"""
from __future__ import annotations

from pathlib import Path

import pytest

from composition_model.ground_line_harmony import window_chords
from composition_model.ground_line_rules import load_ground_line_rules

_GRAMMARS: Path = Path(__file__).resolve().parents[1] / "data" / "grammars"
_SLICES: tuple[Path, ...] = tuple(sorted(p.parent for p in _GRAMMARS.glob("*/ground.yaml")))

_I, _VI, _IV_MINOR, _V65, _V7 = frozenset({0, 3, 7}), frozenset({8, 0, 3}), frozenset({5, 8, 0}), \
    frozenset({11, 2, 5, 7}), frozenset({7, 11, 2, 5})
_CASES = (
    ("theme", (0, 0, 11, 0, 8, 5, 7, 0), (_I, _I, _V65, _I, _VI, _IV_MINOR, _V7, _I)),
    ("lament", (0, 11, 10, 9, 8, 7, 11, 0),
     (_I, frozenset({11, 2, 7}), frozenset({10, 2, 7}), frozenset({9, 0, 5}), frozenset({8, 0, 5}),
      frozenset({7, 11, 2}), _V65, _I)),
)


@pytest.mark.parametrize("slice_dir", _SLICES, ids=[p.name for p in _SLICES])
@pytest.mark.parametrize("name, path, chords", _CASES, ids=[c[0] for c in _CASES])
def check_the_rules_give_the_classical_harmonisation(slice_dir: Path, name: str, path: tuple[int, ...],
                                                     chords: tuple[frozenset[int], ...]) -> None:
    rules = load_ground_line_rules(slice_dir=slice_dir)
    assert window_chords(path=path, mode="minor", cadence_mode="minor", rules=rules) == chords, name


@pytest.mark.parametrize("slice_dir", _SLICES, ids=[p.name for p in _SLICES])
def check_the_cadence_takes_the_following_mode(slice_dir: Path) -> None:
    rules = load_ground_line_rules(slice_dir=slice_dir)
    chords = window_chords(path=_CASES[0][1], mode="minor", cadence_mode="major", rules=rules)
    assert chords[-1] == frozenset({0, 4, 7}), "a cadence into the parallel major lands on its major tonic"


@pytest.mark.parametrize("slice_dir", _SLICES, ids=[p.name for p in _SLICES])
def check_a_doctored_rule_moves_the_chords(slice_dir: Path) -> None:
    """The fixture: the leap rule's sixth degree turned to 6/3 must change the theme's VI."""
    rules = load_ground_line_rules(slice_dir=slice_dir)
    rules.docs["harmony"]["rules"]["leap"]["value"]["by_degree"][6] = "6/3"
    chords = window_chords(path=_CASES[0][1], mode="minor", cadence_mode="minor", rules=rules)
    assert chords[4] != _VI, "the derivation must read the rule file, not a table of its own"
