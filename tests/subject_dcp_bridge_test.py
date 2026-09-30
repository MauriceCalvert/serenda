# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""The DCP->solver bridge resolves the Roman-numeral skeleton to HarmonicSlots with the
warranted leading tone, threads the register-neutral domain in, names the final slot's arrival
degrees, and drives one COMPLEX (product B) sweep unit end to end."""

from fractions import Fraction

import pytest

import subject_generator.subject_dcp_bridge as bridge
from common.constants import LIBRARY_LINE_RESTRIKE_MAX
from counterpoint.frame import MODE_PLAIN
from counterpoint.gesture_source import HEAD_CLASSES
from counterpoint.solve_register import neutral_voice_ranges
from subject_generator.subject_dcp_bridge import resolve_slots, _solver_ranges
from subject_generator.subject_dcp_brief import build_search_brief


def check_dominant_slot_raises_the_minor_leading_tone() -> None:
    # Am: natural 7th is G (pc 7); the dominant E major raises it to G# -> raised {7}.
    slots = resolve_slots(home_key="Am", skeleton=["i", "V"], n_bars=2, metre=(4, 4))
    assert len(slots) == 2
    tonic, dominant = slots
    assert tonic.local_key == "Am" and dominant.local_key == "Am"
    assert tonic.raised_natural_pcs == frozenset(), "the tonic slot warrants no raise"
    assert dominant.raised_natural_pcs == frozenset({7}), "V must warrant the leading tone"
    # contiguous cover of [0, 2 bars) = [0, 2)
    assert tonic.start == Fraction(0) and tonic.end == Fraction(1)
    assert dominant.start == Fraction(1) and dominant.end == Fraction(2)


def check_major_dominant_needs_no_raise() -> None:
    slots = resolve_slots(home_key="C", skeleton=["I", "V"], n_bars=1, metre=(4, 4))
    assert all(s.raised_natural_pcs == frozenset() for s in slots), (
        "in major the dominant's third is already the diatonic leading tone"
    )
    assert slots[-1].end == Fraction(1)


def check_the_register_is_neutral_one_shared_range_per_voice_count() -> None:
    """No hand and no instrument (counterpoint_solver_legal_set.md sec 20): every voice of the sweep's solve shares
    the register-neutral domain for its voice count and subject length -- the harpsichord's right hand over its
    left is gone, and a triple no longer gives its two upper voices one hand."""
    for voice_count in (2, 3):
        brief = build_search_brief(mode="major", seed=1, length_bars=2, metre=(4, 4),
                                   harmonic_rhythm="half_bar", voice_count=voice_count)
        ranges = _solver_ranges(brief=brief)
        assert ranges == neutral_voice_ranges(n_voices=voice_count, n_bars=2)
        assert len(set(ranges.values())) == 1, f"the voices' registers differ: {ranges}"


# ---- the complex product (sg_engaging_subjects_solution.md 4.3) --------------------------------

def check_arrival_degrees_are_the_final_slot_triad() -> None:
    """A composed subject arrives on the final skeleton slot's chord: the tonic triad under I/i, the
    dominant triad under V (its minor raise is a spelling, not a degree)."""
    assert bridge.arrival_degrees_for("I") == frozenset({1, 3, 5})
    assert bridge.arrival_degrees_for("i") == frozenset({1, 3, 5})
    assert bridge.arrival_degrees_for("V") == frozenset({5, 7, 2})


def check_an_unknown_skeleton_numeral_is_refused() -> None:
    """FALSIFIABLE: a numeral outside the sweep's diatonic vocabulary names no slot chord."""
    with pytest.raises(AssertionError, match="DCP vocabulary"):
        bridge.arrival_degrees_for("VII")


def _complex_unit(monkeypatch: pytest.MonkeyPatch) -> tuple[list, list[str]]:
    """One COMPLEX sweep unit on a tiny budget: two composed subjects, the plain mode only, through
    the bridge entry the sweep's workers call."""
    # Product B's batch size lives in subject_dcp_complex (split from the bridge under M008).
    import subject_generator.subject_dcp_complex as complex_unit
    monkeypatch.setattr(complex_unit, "COMPLEX_SUBJECTS_PER_UNIT", 2)
    brief = build_search_brief(mode="major", seed=1, length_bars=1, metre=(4, 4),
                               harmonic_rhythm="bar")
    return bridge.collect_pairs_via_solver(brief=brief, seed=1, modes=(MODE_PLAIN,),
                                           restrike_max=LIBRARY_LINE_RESTRIKE_MAX)


def check_a_complex_unit_collects_pairs(monkeypatch: pytest.MonkeyPatch) -> None:
    """THE sweep-path falsifier: the complex sweep crashed on every unit from 55af8e76 -- the bridge
    called compose_batch without its required rhythm source -- and no test drove that path. One unit,
    end to end through the bridge, must collect pairs."""
    pairs, skeleton = _complex_unit(monkeypatch)
    assert skeleton == ["I"]
    assert pairs, "a complex unit collected no pairs"


def check_complex_pairs_name_their_gesture(monkeypatch: pytest.MonkeyPatch) -> None:
    """Each complex pair carries its composed subject's recipe, which the manifest row records -- the LIBRARY
    composer's (counterpoint.subject_library_compose), whose recipe opens with its head's class and shape. Its
    subject no longer promises to end on the tonic slot's triad: operator ruling E1 draws a library subject's
    final degree from Bach's endings over all seven degrees."""
    pairs, _ = _complex_unit(monkeypatch)
    assert pairs
    assert all(p.gesture for p in pairs), "a composed subject's recipe must travel onto its pairs"
    assert all(p.gesture.split("(")[0] in HEAD_CLASSES for p in pairs), [p.gesture for p in pairs]


def _line_brief():
    return build_search_brief(mode="major", seed=1, length_bars=1, metre=(4, 4), harmonic_rhythm="bar",
                              invertible=False)


def check_a_line_frame_complex_unit_constructs_countersubjects_the_gate_keeps(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A LINE frame's complex unit, end to end through the bridge: every pair's countersubject is CONSTRUCTED, not
    solved, and the sweep's unchanged gate (statement walk, motion floor, answer-clean, the octave) keeps some."""
    from subject_generator.subject_dcp_search import evaluate_pair
    import subject_generator.subject_dcp_complex as complex_unit
    monkeypatch.setattr(complex_unit, "COMPLEX_SUBJECTS_PER_UNIT", 2)
    brief = _line_brief()
    pairs, skeleton = bridge.collect_pairs_via_solver(brief=brief, seed=1, restrike_max=LIBRARY_LINE_RESTRIKE_MAX)
    assert skeleton == ["I"] and pairs, "a line-frame complex unit constructed no pair"
    assert {p.cs1_transform for p in pairs} == {"cs_constructed"}, {p.cs1_transform for p in pairs}
    survivors = [r for p in pairs if (r := evaluate_pair(
        pair=p, brief=brief, seed=1, restrike_max=LIBRARY_LINE_RESTRIKE_MAX)) is not None]
    assert survivors, f"none of {len(pairs)} constructed pairs cleared the line frame's gate"
    assert all(8 in r.pair.invertible_at for r in survivors)
