"""The essercizio genre's keyboard texture, primitive by primitive (scarlatti_genre.md S4 G3; surface_algebra.md S6):
`figure_cells`, `sequence_head` (`melody_fill.fill_line` rebuilt) and `beat_bass` (the gait bass's MOVING preference),
on a hand-built 3/8 span. Must-reject fixtures: a missing head, a missing figure plan, a non-two-voice layout; the
gait's own bass unchanged by the moving preference."""
from dataclasses import replace
from fractions import Fraction

import pytest

from common.domain import FigurationSpec, GaitVariant
from common.domain_figure_plan import FIGURE_FREE, FIGURE_RESTATE, FIGURE_STATE, FigurePlan
from gait.gait_bass import GaitBassBeat, _gait_bass_candidates, _swept
from register.skeleton import key_pos_midi
from surface.surface_beat_bass import beat_bass
from surface.surface_contract import assert_accompaniment_chord_tones, assert_lead_in_band
from surface.melody_fill import _treated
from surface.surface_figure import figure_cells, sequence_head
from surface.surface_frame import keyboard_4voice, two_voice
from theory.gestures import GestureSeed

from tests.surface_fixtures import am_grid, harpsichord4_scoring

_BL: Fraction = Fraction(3, 8)
_METRE: tuple[int, int] = (3, 8)
_E: Fraction = Fraction(1, 8)
_S: Fraction = Fraction(1, 16)
_HEAD = GestureSeed(name="kopfmotiv", intervals=(1, 1, -1), durations=(_S,) * 4)
# Bar roles: state, restate (a step down), restate exactly, free, state, and the last bar (walks to the departure).
_ROLES = (FIGURE_STATE, FIGURE_RESTATE, FIGURE_RESTATE, FIGURE_FREE, FIGURE_STATE, FIGURE_STATE)
_CELLS = ((_S,) * 6, (_S,) * 6, (_S,) * 6, (_E,) * 3, (_E,) * 3, (_E,) * 3)
_SHIFTS = (0, -1, 0, 0, 0, 0)
_BARS = len(_ROLES)
_LH = ((_E,) * 3,) * _BARS


def _spec(**changes) -> FigurationSpec:
    variant = GaitVariant(
        motif_rank=0, secondary_rank=0, rhythm_plan_rank=0, cadence_rank=0, peak_fraction=Fraction(1, 2),
        peak_steps=2, head_name="kopfmotiv", head_intervals=_HEAD.intervals, head_durations=_HEAD.durations,
        register_targets=(74,) * _BARS, bass_targets=(45,) * _BARS)
    spec = FigurationSpec(start_bar=1, bars=_BARS, from_key="Am", progression=(1,) * _BARS, gait_variant=variant,
                          figure_plan=FigurePlan(roles=_ROLES, cells=_CELLS, shifts=_SHIFTS, lower_cells=_LH))
    return replace(spec, **changes)


def _stage(spec: FigurationSpec | None = None):
    spec = spec or _spec()
    grid = am_grid(bars=_BARS, bl=_BL)
    frame = two_voice(spec=spec, scoring=harpsichord4_scoring(), bar_length=_BL, metre=_METRE, harmonic_grid=grid)
    rhythm = figure_cells(span=spec, frame=frame, metre=_METRE, bl=_BL)
    return spec, grid, frame, rhythm


def _bars(lead) -> list[list[tuple[Fraction, Fraction, int, int]]]:
    return [[n for n in lead if b * _BL <= n[0] < (b + 1) * _BL] for b in range(_BARS)]


def check_figure_cells_give_each_bar_its_planned_rhythm() -> None:
    _spec_, _grid, _frame, rhythm = _stage()
    assert [tuple(c) for c in rhythm] == list(_CELLS)


def check_sequence_head_states_restates_and_walks_to_the_departure() -> None:
    spec, grid, frame, rhythm = _stage()
    lead = sequence_head(cell=_HEAD, frame=frame, rhythm=rhythm, grid=grid, span=spec, plan=None, metre=_METRE,
                         departure=72)
    assert_lead_in_band(lead=lead, frame=frame)
    bars = _bars(lead)
    stated = [m for _o, _d, m, _g in bars[0]]
    steps = [b - a for a, b in zip(stated, stated[1:])]
    assert all(s != 0 for s in steps), f"the stated head moves on every note (no snapped stutter): {stated}"
    pm = key_pos_midi("Am")
    pos = [next(p for p in range(-30, 60) if pm(p) == m) for m in stated]
    assert [b - a for a, b in zip(pos, pos[1:])][:3] == [1, 1, -1], "bar 1 walks the head's intervals literally"
    restated = [m for _o, _d, m, _g in bars[1]]
    moved = [next(p for p in range(-30, 60) if pm(p) == m) for m in restated]
    # Only the downbeat (3/8's one accent) is snapped to the new chord; every other note is bar 1's moved a step down.
    assert [p + 1 for p in moved[1:]] == pos[1:], f"bar 2 restates bar 1 a step down: {pos} -> {moved}"
    last = bars[-1][-1][2]
    assert abs(last - 72) <= 4, f"the last bar arrives at the departure (72) within a third, not by leap: {last}"


def check_a_stated_bar_says_the_head_once_and_walks_on() -> None:
    """G3b: the head's four notes, then the bar walks on -- never the head restarted at its anchor (Bob, G3: the right
    hand spun in place)."""
    spec, grid, frame, rhythm = _stage()
    lead = sequence_head(cell=_HEAD, frame=frame, rhythm=rhythm, grid=grid, span=spec, plan=None, metre=_METRE,
                         departure=72)
    bar = [m for _o, _d, m, _g in _bars(lead)[0]]
    assert bar[4] != bar[0] or bar[5] != bar[1], f"the fifth and sixth notes do not restart the head: {bar}"


def check_a_stated_bar_opens_within_a_sixth_of_the_note_before() -> None:
    """G3b: no STATE or FREE bar opens more than a sixth from the note before it (the peaks were leapt at)."""
    plan = FigurePlan(roles=(FIGURE_STATE, FIGURE_STATE, FIGURE_FREE, FIGURE_STATE, FIGURE_STATE, FIGURE_STATE),
                      cells=_CELLS, shifts=(0,) * _BARS, lower_cells=_LH)
    spec, grid, frame, rhythm = _stage(_spec(figure_plan=plan))
    lead = sequence_head(cell=_HEAD, frame=frame, rhythm=rhythm, grid=grid, span=spec, plan=None, metre=_METRE)
    bars = _bars(lead)
    for b in range(1, _BARS):
        assert abs(bars[b][0][2] - bars[b - 1][-1][2]) <= 9, f"bar {b + 1} opens by a leap over a sixth: {bars}"


def check_an_untreated_pulse_dissonance_is_moved_and_a_passing_tone_kept() -> None:
    """G3c (Bob's BLOCKER, Am/2 bars 13 and 15): over a C triad, E F F in three 8ths -- the F struck on two pulses,
    repeated, never stepped on -- becomes chord tones; E F G keeps its passing F."""
    pm = key_pos_midi("C")
    c = _pos(60)
    onsets = [Fraction(0), _E, 2 * _E]
    hanging = _treated(positions=[c + 2, c + 3, c + 3], onsets=onsets, base_pos=c, pos_midi=pm, metre=_METRE)
    assert all((p - c) % 7 in (0, 2, 4) for p in hanging), f"no struck, unresolved non-chord pulse: {hanging}"
    assert hanging[1] != hanging[0], "and never back onto the note before (G3's stutter)"
    passing = _treated(positions=[c + 2, c + 3, c + 4], onsets=onsets, base_pos=c, pos_midi=pm, metre=_METRE)
    assert passing == [c + 2, c + 3, c + 4], "a passing tone continued by step is the figure's own"


def check_a_free_bar_runs_without_shuttling() -> None:
    """G3c: a FREE bar of six 16ths is a run -- it never turns back on a step (x y x y, Bob's 'written-out trill')
    unless the compass turns it."""
    plan = FigurePlan(roles=(FIGURE_STATE, FIGURE_FREE, FIGURE_FREE, FIGURE_FREE, FIGURE_FREE, FIGURE_STATE),
                      cells=((_S,) * 6,) * 6, shifts=(0,) * 6, lower_cells=_LH)
    spec, grid, frame, rhythm = _stage(_spec(figure_plan=plan))
    lead = sequence_head(cell=_HEAD, frame=frame, rhythm=rhythm, grid=grid, span=spec, plan=None, metre=_METRE)
    for b in range(1, 5):
        ps = [m for _o, _d, m, _g in _bars(lead)[b]]
        moves = [y - x for x, y in zip(ps, ps[1:])]
        assert all(m != 0 for m in moves) and len({m > 0 for m in moves}) == 1, f"bar {b + 1} runs one way: {ps}"


@pytest.mark.parametrize("lower, count", [((Fraction(3, 8),), 1), ((Fraction(1, 4), _E), 2), ((_S,) * 6, 6)],
                         ids=["held_bar", "quarter_and_eighth", "six_sixteenths"])
def check_beat_bass_strikes_on_the_planned_lower_cell(lower: tuple[Fraction, ...], count: int) -> None:
    """G3c: the bass strikes on each onset of the bar's planned lower-part cell, not on every pulse."""
    plan = FigurePlan(roles=_ROLES, cells=_CELLS, shifts=_SHIFTS, lower_cells=(lower,) * _BARS)
    spec, grid, frame, rhythm = _stage(_spec(figure_plan=plan))
    lead = sequence_head(cell=_HEAD, frame=frame, rhythm=rhythm, grid=grid, span=spec, plan=None, metre=_METRE,
                         departure=72)
    lower_voice = beat_bass(lead=lead, span=spec, frame=frame, grid=grid, ranges=frame.ranges, voicer=None)[1]
    assert len(lower_voice) == count * _BARS
    assert [d for _o, d, _m, _g in lower_voice[:count]] == list(lower)


def check_beat_bass_refuses_a_span_without_a_figure_plan() -> None:
    """MUST-REJECT: no planned lower cells -- never a default rhythm."""
    spec, grid, frame, rhythm = _stage()
    lead = sequence_head(cell=_HEAD, frame=frame, rhythm=rhythm, grid=grid, span=spec, plan=None, metre=_METRE)
    with pytest.raises(AssertionError, match="planned left-hand cells"):
        beat_bass(lead=lead, span=replace(spec, figure_plan=None), frame=frame, grid=grid, ranges=frame.ranges,
                  voicer=None)


def check_a_third_literal_statement_is_left_for_a_walk() -> None:
    """Three bars planned identical (state, exact restate, exact restate over one harmony) -- the checker's
    literal_repeat ERROR: the third walks on instead."""
    plan = FigurePlan(roles=(FIGURE_STATE, FIGURE_RESTATE, FIGURE_RESTATE, FIGURE_STATE, FIGURE_STATE, FIGURE_STATE),
                      cells=((_S,) * 6,) * 6, shifts=(0,) * 6, lower_cells=_LH)
    spec, grid, frame, rhythm = _stage(_spec(figure_plan=plan, progression=(1,) * _BARS))
    grid = replace(grid, slots=tuple(replace(s, chord_pcs=grid.slots[0].chord_pcs, root_pc=grid.slots[0].root_pc,
                                             numeral="i", function="T") for s in grid.slots))
    lead = sequence_head(cell=_HEAD, frame=frame, rhythm=rhythm, grid=grid, span=spec, plan=None, metre=_METRE)
    pitches = [tuple(m for *_x, m, _g in bar) for bar in _bars(lead)]
    assert pitches[0] == pitches[1], "the figure is said and said again"
    assert pitches[2] != pitches[1], "and left the third time"


def check_sequence_head_refuses_a_missing_head() -> None:
    """MUST-REJECT: no head drawn -- never a default head (#0372)."""
    spec, grid, frame, rhythm = _stage()
    with pytest.raises(AssertionError, match="SINGS a head"):
        sequence_head(cell=None, frame=frame, rhythm=rhythm, grid=grid, span=spec, plan=None, metre=_METRE)


def check_the_figure_primitives_refuse_a_span_without_a_figure_plan() -> None:
    """MUST-REJECT: no figure plan drawn -- the rhythm and the deployment each refuse, naming the planner."""
    spec, grid, frame, rhythm = _stage()
    bare = replace(spec, figure_plan=None)
    with pytest.raises(AssertionError, match="figure plan"):
        figure_cells(span=bare, frame=frame, metre=_METRE, bl=_BL)
    with pytest.raises(AssertionError, match="figure plan"):
        sequence_head(cell=_HEAD, frame=frame, rhythm=rhythm, grid=grid, span=bare, plan=None, metre=_METRE)


def check_beat_bass_moves_on_every_pulse() -> None:
    spec, grid, frame, rhythm = _stage()
    lead = sequence_head(cell=_HEAD, frame=frame, rhythm=rhythm, grid=grid, span=spec, plan=None, metre=_METRE,
                         departure=72)
    lower = beat_bass(lead=lead, span=spec, frame=frame, grid=grid, ranges=frame.ranges, voicer=None)
    assert set(lower) == {1}
    assert_accompaniment_chord_tones(lower=lower, grid=grid)
    bass = [m for _o, _d, m, _g in lower[1]]
    assert len(bass) == 3 * _BARS, "one bass note on each onset of the planned left-hand cell (three 8ths)"
    assert all(a != b for a, b in zip(bass, bass[1:])), f"the moving bass never re-strikes a pitch: {bass}"
    for onset, _d, m, _g in lower[1]:
        above = max((n for n in lead if n[0] <= onset), key=lambda n: n[0])
        assert m < above[2], f"the bass at {onset} ({m}) sounds below the right hand ({above[2]})"


def check_beat_bass_refuses_a_layout_of_more_than_one_bass() -> None:
    """MUST-REJECT: beat_bass is one line under the lead; a four-voice layout is refused."""
    spec, grid, _frame, rhythm = _stage()
    frame4 = keyboard_4voice(spec=spec, scoring=harpsichord4_scoring(), bar_length=_BL, metre=_METRE,
                             harmonic_grid=grid)
    lead = sequence_head(cell=_HEAD, frame=frame4, rhythm=rhythm, grid=grid, span=spec, plan=None, metre=_METRE)
    with pytest.raises(AssertionError, match="two_voice"):
        beat_bass(lead=lead, span=spec, frame=frame4, grid=grid, ranges=frame4.ranges, voicer=None)


def _pos(midi: int) -> int:
    pm = key_pos_midi("C")
    return next(p for p in range(-70, 70) if pm(p) == midi)


def _beat(*, mel: int, prefer_motion: bool, downbeat: bool = False) -> GaitBassBeat:
    return GaitBassBeat(onset=_E, duration=_E, prev_mel_midi=None, mel_midi=mel, bass_base_pos=_pos(48),
                        target_midi=48, inst_low=36, inst_high=60, seam_mel_midi=None, pos_midi=key_pos_midi("C"),
                        require_root=False, prefer_motion=prefer_motion, downbeat=downbeat)


def check_the_gait_bass_still_drums_the_root_and_refuses_a_dissonance() -> None:
    """The gait (prefer_motion False) is unchanged: the root first even when it re-strikes, and no candidate
    dissonant under the melody (D over a C triad leaves G alone)."""
    pm = key_pos_midi("C")
    gait = [pm(p) for p in _gait_bass_candidates(beat=_beat(mel=72, prefer_motion=False), prev_pos=_pos(48),
                                                 prev_bass_midi=48)]
    assert gait[0] == 48, f"the gait ranks the root first, re-strike or not: {gait}"
    under_f = [pm(p) % 12 for p in _gait_bass_candidates(beat=_beat(mel=74, prefer_motion=False), prev_pos=None,
                                                         prev_bass_midi=None)]
    assert set(under_f) == {7}, f"under D only G is consonant among C-E-G: {under_f}"


def check_the_moving_bass_avoids_the_restrike_and_admits_a_weak_dissonance_last() -> None:
    pm = key_pos_midi("C")
    moving = [pm(p) for p in _gait_bass_candidates(beat=_beat(mel=72, prefer_motion=True), prev_pos=_pos(48),
                                                   prev_bass_midi=48)]
    consonant = [m for m in moving if (72 - m) % 12 in (0, 3, 4, 7, 8, 9)]
    assert consonant[-1] == 48, f"a re-strike ranks last among the consonant moves off the downbeat: {moving}"
    under_f = [pm(p) % 12 for p in _gait_bass_candidates(beat=_beat(mel=74, prefer_motion=True), prev_pos=None,
                                                         prev_bass_midi=None)]
    assert under_f[0] == 7 and {0, 4} <= set(under_f), f"consonant first, a weak passing dissonance admitted: {under_f}"
    on_downbeat = [pm(p) % 12 for p in _gait_bass_candidates(
        beat=_beat(mel=74, prefer_motion=True, downbeat=True), prev_pos=None, prev_bass_midi=None)]
    assert set(on_downbeat) == {7}, f"on the downbeat consonance stays hard: {on_downbeat}"


def check_the_moving_bass_sweeps_instead_of_ping_ponging() -> None:
    """Two back was C, the bass before E: G and the octave C rank before a return to C."""
    beat = _beat(mel=79, prefer_motion=True)
    pm = key_pos_midi("C")
    beats = [beat, beat, beat]
    cands = [_pos(m) for m in (48, 52, 55, 60)]
    swept = [pm(p) for p in _swept(beats=beats, k=2, cands=cands, prev=52, two_back=48)]
    assert swept.index(48) > swept.index(55) and swept[-1] in (48, 52), f"no return to two back first: {swept}"
