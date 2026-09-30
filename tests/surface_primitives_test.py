"""Standalone isolation harnesses per seeded surface primitive (surface_algebra.md S6.2).

S6.2 mandates a hand-built fixture fed STRAIGHT to each primitive, asserting its invariant in ms
without the CP-SAT pipeline -- the discipline the arioso build skipped. The render test drives the
four seeded primitives only THROUGH render_surface; these exercise each ALONE (register frame ->
rhythm -> deployment -> accompaniment -> voicing), asserting each stage's own construction contract.

The register frame's MUST-REJECT (nvoice_parts.md S10.6 item 133; the parts core's K11): a span whose variant is
short of a per-bar register or bass target is refused through the same entry, never seated on a silent default.
Its second (item 154, K12): a scoring that carries no formation is refused, since the frame seats the formation's
first part as the melody and its foundation as the bass. The FOUNDATION read is told apart from the old rank read
(the bass = the lowest-seated part) past the loader: the foundation moved onto a narrowed part 1 re-seats the bass.
"""
import re
from dataclasses import replace
from fractions import Fraction

import pytest

from common.domain import FigurationSpec
from register.skeleton import key_pos_midi
from surface.arioso_voicing import candidate_voicings
from theory.gestures import GestureSeed

from surface.surface_accompany import bass_line, pulsing_triad
from surface.surface_contract import assert_accompaniment_chord_tones, assert_lead_in_band
from surface.surface_deploy import voice_led_cantabile
from surface.surface_frame import keyboard_4voice, two_voice
from surface.surface_rhythm import cantabile, dotted_compound

from tests.formed_scoring import with_foundation
from tests.surface_fixtures import (
    SICILIANO_BL, SICILIANO_METRE, am_grid, arioso_plan, harpsichord4_scoring, melisma_plan,
    melody_led_spec,
)

_BARS = 8


def _stage():
    """The frame + head + rhythm a siciliano span deploys from -- built ONCE for the primitive harnesses."""
    spec = melody_led_spec(bars=_BARS, plan=melisma_plan(bars=_BARS))
    grid = am_grid(bars=_BARS, bl=SICILIANO_BL)
    frame = keyboard_4voice(
        spec=spec, scoring=harpsichord4_scoring(), bar_length=SICILIANO_BL, metre=SICILIANO_METRE,
        harmonic_grid=grid,
    )
    v = spec.gait_variant
    head = GestureSeed(name=v.head_name, intervals=v.head_intervals, durations=v.head_durations)
    rhythm = dotted_compound(span=spec, frame=frame, metre=SICILIANO_METRE, bl=SICILIANO_BL)
    return spec, grid, frame, head, rhythm


def check_keyboard_4voice_layout_splits_lead_and_accompaniment() -> None:
    _spec, _grid, frame, _head, _rhythm = _stage()
    assert frame.lead_voice == 0 and frame.acc_voices == (1, 2, 3)
    assert set(frame.ranges) == {1, 2, 3}


def check_cantabile_rhythm_cells_fill_each_bar() -> None:
    spec = melody_led_spec(bars=_BARS, plan=arioso_plan(bars=_BARS))
    frame = keyboard_4voice(
        spec=spec, scoring=harpsichord4_scoring(), bar_length=Fraction(1), metre=(4, 4),
        harmonic_grid=am_grid(bars=_BARS, bl=Fraction(1)),
    )
    cells = cantabile(span=spec, frame=frame, metre=(4, 4), bl=Fraction(1), plan=spec.arioso_plan)
    assert all(sum(cell, Fraction(0)) == Fraction(1) for cell in cells)


def check_voice_led_cantabile_seats_the_melody_in_the_singing_band() -> None:
    spec, grid, frame, head, rhythm = _stage()
    lead = voice_led_cantabile(
        cell=head, frame=frame, rhythm=rhythm, grid=grid, span=spec, plan=spec.arioso_plan,
        metre=SICILIANO_METRE,
    )
    assert lead
    assert_lead_in_band(lead=lead, frame=frame)          # the deployment's own construction contract (S6.1)


def check_pulsing_triad_seats_chord_tones_twice_a_bar() -> None:
    spec, grid, frame, head, rhythm = _stage()
    lead = voice_led_cantabile(
        cell=head, frame=frame, rhythm=rhythm, grid=grid, span=spec, plan=spec.arioso_plan,
        metre=SICILIANO_METRE,
    )
    lower = pulsing_triad(lead=lead, span=spec, frame=frame, grid=grid, ranges=frame.ranges, voicer=candidate_voicings)
    assert_accompaniment_chord_tones(lower=lower, grid=grid)   # the accompaniment's construction contract
    for voice in (1, 2, 3):
        assert len(lower[voice]) == 2 * _BARS, "two dotted-beat strikes per bar (the 6/8 cradle-rock)"


def check_candidate_voicings_orders_non_empty_seatings() -> None:
    slot = am_grid(bars=1, bl=SICILIANO_BL).slots[0]
    cands = candidate_voicings(
        slot=slot, local_key="Am", degrees=[1, 3, 5], mel_min=79,
        ranges={1: (29, 89), 2: (29, 89), 3: (29, 89)}, pos_midi=key_pos_midi("Am"), prev_midi=None,
    )
    assert cands and all(len(c) == 3 for c in cands), "the voicer returns ordered (upper,lower,bass) seatings"


# ---- the STRICT 2-voice primitives (operator 2026-07-17): two_voice register + bass_line accompaniment.

def _two_voice_stage():
    """The strict 2-voice frame + realised melody a siciliano span deploys -- built for the harnesses."""
    spec = melody_led_spec(bars=_BARS, plan=melisma_plan(bars=_BARS))
    grid = am_grid(bars=_BARS, bl=SICILIANO_BL)
    frame = two_voice(
        spec=spec, scoring=harpsichord4_scoring(), bar_length=SICILIANO_BL, metre=SICILIANO_METRE,
        harmonic_grid=grid,
    )
    v = spec.gait_variant
    head = GestureSeed(name=v.head_name, intervals=v.head_intervals, durations=v.head_durations)
    rhythm = dotted_compound(span=spec, frame=frame, metre=SICILIANO_METRE, bl=SICILIANO_BL)
    lead = voice_led_cantabile(
        cell=head, frame=frame, rhythm=rhythm, grid=grid, span=spec, plan=spec.arioso_plan,
        metre=SICILIANO_METRE,
    )
    return spec, grid, frame, lead


def check_two_voice_layout_splits_lead_and_single_bass() -> None:
    _spec, _grid, frame, _lead = _two_voice_stage()
    assert frame.lead_voice == 0 and frame.acc_voices == (1,), "voice 0 sings, voice 1 is the one bass"
    assert set(frame.ranges) == {1}, "the strict 2-voice register seats only the single bass voice"


def check_bass_line_seats_one_consonant_bass_per_strong_beat() -> None:
    spec, grid, frame, lead = _two_voice_stage()
    lower = bass_line(lead=lead, span=spec, frame=frame, grid=grid, ranges=frame.ranges, voicer=None)
    assert set(lower) == {1}, "bass_line fills the one bass voice only (strict 2-voice)"
    assert_accompaniment_chord_tones(lower=lower, grid=grid)   # every bass note is a chord tone of its slot
    # 6/8 -> two dotted-crotchet strong beats a bar -> two bass notes a bar (the gait bass per strong beat).
    assert len(lower[1]) == 2 * _BARS, "one consonant bass note per strong beat, held to the next"
    # the bass line sits in the bass register, clearly below the singing melody (L004: no crossing).
    bass_mids = [m for _o, _d, m, _g in lower[1]]
    lead_mids = [m for _o, _d, m, _g in lead]
    assert max(bass_mids) < max(lead_mids), "the bass line stays below the melody register"


# ---- the register frame refuses a span short of a per-bar target (register.melody_skeleton.build_frame; the ruled
# L021 cure, planner_authority_specs.md S17 item 5, design S10.6 item 133): every bar carries a register and a bass
# target, as register.span_frame.fig_register_target has required since K4 -- no silent melody or bass default.

def _short_of_targets(*, register_count: int, bass_count: int) -> FigurationSpec:
    """The siciliano span of the harnesses above, its variant's per-bar targets cut to the first *register_count* /
    *bass_count* entries; nothing else changed, so each fixture breaks exactly one rule (E007)."""
    spec = melody_led_spec(bars=_BARS, plan=melisma_plan(bars=_BARS))
    v = spec.gait_variant
    assert v is not None and len(v.register_targets) == len(v.bass_targets) == _BARS, (
        "fixture: the melody-led span carries a register and a bass target for every bar")
    return replace(spec, gait_variant=replace(v, register_targets=v.register_targets[:register_count],
                                              bass_targets=v.bass_targets[:bass_count]))


@pytest.mark.parametrize("register_count, bass_count", [(0, _BARS), (_BARS, _BARS - 1)],
                         ids=["no_register_targets", "bass_targets_a_bar_short"])
def check_a_span_short_of_a_per_bar_target_is_refused(register_count: int, bass_count: int) -> None:
    """MUST-REJECT: no register targets at all, and bass targets one bar short, are each refused by the frame the
    positive harnesses build (a silent per-bar default would seat both and raise nothing)."""
    with pytest.raises(AssertionError, match=re.escape("must stamp GaitVariant.register_targets")) as refused:
        keyboard_4voice(
            spec=_short_of_targets(register_count=register_count, bass_count=bass_count),
            scoring=harpsichord4_scoring(), bar_length=SICILIANO_BL, metre=SICILIANO_METRE,
            harmonic_grid=am_grid(bars=_BARS, bl=SICILIANO_BL),
        )
    assert f"carries {register_count} register / {bass_count} bass targets" in str(refused.value), str(refused.value)


# ---- the register frame refuses a scoring with no formation (register.melody_skeleton.build_frame; design S10.6
# item 154): the melody is the formation's first part and the bass its foundation, so a scoring that carries no
# formation names no melody or bass part -- refused by name, never read off a rank.

def check_a_scoring_with_no_formation_is_refused() -> None:
    """MUST-REJECT: the positive harnesses' scoring with its formation withheld (nothing else changed, E007) is
    refused by the frame they build, before any part is read."""
    scoring = harpsichord4_scoring()
    assert scoring.formation is not None, "fixture: the harnesses' scoring carries its formation"
    with pytest.raises(AssertionError, match=re.escape("carries none")) as refused:
        keyboard_4voice(
            spec=melody_led_spec(bars=_BARS, plan=melisma_plan(bars=_BARS)),
            scoring=replace(scoring, formation=None), bar_length=SICILIANO_BL, metre=SICILIANO_METRE,
            harmonic_grid=am_grid(bars=_BARS, bl=SICILIANO_BL),
        )
    assert "the melody frame seats the formation's first part" in str(refused.value), str(refused.value)


def check_the_frame_seats_the_bass_in_the_foundation_s_band_not_the_lowest_seated_part_s() -> None:
    """The bass is the formation's FOUNDATION (item 154), told apart from the old rank read past the loader: part 1's
    tessitura narrowed well above the bass targets, then the foundation moved onto part 1 (`with_foundation`). The
    bass re-seats in part 1's band while the melody stays on the first part; a rank read seats the bass on part 3
    in both scorings, so its two frames' bass bases would be equal."""
    tessitura_low: int = 55    # a band above the fixture's bass targets, inside the harpsichord's compass
    tessitura_high: int = 70
    s = harpsichord4_scoring()
    narrow = replace(s.assignments[1], tessitura_low=tessitura_low, tessitura_high=tessitura_high)
    a = replace(s, assignments={**s.assignments, 1: narrow})
    assert a.formation is not None, "fixture: the harnesses' scoring carries its formation"
    b = replace(a, formation=with_foundation(a.formation, part=1))
    assert b.formation is not None and b.formation.foundation() == 1, "fixture did not move the foundation"
    assert a.formation.foundation() == max(a.assignments), "fixture: a's foundation is its lowest-seated part"
    assert a.formation.first_in_order() == b.formation.first_in_order(), "fixture: the move keeps the first part"
    frame_a = keyboard_4voice(
        spec=melody_led_spec(bars=_BARS, plan=melisma_plan(bars=_BARS)), scoring=a, bar_length=SICILIANO_BL,
        metre=SICILIANO_METRE, harmonic_grid=am_grid(bars=_BARS, bl=SICILIANO_BL))
    frame_b = keyboard_4voice(
        spec=melody_led_spec(bars=_BARS, plan=melisma_plan(bars=_BARS)), scoring=b, bar_length=SICILIANO_BL,
        metre=SICILIANO_METRE, harmonic_grid=am_grid(bars=_BARS, bl=SICILIANO_BL))
    assert frame_b.melody_frame.bass_base != frame_a.melody_frame.bass_base, (
        "the bass must seat in the foundation's band: moving the foundation onto the narrowed part 1 left every "
        f"bass base at {frame_a.melody_frame.bass_base} -- the frame reads the lowest-seated part, not the foundation")
    assert frame_b.melody_frame.mel_base == frame_a.melody_frame.mel_base, (
        "the melody stays on the formation's first part")
