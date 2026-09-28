"""The half-bar clock before the final prep's V/V, and the ROOT SETS its second chord avoids (#0527).

The walk plans the downbeat before the final prep under the final approach law (`fixed_roots.
final_approach`: never home V or vii, never the V/V's own root, never a chord holding the natural of a
pitch the V/V raises); the clock's second chord is the half AFTER that downbeat, so it answers to the
same law. Worked by hand, independently of the law's code:

  * C major: the V/V is D-F#-A. Forbidden roots D, G, B (ii, V, vii); forbidden member F (ii, IV,
    vii). Admitted: I, iii, vi.
  * A minor: the V/V is B-D#-F#. Forbidden roots B, E, G (ii, v, VII -- and a VII whose root the
    quality draw may raise to G#, #0360); forbidden members D and F (ii, iv, VI, VII). Admitted: i, III.

Falsifiable both ways: over many clock seeds, every bar before the V/V draws only an admitted second
chord (or holds); and the SAME bar before a plain landing on the same root DOES draw a forbidden one
in some seed -- the must-reject that proves the admitted set is the approach law's, not an accident
of the mined weights.

`_proto_roots` is the root SET the second chord must avoid: a minor degree 6 or 7 carries the pc a
semitone above its natural root, where a major degree 7 carries only its own.
"""
import random
from fractions import Fraction
from pathlib import Path

import pytest

from planner.half_bar_clock import ClockContext, ClockTable, load_clock_table
from planner.harmonic_planner_clock import _proto_roots, proto_root_pc, second_degree
from planner.harmonic_planner_proto import Proto
from planner.key_planner import dominant

_TABLE_PATH: Path = (
    Path(__file__).resolve().parents[1] / "data" / "mined" / "_corpus" / "half_bar_clock.yaml")
_SEEDS: range = range(300)
_DEGREES: range = range(1, 8)
_SUPERTONIC: int = 2
_DOMINANT_DEGREE: int = 5
# Hand-worked admitted second chords before each home's V/V (module docstring).
_ADMITTED: dict[str, frozenset[int]] = {"C": frozenset({1, 3, 6}), "Am": frozenset({1, 3})}
# A, and the G / G# the quality draw may root A minor's VII on.
_A_MINOR_VII_ROOTS: frozenset[int] = frozenset({7, 8})
_A_MINOR_VI_ROOTS: frozenset[int] = frozenset({5, 6})
_C_MAJOR_VII_ROOT: frozenset[int] = frozenset({11})


@pytest.fixture(scope="module")
def table() -> ClockTable:
    return load_clock_table(path=_TABLE_PATH)


def _proto(bar: int, degree: int, *, key: str) -> Proto:
    return Proto(start=Fraction(bar - 1), end=Fraction(bar), local_key=key, root_degree=degree,
                 force_dominant=False, secondary_target=None, numeral_override=None,
                 is_dominant_prep=False)


def _final_vv(*, home: str) -> Proto:
    """Bar 2 as the prep pass stamps the final prep's earlier bar (`_prep_stamps`)."""
    return Proto(start=Fraction(1), end=Fraction(2), local_key=home, root_degree=_DOMINANT_DEGREE,
                 force_dominant=False, secondary_target=dominant(key=home), numeral_override="V/V",
                 is_dominant_prep=True)


def _draws(*, table: ClockTable, proto: Proto, landing: Proto) -> set["int | None"]:
    return {second_degree(proto=proto, landing=landing,
                          clock=ClockContext(table=table, rng=random.Random(seed)))
            for seed in _SEEDS}


def check_the_plain_landing_shares_the_vv_root() -> None:
    """The must-reject's landing differs from the V/V in its marks only, never in the root the
    second chord must avoid -- so the two draw over the same options."""
    for home in _ADMITTED:
        plain: Proto = _proto(2, _SUPERTONIC, key=home)
        assert proto_root_pc(proto=plain) == proto_root_pc(proto=_final_vv(home=home)), home
        assert _proto_roots(proto=plain) == _proto_roots(proto=_final_vv(home=home)), home


def check_the_bar_before_the_final_vv_draws_only_an_admitted_second_chord(table: ClockTable) -> None:
    for home, admitted in _ADMITTED.items():
        drawn: set[int] = set()
        for x in _DEGREES:
            draws = _draws(table=table, proto=_proto(1, x, key=home), landing=_final_vv(home=home))
            chords: set[int] = {d for d in draws if d is not None}
            assert chords <= admitted, (home, x, sorted(chords - admitted))
            drawn |= chords
        assert drawn, f"{home}: no bar before the V/V ever split -- the fixture binds nothing"


def check_the_same_bar_before_a_plain_landing_draws_a_forbidden_chord(table: ClockTable) -> None:
    """Must reject: with the approach law out of play (a plain ii on the V/V's own root), the same bars
    draw second chords the law forbids."""
    for home, admitted in _ADMITTED.items():
        forbidden: set[int] = set()
        for x in _DEGREES:
            draws = _draws(table=table, proto=_proto(1, x, key=home),
                           landing=_proto(2, _SUPERTONIC, key=home))
            forbidden |= {d for d in draws if d is not None and d not in admitted}
        assert forbidden, f"{home}: a plain landing never drew a forbidden chord -- the must-reject is vacuous"


def check_proto_roots_carries_the_raised_root_of_a_minor_seventh_and_sixth() -> None:
    assert _proto_roots(proto=_proto(1, 7, key="Am")) == _A_MINOR_VII_ROOTS
    assert _proto_roots(proto=_proto(1, 6, key="Am")) == _A_MINOR_VI_ROOTS
    # The contrast: the raise is minor's alone, and an applied dominant sounds its one root.
    assert _proto_roots(proto=_proto(1, 7, key="C")) == _C_MAJOR_VII_ROOT
    vv: Proto = _final_vv(home="C")
    assert _proto_roots(proto=vv) == frozenset({proto_root_pc(proto=vv)})
