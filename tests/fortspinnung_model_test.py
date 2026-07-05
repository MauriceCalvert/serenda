"""FortspinnungModel registry-wrapper tests (prelude_refactor_plan.md 1a.1).

The wrapper routes the fortspinnung tower through compose(); these pin that it
changes NO composed note (the body notes serialise byte-for-byte identically to
the tower's own compose_full_prelude events -- the byte-identity anchor), that
the plan is well-formed (zero SHARED cadences, a figuration tiling, a contiguous
modulating grid), that the derived degrees are in range, and that the coverage
invalidator is falsifiable (a gap raises).
"""

import pytest

from common.domain import FigurationSpec
from composition_model.fortspinnung_sections import validate_fortspinnung_invariants
from figuration.fortspinnung.audition import events_to_midi_bytes
from figuration.fortspinnung.events import PeriodEvent
from figuration.fortspinnung.full_prelude import compose_full_prelude
from figuration.fortspinnung.keys import Key
from fortspinnung_compose import compose_fortspinnung
from theory.grid_harmony import slot_at


def _compose_C():
    return compose_fortspinnung(
        home_key="C", seed=42, output_dir=None, trace=False, humanise_profile=None,
    )


def check_fortspinnung_body_notes_match_the_tower() -> None:
    """The composed body notes, serialised through the audition MIDI writer, are
    byte-identical to the tower's own compose_full_prelude events: routing through
    compose() changes no note (the 1a.1 byte-identity guarantee)."""
    result = _compose_C()
    composed: bytes = events_to_midi_bytes([
        PeriodEvent(onset=n.onset, duration=n.duration, midi=n.pitch, voice=n.voice)
        for n in result.notes
    ])
    tower_events, _plan, _head, _end = compose_full_prelude(
        home=Key(0, "major"), voiced=False, bass_climax=True)
    assert composed == events_to_midi_bytes(tower_events), (
        "the wrapper's composed notes differ from the tower's prelude byte-for-byte"
    )


def check_fortspinnung_plan_has_no_shared_cadence_and_tiles_the_bars() -> None:
    """The tour's own close is the single PAC, so the plan takes zero shared
    cadences; the figuration tiling covers every bar; the piece is two-voice."""
    result = _compose_C()
    assert result.plan.cadences == [], "fortspinnung takes no SHARED cadence"
    assert not result.plan.entries and not result.plan.episodes
    assert result.plan.figurations, "the section tiling is empty"
    covered = sorted(
        b for fg in result.plan.figurations
        for b in range(fg.start_bar, fg.start_bar + fg.bars)
    )
    assert covered == list(range(1, result.plan.total_bars + 1)), (
        f"figuration tiling {covered} does not cover 1..{result.plan.total_bars}"
    )
    assert {n.voice for n in result.notes} == {0, 1}


def check_fortspinnung_grid_covers_every_note_and_degrees_are_diatonic() -> None:
    """Every note onset is covered by the modulating grid, and every derived
    degree is a real 1..7 diatonic degree."""
    result = _compose_C()
    grid = result.plan.harmonic_grid
    for n in result.notes:
        slot_at(grid=grid, onset=n.onset)          # asserts coverage
        assert 1 <= n.degree <= 7, f"note at {n.onset} has degree {n.degree}"


def check_fortspinnung_coverage_invariant_rejects_a_gap() -> None:
    """The coverage invariant is falsifiable: a figuration tiling with a hole
    raises (the validator is not vacuous)."""
    holed = [
        FigurationSpec(start_bar=1, bars=2, from_key="C", lead_voice=0, progression=(1, 1)),
        FigurationSpec(start_bar=4, bars=1, from_key="C", lead_voice=0, progression=(1,)),
    ]
    with pytest.raises(ValueError):
        validate_fortspinnung_invariants(holed, total_bars=4)
