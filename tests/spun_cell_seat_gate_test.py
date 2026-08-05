"""Falsifiable tests for the spun-cell seat gate (finding 0163).

``cell_seats_spans`` predicts, WITHOUT throwing, whether a cell's figure seats in compass on every
spun bar -- the exact twin of the render seat (``_bar_bases`` -> ``_voice_octave``). The
device_schedule Form consults it so ``generate_subject_cell`` returns the top-ranked kopfmotiv whose
cell seats, instead of blindly the first, curing the born-in-compass abort on a narrow figure
compass (a cell whose downward reach is too wide for the figure voice in some key/degree).
"""
import dataclasses
import random
from fractions import Fraction

import pytest

from common.domain import GestureCell
from common.testing.dto_builders import (
    a_brief,
    a_figuration_spec,
    a_grid,
    a_instrument,
    a_scoring,
)
from driver import compose
from figuration.figuration_spun_seat import cell_seats_spans
from subject_generator.spun_cell import generate_subject_cell

_S: Fraction = Fraction(1, 16)
_BAR: Fraction = Fraction(1)

# A cell whose statements run DOWN a diatonic 11th from the anchor (up=0, down=10): the real
# over-reaching shape that aborted seed 1005/1007's seat (finding 0163).
_OVER_REACH: GestureCell = GestureCell(intervals=(-4, -2, -4), durations=(_S, _S, _S, _S))
# A compact cell (up=0, down=1): seats on the narrowest figure compass.
_COMPACT: GestureCell = GestureCell(intervals=(-1, 1), durations=(_S, _S, _S))


def _narrow_fig_scoring():
    """A scoring whose figure voice (0, soprano-led) is a NARROW one-octave compass [53, 65] --
    the compass on which the real crash bit (finding 0163)."""
    return a_scoring(assignments={
        0: a_instrument(name="rh", sounding_low=53, sounding_high=65),
        1: a_instrument(name="lh", sounding_low=29, sounding_high=65),
    })


def _spun_span(cell: GestureCell):
    """A one-bar soprano-led spun span carrying *cell* (so the figure rides voice 0)."""
    return dataclasses.replace(
        a_figuration_spec(start_bar=1, bars=1, lead_role="soprano"), spun_cell=cell)


def check_over_reaching_cell_is_rejected_on_a_narrow_compass():
    """A down=10 cell cannot be born on a one-octave figure compass -- the gate is False.
    Falsifiable: a gate that ignored the down-reach (or always returned True) would pass this
    over-reaching cell, and render would then abort in ``_voice_octave``."""
    ok = cell_seats_spans(
        cell=_OVER_REACH, figurations=[_spun_span(_OVER_REACH)], harmonic_grid=a_grid(),
        scoring=_narrow_fig_scoring(), bar_length=_BAR)
    assert ok is False, "a down=10 cell cannot seat on a one-octave figure compass"


def check_compact_cell_seats_on_the_same_narrow_compass():
    """A compact cell (down=1) DOES seat on the same narrow compass -- the gate is not vacuously
    False. Falsifiable: a gate that rejected everything would fail this."""
    ok = cell_seats_spans(
        cell=_COMPACT, figurations=[_spun_span(_COMPACT)], harmonic_grid=a_grid(),
        scoring=_narrow_fig_scoring(), bar_length=_BAR)
    assert ok is True, "a down=1 cell seats comfortably on a one-octave figure compass"


def check_a_cell_less_span_is_skipped_by_the_gate():
    """A spec with no ``spun_cell`` (a pedal block, a cadence frame) does not use this seat and
    is ignored: with only a cell-less span present, even an over-reaching cell passes vacuously.
    Falsifiable: a gate that seat-checked cell-less specs would reject here."""
    cell_less = a_figuration_spec(start_bar=1, bars=1)             # spun_cell defaults to None
    ok = cell_seats_spans(
        cell=_OVER_REACH, figurations=[cell_less], harmonic_grid=a_grid(),
        scoring=_narrow_fig_scoring(), bar_length=_BAR)
    assert ok is True, "with no spun span to seat, the gate has nothing to reject"


def check_seats_none_and_an_accept_all_gate_return_the_same_cell():
    """The gate is a pure FILTER over the ranked candidates, not a re-rank: ``seats=None`` and a
    gate that accepts everything both return the top-ranked cell. Falsifiable: a selection that
    reordered candidates would return different cells."""
    brief = a_brief(genre="prelude_fortspinnung", composition_model="device_schedule", seed=1007)
    top = generate_subject_cell(brief=brief, rng=random.Random(1007))
    accepted = generate_subject_cell(brief=brief, rng=random.Random(1007), seats=lambda c: True)
    assert accepted == top


def check_no_seatable_candidate_asserts_with_a_fix_message():
    """If the gate rejects EVERY candidate, ``generate_subject_cell`` asserts (never a silent
    over-reaching fallback, L021) with a message naming the fix. Falsifiable: a fallback-y draw
    would return an unseatable cell instead of raising."""
    brief = a_brief(genre="prelude_fortspinnung", composition_model="device_schedule", seed=1000)
    with pytest.raises(AssertionError, match="seatable spun cell"):
        generate_subject_cell(brief=brief, rng=random.Random(1000), seats=lambda c: False)


def check_previously_crashing_seed_now_composes():
    """Seed 1007 in C aborted the born-in-compass seat before finding 0163 (its top-ranked
    kopfmotiv reaches a diatonic 11th below the anchor, unseatable on the figure compass); the
    draw now picks a seatable cell, so the piece composes and every note passes the render range
    guard. Falsifiable: reverting the seat gate reinstates the AssertionError from
    ``_voice_octave``."""
    result = compose(
        brief_dict={"genre": "prelude_fortspinnung", "seed": 1007, "home_key": "C"},
        output_dir=None, total_bars=None, trace=False, humanise_profile=None)
    assert result.notes, "the piece must produce notes"
