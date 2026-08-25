"""Stage 1 of the canonical root-statement fix (docs/Tier3_Design/root_pin.md): the per-slot
``RootPin`` and its planner.

The pins are additive here -- computed and validated, not yet consumed -- so the checks are on
the COMMITMENT (which voice, which onset, which pitch class) and, per CLAUDE.md, every check ships
beside a fixture the planner or the type MUST reject: a malformed pin, a root the chord does not
contain, an empty grid.
"""
from fractions import Fraction

import pytest

from common.domain import RootPin
from common.domain_harmony import HarmonicGrid
from common.testing.dto_builders import a_grid, a_scoring, a_slot
from planner.root_pin import plan_root_pins


def check_low_voice_carries_the_root() -> None:
    """The pin's voice is the register bass -- the lowest seat (index 1 of a two-voice
    keyboard scoring), the bare-octave-safe carrier."""
    pins = plan_root_pins(grid=a_grid(), scoring=a_scoring())
    assert len(pins) == 1
    assert pins[0].voice == 1


def check_pin_anchors_on_the_slot_onset_and_root() -> None:
    """Each pin carries its slot's own onset and root pitch class."""
    slot = a_slot(start=Fraction(3), end=Fraction(4), root_pc=0)
    (pin,) = plan_root_pins(grid=a_grid(slots=(slot,)), scoring=a_scoring())
    assert pin.onset == Fraction(3)
    assert pin.root_pc == 0


def check_one_pin_per_slot_each_its_own_root() -> None:
    """A multi-slot grid yields one pin per slot, each anchored on that slot's root and onset --
    a moving harmony is pinned chord by chord, not once for the bar."""
    tonic = a_slot(start=Fraction(0), end=Fraction(1), root_pc=0, chord_pcs=frozenset({0, 4, 7}))
    dominant = a_slot(
        start=Fraction(1), end=Fraction(2), function="D", numeral="V",
        root_pc=7, chord_pcs=frozenset({7, 11, 2}),
    )
    pins = plan_root_pins(grid=a_grid(slots=(tonic, dominant)), scoring=a_scoring())
    assert [(p.onset, p.root_pc) for p in pins] == [(Fraction(0), 0), (Fraction(1), 7)]


def check_root_absent_from_the_chord_is_rejected() -> None:
    """REJECT: a slot whose root_pc is not among its own chord_pcs is a malformed plan -- the pin
    cannot commit to a root the chord never sounds, so the planner throws rather than emit it."""
    rootless = a_slot(root_pc=2, chord_pcs=frozenset({0, 4, 7}))
    with pytest.raises(AssertionError, match="root must be a chord tone"):
        plan_root_pins(grid=a_grid(slots=(rootless,)), scoring=a_scoring())


def check_empty_grid_is_rejected() -> None:
    """REJECT: an empty grid is an upstream planner bug, not a piece with no harmony."""
    with pytest.raises(AssertionError, match="at least one slot"):
        plan_root_pins(grid=HarmonicGrid(slots=()), scoring=a_scoring())


def check_a_pitch_class_out_of_range_is_rejected() -> None:
    """REJECT: root_pc is a chromatic pitch class in [0, 12) -- a MIDI note (60) or a degree slips
    through only if the type does not guard it."""
    with pytest.raises(AssertionError, match="pitch class in"):
        RootPin(voice=1, onset=Fraction(0), root_pc=60)


def check_a_negative_voice_is_rejected() -> None:
    """REJECT: a pin names a seated voice index, never a sentinel."""
    with pytest.raises(AssertionError, match="seated voice index"):
        RootPin(voice=-1, onset=Fraction(0), root_pc=0)
