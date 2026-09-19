"""Must-reject fixtures for the caused development's invariants (fingerprints W1).

Each predicate gets a plan it MUST refuse, hand-authored against the sentence it enforces
(E008: never extracted from a composed piece).
"""
from __future__ import annotations

import dataclasses

import pytest

from common.domain import DevelopmentBlock, DevelopmentPlan, EntryCause
from common.testing.dto_builders import a_cadence_spec, a_entry_spec, a_episode_spec
from planner.plan_invariants_development import validate_development


def _plan(*, blocks: tuple[DevelopmentBlock, ...], causes: tuple[EntryCause, ...]):
    return DevelopmentPlan(
        blocks=blocks, causes=causes, link_members=("BWV 772",), link_weights=(1.0,))


def _ground(*, start: int, bars: int, arrival: bool = False, station: str = "middle"):
    return DevelopmentBlock(
        start_bar=start, bars=bars, device="D.trade",
        starts_on_arrival=arrival, station=station)


def _entry(*, bar: int, cause: str, bars: int = 1):
    return dataclasses.replace(a_entry_spec(), bar=bar, cause=cause, entry_bars=bars)


def _episode(*, start: int, bars: int, device: str = "link"):
    return dataclasses.replace(a_episode_spec(), start_bar=start, bars=bars, device=device)


def _well_formed() -> dict:
    """An exposition, one arrival stated with an episode before it, and a peroration."""
    return dict(
        entries=[
            _entry(bar=1, cause="exposition"), _entry(bar=2, cause="exposition"),
            _entry(bar=3, cause="trade"), _entry(bar=7, cause="arrival"),
            _entry(bar=11, cause="peroration"),
        ],
        episodes=[_episode(start=4, bars=3), _episode(start=8, bars=3)],
        cadences=[dataclasses.replace(a_cadence_spec(), bar=13, bars=2)],
        key_journey=[(1, "C"), (7, "G")],
        development=_plan(
            blocks=(_ground(start=3, bars=4), _ground(start=7, bars=4, arrival=True)),
            causes=(EntryCause(bar=3, cause="trade", block_index=0),
                    EntryCause(bar=7, cause="arrival", block_index=1))),
    )


def check_a_well_formed_development_passes() -> None:
    validate_development(**_well_formed())


def check_an_uncaused_entry_is_refused() -> None:
    """MUST REJECT: an entry with no cause is the retired grid's clock coming back."""
    args = _well_formed()
    args["entries"] = [*args["entries"][:2], _entry(bar=3, cause=""), *args["entries"][3:]]
    with pytest.raises(ValueError, match="which is not one of"):
        validate_development(**args)


def check_an_episode_without_a_device_is_refused() -> None:
    """MUST REJECT: every gap realises a walked block, a ground link or the preparation."""
    args = _well_formed()
    args["episodes"] = [_episode(start=4, bars=3, device=""), args["episodes"][1]]
    with pytest.raises(ValueError, match="carries no device"):
        validate_development(**args)


def check_an_unstated_arrival_is_refused() -> None:
    """MUST REJECT: a key arrival inside the development with no statement to establish it --
    exactly what the retired grid's SNAP could produce (#0468)."""
    args = _well_formed()
    args["entries"] = [
        e if e.bar != 7 else dataclasses.replace(e, cause="trade") for e in args["entries"]]
    with pytest.raises(ValueError, match="not stated by an entry"):
        validate_development(**args)


def check_an_arrival_abutting_an_entry_is_refused() -> None:
    """MUST REJECT: the bar before an arrival owned by an entry leaves the key seam no joint."""
    args = _well_formed()
    args["episodes"] = [_episode(start=4, bars=2), args["episodes"][1]]
    args["entries"] = [
        *args["entries"][:3], _entry(bar=6, cause="trade"), *args["entries"][3:]]
    with pytest.raises(ValueError, match="not episode-owned"):
        validate_development(**args)


def check_two_perorations_are_refused() -> None:
    """MUST REJECT: the recap is ONE entry, at the tonic return."""
    args = _well_formed()
    args["entries"] = [*args["entries"], _entry(bar=12, cause="peroration")]
    with pytest.raises(ValueError, match="peroration entries"):
        validate_development(**args)


def check_a_development_cause_before_the_exposition_is_refused() -> None:
    """MUST REJECT: the exposition states the subject once per voice before any cause."""
    args = _well_formed()
    args["entries"] = [
        _entry(bar=1, cause="trade"), *args["entries"][1:]]
    with pytest.raises(ValueError, match="not an exposition"):
        validate_development(**args)


def check_an_unclassified_walked_device_is_refused() -> None:
    """MUST REJECT: a device the vocabulary classes as neither ground nor panel."""
    with pytest.raises(AssertionError, match="neither ground"):
        DevelopmentBlock(start_bar=3, bars=4, device="D.fugato",
                         starts_on_arrival=False, station="middle")


def check_an_unknown_cause_is_refused() -> None:
    """MUST REJECT: a cause outside the vocabulary, and the exposition's own label, which
    belongs to the span before the development."""
    with pytest.raises(AssertionError, match="not a development cause"):
        EntryCause(bar=3, cause="because_it_is_bar_three", block_index=0)
    with pytest.raises(AssertionError, match="not a development cause"):
        EntryCause(bar=3, cause="exposition", block_index=0)


def check_overlapping_blocks_are_refused() -> None:
    """MUST REJECT: two blocks claiming the same bar."""
    with pytest.raises(AssertionError, match="blocks overlap"):
        _plan(blocks=(_ground(start=3, bars=5), _ground(start=6, bars=4)), causes=())


def check_a_cause_outside_its_block_is_refused() -> None:
    """MUST REJECT: a cause stamped with a block that does not contain its bar."""
    with pytest.raises(AssertionError, match="outside its block"):
        _plan(blocks=(_ground(start=3, bars=4),),
              causes=(EntryCause(bar=9, cause="trade", block_index=0),))
