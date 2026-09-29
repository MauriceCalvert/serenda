"""The dialogue peer counter-line: the DRAWN rhythm + the parallel veto.

The peer's rhythm is drawn per piece from the mined density population and realised on the
metre's slot-weight profile (peer_rhythm_grammar.md), replacing the four authored shapes on a
7-bar clock. Its onset COUNT is `round(density * figure onsets)`, bounded by the figure (the
peer never out-moves the melody) and floored by the strong-beat figure onsets it must
re-articulate (R015). Each note SUSTAINS to its next onset; sustaining creates the intervening
common offsets the checker sees, so every peer candidate is parallel-vetoed by the checker's OWN
D013 authority (find_pair_parallels) -- the single source of truth every generator uses (L017),
NOT a hand-rolled attack-sampled copy (finding 0163).
"""
from fractions import Fraction

from checker.piece_checker import find_pair_parallels
from common.constants import (
    ROOT_PIN_WINDOW_BAR_START,
    ROOT_PIN_WINDOW_EVERY,
    ROOT_PIN_WINDOW_NONE,
)
from common.constants_two_voice_texture import CARRIER_SWAP_COPRIME_BARS, TWO_VOICE_UPPER_LOWER_RATIO
from common.domain import HarmonicSlot, Note, RootPin, RootPinRule
from realizer.spun_peer import peer_onsets_in_bar, spin_bar_peer
from realizer.spun_request import window_root_pin
from realizer.spun_vertical import _first_parallel_free

# A representative 4/4 slot-weight profile (the mined shape: downbeat highest, strong beats next,
# 8th-offbeats, then 16th-offbeats) -- kept only for the executor's cap priority.
_RATES_44: tuple[float, ...] = (
    0.87, 0.13, 0.43, 0.19, 0.71, 0.13, 0.47, 0.16,
    0.75, 0.13, 0.42, 0.17, 0.71, 0.14, 0.45, 0.17)
# A full 4/4 pattern (every slot), so the pitch tests below drive the peer at the figure's own
# onsets (capped at the figure). The rhythm tests pass their own drawn pattern.
_FULL_44: tuple[int, ...] = tuple(range(16))
# The peer's lane bounds, now REQUIRED (S1.1a): the whole MIDI range, so `in_window` is the constant 0
# the deleted window-None path gave -- every candidate lies inside the instrument compass, itself inside it.
_ANY_WINDOW: tuple[int, int] = (0, 127)
# One bar of C major, for the pin-resolve checks: only `root_pc` is read off it.
_SLOT: HarmonicSlot = HarmonicSlot(
    start=Fraction(0), end=Fraction(1), local_key="C", function="T", numeral="I",
    root_pc=0, chord_pcs=frozenset({0, 4, 7}), raised_natural_pcs=frozenset(),
    is_dominant_prep=False)


def _pm(p: int) -> int:
    return 60 + p


def _run_peer(fig_raw, fig_is_upper, base_pos, bar_start, bar_end, pattern=_FULL_44):
    """One bar of peer, with the ROOT PIN the planner stamps for a bar-starting window whose peer
    is the register bass (#0381) -- i.e. exactly where the figure leads above it. A bass-led figure
    leaves the peer above, so the plan pins it nothing and `root_pin` stays None."""
    onsets = peer_onsets_in_bar(
        bar_start=bar_start, bar_end=bar_end, metre=(4, 4), fig_notes=fig_raw,
        pattern=pattern, rates=_RATES_44)
    notes, _ = spin_bar_peer(
        fig_notes=fig_raw, peer_base_pos=base_pos, fig_is_upper=fig_is_upper, peer_onsets=onsets,
        bar_end=bar_end, metre=(4, 4), inst_low=0, inst_high=127, prev_pos=None, pos_midi=_pm,
        root_pin=RootPin(voice=1, onset=bar_start, root_pc=0) if fig_is_upper else None, window=_ANY_WINDOW)
    return notes


def _const_fig(bar_start, bar_end, midi):
    n = int((bar_end - bar_start) / Fraction(1, 16))
    return [(bar_start + i * Fraction(1, 16), Fraction(1, 16), midi, 1) for i in range(n)]


# --- The DRAWN rhythm: the planner's per-bar pattern, bounded by the figure ---

def check_the_peer_never_out_moves_the_figure():
    """The density inversion Bob named ("the accompanying voice out-moves the melody", section 8
    #7), now impossible by construction: however busy the drawn pattern, the peer's onset count is
    capped at the figure's. Asserted at the extreme -- a full 16-slot pattern over a slow four-note
    figure -- where the old fixed 8th grid drew EIGHT quavers under four crotchets.

    Falsifiable: removing the `len(onsets) >= len(fig_onsets)` trim returns all 16 drawn slots
    under a four-note figure."""
    slow = [(Fraction(i, 4), Fraction(1, 4), 60, 1) for i in range(4)]
    onsets = peer_onsets_in_bar(
        bar_start=Fraction(0), bar_end=Fraction(1), metre=(4, 4), fig_notes=slow,
        pattern=_FULL_44, rates=_RATES_44)
    assert len(onsets) <= len(slow), (
        f"the peer must never carry more onsets than the figure; got {len(onsets)} against 4")


def check_the_drawn_pattern_places_the_peer_onsets():
    """The peer sounds the planner's drawn slots (plus the mandatory strong beats), so its rhythm
    is the draw, not a fixed grid. Falsifiable: the old grid ignored any per-bar draw and always
    laid the same slots; here two different patterns place different onsets."""
    fig = _const_fig(Fraction(0), Fraction(1), 80)              # 16 onsets, room for any pattern
    a = peer_onsets_in_bar(
        bar_start=Fraction(0), bar_end=Fraction(1), metre=(4, 4), fig_notes=fig,
        pattern=(0, 4, 8, 12), rates=_RATES_44)
    b = peer_onsets_in_bar(
        bar_start=Fraction(0), bar_end=Fraction(1), metre=(4, 4), fig_notes=fig,
        pattern=(2, 6, 10, 14), rates=_RATES_44)
    assert a == [Fraction(i, 4) for i in range(4)], f"pattern (0,4,8,12) must place the beats; {a}"
    # b's drawn slots are the off-beats; the mandatory strong beats 0 and 8 are added on top.
    assert set(b) == {Fraction(1, 8), Fraction(3, 8), Fraction(5, 8), Fraction(7, 8),
                      Fraction(0), Fraction(1, 2)}, f"pattern (2,6,10,14)+strong beats; got {b}"
    assert a != b, "different drawn patterns must give different peer rhythms"


def check_an_empty_pattern_still_articulates_the_strong_beats():
    """The metrical invariant (R015): a peer note may never SUSTAIN across a strong beat at which
    the figure has moved. Every figure onset on a strong beat is a MANDATORY peer attack even when
    the stochastic draw came up empty -- so a bar the draw skipped entirely still re-articulates
    the figure's accents rather than tying over them.

    Falsifiable: the fixture is a four-crotchet figure with an EMPTY drawn pattern; without the
    strong-beat floor the peer would sound nothing across beat 3 and sustain the downbeat through
    it (the 13 R015 warnings the old halved grid measured over the 12-seed sweep)."""
    slow = [(Fraction(2) + Fraction(i, 4), Fraction(1, 4), 60, 1) for i in range(4)]
    onsets = peer_onsets_in_bar(
        bar_start=Fraction(2), bar_end=Fraction(3), metre=(4, 4), fig_notes=slow,
        pattern=(), rates=_RATES_44)
    assert onsets == [Fraction(2), Fraction(5, 2)], (
        f"an empty draw must still re-attack the figure's strong beats 1 and 3; got {onsets}")


def check_the_carrier_swap_prefers_a_role_period_that_cannot_lock():
    """Section 5.18's mechanism, refused at the draw. 100% of this engine's 85 verbatim bar pairs
    shared (root, led role, bar index mod 4) with ZERO residue, because the shape cycle was 4 long
    and the swap's role period was also 4. The bass turn PREFERS a role period coprime to the
    carrier-swap coprimality seed, and the corpus ratio picks among the survivors. Both are the
    law's parameters (planner.device_schedule_owner), handed here from their N=2 homes.

    It ranks rather than gates, so it can never abort a compose: it must return a real turn for
    every period, including the escalated one. Falsifiable: a hard filter over "coprime only"
    raises on the period where none exists, and a plain round(period / ratio) returns 2 for a mined
    swap of 5, whose role period of 7 locks with the seed exactly."""
    from math import gcd
    from planner.device_schedule_owner import bass_led_bars

    def _bass_led_bars(*, period: int) -> int:
        return bass_led_bars(period=period, ratio=TWO_VOICE_UPPER_LOWER_RATIO,
                             coprime=CARRIER_SWAP_COPRIME_BARS)

    for period in range(1, 33):
        bass = _bass_led_bars(period=period)
        assert 1 <= bass <= period, (
            f"swap {period}: a bass turn of {bass} is either no swap at all or outruns the "
            f"soprano turn, which would invert the ratio it exists to state")
        assert gcd(period + bass, CARRIER_SWAP_COPRIME_BARS) == 1, (
            f"swap {period}: role period {period + bass} locks with the "
            f"{CARRIER_SWAP_COPRIME_BARS}-bar coprimality seed")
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
        prev_pos=4, fig_dir=0, is_strong=True, states_root=True,
        inst_low=0, inst_high=127, pos_midi=_pm, window=_ANY_WINDOW)
    assert 0 in ranked and 7 in ranked, f"both roots must be candidates; got {ranked}"
    assert ranked[0] == 0, (
        f"the downbeat bass must take the root at its SEAT (0), not the octave nearest its "
        f"previous note (7); got {ranked[0]} (ranked {ranked[:5]})")


def check_the_downbeat_bass_leaps_to_a_clean_root_over_a_near_non_root():
    """#0329 sub-case 2: the ROOT obligation outranks the near-a-6th STEP TIER. Where the near
    root octave is figure-BLOCKED (unclear), the only clean root is a wide leap away, and the old
    tier-first key demoted it below a nearer clean non-root -- so the bass took the non-root and,
    the figure missing the root too, the chord went unstated (seed 8 b15: VII/F, root unsounded).

    The fixture isolates root-vs-tier. `prev_pos=7` sits at the near root octave (pos 7), which
    `clear_midi=74` makes UNCLEAR (it does not clear the figure), while the far root at the seat
    (pos 0, a wide leap of 7) and a near non-root (pos 6, a step of 1) are both clear and equally
    consonant against the figure at 87. So the only difference is root-vs-tier.

    Falsifiable: the old key `(tier, cons, clear, root, ...)` returns the near non-root (pos 6);
    the fix `(cons, clear, root, tier, ...)` returns the clean root (pos 0)."""
    from realizer.spun_peer import _ranked_peer_positions
    from realizer.spun_vertical import _consonance_rank, clears_the_figure
    # Self-checks: the fixture must set up the intended (consonance, clear) structure or it tests
    # something else.
    assert _consonance_rank(87 - _pm(0)) == _consonance_rank(87 - _pm(6)) == 0, (
        "seat root (0) and near non-root (6) must be equally consonant with the figure")
    assert clears_the_figure(midi=_pm(0), clear_midi=74, fig_is_upper=True), "the far root must clear"
    assert clears_the_figure(midi=_pm(6), clear_midi=74, fig_is_upper=True), "the near non-root must clear"
    assert not clears_the_figure(midi=_pm(7), clear_midi=74, fig_is_upper=True), (
        "the near root octave (7) must be figure-blocked, else a clean near root defeats the test")
    ranked = _ranked_peer_positions(
        fig_midi=87, clear_midi=74, base_pos=0, fig_is_upper=True,
        prev_pos=7, fig_dir=0, is_strong=True, states_root=True,
        inst_low=0, inst_high=127, pos_midi=_pm, window=_ANY_WINDOW)
    assert 0 in ranked and 6 in ranked, f"both the far root and the near non-root must be candidates; got {ranked}"
    assert ranked[0] == 0, (
        f"the downbeat bass must LEAP to the clean root (0) over the near non-root (6); "
        f"got {ranked[0]} (ranked {ranked[:5]})")


def check_the_root_preference_is_the_pinned_onset_only():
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
        prev_pos=None, fig_dir=0, is_strong=True, states_root=True,
        inst_low=0, inst_high=127, pos_midi=_pm, window=_ANY_WINDOW)
    best = ranked[0]
    assert _consonance_rank(fig_midi - _pm(best)) == 0, (
        f"the downbeat bass must still be consonant against the figure; position {best} is not")


def check_the_peer_is_not_pinned_when_it_is_the_upper_voice():
    """The rule is about the BASS, and since #0381 that test lives ONCE, in the plan's pin resolve
    -- `_ranked_peer_positions` is handed the answer, it does not re-derive it. When the figure is
    bass-led the peer is the upper voice, is not the rule's `voice`, and gets no pin at all.

    Falsifiable: resolving the pin without the voice test returns a pin here, which is exactly the
    `is_downbeat and fig_is_upper` coupling this wire replaced."""
    rule = RootPinRule(voice=1, windows=ROOT_PIN_WINDOW_EVERY)   # the foundation: part 1 of the two-part keyboard
    upper_peer = window_root_pin(
        rule=rule, slot=_SLOT, second_voice=0, win_start=Fraction(0), bar_start=Fraction(0), metre=(4, 4))
    assert upper_peer is None, (
        f"an upper peer is not the plan's root voice and must get no pin; got {upper_peer}")
    lower_peer = window_root_pin(
        rule=rule, slot=_SLOT, second_voice=1, win_start=Fraction(0), bar_start=Fraction(0), metre=(4, 4))
    assert lower_peer is not None and lower_peer.root_pc == _SLOT.root_pc, (
        f"the register bass IS the plan's root voice and must get the slot's root; got {lower_peer}")


def check_a_mid_bar_window_pins_the_peer_nothing():
    """The moving peer's own onset rule, now planner data: only a window that STARTS its bar
    carries the pin, because a mid-bar window's first onset is a LINE onset onto the new chord
    (prelude_break_plan.md S5.3, the B3 refit (f)). Falsifiable: the held families' `every` rule
    DOES pin the same mid-bar window, so this is the rule and not the geometry."""
    at_half = dict(slot=_SLOT, second_voice=1, win_start=Fraction(1, 2), bar_start=Fraction(0), metre=(4, 4))
    assert window_root_pin(rule=RootPinRule(voice=1, windows=ROOT_PIN_WINDOW_BAR_START), **at_half) is None, (
        "the peer's mid-bar window must carry no root pin")
    assert window_root_pin(rule=RootPinRule(voice=1, windows=ROOT_PIN_WINDOW_EVERY), **at_half) is not None, (
        "a held family's mid-bar window DOES carry one -- the difference is the rule, not the bar")
    assert window_root_pin(rule=RootPinRule(voice=1, windows=ROOT_PIN_WINDOW_NONE), **at_half) is None, (
        "the locked parallel shadow carries no root pin anywhere")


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


# --- #0333 Part 2: the seam APPROACH -- the peer leads its close into the planned entry ---

def check_approach_leans_the_close_toward_the_planned_entry():
    """On a hand-over bar's FINAL onset the peer (which becomes the figure next bar) leans toward
    the next bar's PLANNED figure entry. The term ranks UNDER the safety+obligation keys and OVER
    the register `seat`, so it chooses WHICH octave of a safe root to approach by. Reuses the
    octave-pair fixture (roots 0 and 7 of base_pos=0, equally consonant/clear against the figure at
    87): with `approach_midi=None` the bass takes the seat-nearest 0 (byte-identical to before the
    term); with the entry at pos 7 it takes 7, and at pos 0 it keeps 0. MUST REJECT the seat-nearest
    0 when the entry is at 7."""
    from realizer.spun_peer import _ranked_peer_positions
    from realizer.spun_vertical import _consonance_rank
    assert _consonance_rank(87 - _pm(0)) == _consonance_rank(87 - _pm(7)) == 0, (
        "the fixture must make the two roots equally consonant, or it tests consonance")
    common = dict(fig_midi=87, clear_midi=87, base_pos=0, fig_is_upper=True,
                  prev_pos=4, fig_dir=0, is_strong=True, states_root=True,
                  inst_low=0, inst_high=127, pos_midi=_pm, window=_ANY_WINDOW)
    plain = _ranked_peer_positions(**common)
    to_high = _ranked_peer_positions(**common, approach_midi=_pm(7))
    to_low = _ranked_peer_positions(**common, approach_midi=_pm(0))
    assert 0 in plain and 7 in plain, f"both root octaves must be candidates; got {plain[:6]}"
    assert plain[0] == 0, (
        f"with no approach the bass takes the seat-nearest root 0 (byte-identical); got {plain[0]}")
    assert to_high[0] == 7, (
        f"the entry at pos 7 must lean the close to 7 OVER the seat 0; got {to_high[0]}")
    assert to_low[0] == 0, f"the entry at pos 0 keeps 0; got {to_low[0]}"


def check_approach_never_beats_the_safety_keys():
    """The seam term sits UNDER `clear` (and `root`): it can never pull the close onto the figure,
    or off a stated root, to reach the entry. Reuses #0329's fixture -- the near octave 7 is
    figure-BLOCKED (clear_midi=74) and the near non-root 6 is clear; the only clean root is the far
    0. Even with the entry pointed AT the blocked 7, the bass must take the clear root 0. MUST
    REJECT both 7 (blocked) and 6 (non-root) when the approach points at 7."""
    from realizer.spun_peer import _ranked_peer_positions
    from realizer.spun_vertical import clears_the_figure
    assert not clears_the_figure(midi=_pm(7), clear_midi=74, fig_is_upper=True), (
        "the near octave 7 must be figure-blocked, or the term is not tested against clearance")
    assert clears_the_figure(midi=_pm(0), clear_midi=74, fig_is_upper=True), "the far root must clear"
    ranked = _ranked_peer_positions(
        fig_midi=87, clear_midi=74, base_pos=0, fig_is_upper=True,
        prev_pos=7, fig_dir=0, is_strong=True, states_root=True,
        inst_low=0, inst_high=127, pos_midi=_pm, window=_ANY_WINDOW, approach_midi=_pm(7))
    assert ranked[0] == 0, (
        f"approach must not buy the figure-blocked octave 7 (nor the non-root 6) to reach the "
        f"entry; the safety+root keys still win with the clean root 0; got {ranked[0]}")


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
        prev_pos=0, fig_dir=0, is_strong=True, states_root=False,
        inst_low=0, inst_high=127, pos_midi=_pm, window=_ANY_WINDOW)
    steps = [abs(p - 0) for p in ranked]
    assert max(steps) > _PEER_MAX_STEP, (
        f"the band must reach beyond the old {_PEER_MAX_STEP}-step window; got max step {max(steps)}")
    assert max(steps) <= _PEER_BAND, (
        f"but never past the register band {_PEER_BAND}; got max step {max(steps)}")
    assert steps[0] <= _PEER_MAX_STEP, (
        f"the near tier must rank first (leading candidate within a 6th of prev); got step {steps[0]}")
