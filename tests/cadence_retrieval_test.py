"""Tests for the corpus final-cadence retrieval (cadence_retrieval).

Every filter ships with an entry it must REJECT: a validator that never fails
proves nothing. The positive draws read the real committed vocabulary
(data/cadences/bach_finals.json) -- the retrieval's contract is over that data.
"""

from fractions import Fraction

import pytest

from cadence import cadence_retrieval as cr
from theory.metre import bar_length

_SIXTEENTH: Fraction = Fraction(1, 16)


def _entry(**over: object) -> dict:
    """A minimal appropriate 4/4-major-running entry; override one field to make
    it inappropriate. The default hi/lo are grid-clean half-note pairs closing on
    the tonic (pc 0)."""
    base: dict = {
        "mode": "major", "metre": [4, 4], "subdivision": 0.0625, "bars": 2,
        "tonic_pc": 0, "final_pc_lo": 0, "final_pc_hi": 0,
        "distinctness": 1.0, "hi_range": 14,
        "hi": [[0.0, 0.5, 72], [0.5, 0.5, 72]],
        "lo": [[0.0, 0.5, 48], [0.5, 0.5, 48]],
    }
    base.update(over)
    return base


# --- the appropriateness filter, each clause falsified ---------------------


def check_a_fitting_entry_is_appropriate() -> None:
    """POSITIVE: the baseline entry passes every clause."""
    assert cr._appropriate(_entry(), mode="major", metre=(4, 4), subdivision=_SIXTEENTH)


def check_wrong_mode_rejected() -> None:
    assert not cr._appropriate(_entry(mode="minor"), mode="major", metre=(4, 4), subdivision=_SIXTEENTH)


def check_wrong_metre_rejected() -> None:
    assert not cr._appropriate(_entry(metre=[3, 4]), mode="major", metre=(4, 4), subdivision=_SIXTEENTH)


def check_too_slow_rejected() -> None:
    """A gesture moving slower than the piece (a quarter-note surface) ruptures a
    running texture -- rejected."""
    assert not cr._appropriate(_entry(subdivision=0.25), mode="major", metre=(4, 4), subdivision=_SIXTEENTH)


def check_unrooted_close_rejected() -> None:
    assert not cr._appropriate(_entry(final_pc_lo=7), mode="major", metre=(4, 4), subdivision=_SIXTEENTH)


def check_non_octave_top_rejected() -> None:
    """The top voice not landing on the tonic (an inner/third close) is out: the
    invention wants the bare octave."""
    assert not cr._appropriate(_entry(final_pc_hi=4), mode="major", metre=(4, 4), subdivision=_SIXTEENTH)


def check_monophonic_slice_rejected() -> None:
    assert not cr._appropriate(_entry(distinctness=0.1), mode="major", metre=(4, 4), subdivision=_SIXTEENTH)


def check_plunging_soprano_rejected() -> None:
    """A HI line ranging over three octaves is a thick-texture reduction, not a
    soprano -- rejected."""
    assert not cr._appropriate(_entry(hi_range=40), mode="major", metre=(4, 4), subdivision=_SIXTEENTH)


def check_two_voice_fit_accepts_the_baseline_octave_close() -> None:
    """POSITIVE: distinct voices an octave apart with no wild leap -- a proper two-voice final."""
    assert cr._two_voice_fit(_entry())


def check_unison_run_final_is_unfit() -> None:
    """A final whose voices collapse to a UNISON run (hi == lo at the same onsets) is not a
    two-voice gesture -- it renders as a parallel_perfect run of unisons."""
    assert not cr._two_voice_fit(_entry(
        hi=[[0.0, 0.5, 60], [0.5, 0.5, 59]], lo=[[0.0, 0.5, 60], [0.5, 0.5, 59]]))


def check_unplayable_internal_leap_final_is_unfit() -> None:
    """A voice with an internal leap wider than the actuator ceiling seats as a physical_leap
    (a low pedal jumping to a high trill) -- rejected at the draw."""
    assert not cr._two_voice_fit(_entry(lo=[[0.0, 0.5, 41], [0.5, 0.5, 70]]))


def check_unwarranted_chromatic_final_is_unfit() -> None:
    """A tone non-diatonic to the final's key that does NOT resolve by semitone is an unwarranted
    chromatic against the piece grid (#0310-class) -- rejected at the draw. F#5 (pc 6, chromatic to
    C major) leaping to C5 has no semitone resolution."""
    assert not cr._two_voice_fit(_entry(hi=[[0.0, 0.25, 66], [0.25, 0.25, 72], [0.5, 0.5, 72]]))


def check_figural_chromatic_final_is_fit() -> None:
    """A non-diatonic tone that RESOLVES by semitone is figural and kept: F#5 stepping to G5."""
    assert cr._two_voice_fit(_entry(hi=[[0.0, 0.25, 66], [0.25, 0.25, 67], [0.5, 0.5, 72]]))


def check_offgrid_ornament_note_not_stampable_but_appropriate() -> None:
    """A final carrying a sub-1/32 note (a written-out trill at 1/64) is APPROPRIATE
    (right mode/metre/rhythm/close) yet not STAMPABLE on the 1/32 grid -- the two are
    separate (D008/L006). This is the Am seed-1004 crash: a corpus final whose
    leading-tone trill sits on a 1/64 lattice, stamped verbatim, tripped
    score_source._validate. The draw passes over it; `_appropriate` still accepts it."""
    offgrid = _entry(hi=[[0.0, Fraction(1, 64), 72], [Fraction(1, 64), 0.5 - Fraction(1, 64), 72], [0.5, 0.5, 72]])
    assert not cr._composable_on_grid(offgrid)
    assert cr._appropriate(offgrid, mode="major", metre=(4, 4), subdivision=_SIXTEENTH)


def check_offgrid_onset_not_stampable() -> None:
    """An on-grid duration but an off-grid ONSET (1/64) is not stampable either:
    _validate asserts both onset and duration on the grid."""
    offgrid = _entry(lo=[[0.0, 0.5, 48], [Fraction(1, 64), 0.5, 48]])
    assert not cr._composable_on_grid(offgrid)


# --- the LANDING filter, falsified -----------------------------------------


def check_broadened_final_lands() -> None:
    """POSITIVE: the baseline half-note octave close is held far longer than the
    sixteenth surface -- it broadens, so it lands."""
    assert cr._lands(_entry(), metre=(4, 4), subdivision=_SIXTEENTH)


def check_non_arrival_final_does_not_land() -> None:
    """A resolving octave held only ONE surface note (a sixteenth) is the figuration
    running through the barline, not a cadence -- rejected. end = bl*bars = 2.0; the
    octave onsets at 1.9375 and is held 0.0625 == the surface, so it does NOT broaden."""
    non_arrival = _entry(
        hi=[[1.875, 0.0625, 72], [1.9375, 0.0625, 72]],
        lo=[[1.875, 0.0625, 48], [1.9375, 0.0625, 48]])
    assert not cr._lands(non_arrival, metre=(4, 4), subdivision=_SIXTEENTH)


def check_a_final_held_just_over_the_surface_lands() -> None:
    """The line is STRICT broadening: held one sixteenth == surface fails, held two
    (an eighth) passes. Octave onsets at 1.875, held 0.125 > 0.0625."""
    eighth = _entry(
        hi=[[1.8125, 0.0625, 72], [1.875, 0.125, 72]],
        lo=[[1.8125, 0.0625, 48], [1.875, 0.125, 48]])
    assert cr._lands(eighth, metre=(4, 4), subdivision=_SIXTEENTH)


def check_arrival_measured_from_the_later_outer_voice() -> None:
    """The FULL octave arrives only when BOTH outer voices have resolved: a soprano held
    long over a bass that lands on the last sixteenth is still a non-arrival (the octave
    sounds a sixteenth). Rejected on the LATER onset (1.9375), not the earlier (1.5)."""
    late_bass = _entry(
        hi=[[1.0, 0.5, 72], [1.5, 0.5, 72]],
        lo=[[1.875, 0.0625, 48], [1.9375, 0.0625, 48]])
    assert not cr._lands(late_bass, metre=(4, 4), subdivision=_SIXTEENTH)


def check_vocabulary_has_appropriate_non_arrival_finals() -> None:
    """The LANDING skip is EXERCISED, not dead: the committed vocabulary contains at least
    one final that is appropriate for its own slice yet runs through the barline without
    broadening (BWV 988/592, a Goldberg variation ending on a single sixteenth). If this
    ever hits zero the skip is vacuous -- but the guard stays."""
    non_arrival_appropriate = [
        e for e in cr._library()
        if cr._appropriate(e, mode=e["mode"], metre=tuple(e["metre"]),
                           subdivision=cr._frac(e["subdivision"]))
        and not cr._lands(e, metre=tuple(e["metre"]), subdivision=cr._frac(e["subdivision"]))
    ]
    assert non_arrival_appropriate, "no appropriate-but-non-arrival final -- LANDING skip is vacuous"


def check_draw_never_returns_a_non_arrival_final() -> None:
    """Vocabulary invariant: over every (mode, metre) slice present in the data, no variant
    ever draws a final that runs through the barline -- the walk always lands on a broadening
    final (or the slice throws, never returns a non-arrival)."""
    slices = {(e["mode"], tuple(e["metre"])) for e in cr._library()}
    for mode, metre in slices:
        for variant in range(0, 30, 7):
            try:
                final = cr.draw_retrieved_final(
                    mode=mode, metre=metre, subdivision=_SIXTEENTH, variant=variant)
            except AssertionError:
                continue  # no landing fit for this slice -- a throw, not a non-arrival draw
            end = bar_length(metre=metre) * final.bars
            held = end - max(final.hi[-1][0], final.lo[-1][0])
            assert held > _SIXTEENTH, (mode, metre, variant, held)


# --- the draw over the real vocabulary -------------------------------------


def check_draws_a_rooted_octave_major_final() -> None:
    """POSITIVE: a 4/4 major running draw ends BOTH voices on the tonic."""
    final = cr.draw_retrieved_final(mode="major", metre=(4, 4), subdivision=_SIXTEENTH, variant=0)
    assert final.bars in (2, 3)
    assert final.hi[-1][2] % 12 == final.source_tonic_pc
    assert final.lo[-1][2] % 12 == final.source_tonic_pc


def check_draw_is_deterministic() -> None:
    """Same brief + variant -> same final (A005)."""
    a = cr.draw_retrieved_final(mode="major", metre=(4, 4), subdivision=_SIXTEENTH, variant=3)
    b = cr.draw_retrieved_final(mode="major", metre=(4, 4), subdivision=_SIXTEENTH, variant=3)
    assert a.bwv == b.bwv and a.hi == b.hi


def check_no_fitting_final_throws() -> None:
    """No fallback (L030): an unsatisfiable request throws, never degrades."""
    with pytest.raises(AssertionError):
        cr.draw_retrieved_final(mode="major", metre=(5, 4), subdivision=_SIXTEENTH, variant=0)


def check_draw_never_returns_offgrid_final() -> None:
    """Vocabulary invariant over the real data: for the Am seed-1004 slice
    (minor, 4/4, 1/16 -- the crash repro), the draw returns a final whose every
    onset and duration lands on the 1/32 grid, for every variant. The off-grid
    movement 1643 (a 1/64 leading-tone trill) is never chosen."""
    from common.constants_duration import LEGAL_GRID
    for variant in range(40):
        final = cr.draw_retrieved_final(
            mode="minor", metre=(4, 4), subdivision=_SIXTEENTH, variant=variant)
        for onset, dur, _m in (*final.hi, *final.lo):
            assert (onset / LEGAL_GRID).denominator == 1, (onset, variant)
            assert (dur / LEGAL_GRID).denominator == 1, (dur, variant)


def check_vocabulary_has_appropriate_offgrid_finals() -> None:
    """The skip is EXERCISED, not dead code: the committed vocabulary contains at
    least one final that is appropriate for its own slice yet not stampable (a
    written-out ornament finer than 1/32). If this ever hits zero the skip is
    vacuous and the crash it guards can no longer occur -- but the guard stays."""
    offgrid_appropriate = [
        e for e in cr._library()
        if not cr._composable_on_grid(e)
        and cr._appropriate(
            e, mode=e["mode"], metre=tuple(e["metre"]),
            subdivision=cr._frac(e["subdivision"]),
        )
    ]
    assert offgrid_appropriate, "no appropriate-but-off-grid final -- skip is vacuous"


def check_draw_skips_offgrid_across_every_slice() -> None:
    """Vocabulary invariant: over every (mode, metre) slice present in the data, no
    variant ever draws an off-grid final -- the walk always lands on a stampable one
    (or the slice throws, never returns off-grid)."""
    from common.constants_duration import LEGAL_GRID
    slices = {(e["mode"], tuple(e["metre"])) for e in cr._library()}
    for mode, metre in slices:
        for variant in range(0, 30, 7):
            try:
                final = cr.draw_retrieved_final(
                    mode=mode, metre=metre, subdivision=_SIXTEENTH, variant=variant)
            except AssertionError:
                continue  # no stampable fit for this slice -- a throw, not an off-grid draw
            for onset, dur, _m in (*final.hi, *final.lo):
                assert (onset / LEGAL_GRID).denominator == 1, (mode, metre, onset)
                assert (dur / LEGAL_GRID).denominator == 1, (mode, metre, dur)
