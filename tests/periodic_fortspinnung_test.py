"""I1 -- the Fortspinnung development treatment on the periodic model.

Part B, component_refactor_plan.md: the periodic model develops its material
by REUSING the soft-cost CounterpointSolver over the DANCE'S OWN rhythm --
render_gait_development spins the gait melody down in a descending sequence, in
the gait rhythm, while the soft-cost solver voices the accompanying
counterpoint. Fortspinnung is a SURFACE relation realised in the dance's tongue
(genre_pluralism.md S6), NOT the invention episode renderer (whose diminution /
transform / free-tail machinery broke the minuet gait) and NOT a new model.

Falsifiable coverage (CLAUDE.md testing rule -- a validator/consumer ships with
a fixture it must REJECT):
  * _seam_bass_position returns a chord tone IMPERFECT below the melody (rejects
    a fifth/octave seam that would let a parallel perfect through);
  * _mark_development_span marks exactly the latest second-half body span, and
    marks NOTHING when no span is long enough (a short dance just restates);
  * render_gait_development routes its bass through the INJECTED solver -- the
    RaisingCounterpointSolver makes it raise (proof the solver is load-bearing),
    and it renders in the gait rhythm (no sub-eighth diminution);
  * end to end, the flag ON develops the second half with zero hard faults and
    a steady gait rhythm; OFF (the default) develops nothing -- the
    byte-identical pre-I1 minuet.
"""
from fractions import Fraction

import pytest

from common.domain import HarmonicGrid, Note
from common.testing.dto_builders import a_figuration_spec, a_scoring, a_slot, a_variant
from common.testing.service_fakes import RaisingCounterpointSolver
from composition_model import periodic
from composition_model.periodic import _mark_development_span
from driver import compose
from figuration.gait_renderer import _seam_bass_position, render_gait_development

_BL: Fraction = Fraction(3, 4)  # a 3/4 bar (the minuet metre)


def _two_bar_c_grid() -> HarmonicGrid:
    """Two contiguous C-major tonic bars in 3/4 -- the minimal grid a two-bar
    development span queries (slot_at + chord tones per bar)."""
    return HarmonicGrid(slots=(
        a_slot(start=Fraction(0), end=_BL),
        a_slot(start=_BL, end=2 * _BL),
    ))


# ---------------------------------------------------------------------------
# _seam_bass_position: an imperfect chord tone below the melody.
# ---------------------------------------------------------------------------


def check_seam_bass_position_is_imperfect_and_below():
    """The seam bass sits BELOW the melody and forms an imperfect interval (a
    third or a sixth), so the span's edge cannot complete a parallel perfect
    into the abutting cadence. Melody on diatonic position 14 (two octaves up),
    C-major triad {1,3,5}: the pick must be a chord tone, below 14, imperfect."""
    pos: int = _seam_bass_position(
        mel_pos=14, chord_degrees=frozenset({1, 3, 5}),
        near=0, pl_low=-3, pl_high=6,
    )
    assert pos < 14, "seam bass must sound below the melody"
    assert ((pos % 7) + 1) in {1, 3, 5}, "seam bass must be a chord tone"
    assert (14 - pos) % 7 in (2, 5), (
        f"seam bass at {pos} is a perfect interval below 14 -- a parallel could "
        f"slip into the cadence"
    )


def check_seam_bass_position_stays_in_range():
    pos: int = _seam_bass_position(
        mel_pos=20, chord_degrees=frozenset({1, 3, 5}),
        near=7, pl_low=4, pl_high=10,
    )
    assert 4 <= pos <= 10


# ---------------------------------------------------------------------------
# _mark_development_span: the latest second-half body span, or nothing.
# ---------------------------------------------------------------------------


def check_mark_development_marks_latest_second_half_span():
    """Given a first-half body span (bars 1-6) and a second-half body span
    (bars 9-14) of a 16-bar binary, exactly the second-half span is marked."""
    figs = [
        a_figuration_spec(start_bar=1, bars=6),
        a_figuration_spec(start_bar=9, bars=6),
    ]
    marked = _mark_development_span(figurations=figs, total_bars=16)
    developed = [fg for fg in marked if fg.melody_develops]
    assert len(developed) == 1, "exactly one span develops"
    assert developed[0].start_bar == 9, "the second-half body span is the development"


def check_mark_development_marks_nothing_when_too_short():
    """No second-half body span long enough to spin -> nothing is marked (the
    short dance simply restates; a placement decision, not a degrade)."""
    figs = [
        a_figuration_spec(start_bar=1, bars=6),
        a_figuration_spec(start_bar=9, bars=1),  # 1 bar < the min span
    ]
    marked = _mark_development_span(figurations=figs, total_bars=16)
    assert not any(fg.melody_develops for fg in marked)


# ---------------------------------------------------------------------------
# render_gait_development: gait rhythm + the solver is load-bearing.
# ---------------------------------------------------------------------------


def check_development_renders_two_voices_in_gait_rhythm():
    """A development span renders both voices, all within the span, in the gait
    rhythm (no sub-eighth diminution -- the invention 16th-note runs are gone)."""
    spec = a_figuration_spec(
        start_bar=1, bars=2, from_key="C", gait_variant=a_variant(),
    )
    notes: list[Note] = render_gait_development(
        spec=spec, scoring=a_scoring(), bar_length=_BL, metre=(3, 4),
        harmonic_grid=_two_bar_c_grid(),
    )
    assert notes, "the development must render notes"
    assert {n.voice for n in notes} == {0, 1}, "both voices sound"
    assert all(0 <= n.onset < 2 * _BL for n in notes), "notes stay in the span"
    assert all(n.duration >= Fraction(1, 8) for n in notes), (
        "the development is in the gait rhythm -- no sub-eighth invention diminution"
    )


def check_development_routes_bass_through_injected_solver():
    """The bass is voiced by the INJECTED solver -- a RaisingCounterpointSolver
    makes render_gait_development raise. If it still called solve_episode_voice
    directly (or used the gait bass), the assert would never fire (E007)."""
    spec = a_figuration_spec(
        start_bar=1, bars=2, from_key="C", gait_variant=a_variant(),
    )
    with pytest.raises(AssertionError, match="must not be called"):
        render_gait_development(
            spec=spec, scoring=a_scoring(), bar_length=_BL, metre=(3, 4),
            harmonic_grid=_two_bar_c_grid(), solver=RaisingCounterpointSolver(),
        )


# ---------------------------------------------------------------------------
# End to end: the flag gates a real development in the second half.
# ---------------------------------------------------------------------------


def check_fortspinnung_off_develops_nothing():
    """The default (flag OFF) periodic plan marks no development span -- the
    byte-identical pre-I1 minuet."""
    assert periodic.PERIODIC_USE_FORTSPINNUNG is False, (
        "the committed default must be OFF (byte-identical corpus)"
    )
    r = compose(
        brief_dict={"genre": "minuet", "seed": 42, "home_key": "C"},
        output_dir=None, trace=False, humanise_profile=None,
    )
    assert not any(fg.melody_develops for fg in r.plan.figurations)


def check_fortspinnung_on_develops_second_half(monkeypatch):
    """Flag ON: the binary second-half body span is developed (one span marked,
    after the midpoint), the piece still has zero hard faults, and the developed
    bars stay in the gait rhythm (no sub-eighth diminution). Falsifiable against
    check_fortspinnung_off_develops_nothing (same brief, nothing developed OFF)."""
    monkeypatch.setattr(periodic, "PERIODIC_USE_FORTSPINNUNG", True)
    r = compose(
        brief_dict={"genre": "minuet", "seed": 42, "home_key": "C"},
        output_dir=None, trace=False, humanise_profile=None,
    )
    developed = [fg for fg in r.plan.figurations if fg.melody_develops]
    assert len(developed) == 1, "flag ON develops exactly one span"
    midpoint = r.plan.total_bars // 2
    dev = developed[0]
    assert dev.start_bar > midpoint, "the development belongs to the second half"
    errors = [f for f in r.faults if f.severity == "error"]
    assert not errors, f"developed minuet has hard faults: {[f.kind for f in errors]}"
    # The developed span's notes are in the gait rhythm (no invention diminution).
    bl = Fraction(3, 4)  # the minuet metre
    dev_span = (dev.start_bar - 1) * bl
    dev_end = dev_span + dev.bars * bl
    dev_notes = [n for n in r.notes if dev_span <= n.onset < dev_end]
    assert dev_notes, "the development span produced notes"
    assert all(n.duration >= Fraction(1, 8) for n in dev_notes), (
        "the development is in the gait rhythm, not the invention's 16th diminution"
    )
