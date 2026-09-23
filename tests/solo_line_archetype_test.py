"""S9's gate: a realised form is one of the genre's two shapes, whole, and not an average of them.

Operator ruling 2026-09-20: *"the genre has N coherent form-archetypes, draw one and realise it"*,
after the band approach produced a piece worse than the simpler thing before it.

The check that carries the argument is `check_the_two_archetypes_do_not_overlap_in_bars_per_phase`.
The band this replaces was `[5.25, 8.8]` over a quantity whose observations are 5.20 / 5.25 / 5.25
and 8.80 / 9.45 / 10.11 -- bimodal, with no prelude in the interior. If the realiser's own output
filled that interior it would have reinvented the fault, so the test asserts the gap survives
generation. Nothing else in the suite would catch that.
"""
from __future__ import annotations

import random

import pytest

from common.domain_archetype import (CLOSE, HOME_SPIN, OPENING, PEDAL, SEQUENCE, TRAVEL_SPIN,
                                     Archetype)
from composition_model.solo_line_archetype import realise
from composition_model.solo_line_archetype_grammar import load_archetypes

_SLICE = "cello_prelude"
_SEEDS = range(200, 300)
# The gap in the family's own bars-per-phase: 5.25 to 8.80, holding no prelude.
_VOID = (5.25, 8.80)


@pytest.fixture(scope="module")
def archetypes() -> tuple[Archetype, ...]:
    return load_archetypes(slice_name=_SLICE)


def _layouts(archetype: Archetype):
    return [realise(rng=random.Random(seed), archetype=archetype) for seed in _SEEDS]


# ------------------------------------------------------------------------------------------------
# the shapes themselves

def check_the_genre_has_exactly_the_two_measured_forms(archetypes) -> None:
    """Two, each attested twice. A third would be composition, not measurement."""
    assert [a.name for a in archetypes] == ["sequential", "spun"]
    assert all(a.attested_by == 2 for a in archetypes)
    spun = next(a for a in archetypes if a.name == "spun")
    sequential = next(a for a in archetypes if a.name == "sequential")
    assert spun.sequences == 0 and sequential.sequences == 4
    assert spun.phase_bars == (5.25, 5.25), "spun's two members sit on one phase length"
    assert sequential.phase_bars == (8.8, 10.111)
    assert spun.device == TRAVEL_SPIN and sequential.device == SEQUENCE


# ------------------------------------------------------------------------------------------------
# what every realisation obeys

def check_the_phases_tile_the_piece(archetypes) -> None:
    """No gap, no overlap, opening at bar 1, and the length is the sum of the phases."""
    for archetype in archetypes:
        for layout in _layouts(archetype):
            assert layout.phases[0].first_bar == 1
            assert layout.bars == sum(p.last_bar - p.first_bar + 1 for p in layout.phases)
            assert all(a.last_bar + 1 == b.first_bar
                       for a, b in zip(layout.phases, layout.phases[1:]))


def check_the_opening_and_the_close_are_positional(archetypes) -> None:
    """S3.1's law, re-asserted on generated output rather than trusted from the draw."""
    for archetype in archetypes:
        for layout in _layouts(archetype):
            kinds = [p.kind for p in layout.phases]
            assert kinds[0] == OPENING and kinds[-1] == CLOSE
            assert OPENING not in kinds[1:] and CLOSE not in kinds[:-1]


def check_the_piece_travels_then_comes_home(archetypes) -> None:
    """Every travelling spin precedes every home spin -- 4/4 in the family, and enforced here."""
    for archetype in archetypes:
        for layout in _layouts(archetype):
            kinds = [p.kind for p in layout.phases]
            travel = [i for i, k in enumerate(kinds) if k == TRAVEL_SPIN]
            home = [i for i, k in enumerate(kinds) if k == HOME_SPIN]
            assert not travel or not home or max(travel) < min(home), kinds


def check_the_interior_opens_on_the_archetypes_own_device(archetypes) -> None:
    """A sequential piece starts sequencing at once; a spun one starts spinning."""
    for archetype in archetypes:
        for layout in _layouts(archetype):
            kinds = [p.kind for p in layout.phases]
            if archetype.device in kinds[1:-1]:
                assert kinds[1] == archetype.device, kinds


def check_the_sequence_count_is_exact_and_never_a_share(archetypes) -> None:
    """Four or none. The family writes no prelude with one, two or three."""
    for archetype in archetypes:
        for layout in _layouts(archetype):
            assert sum(1 for p in layout.phases if p.kind == SEQUENCE) == archetype.sequences


def check_only_the_measured_kinds_appear(archetypes) -> None:
    for archetype in archetypes:
        allowed = {OPENING, CLOSE} | {kind for kind, _count in archetype.interior}
        for layout in _layouts(archetype):
            assert {p.kind for p in layout.phases} <= allowed


def check_the_draw_is_deterministic_in_its_seed(archetypes) -> None:
    for archetype in archetypes:
        first = realise(rng=random.Random(42), archetype=archetype)
        assert first == realise(rng=random.Random(42), archetype=archetype)


# ------------------------------------------------------------------------------------------------
# the fault this design exists to avoid

def check_the_two_archetypes_do_not_overlap_in_bars_per_phase(archetypes) -> None:
    """The realised forms must stay out of the void the old band drew from.

    This is the whole argument for archetypes in one assertion. `bars_per_phase` is bimodal in the
    family with nothing between 5.25 and 8.80; a generator that filled that interior would have
    reinvented the fault that made the band approach produce pieces nobody wanted."""
    ranges = {}
    for archetype in archetypes:
        seen = [layout.bars / len(layout.phases) for layout in _layouts(archetype)]
        ranges[archetype.name] = (min(seen), max(seen))
    assert ranges["spun"][1] < _VOID[1], (
        f"spun realises up to {ranges['spun'][1]:.2f} bars a phase, inside the family's empty gap")
    assert ranges["sequential"][0] > _VOID[0], (
        f"sequential realises down to {ranges['sequential'][0]:.2f}, inside the empty gap")
    assert ranges["spun"][1] < ranges["sequential"][0], (
        f"the two archetypes overlap: {ranges} -- they are supposed to be different clothes")


def check_a_realised_length_stays_near_what_the_family_wrote(archetypes) -> None:
    """Bach's four complete preludes run 42 to 91 bars; a generated one should not be absurd."""
    for archetype in archetypes:
        lengths = [layout.bars for layout in _layouts(archetype)]
        assert 30 <= min(lengths) and max(lengths) <= 130, (
            f"{archetype.name} realises {min(lengths)}-{max(lengths)} bars")


# ------------------------------------------------------------------------------------------------
# what is refused

def check_a_form_with_no_interior_is_refused() -> None:
    """Two phases is an opening and a close with no piece between them."""
    with pytest.raises(AssertionError, match="has no interior"):
        Archetype(name="x", attested_by=1, phase_count=(2, 4), phase_bars=(5.0, 5.0), sequences=0,
                  closes_over="V", interior=((TRAVEL_SPIN, 1),), opening_lengths=((4, 1),),
                  interior_lengths=((4, 1),), close_lengths=((4, 1),))


def check_more_sequences_than_interior_slots_is_refused() -> None:
    """A shape that cannot hold its own device count is not a shape."""
    with pytest.raises(AssertionError, match="cannot fit"):
        Archetype(name="x", attested_by=1, phase_count=(4, 6), phase_bars=(5.0, 5.0), sequences=4,
                  closes_over="V", interior=((SEQUENCE, 4),), opening_lengths=((4, 1),), interior_lengths=((4, 1),),
                  close_lengths=((4, 1),))


def check_an_empty_length_pool_is_refused() -> None:
    with pytest.raises(AssertionError, match="length pool"):
        Archetype(name="x", attested_by=1, phase_count=(4, 6), phase_bars=(5.0, 5.0), sequences=0,
                  closes_over="I", interior=((PEDAL, 1),), opening_lengths=(), interior_lengths=((4, 1),),
                  close_lengths=((4, 1),))


def check_a_close_standing_on_no_pedal_degree_is_refused() -> None:
    """S9.4 rule 4 is only usable if the degree is one a pedal can stand on: `solo_line_rules_pedals`
    reads it straight into the block the apex sings over, so a phase name the mine could not reduce
    must stop here and not arrive as a pitch class nobody can seat."""
    with pytest.raises(AssertionError, match="not a pedal degree"):
        Archetype(name="x", attested_by=1, phase_count=(4, 6), phase_bars=(5.0, 5.0), sequences=0,
                  closes_over="iv", interior=((PEDAL, 1),), opening_lengths=((4, 1),),
                  interior_lengths=((4, 1),), close_lengths=((4, 1),))


@pytest.mark.parametrize("archetype, degree", [("spun", "V"), ("sequential", "I")])
def check_each_archetype_carries_the_pedal_its_close_stands_on(archetypes, archetype: str,
                                                               degree: str) -> None:
    """The promoted value, read off the closing phase's own name: BWV 1007 and 1008 end
    `dominant_pedal_to_close`, BWV 1009 and 1010 `tonic_pedal_close`. It is what decides whether the
    closing block is also the home-dominant one, so it is asserted and not merely loaded."""
    found = next(a for a in archetypes if a.name == archetype)
    assert found.closes_over == degree
