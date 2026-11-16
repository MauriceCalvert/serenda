"""The arch prelude's KEY JOURNEY (`composition_model.phase_bank_journey`, harmonic_journey_spine.md S9): the
planned journey travelled by the SPIN alone, each arrival opening on its own tonic after its own applied dominant.

Must-reject first (E007): a slice that ships no journey is refused; a HEAD or a pedal that leaves home is refused by
the phase bank; a seam whose incoming key cannot be named in the outgoing one gets no dominant, and its spans are
left untouched. E008: no comparison with past output.
"""
from types import SimpleNamespace

import pytest

from common.constants_phase_bank_arch import DOMINANT_PEDAL_BARS, HEAD_BARS, STATIONS_SPIN, TONIC_PEDAL_BARS
from composition_model.prelude_arch import _phase_spans, _phase_turns, _spun_span
from composition_model.phase_bank_journey import (
    arch_key_journey,
    arrival_dominants,
    key_at,
    spin_progressions,
    spin_turns,
)
from planner.owner_clock import OwnerParts

_BODY: int = 32
_PARTS = OwnerParts(rotation=(0, 1), pedal=0, develop=0, spin=0, migration=1)


def _brief(key: str = "C", seed: int = 1000, schedule_type: str = "preludes") -> SimpleNamespace:
    return SimpleNamespace(schedule_type=schedule_type, seed=seed, home_key=key)


def check_a_slice_with_no_journey_is_refused() -> None:
    with pytest.raises(AssertionError, match="ships no mined"):
        arch_key_journey(brief=_brief(schedule_type="no_such_slice"), body_end=_BODY)


def check_the_journey_travels_the_spin_alone_and_comes_home_at_the_gather() -> None:
    journey = arch_key_journey(brief=_brief(), body_end=_BODY)
    turns = spin_turns(body_end=_BODY)
    gather: int = _BODY - DOMINANT_PEDAL_BARS - TONIC_PEDAL_BARS + 1
    assert journey[0] == (1, "C") and key_at(journey, HEAD_BARS) == "C"
    assert key_at(journey, gather) == "C" and key_at(journey, _BODY) == "C"
    assert {b for b, _k in journey[1:]} <= {t.start for t in turns} | {gather}
    assert len({k for _b, k in journey}) > 1, f"seed 1000 draws C -> G -> Em -> C, but the spin stayed home: {journey}"
    assert journey == arch_key_journey(brief=_brief(), body_end=_BODY)          # deterministic in the seed (A005)


def check_a_head_or_pedal_that_leaves_home_is_refused() -> None:
    turns = _phase_turns(body_end=_BODY, parts=_PARTS)
    with pytest.raises(AssertionError, match="leaves home at the HEAD or a pedal"):
        _phase_spans(home_key="C", body_end=_BODY, turns=turns, key_journey=[(1, "C"), (_BODY - 3, "G")])


def check_an_arrived_area_opens_on_its_tonic_and_the_home_area_withholds_it() -> None:
    turns = spin_turns(body_end=_BODY)
    journey = [(1, "C"), (turns[2].start, "G")]          # two turns at home, then G to the end of the spin
    roots = spin_progressions(turns=turns, journey=journey, home="C", circle=STATIONS_SPIN)
    home = [r for t, r in zip(turns, roots) if t.start < turns[2].start]
    away = [r for t, r in zip(turns, roots) if t.start >= turns[2].start]
    assert all(1 not in r for r in home), home                                   # REJECT: home keeps it withheld
    assert away[0][0] == 1 and [d for r in away for d in r][1:6] == list(STATIONS_SPIN)
    assert [len(r) for r in roots] == [t.bars for t in turns]


def check_each_arrival_takes_its_own_applied_dominant_on_the_bar_before() -> None:
    spans = [_spun_span(start_bar=1, bars=4, key="C", progression=(1, 2, 5, 1), lead_part=0),
             _spun_span(start_bar=5, bars=3, key="Am", progression=(1, 4, 7), lead_part=0),
             _spun_span(start_bar=8, bars=3, key="Am", progression=(3, 6, 2), lead_part=0),
             _spun_span(start_bar=11, bars=3, key="C", progression=(1, 4, 7), lead_part=0)]
    phases, planned = arrival_dominants([("SPIN", fg) for fg in spans])
    out = [fg for _phase, fg in phases]
    assert planned == {4: ("Am", "V/vi"), 10: ("C", "V/III")}
    assert out[0].progression == (1, 2, 5, 3)     # E, V of A minor, is C's third degree
    assert out[2].progression == (3, 6, 7)        # G, V of C, is A minor's seventh
    assert out[1] == spans[1] and out[3] == spans[3]


def check_a_seam_whose_key_cannot_be_named_there_gets_no_dominant() -> None:
    spans = [_spun_span(start_bar=1, bars=4, key="C", progression=(1, 2, 5, 1), lead_part=0),
             _spun_span(start_bar=5, bars=3, key="F#m", progression=(1, 4, 7), lead_part=0)]
    phases, planned = arrival_dominants([("SPIN", fg) for fg in spans])
    assert planned == {} and [fg for _phase, fg in phases] == spans
