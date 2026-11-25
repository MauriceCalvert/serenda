"""The phrased span schedule and its parse (canon_engine.md section 11.14).

Pure -- no solve, no compose. The fixture is canon_017's own plan: a 31-bar body in 4/4 over the
journey Gm@1, Bb@10, Gm@27, under a 2-bar subject. Falsifiable: the parse ships the blocks it must
refuse, and the schedule the phrase it cannot fit.
"""

import random
from fractions import Fraction
from types import SimpleNamespace

import pytest

from canon.canon_phrase_plan import phrase_lengths, phrase_schedule
from canon.canon_schedule import key_spans
from canon.canon_span_lines import _degree, _steps
from canon.canon_spec_phrasing import phrasing_from_block
from common.domain_canon_phrasing import CanonPhrasing

_PHRASING = CanonPhrasing(phrase_bars=6, stable_degrees=(1, 3, 5), cadence_hold=Fraction(1, 2),
                          entry_reach=2, register_home=0, register_away=2, register_climax=4)
_BLOCK = {"phrase_bars": 6, "stable_degrees": [1, 3, 5], "cadence_hold": "1/2",
          "entry_reach": 2, "register": {"home": 0, "away": 2, "climax": 4}}
_BAR = Fraction(1)
_FAMILIES = ("head", "head", "tail", "seq")


def _schedule(*, journey: list[tuple[int, str]], bars: int, subject_bars: int = 2):
    keys = key_spans(key_journey=journey, body_end=bars * _BAR, bar_length=_BAR)
    return phrase_schedule(keys=keys, phrasing=_PHRASING, subject_total=subject_bars * _BAR,
                           body_end=bars * _BAR, bar_length=_BAR, families=_FAMILIES,
                           rng=random.Random(7))


def check_phrase_lengths_are_even_and_never_empty():
    assert phrase_lengths(bars=9, phrase_bars=6) == (5, 4)
    assert phrase_lengths(bars=17, phrase_bars=6) == (6, 6, 5)
    assert phrase_lengths(bars=5, phrase_bars=6) == (5,)
    assert phrase_lengths(bars=2, phrase_bars=6) == (2,)


def check_canon_017_plan_restates_the_subject_and_cadences_every_phrase():
    slots = _schedule(journey=[(1, "Gm"), (10, "Bb"), (27, "Gm")], bars=31)
    cadence_bars = [int(s.start) + 1 for s in slots if s.role == "cadence"]
    subject_bars = [int(s.start) + 1 for s in slots if s.role == "subject"]
    assert cadence_bars == [5, 9, 15, 21, 26], (
        f"every phrase but the last closes on its own last bar: {cadence_bars}")
    assert subject_bars == [10, 27], f"the subject returns at each later key arrival: {subject_bars}"
    assert all(s.end - s.start == _BAR for s in slots if s.role == "cadence")


def check_register_follows_the_formal_role_and_peaks_before_the_return():
    slots = _schedule(journey=[(1, "Gm"), (10, "Bb"), (27, "Gm")], bars=31)
    by_bar = {int(s.start) + 1: s.target_pl for s in slots}
    assert by_bar[3] == 0 and by_bar[27] == 0, "the first and last stations sit at home"
    assert by_bar[10] == 2 and by_bar[16] == 2, "the middle station sits away"
    assert by_bar[22] == 4 and by_bar[26] == 4, "the middle's last phrase is the climax"


def check_a_head_phrase_enters_on_a_head_role_then_seq():
    slots = _schedule(journey=[(1, "Gm"), (10, "Bb"), (27, "Gm")], bars=31)
    after_cadence = [i + 1 for i, s in enumerate(slots[:-1]) if s.role == "cadence"]
    interior = [i for i in after_cadence if slots[i].role != "subject"]
    assert [int(slots[i].start) + 1 for i in interior] == [6, 16, 22], (
        f"the interior phrases enter at bars 6, 16 and 22: {[slots[i].start for i in interior]}")
    assert all(slots[i].role == "head" and slots[i].family == "head" for i in interior)
    assert all(slots[i + 1].family == "seq" and not slots[i + 1].role for i in interior), (
        "the span after a phrase entry spins it, and is placed by step")
    opening = slots[0]
    assert opening.start == 2 and opening.family == "seq" and not opening.role, (
        "the opening subject is spun at once")


def check_schedule_tiles_the_body():
    slots = _schedule(journey=[(1, "Gm"), (10, "Bb"), (27, "Gm")], bars=31)
    assert slots[0].start == 2 and slots[-1].end == 31
    assert all(a.end == b.start for a, b in zip(slots, slots[1:]))


def check_schedule_refuses_a_phrase_too_short_for_subject_and_cadence():
    with pytest.raises(AssertionError):
        _schedule(journey=[(1, "C"), (4, "G"), (6, "C")], bars=10)


def _entry_ctx():
    """The three facts the entry reading uses: the home key, the phrasing and the drawn steps."""
    return SimpleNamespace(key="Gm", spec=SimpleNamespace(phrasing=_PHRASING), steps=(-2, -1, 1, 2))


def check_a_station_degree_is_counted_from_its_own_tonic():
    """A B-flat station over G minor keeps the home lattice, so home degree 3 is its tonic. The
    first build read home degree 1 (G) as the station's tonic and restated the subject in G minor."""
    gen = SimpleNamespace(degrees=[1], pitch_levels=[0])
    bb = SimpleNamespace(key="Bb")
    gm = SimpleNamespace(key="Gm")
    assert _degree(ctx=_entry_ctx(), gen=gen, span=bb, pl=2) == 1, "B-flat is B-flat's degree 1"
    assert _degree(ctx=_entry_ctx(), gen=gen, span=bb, pl=0) != 1, "G is not B-flat's tonic"
    assert _degree(ctx=_entry_ctx(), gen=gen, span=gm, pl=0) == 1


def check_a_subject_return_enters_on_the_local_tonic_nearest_its_target():
    gen = SimpleNamespace(degrees=[1], pitch_levels=[-1])
    span = SimpleNamespace(key="Bb", role="subject")
    steps = _steps(ctx=_entry_ctx(), gen=gen, span=span, target=2)
    assert [s + gen.pitch_levels[-1] for s in steps] == [2, -5], (
        f"the return enters on B-flat at the target's octave, then the octave below: {steps}")


def check_a_head_entry_takes_a_local_triad_degree_nearest_its_target():
    gen = SimpleNamespace(degrees=[1], pitch_levels=[0])
    span = SimpleNamespace(key="Bb", role="head")
    entries = [s for s in _steps(ctx=_entry_ctx(), gen=gen, span=span, target=4)]
    assert entries == [4, 2, 6], (
        f"in B-flat the triad is home levels 2, 4 and 6 (B-flat, D, F); nearest 4 first: {entries}")
    drawn = SimpleNamespace(key="Bb", role="")
    assert _steps(ctx=_entry_ctx(), gen=gen, span=drawn, target=4) == (-2, -1, 1, 2), (
        "a drawn span keeps moving by step")


def check_parse_reads_the_preset_block():
    assert phrasing_from_block(_BLOCK) == _PHRASING
    assert phrasing_from_block(None) is None


@pytest.mark.parametrize("block", [
    {k: v for k, v in _BLOCK.items() if k != "register"},          # a key missing
    {**_BLOCK, "cadence_hold": 0.5},                               # not an 'a/b' fraction
    {**_BLOCK, "phrase_bars": 2},                                  # too short for a phrase
    {**_BLOCK, "stable_degrees": [8]},                             # not a degree
    {**_BLOCK, "entry_reach": 7},                                  # an octave or more
    {**_BLOCK, "extra": 1},                                        # an unknown key
    {**_BLOCK, "register": {"home": 0, "away": 2}},                # a register role missing
])
def check_parse_refuses_a_malformed_block(block: dict):
    with pytest.raises(AssertionError):
        phrasing_from_block(block)
