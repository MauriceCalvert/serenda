"""Fixtures for the weave's ALTERATION channel (`weave.weave_alteration`, finding #0411).

The planner stamps `HarmonicSlot.raised_natural_pcs` -- "the only alteration channel" -- on every
slot, and until now no module under `src/weave/` read it: the woven body minted the natural scale
of its station key and stopped, so a planned applied dominant never sounded its leading tone and
four measured sinfonias covered 8-10 distinct pitch classes against Bach's 11-12.

Every check here must be able to FAIL. The reject halves: a block with no grid and a block whose
covered warrants are all empty must come back with EVERY pitch unchanged (so the positive half is
that a real warrant actually MOVES a pitch); a note whose pitch class the slot does not warrant
must stay natural INSIDE a warranting slot; an onset the grid does not cover must assert rather
than default to no alteration. The last two checks are named for the OUTPUT of the change -- the
woven SURFACE that `weave_itinerary` assembles -- not for this module's vocabulary.
"""
from fractions import Fraction

import pytest

from common.domain import EntrySpec, HarmonicGrid, HarmonicSlot
from weave.weave_alteration import sounded
from weave.weave_complex import example_a
from weave.weave_note import Placed
from weave.weaver_search import weave_itinerary

_BAR: Fraction = Fraction(1)
_SIXTEENTH: Fraction = Fraction(1, 16)
# Example A is in A minor: pc 7 is its natural seventh (G), pc 8 its leading tone (G#).
_NATURAL_SEVENTH_PC: int = 7
_LEADING_TONE_PC: int = 8
# The window the warranting fixtures put the dominant in: Example A's bars 6-9 (0-based onsets).
_V_FROM: Fraction = 5 * _BAR
_V_TO: Fraction = 9 * _BAR


def _slot(start: Fraction, end: Fraction, raised: frozenset[int]) -> HarmonicSlot:
    """An A-minor slot: the tonic triad with no warrant, or the true dominant, which raises G."""
    dominant: bool = bool(raised)
    return HarmonicSlot(
        start=start, end=end, local_key="Am", function="D" if dominant else "T",
        numeral="V" if dominant else "i", root_pc=4 if dominant else 9,
        chord_pcs=frozenset({4, 8, 11}) if dominant else frozenset({9, 0, 4}),
        raised_natural_pcs=raised, is_dominant_prep=False)


def _grid(*, warranted: bool) -> HarmonicGrid:
    """Twelve bars of A minor, every slot the tonic -- except, when ``warranted``, bars 6-9, which
    are the true dominant and warrant the raised seventh. The local key never leaves the home key,
    so the STATION KEY is inert in both and the only thing under test is the alteration."""
    raised: frozenset[int] = frozenset({_NATURAL_SEVENTH_PC})
    return HarmonicGrid(slots=tuple(
        _slot(b * _BAR, (b + 1) * _BAR,
              raised if warranted and _V_FROM <= b * _BAR < _V_TO else frozenset())
        for b in range(12)))


def _note(pitch: int, onset: Fraction, voice: int = 0) -> Placed:
    return Placed(pitch=pitch, onset=onset, duration=_SIXTEENTH, voice=voice, degree=7,
                  role="S", prov=f"fix.v{voice}@{onset}", local_key="Am")


# G4 and A4 inside the warranted window, in two voices, deliberately NOT in onset order.
_BLOCK: list[Placed] = [
    _note(67, _V_FROM + Fraction(1, 4), voice=1),
    _note(55, _V_FROM, voice=1),
    _note(69, _V_FROM, voice=0),
    _note(67, _V_FROM + Fraction(1, 2), voice=0),
]


def check_no_grid_leaves_the_block_untouched() -> None:
    """REJECT half. The frame/prototype and demonstration paths carry no plan, so they must be
    byte-identical -- returned by object, not merely equal."""
    assert sounded(block=_BLOCK, grid=None) is _BLOCK


def check_an_empty_block_is_returned_as_it_came() -> None:
    empty: list[Placed] = []
    assert sounded(block=empty, grid=_grid(warranted=True)) is empty


def check_a_grid_that_warrants_nothing_leaves_every_pitch_untouched() -> None:
    """REJECT half, and the additive claim in one line: a plan whose slots raise nothing sounds
    exactly what the station key minted. If this ever fails, the change is not additive."""
    assert [p.pitch for p in sounded(block=_BLOCK, grid=_grid(warranted=False))] == [
        p.pitch for p in _BLOCK]


def check_a_warranted_natural_sounds_a_semitone_higher() -> None:
    """The mechanism: inside a slot that raises the natural seventh, every G sounds G#."""
    out: list[Placed] = sounded(block=_BLOCK, grid=_grid(warranted=True))
    assert [p.pitch for p in out] == [68, 56, 69, 68], [p.pitch for p in out]


def check_a_pitch_class_the_slot_does_not_warrant_stays_natural() -> None:
    """REJECT half of the mechanism: the raise is per PITCH CLASS from the slot's own warrant, not
    a blanket sharpening. The A (pc 9) inside the dominant slot is untouched."""
    out: list[Placed] = sounded(block=_BLOCK, grid=_grid(warranted=True))
    assert [p.pitch for p in out if p.pitch % 12 == 9] == [69]


def check_only_the_pitch_moves_and_the_block_keeps_its_order() -> None:
    """A raise is a PITCH. Onset, duration, voice, degree, role, provenance and the minting key are
    the block's own, and the returned list is in the block's order, not sorted."""
    out: list[Placed] = sounded(block=_BLOCK, grid=_grid(warranted=True))
    assert [(p.onset, p.duration, p.voice, p.degree, p.role, p.prov, p.local_key) for p in out] == [
        (p.onset, p.duration, p.voice, p.degree, p.role, p.prov, p.local_key) for p in _BLOCK]


def check_an_onset_the_grid_does_not_cover_is_refused() -> None:
    """REJECT half: an alteration is never guessed. A note past the grid asserts rather than
    quietly sounding natural -- a silent natural is exactly the fault #0411 names."""
    with pytest.raises(AssertionError):
        sounded(block=[_note(67, 20 * _BAR)], grid=_grid(warranted=True))


# ---------------------------------------------------------------- the woven SURFACE

def _entry(bar: int, lead_voice: int) -> EntrySpec:
    return EntrySpec(bar=bar, local_key="Am", lead_voice=lead_voice, treatment="statement",
                     register={}, delay=None, entry_bars=1, octaves={})


_ITINERARY: list[EntrySpec] = [_entry(1, 0), _entry(2, 1), _entry(3, 2), _entry(4, 0), _entry(7, 1)]
_BODY_BARS: int = 9


def _woven(grid: HarmonicGrid | None) -> list[Placed]:
    surface = weave_itinerary(cx=example_a(), entries=_ITINERARY, body_bars=_BODY_BARS, grid=grid)
    assert surface is not None, "Example A's itinerary must assemble"
    return surface


def check_the_woven_surface_is_unchanged_when_the_plan_warrants_nothing() -> None:
    """REJECT half at the OUTPUT: a plan in the home key that raises nothing weaves the same
    surface, note for note, as no plan at all."""
    assert [(p.pitch, p.onset, p.voice) for p in _woven(_grid(warranted=False))] == [
        (p.pitch, p.onset, p.voice) for p in _woven(None)]


def check_the_woven_surface_sounds_the_warranted_leading_tone() -> None:
    """The OUTPUT this change exists for: over the warranted bars the woven body sounds A minor's
    leading tone, which the same itinerary on an unwarranted plan cannot sound at all, and sounds
    the natural seventh strictly less often.

    Strictly less often, not never: `spell_lines` keeps the engine's melodic-minor discipline, so a
    raise that would leave an augmented second against a natural sixth reverts
    (`_revert_augmented_seconds`). Asserting "no natural seventh" would be asserting against the
    canonical raise component, which is precisely what this change declines to duplicate (A007)."""
    def at(surface: list[Placed], pc: int) -> int:
        return sum(1 for p in surface if _V_FROM <= p.onset < _V_TO and p.pitch % 12 == pc)
    natural: list[Placed] = _woven(_grid(warranted=False))
    raised: list[Placed] = _woven(_grid(warranted=True))
    assert at(natural, _LEADING_TONE_PC) == 0, "the unwarranted plan cannot sound a leading tone"
    assert at(raised, _LEADING_TONE_PC) > 0, "the warranted plan must sound it"
    assert at(raised, _NATURAL_SEVENTH_PC) < at(natural, _NATURAL_SEVENTH_PC), (
        at(raised, _NATURAL_SEVENTH_PC), at(natural, _NATURAL_SEVENTH_PC))
