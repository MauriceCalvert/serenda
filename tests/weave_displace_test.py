"""Fixtures for the weaver's Step-1 Displacement table (`weave.weave_displace`).

`displacements` decides which single-voice dovetail shifts the woven sinfonia may deploy, and
`weave_complex.certify_complex` is the widening it certifies under -- as every other certified table
does since #0379. Neither was tested nor reached by any test, so a band or apex change could silently
alter which entries dovetail.
"""
from dataclasses import replace
from fractions import Fraction

from common.constants import FULL_MIDI_RANGE
from weave.weave_complex import certify_complex, example_a
from weave.weave_displace import displacements

_DELTAS: tuple[Fraction, ...] = (Fraction(1, 4), Fraction(1, 2), Fraction(3, 4))


def check_certify_complex_unbounds_the_bands_and_clears_the_apex() -> None:
    """The certification contract: every seating band opens to the full MIDI range and the register
    apex is cleared, while the lines, the hard compass and the seating centres are kept."""
    planned = replace(example_a(), apex={0: 80, 1: 70, 2: 60})
    wide = certify_complex(planned)
    assert wide.bands == {v: FULL_MIDI_RANGE for v in range(len(planned.lines))}
    assert wide.apex is None
    assert (wide.lines, wide.compass, wide.centres) == (planned.lines, planned.compass, planned.centres)


def check_the_example_a_dovetail_is_admitted() -> None:
    """Example A's certified dovetail: CS2, the bass register position in the home order, entering a
    crotchet late stays counterpoint-clean (the module's own worked example)."""
    assert (2, Fraction(1, 4)) in displacements(example_a())


def check_the_table_refuses_some_shift_and_keeps_its_walk_order() -> None:
    """REJECT half: a table admitting every candidate is a gate that never refuses. Some shift of
    Example A must be refused, and the survivors come back CHEAPEST TIER first (``weave_gate.cheapest_first``,
    plan_execute.md S7.3.4), each tier in the fixed voice-then-delta order the first-fit walk takes."""
    cx = example_a()
    table = displacements(cx)
    candidates = {(v, d) for v in range(len(cx.lines)) for d in _DELTAS}
    assert set(table) < candidates, table
    cut: int = next((i for i in range(1, len(table)) if table[i] < table[i - 1]), len(table))
    assert list(table[:cut]) == sorted(table[:cut]) and list(table[cut:]) == sorted(table[cut:]), table
