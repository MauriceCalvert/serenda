"""The dialogue peer counter-line: sustain + the parallel veto (operator ear 2026-07-15).

The peer note SUSTAINS to its next onset (was capped at an 8th), so the calm/syncopated rhythm
patterns breathe as crotchets / dotted crotchets instead of gappy 8ths-with-rests. Sustaining
creates intervening common offsets the checker sees, so every peer candidate is parallel-vetoed by
the checker's OWN D013 authority (find_pair_parallels) -- the single source of truth every other
generator uses (L017), NOT a hand-rolled attack-sampled copy (the root cause of the earlier leak,
finding 0163). Positive: sustained durations + the no-parallel invariant. Negative: the veto
rejects a paralleling candidate (falsifier -- without the authority check it returns the parallel).
"""
from fractions import Fraction

from checker.piece_checker import find_pair_parallels
from common.constants_two_voice_texture import PEER_RHYTHM_CYCLE_BARS
from common.domain import Note
from realizer.spun_peer import peer_onsets_in_bar, spin_bar_peer
from realizer.spun_vertical import _first_parallel_free


def _pm(p: int) -> int:
    return 60 + p


def _run_peer(fig_raw, fig_is_upper, base_pos, bar_start, bar_end):
    onsets = peer_onsets_in_bar(
        bar_start=bar_start, bar_end=bar_end, metre=(4, 4), fig_notes=fig_raw)
    notes, _ = spin_bar_peer(
        fig_notes=fig_raw, peer_base_pos=base_pos, fig_is_upper=fig_is_upper, peer_onsets=onsets,
        bar_end=bar_end, metre=(4, 4), inst_low=0, inst_high=127, prev_pos=None, pos_midi=_pm)
    return notes


def _const_fig(bar_start, bar_end, midi):
    n = int((bar_end - bar_start) / Fraction(1, 16))
    return [(bar_start + i * Fraction(1, 16), Fraction(1, 16), midi, 1) for i in range(n)]


# --- Change C: the sustain gives the calm/syncopated patterns their natural note values ---
#
# Under a 16th-note figure the peer's grid is the shipped 1/8 exactly (max(1/8, 2 x 1/16)), so
# these three assert the same bar indices and the same ear-approved note values they always did.

def check_calm_bar_sustains_as_crotchets():
    # bar index 0 -> the calm (0,2,4,6) pattern: four quarter-spaced onsets must SUSTAIN as crotchets
    # (0.25), not the former gappy 8th-then-rest (operator ear: "crotchets too short, too much breath").
    durs = [d for (_o, d, _m, _g) in _run_peer(_const_fig(Fraction(0), Fraction(1), 80),
                                               True, -5, Fraction(0), Fraction(1))]
    assert durs == [Fraction(1, 4)] * 4, f"the calm bar must flow as crotchets, got {durs}"


def check_syncopated_bar_breathes_as_dotted_crotchets():
    # bar index 2 -> the syncopated (0,3,4,7) pattern breathes as dotted-crotchet / 8th values.
    durs = [d for (_o, d, _m, _g) in _run_peer(_const_fig(Fraction(2), Fraction(3), 80),
                                               True, -5, Fraction(2), Fraction(3))]
    assert durs == [Fraction(3, 8), Fraction(1, 8), Fraction(3, 8), Fraction(1, 8)], \
        f"the syncopated bar must breathe as dotted crotchets, got {durs}"


def check_running_bar_stays_eighths():
    # bar index 3 -> the running (0..7) pattern is unchanged: each note holds only to the next 8th.
    durs = [d for (_o, d, _m, _g) in _run_peer(_const_fig(Fraction(3), Fraction(4), 80),
                                               True, -5, Fraction(3), Fraction(4))]
    assert durs == [Fraction(1, 8)] * 8, f"the running bar must stay 8ths, got {durs}"


# --- The density inversion: the peer's currency is BOUNDED BY THE FIGURE'S (section 5.17) ---

def check_the_peer_never_out_moves_a_slow_figure():
    """Bob's "the accompanying voice out-moves the melody" (section 8 #7), fixed at its source.
    A bar whose cell runs CROTCHETS gets four figure notes; the peer must not answer with eight
    quavers.

    Bar index 0 is the CALM shape. The RUNNING shape at slot index 3 deliberately matches the
    figure -- it is the interlocking bar, one in seven -- so the invariant is "never MORE", and it
    is asserted here on a shape that must be strictly fewer.

    Falsifiable, and this is the exact shipped behaviour it rejects: the shipped grid was a fixed
    1/8 with no reference to the figure, so a four-note bar got four calm quavers and, three bars
    later, eight running ones -- an accompaniment at up to twice the melody's density."""
    slow = [(Fraction(i, 4), Fraction(1, 4), 60, 1) for i in range(4)]
    onsets = peer_onsets_in_bar(
        bar_start=Fraction(0), bar_end=Fraction(1), metre=(4, 4), fig_notes=slow)
    assert len(onsets) < len(slow), (
        f"a calm bar's peer must carry strictly fewer notes than the four-note figure; got "
        f"{len(onsets)}, where the fixed 1/8 grid this replaces drew 4 here and 8 on running")


def check_a_sixteenth_figure_keeps_the_shipped_eighth_grid():
    """The bound only bites where the figure is SLOW. Under a 16th-note figure the peer's grid is
    the shipped 1/8 exactly (max(1/8, 1/16)) -- the case the constant was written for and the ear
    approved -- so the fast-figure texture is untouched.

    Falsifiable: dropping the 1/8 floor would put the peer on sixteenths too, sixteen onsets of
    accompaniment under a sixteen-note figure."""
    onsets = peer_onsets_in_bar(
        bar_start=Fraction(3), bar_end=Fraction(4), metre=(4, 4),
        fig_notes=_const_fig(Fraction(3), Fraction(4), 80))
    assert onsets == [Fraction(3) + Fraction(i, 8) for i in range(8)], (
        f"a 16th figure must keep the shipped 8th grid, got {onsets}")


def check_the_peer_re_attacks_on_every_strong_beat_the_figure_moves_on():
    """The metrical invariant the eight-slot shapes silently supplied and the bounded grid does
    not: a peer note may never SUSTAIN across a strong beat at which the figure has moved, because
    it was ranked consonant only against the chord sounding at its own onset.

    The fixture is the exact case that produced the regression -- bar index 2 is the syncopated
    shape (0,3,4,7), which over a four-slot bar keeps slots 0 and 3 and DROPS the beat-3 accent at
    slot 2. Falsifiable: without the accent term this returns [2, 2+3/4] and the downbeat note
    sustains through beat 3, which measured 13 R015 warnings across the 12-seed sweep."""
    slow = [(Fraction(2) + Fraction(i, 4), Fraction(1, 4), 60, 1) for i in range(4)]
    onsets = peer_onsets_in_bar(
        bar_start=Fraction(2), bar_end=Fraction(3), metre=(4, 4), fig_notes=slow)
    assert Fraction(5, 2) in onsets, (
        f"the peer must re-attack on beat 3, where the figure attacks; got {onsets}")
    assert len(onsets) < len(slow), f"and still not tie the figure; got {onsets}"




def check_the_carrier_swap_prefers_a_role_period_that_cannot_lock():
    """Section 5.18's mechanism, refused at the draw. 100% of this engine's 85 verbatim bar pairs
    shared (root, led role, bar index mod 4) with ZERO residue, because the shape cycle was 4 long
    and the swap's role period was also 4. The bass turn now PREFERS a role period coprime to the
    schedule, and the corpus ratio picks among the survivors.

    It ranks rather than gates, so it can never abort a compose: it must return a real turn for
    every period, including the escalated one. Falsifiable: a hard filter over "coprime only"
    raises on the period where none exists, and a plain round(period / ratio) returns 2 for a mined
    swap of 5, whose role period of 7 locks with the schedule exactly."""
    from math import gcd
    from device_schedule.device_isa import _bass_led_bars
    for period in range(1, 33):
        bass = _bass_led_bars(period=period)
        assert 1 <= bass <= period, (
            f"swap {period}: a bass turn of {bass} is either no swap at all or outruns the "
            f"soprano turn, which would invert the ratio it exists to state")
        assert gcd(period + bass, PEER_RHYTHM_CYCLE_BARS) == 1, (
            f"swap {period}: role period {period + bass} locks with the peer's "
            f"{PEER_RHYTHM_CYCLE_BARS}-bar schedule")
    assert _bass_led_bars(period=1) == 1, "the escalated period must still hand the figure over"
    assert _bass_led_bars(period=2) == 1, (
        "the mined swap of 2 must give the corpus's 2:1 soprano:bass turn, role period 3")
    assert _bass_led_bars(period=5) != 2, (
        "a mined swap of 5: the ratio's own answer is 2, giving the locking role period 7; the "
        "preference must move it")


# --- The root-cause fix: the peer consults the shared D013 authority, so it never parallels ---

def _no_parallel(fig_raw, notes):
    fig_objs = [Note(pitch=m, onset=o, duration=d, voice=0, degree=0) for o, d, m, _g in fig_raw]
    peer_objs = [Note(pitch=m, onset=o, duration=d, voice=1, degree=0) for o, d, m, _g in notes]
    return not find_pair_parallels(fig_objs, peer_objs, 0, 1)


def check_peer_never_parallels_a_moving_figure_below():
    # bass-led (the leak class): a MOVING figure sounds BELOW the sustaining peer. Whatever the peer
    # picks, the shared authority must find ZERO parallel -- the generator uses the same check.
    fig = [(Fraction(i, 16), Fraction(1, 16), 48 + (i % 6), 1) for i in range(16)]  # low, moving
    notes = _run_peer(fig, fig_is_upper=False, base_pos=12, bar_start=Fraction(0), bar_end=Fraction(1))
    assert _no_parallel(fig, notes), "a sustained peer over a moving low figure must not parallel it"


def check_peer_never_parallels_a_moving_figure_above():
    # soprano-led: a MOVING figure above the sustaining peer -- same invariant.
    fig = [(Fraction(1) + Fraction(i, 16), Fraction(1, 16), 84 - (i % 6), 1) for i in range(16)]
    notes = _run_peer(fig, fig_is_upper=True, base_pos=-8, bar_start=Fraction(1), bar_end=Fraction(2))
    assert _no_parallel(fig, notes), "a sustained peer under a moving high figure must not parallel it"


# --- The functional bass: the peer states the ROOT on the downbeat (2026-08-05) ---

def check_peer_states_the_root_on_the_downbeat_when_it_is_the_bass():
    """The fix for the inverted-harmony defect: the lowest voice must state the planned root at
    the bar head. `base_pos` is the peer's ROOT seat, so a root position is any octave of it.

    Falsifiable: the peer's previous note is left at None so it opens from the seat, and the
    figure sits high and still. Before the root term the ranking chose on (consonance, clear,
    step, contrary) alone and took whichever chord tone voice-led best; it is the root now."""
    fig = _const_fig(Fraction(0), Fraction(1), 84)          # high, still -> peer is the bass
    notes = _run_peer(fig, fig_is_upper=True, base_pos=-8, bar_start=Fraction(0),
                      bar_end=Fraction(1))
    downbeat_pos = notes[0][2] - 60                          # _pm is +60, so midi -> position
    assert (downbeat_pos - (-8)) % 7 == 0, (
        f"the bass must open the bar on a root position (any octave of base_pos=-8); "
        f"got position {downbeat_pos}")


def check_the_downbeat_bass_takes_the_root_NEAREST_ITS_SEAT():
    """The register half, and the fault the root term alone spawned: among octaves of the root
    the bass must take the one nearest `base_pos` -- its own seat for this bar -- not the one
    nearest its previous note.

    The fixture isolates the seat key and nothing else. `prev_pos=4` puts BOTH the seat root (0)
    and the octave above it (7) inside the +-5 candidate window; the figure at midi 87 is a minor
    third above position 0 and a minor sixth above position 7, so the two are EQUALLY consonant
    and equally clear -- every key above `seat` ties. Distance to `prev` prefers 7 (3 against 4);
    distance to the seat prefers 0.

    Falsifiable: ranking roots by `step` returns 7, which is the measured regression (bars whose
    lower voice sits at G3 or above went 4.1% -> 23.9%). Ranking by `seat` returns 0."""
    from realizer.spun_peer import _ranked_peer_positions
    from realizer.spun_vertical import _consonance_rank
    assert _consonance_rank(87 - _pm(0)) == _consonance_rank(87 - _pm(7)) == 0, (
        "the fixture must make the two roots equally consonant, or it tests consonance")
    ranked = _ranked_peer_positions(
        fig_midi=87, clear_midi=87, base_pos=0, fig_is_upper=True,
        prev_pos=4, fig_dir=0, is_strong=True, is_downbeat=True,
        inst_low=0, inst_high=127, pos_midi=_pm)
    assert 0 in ranked and 7 in ranked, f"both roots must be candidates; got {ranked}"
    assert ranked[0] == 0, (
        f"the downbeat bass must take the root at its SEAT (0), not the octave nearest its "
        f"previous note (7); got {ranked[0]} (ranked {ranked[:5]})")


def check_the_root_preference_is_downbeat_only():
    """It must not flatten the counter-line into a root drone -- the rest of the bar stays the
    free moving peer. Falsifiable: applying the term to every onset would return one repeated
    root position across the whole running bar."""
    fig = _const_fig(Fraction(0), Fraction(1), 84)
    notes = _run_peer(fig, fig_is_upper=True, base_pos=-8, bar_start=Fraction(0),
                      bar_end=Fraction(1))
    interior = {m for (_o, _d, m, _g) in notes[1:]}
    assert len(interior) > 1, (
        f"the peer after the downbeat must still move; got a single pitch {interior}")


def check_the_root_preference_never_admits_a_strong_beat_clash():
    """The root term sits UNDER consonance, so it can never buy a bass note by admitting a
    dissonance the texture rule forbids. Falsifiable: ranking root ABOVE consonance would return
    a root that is a 2nd/7th against this figure rather than the consonant alternative."""
    from realizer.spun_peer import _ranked_peer_positions
    from realizer.spun_vertical import _consonance_rank
    fig_midi = _pm(0)                                        # figure on the root, one octave up
    ranked = _ranked_peer_positions(
        fig_midi=fig_midi, clear_midi=fig_midi, base_pos=-7, fig_is_upper=True,
        prev_pos=None, fig_dir=0, is_strong=True, is_downbeat=True,
        inst_low=0, inst_high=127, pos_midi=_pm)
    best = ranked[0]
    assert _consonance_rank(fig_midi - _pm(best)) == 0, (
        f"the downbeat bass must still be consonant against the figure; position {best} is not")


def check_the_peer_is_not_forced_to_the_root_when_it_is_the_upper_voice():
    """The rule is about the BASS. When the figure is bass-led the peer is above it and keeps its
    free counter-line ranking. Falsifiable: keying the term on the downbeat alone, without the
    voice test, would pin the upper peer to a root too."""
    from realizer.spun_peer import _ranked_peer_positions
    lower = _ranked_peer_positions(
        fig_midi=_pm(-14), clear_midi=_pm(-14), base_pos=0, fig_is_upper=False,
        prev_pos=3, fig_dir=1, is_strong=True, is_downbeat=True,
        inst_low=0, inst_high=127, pos_midi=_pm)
    assert lower, "the upper peer must still rank candidates"
    assert (lower[0] - 0) % 7 != 0 or lower[0] == 3, (
        "an upper peer must be ranked by its own melodic keys, not pinned to a root")


def check_first_parallel_free_rejects_a_paralleling_candidate():
    # negative / falsifier: the peer sustains D5 (74) over a figure whose last 16th before the attack
    # is G3 (55) -> F3 (53). Landing on C5 (72) is a parallel 12th (fifth); _first_parallel_free must
    # skip it for the safe A4 (69). Deleting the find_pair_parallels veto would return 72.
    fig = [Note(pitch=60, onset=Fraction(0), duration=Fraction(1, 16), voice=0, degree=0),
           Note(pitch=55, onset=Fraction(1, 16), duration=Fraction(1, 16), voice=0, degree=0),
           Note(pitch=53, onset=Fraction(1, 8), duration=Fraction(1, 16), voice=0, degree=0)]
    prev = [(Fraction(0), Fraction(1, 8), 74, 1)]                  # peer D5 sustained to 1/8
    pos = _first_parallel_free(ranked=[72, 69], onset=Fraction(1, 8), dur=Fraction(1, 16),
                               prev_notes=prev, fig_objs=fig, pos_midi=lambda p: p)
    assert pos == 69, "must reject the paralleling C5 (72) for the safe A4 (69)"


# --- #0278: no illegal fallback -- the candidate set is widened, and an empty one HARD-STOPS ---

def check_first_parallel_free_hard_stops_instead_of_emitting_a_known_parallel():
    """The #0278 root cause, refused at the draw. When EVERY ranked candidate adds a D013 parallel,
    `_first_parallel_free` used to `return ranked[0]` -- emitting a note it had just PROVED makes a
    parallel perfect and deferring the fault to the checker (L021 "fallback is a sin", D008/D010).

    Falsifiable: the figure rises 60 -> 62 while the peer sustains its octave-below 48, and the ONLY
    ranked candidate is 50 -- the parallel octave. The illegal fallback returned 50; the fix raises,
    because a bar with no parallel-free choice is genuinely infeasible and must never emit one."""
    fig = [Note(pitch=60, onset=Fraction(0), duration=Fraction(1), voice=0, degree=0),
           Note(pitch=62, onset=Fraction(1), duration=Fraction(1), voice=0, degree=0)]
    prev = [(Fraction(0), Fraction(1), 48, 1)]                     # peer an octave below the figure
    import pytest
    with pytest.raises(AssertionError):
        _first_parallel_free(ranked=[50], onset=Fraction(1), dur=Fraction(1),
                             prev_notes=prev, fig_objs=fig, pos_midi=lambda p: p)


def check_first_parallel_free_reaches_a_free_candidate_beyond_the_near_window():
    """The other half of the #0278 fix: because the candidate set is widened, a parallel-free choice
    outside the old near window is FOUND rather than the set emptying. Here 50 is the parallel octave
    (rejected) and 51 is free -- `_first_parallel_free` returns 51, never the parallel."""
    fig = [Note(pitch=60, onset=Fraction(0), duration=Fraction(1), voice=0, degree=0),
           Note(pitch=62, onset=Fraction(1), duration=Fraction(1), voice=0, degree=0)]
    prev = [(Fraction(0), Fraction(1), 48, 1)]
    pos = _first_parallel_free(ranked=[50, 51], onset=Fraction(1), dur=Fraction(1),
                               prev_notes=prev, fig_objs=fig, pos_midi=lambda p: p)
    assert pos == 51, "must skip the parallel octave (50) and take the free 51"


def check_peer_candidates_span_the_whole_band_not_just_a_sixth_of_prev():
    """The #0278 widening at its source: `_ranked_peer_positions` no longer HARD-caps candidates to a
    6th (`_PEER_MAX_STEP`) of the previous note -- it generates the whole register band (`_PEER_BAND`,
    an octave either side of the seat) so `_first_parallel_free`'s set cannot empty, with the near-a-
    6th window kept as a ranked TIER (near candidates first).

    Falsifiable: the old hard window capped every candidate at `_PEER_MAX_STEP` from prev; with the
    figure high and still and a wide compass, the returned set must now reach a full `_PEER_BAND` from
    the seat, and its leading candidates must all be within the near tier."""
    from realizer.spun_peer import _ranked_peer_positions, _PEER_MAX_STEP, _PEER_BAND
    ranked = _ranked_peer_positions(
        fig_midi=_pm(20), clear_midi=_pm(20), base_pos=0, fig_is_upper=True,
        prev_pos=0, fig_dir=0, is_strong=True, is_downbeat=False,
        inst_low=0, inst_high=127, pos_midi=_pm)
    steps = [abs(p - 0) for p in ranked]
    assert max(steps) > _PEER_MAX_STEP, (
        f"the band must reach beyond the old {_PEER_MAX_STEP}-step window; got max step {max(steps)}")
    assert max(steps) <= _PEER_BAND, (
        f"but never past the register band {_PEER_BAND}; got max step {max(steps)}")
    assert steps[0] <= _PEER_MAX_STEP, (
        f"the near tier must rank first (leading candidate within a 6th of prev); got step {steps[0]}")
