"""The episode carrier's band endpoints come from the PLAN, not from the rendered stream (#0518).

`register_authority.md` S7 rejects realized-feedback seating by name, and the driver was doing it:
the episode's arrival/departure pitches were read back out of `all_notes`. They now come from
`driver_spans.planned_stamp_pitches` -- the entries as `entries_sounding` states them, and each
CADENCE as `render_cadence` stamps it from its own spec. The cadence half is the one #0518's first
build could not state, which left 39% of episodes with no departure at all.
"""

from fractions import Fraction
from types import SimpleNamespace

import pytest

from cadence.cadence_renderer import render_cadence
from common.constants import CADENCE_TEMPLATES_PATH
from common.domain import (
    CadenceSpec,
    DramaturgicArc,
    EntrySpec,
    FormalPlan,
    HarmonicGrid,
    HarmonicSlot,
)
from driver_spans import planned_pitches_before, planned_pitches_within, planned_stamp_pitches

_BAR: Fraction = Fraction(1)
_METRE: tuple[int, int] = (4, 4)
_KEY: str = "C"
# The PAC stamp `_cadence_spec` seats: soprano F4 D4 B3 C4 over bass F3 D3 G3 G3 C4, the octaves
# `cadence_renderer_test` uses for the same template. The pitches are the assertion's point --
# a cadence states an OPENING register, and F4/F3 is it.
_SOPRANO_OPENS: int = 65
_BASS_OPENS: int = 53
_CADENCE_BAR: int = 10


def _grid() -> HarmonicGrid:
    """One plain C-major tonic slot over the whole piece: nothing raised, so the stamp's
    naturals are its sounded pitches and the expected MIDI is stateable here."""
    return HarmonicGrid(slots=(HarmonicSlot(
        start=Fraction(0), end=Fraction(12), local_key=_KEY, function="T", numeral="I",
        root_pc=0, chord_pcs=frozenset({0, 4, 7}), raised_natural_pcs=frozenset(),
        is_dominant_prep=False),))


def _cadence_spec() -> CadenceSpec:
    return CadenceSpec(
        bar=_CADENCE_BAR, cadence_type="PAC", local_key=_KEY, suspension=None, bars=2,
        octaves={0: [4, 4, 3, 4], 1: [3, 3, 3, 3, 4]})


def _plan(*, entries: list[EntrySpec]) -> FormalPlan:
    return FormalPlan(
        genre="test", voice_count=2, total_bars=12, body_bars=10, bar_length=_BAR,
        entries=entries, episodes=[], cadences=[_cadence_spec()],
        arc=DramaturgicArc(climax_bar=1, tension_curve=[0.5] * 12, register_apex={}),
        harmonic_grid=_grid(), coverage_validated=True)


def _brief() -> SimpleNamespace:
    return SimpleNamespace(metre=_METRE)


# ---- the two readers take each voice's OWN note, not the pair's vertical -------------------------

def check_planned_pitches_before_takes_each_voices_own_last() -> None:
    stamped = ((0, Fraction(0), 60), (1, Fraction(0), 48),
               (1, Fraction(1, 2), 50), (0, Fraction(3, 4), 64),
               (0, Fraction(2), 72))
    assert planned_pitches_before(stamped, Fraction(2)) == {0: 64, 1: 50}


def check_planned_pitches_before_omits_a_voice_with_nothing_planned_yet() -> None:
    stamped = ((1, Fraction(1), 48),)
    assert planned_pitches_before(stamped, Fraction(2)) == {1: 48}
    assert planned_pitches_before(stamped, Fraction(1)) == {}


def check_planned_pitches_within_takes_each_voices_own_first() -> None:
    stamped = ((0, Fraction(2), 72), (1, Fraction(2), 48),
               (1, Fraction(5, 2), 50), (0, Fraction(3), 74))
    assert planned_pitches_within(stamped, Fraction(2), Fraction(3)) == {0: 72, 1: 48}


# ---- the CADENCE states its own opening register (#0518's owed half) -----------------------------

def check_planned_stamp_pitches_states_the_cadence_stamp() -> None:
    """The plan's statement of a cadence IS the stamp its own spec renders -- template geometry,
    suspension and grid spelling included, none of which `CadenceSpec.octaves` states alone."""
    stamped = planned_stamp_pitches(plan=_plan(entries=[]), pair=None, brief=_brief(),
                                    scoring=None)
    rendered = render_cadence(spec=_cadence_spec(), metre=_METRE,
                              templates_path=CADENCE_TEMPLATES_PATH,
                              harmonic_grid=_grid(), scoring=None)
    assert stamped == tuple(sorted(((n.voice, n.onset, n.pitch) for n in rendered),
                                   key=lambda row: (row[1], row[0])))


def check_an_episode_running_into_a_cadence_has_a_departure() -> None:
    """The fault blind Bob named: with no planned departure the episode holds whatever register
    the previous entry left it in, and the cadence seam becomes a coin flip. Both voices must be
    stated at the cadence's own opening."""
    stamped = planned_stamp_pitches(plan=_plan(entries=[]), pair=None, brief=_brief(),
                                    scoring=None)
    opening = planned_pitches_within(stamped, Fraction(_CADENCE_BAR - 2),
                                     Fraction(_CADENCE_BAR))
    assert opening == {0: _SOPRANO_OPENS, 1: _BASS_OPENS}


def check_the_statement_carries_no_episode_note() -> None:
    """Episodes are the one adaptive renderer, so nothing they sound may reach the seam: the
    statement is built from the entry and cadence specs alone and covers only their bars."""
    stamped = planned_stamp_pitches(plan=_plan(entries=[]), pair=None, brief=_brief(),
                                    scoring=None)
    assert stamped, "the cadence must state something"
    assert all(Fraction(_CADENCE_BAR - 2) <= onset < Fraction(_CADENCE_BAR)
               for _v, onset, _p in stamped)


# ---- the fixture it must REJECT ------------------------------------------------------------------

def check_entries_without_their_material_are_refused() -> None:
    """A plan with entries but no subject pair cannot state what those entries sound, and there
    is no second source for it -- so it throws rather than quietly stating the cadence alone."""
    entry = EntrySpec(bar=1, local_key=_KEY, lead_voice=0, treatment="statement",
                      register={0: (60, 72), 1: (48, 60)}, delay=None, entry_bars=1,
                      octaves={0: [4], 1: [3]})
    with pytest.raises(AssertionError, match="no subject pair"):
        planned_stamp_pitches(plan=_plan(entries=[entry]), pair=None, brief=_brief(),
                              scoring=None)
