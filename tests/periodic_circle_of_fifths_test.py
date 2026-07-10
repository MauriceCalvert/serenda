"""The circle-of-fifths modulating minuet (operator 2026-07-08: "a minuet that
modulates through the circle of fifths, not broken chords, just the minuet
tune"; constants_form PERIODIC_CIRCLE_OF_FIFTHS).

The feature lives entirely in the SPINE: the periodic model swaps its binary
I->V || V->I journey for a CONTINUOUS one that spins the gait tune DOWN the
circle of fifths (each area a fifth below the last) and home, cadencing only at
the end. The gait renderer already keys every bar to the grid's local key, so a
multi-key journey transposes the tune with no renderer change.

Falsifiable coverage (CLAUDE.md testing rule -- every validator ships a fixture
it must REJECT):
  * _circle_of_fifths_areas descends by fifths and returns home;
  * _circle_of_fifths_anchors tiles the bars exactly, opens home at bar 1, and
    REJECTS a length too small to give every area room;
  * validate_periodic_continuous_invariants ACCEPTS a one-cadence modulating
    plan and REJECTS a binary two-cadence plan, an off-home close, and a journey
    that never leaves the tonic (the invariants the binary set lacks / inverts);
  * end to end, the gate ON composes a single-final-PAC minuet whose harmonic
    grid actually steps through the descending-fifths key areas with zero hard
    faults, and is performed whole (||: whole :||); OFF (the default) the same
    brief is the untouched binary dance (two cadences) -- the falsifying contrast.
"""

from pathlib import Path

import pytest

from common.domain import CadenceSpec, FigurationSpec
from composition_model import periodic
from composition_model.periodic import (
    _circle_of_fifths_anchors,
    _circle_of_fifths_areas,
)
from driver import compose
from planner.plan_invariants import validate_periodic_continuous_invariants
from planner.progression_planner import plan_figuration_progression


# ---------------------------------------------------------------------------
# _circle_of_fifths_areas: descends by fifths, home at both ends.
# ---------------------------------------------------------------------------


def check_areas_descend_by_fifths_and_return_home():
    """C, 3 steps out -> C F Bb Eb (each a fifth below the last) then home C."""
    assert _circle_of_fifths_areas(home_key="C", out_steps=3) == [
        "C", "F", "Bb", "Eb", "C",
    ]


def check_areas_minor_home_stays_in_mode():
    """The excursion keeps the home mode: Am -> Dm Gm Cm and home."""
    assert _circle_of_fifths_areas(home_key="Am", out_steps=3) == [
        "Am", "Dm", "Gm", "Cm", "Am",
    ]


def check_areas_reject_zero_steps():
    """Zero outbound steps is no modulation -- rejected."""
    with pytest.raises(AssertionError, match="outbound step"):
        _circle_of_fifths_areas(home_key="C", out_steps=0)


# ---------------------------------------------------------------------------
# _circle_of_fifths_anchors: exact bar tiling, home at bar 1.
# ---------------------------------------------------------------------------


def check_anchors_tile_bars_and_open_home():
    """Five areas over 25 bars: ascending anchors, first (1, home), tiling the
    whole span, last area = home for the close."""
    areas = _circle_of_fifths_areas(home_key="C", out_steps=3)
    anchors = _circle_of_fifths_anchors(areas=areas, total_bars=25)
    assert anchors[0] == (1, "C")
    assert anchors[-1][1] == "C"
    bars = [b for b, _ in anchors]
    assert bars == sorted(bars) and len(set(bars)) == len(bars), "strictly ascending"
    keys = [k for _, k in anchors]
    assert keys == ["C", "F", "Bb", "Eb", "C"]


def check_anchors_homecoming_covers_the_final_cadence():
    """The home-return anchor must begin at or before the last three bars, so a
    2- or 3-bar final cadence still resolves in the tonic (key_at_bar reads the
    last anchor <= a bar)."""
    areas = _circle_of_fifths_areas(home_key="C", out_steps=3)
    anchors = _circle_of_fifths_anchors(areas=areas, total_bars=25)
    home_return_bar = anchors[-1][0]
    assert home_return_bar <= 25 - 3 + 1, "home area must cover a 3-bar final close"


def check_anchors_reject_too_few_bars():
    """Five areas need >= 20 bars (4/area); a 12-bar request cannot host the
    excursion -- rejected with a fix-obvious message."""
    areas = _circle_of_fifths_areas(home_key="C", out_steps=3)
    with pytest.raises(AssertionError, match="needs at least"):
        _circle_of_fifths_anchors(areas=areas, total_bars=12)


# ---------------------------------------------------------------------------
# validate_periodic_continuous_invariants: accept one modulating plan; reject
# the binary/off-home/never-modulating ones.
# ---------------------------------------------------------------------------


def _cad(bar: int, local_key: str, ctype: str = "PAC") -> CadenceSpec:
    return CadenceSpec(
        bar=bar, cadence_type=ctype, local_key=local_key,
        suspension=None, bars=2, octaves={}, template=None,
    )


def _full_coverage_figs(total_bars: int, cads: list[CadenceSpec]) -> list[FigurationSpec]:
    """Figuration spans covering every non-cadence bar (so coverage passes and
    the continuous-structure check is what bites)."""
    cad_bars = {b for c in cads for b in range(c.bar - c.bars + 1, c.bar + 1)}

    def _span(start_bar: int, bars: int) -> FigurationSpec:
        return FigurationSpec(
            start_bar=start_bar, bars=bars, from_key="C", lead_voice=0,
            progression=plan_figuration_progression(span_bars=bars),
        )

    spans: list[FigurationSpec] = []
    start = None
    for bar in range(1, total_bars + 1):
        if bar in cad_bars:
            if start is not None:
                spans.append(_span(start_bar=start, bars=bar - start))
                start = None
        elif start is None:
            start = bar
    if start is not None:
        spans.append(_span(start_bar=start, bars=total_bars + 1 - start))
    return spans


def _circle_journey() -> list[tuple[int, str]]:
    return _circle_of_fifths_anchors(
        areas=_circle_of_fifths_areas(home_key="C", out_steps=3), total_bars=24,
    )


def check_continuous_invariants_accept_modulating_plan():
    cads = [_cad(24, "C")]
    figs = _full_coverage_figs(24, cads)
    validate_periodic_continuous_invariants(
        figurations=figs, cadences=cads, total_bars=24,
        home_key="C", key_journey=_circle_journey(),
    )


def check_continuous_invariants_reject_two_cadences():
    """A medial + final cadence is the binary form, not the continuous tour."""
    cads = [_cad(12, "G"), _cad(24, "C")]
    figs = _full_coverage_figs(24, cads)
    with pytest.raises(ValueError, match="exactly one structural cadence"):
        validate_periodic_continuous_invariants(
            figurations=figs, cadences=cads, total_bars=24,
            home_key="C", key_journey=_circle_journey(),
        )


def check_continuous_invariants_reject_off_home_close():
    """The single cadence must close in the tonic; a PAC in another key is not a
    homecoming."""
    cads = [_cad(24, "F")]
    figs = _full_coverage_figs(24, cads)
    with pytest.raises(ValueError, match="close home in the tonic"):
        validate_periodic_continuous_invariants(
            figurations=figs, cadences=cads, total_bars=24,
            home_key="C", key_journey=_circle_journey(),
        )


def check_continuous_invariants_reject_never_modulating():
    """A journey that stays in the home key is a dance, not a modulation."""
    cads = [_cad(24, "C")]
    figs = _full_coverage_figs(24, cads)
    with pytest.raises(ValueError, match="visit more than the home key"):
        validate_periodic_continuous_invariants(
            figurations=figs, cadences=cads, total_bars=24,
            home_key="C", key_journey=[(1, "C")],
        )


def check_continuous_invariants_reject_journey_not_home_at_end():
    """The journey must return home for the final cadence."""
    cads = [_cad(24, "C")]
    figs = _full_coverage_figs(24, cads)
    with pytest.raises(ValueError, match="return to the home key"):
        validate_periodic_continuous_invariants(
            figurations=figs, cadences=cads, total_bars=24,
            home_key="C", key_journey=[(1, "C"), (9, "F"), (17, "Bb")],
        )


# ---------------------------------------------------------------------------
# End to end: the gate ON modulates; OFF is the binary dance.
# ---------------------------------------------------------------------------


def check_circle_off_is_the_binary_dance():
    """The committed default is OFF -- the same brief is the untouched binary
    minuet (a medial + a final cadence)."""
    assert periodic.PERIODIC_CIRCLE_OF_FIFTHS is False, (
        "the committed default must be OFF (the binary dance is unchanged)"
    )
    r = compose(
        brief_dict={"genre": "minuet", "seed": 42, "home_key": "C"},
        output_dir=None, trace=False, humanise_profile=None, total_bars=24,
    )
    assert len(r.plan.cadences) == 2, "OFF is the binary two-cadence dance"


def check_circle_on_modulates_through_the_fifths(monkeypatch):
    """Gate ON: one final PAC home, and the harmonic grid actually steps through
    the descending-fifths key areas (the tune modulates), with zero hard faults.
    Falsifiable against check_circle_off_is_the_binary_dance (same brief, two
    cadences and one key OFF)."""
    monkeypatch.setattr(periodic, "PERIODIC_CIRCLE_OF_FIFTHS", True)
    r = compose(
        brief_dict={"genre": "minuet", "seed": 42, "home_key": "C"},
        output_dir=None, trace=False, humanise_profile=None, total_bars=25,
    )
    # One structural cadence, the final PAC home.
    assert len(r.plan.cadences) == 1
    final = r.plan.cadences[0]
    assert final.cadence_type == "PAC" and final.local_key == "C"
    assert final.bar == r.plan.total_bars
    # The grid travels the descending circle of fifths: C F Bb Eb all sound.
    grid_keys = {s.local_key for s in r.plan.harmonic_grid.slots}
    assert {"C", "F", "Bb", "Eb"} <= grid_keys, (
        f"the tune must modulate through C F Bb Eb; grid keys were {sorted(grid_keys)}"
    )
    errors = [f for f in r.faults if f.severity == "error"]
    assert not errors, f"modulating minuet has hard faults: {[f.kind for f in errors]}"


def check_circle_on_is_performed_once(monkeypatch):
    """The modulating tour is through-composed (no medial cadence, no binary
    halves), so it takes NO reprise -- performed once, like the imitative /
    figuration models. Falsifiable: a whole-piece or binary reprise would double
    (or split) the .mid against a same-length engraved score (operator
    2026-07-10)."""
    monkeypatch.setattr(periodic, "PERIODIC_CIRCLE_OF_FIFTHS", True)

    class _Plan:
        total_bars = 25
    assert periodic.PeriodicModel().reprise_bars(plan=_Plan()) == []


def check_circle_seams_arrive_on_the_incoming_dominant(monkeypatch):
    """Each modulation is a subtle V -> I: the last bar of an outgoing area is
    re-keyed to the INCOMING key's dominant, so the boundary downbeat is a real
    cadence into the new key (operator 2026-07-08). With out_steps=3 over 25 bars
    the areas are C F Bb Eb (5 bars each), so bar 5 tonicises F, bar 10 B flat,
    bar 15 E flat. Falsifiable: without the seam pass those bars are the OUTGOING
    tonic (C, F, Bb), a bare key switch."""
    from fractions import Fraction

    from theory.grid_harmony import slot_at

    monkeypatch.setattr(periodic, "PERIODIC_CIRCLE_OF_FIFTHS", True)
    r = compose(
        brief_dict={"genre": "minuet", "seed": 42, "home_key": "C"},
        output_dir=None, trace=False, humanise_profile=None, total_bars=25,
    )
    bl = Fraction(3, 4)  # the minuet metre
    for seam_bar, incoming in ((5, "F"), (10, "Bb"), (15, "Eb")):
        slot = slot_at(grid=r.plan.harmonic_grid, onset=(seam_bar - 1) * bl)
        assert slot.local_key == incoming and slot.function == "D", (
            f"bar {seam_bar} must arrive as V of {incoming} (V -> I into the new "
            f"key); got {slot.local_key} {slot.function}"
        )
