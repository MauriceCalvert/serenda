"""What the register DP is handed for an imitative ENTRY (#0466 / register_authority.md S4).

Three properties the S1 shape did not have, each with the fixture that rejects the old one:
the span covers the PAIR, its window is the material's real extent, and its seat is the chord
ROOT so a seam against an episode span measures a register move rather than a change of
anchor convention. Plus the DP's apex-ceiling term, pinned directly -- `_brute` reuses the same
cost helpers, so it cannot catch a bug in a term on its own.
"""
from fractions import Fraction

from common.domain_register import ApexSpan, GatherSpec, HomeBand, RegisterFrame
from common.testing.dto_builders import a_entry_spec, a_pair, a_scoring
from planner.entry_planner_octaves import _degree_octave_midi
from planner.register_script_costs import DPSpan
from planner.register_script_costs_spans import build_dp_spans
from planner.register_script_solve import solve_placements

_BL = Fraction(1)


def _frame(*, apex: int = 200, shape: str = "early_corridor") -> RegisterFrame:
    """A two-voice frame whose apex is out of the way unless a test puts it in the way."""
    return RegisterFrame(
        home={0: HomeBand(71.6, 2), 1: HomeBand(56.1, 2)},
        shape={0: shape, 1: shape}, opening={0: 0, 1: 0},
        apex=ApexSpan(1, 8, {0: apex, 1: apex}),
        gather=GatherSpec(3, {0: 70, 1: 47}), home_shift=None)


def _entry_span(**kw) -> DPSpan:
    entry = a_entry_spec(**kw)
    spans = build_dp_spans(frame=_frame(), figurations=[], entries=[entry], episodes=[],
                           grid=None, scoring=a_scoring(), bar_length=_BL, pair=a_pair())
    assert len(spans) == 1
    return spans[0]


def check_an_entry_span_covers_the_pair_not_the_lead_alone() -> None:
    """MUST REJECT the S1 shape: placing `(lead_voice,)` left the counter-line with no planned
    window at an entry bar, and the gap between the hands is what the ear reports."""
    span = _entry_span(lead_voice=0, octaves={0: [4], 1: [3]})
    assert span.voices == (0, 1), f"an entry that sounds both voices must place both: {span.voices}"
    assert set(span.candidates) == {0, 1} and set(span.window) == {0, 1}
    lead_only = _entry_span(lead_voice=0, octaves={0: [4]})
    assert lead_only.voices == (0,), "an entry that sounds one voice places one -- the octaves say"


def check_the_window_is_the_lines_own_extent() -> None:
    """MUST REJECT the authored default: `_DEFAULT_REACH` claims a fixed band around the seat.
    The window here is where the line's own pitches sit, so its width is the line's."""
    span = _entry_span(lead_voice=0, octaves={0: [4], 1: [3]})
    seat = span.candidates[0][0]
    low, high = span.window[0][seat]
    assert high - low == 4, (
        f"the fixture subject [0,1,2,0] spans a major third (4 st); window is {high - low}")


def check_the_seat_is_the_chord_root_so_a_seam_is_comparable() -> None:
    """MUST REJECT stating the seat as the line's FIRST NOTE: an episode span states its seat as
    the chord root, so an entry stated as a first note differs from it by the line's own offset
    and a seam reads as a register move nobody made (measured: invention C/1000 refused with four
    `reach ... 12 > 10` rows, every one that artefact)."""
    span = _entry_span(lead_voice=0, octaves={0: [4], 1: [3]}, local_key="C")
    for seat in span.candidates[0]:
        assert seat % 12 == 0, f"a C-major seat must be a C (root), got {seat}"
        assert seat in {_degree_octave_midi(degree=1, octave=o, key="C") for o in range(1, 8)}


def check_the_apex_ceiling_pulls_the_seat_down() -> None:
    """The apex-supremacy obligation PRICED where the seat is chosen, not repaired afterwards.

    A price, not a bound: the cost is the semitones the window sounds above the ceiling, co-equal
    with every other term (D016), so a one-semitone breach can still be the cheapest seat and the
    report names it. That is stage-correct while the imitative regime is report-only; S7 is where
    the obligation becomes gating. With the ceiling out of the way the DP takes the seat nearest
    home, and a ceiling low enough to outprice the home distance moves it down an octave."""
    entry = a_entry_spec(lead_voice=0, octaves={0: [4], 1: [3]})
    def placed(apex: int) -> int:
        spans = build_dp_spans(frame=_frame(apex=apex), figurations=[], entries=[entry],
                               episodes=[], grid=None, scoring=a_scoring(), bar_length=_BL,
                               pair=a_pair())
        return solve_placements(spans)[0][0]
    free = placed(200)
    assert free == 72, f"nearest the 71.6 home is the C5 seat, got {free}"
    assert placed(74) == free, "a breach cheaper than the move down is priced, not forbidden"
    capped = placed(64)
    assert capped < free, (
        f"a ceiling that outprices the home distance must move the seat down, got {capped}")


def check_a_late_singleton_voice_takes_no_flat_ceiling() -> None:
    """MUST REJECT a blanket ceiling: a `late_singleton` voice is ALLOWED to reach its apex
    inside the apex bars (`plan_invariants_register._apex`), so a flat ceiling would forbid the
    one bar the shape exists for."""
    entry = a_entry_spec(lead_voice=0, octaves={0: [4], 1: [3]})
    spans = build_dp_spans(frame=_frame(apex=70, shape="late_singleton"), figurations=[],
                           entries=[entry], episodes=[], grid=None, scoring=a_scoring(),
                           bar_length=_BL, pair=a_pair())
    assert spans[0].ceiling == {}, "a late_singleton voice carries no flat ceiling"
