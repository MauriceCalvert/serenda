"""The W4 beat-octave price of the joint pair solve (`solver_costs_beat.beat_octave_term`).

Unit tests drive the term on authored merged grids and authored backpointer chains, the shape
`solve_episode_pair` hands it: `state` is a state at merged position p - 1, `pred_map` holds the
DP's backpointers for positions 0..p - 1, `end` is where the solve stops sounding, and a PairState
is (leader_pp, leader_pv, follower_pp, follower_pv). The beat priced at p is the first beat of p's
span [onsets[p], next onset or `end`), attacked or sustained across. Both voices open on degree 1, so a pitch level's degree is `pl % 7 + 1` in both and
the octave/unison class is `(follower_pl - leader_pl) % 7 == 0`.

Behaviour tests drive `solve_episode_pair` itself: the class is PRICED, never vetoed (an all-knot
pin into contrary octaves still solves, and pays the price exactly once), and a free follower
routes around the octave only while the price is armed (`beat_octave_cost=0.0` takes it). Every
fixture is authored here; none is taken from composed output (E008).
"""
from __future__ import annotations

from dataclasses import replace
from fractions import Fraction

import pytest

from episode.episode_solver import (
    EpisodeKnot,
    PairState,
    PairVoiceInput,
    SolverConfig,
    SolverResult,
    beat_octave_term,
    load_solver_config,
    solve_episode_pair,
)

# pitch level -> scale degree for a voice opening on degree 1 (both voices here).
_DEGREES: dict[int, int] = {pl: pl % 7 + 1 for pl in range(-21, 22)}
_PRICE: float = 7.25   # a value no other term produces, so a hit is unmistakably this term


def _cfg() -> SolverConfig:
    return replace(load_solver_config(), beat_octave_cost=_PRICE)


def _term(
    *,
    onsets: list[Fraction],
    chain: list[PairState],
    leader_pl: int,
    follower_pl: int,
    metre: tuple[int, int] = (4, 4),
    extra: list[dict[PairState, PairState]] | None = None,
    end: Fraction | None = None,
) -> float:
    """The term for the transition out of chain[-1] (at merged position len(chain) - 1) into
    (leader_pl, follower_pl) at the next merged position. `chain` is the best path into that
    state, one state per merged position from the seed; `extra[k]` adds distractor backpointers
    at position k, so a test can prove the walk follows THIS chain and no other. `end` is the
    solve's end; unset, the last onset sounds one sixteenth -- short of any beat after it, so a
    fixture whose last onset is off the beat stays silent unless it sets `end` past that beat."""
    pred_map: list[dict[PairState, PairState | None]] = [{chain[0]: None}]
    for k in range(1, len(chain)):
        column: dict[PairState, PairState | None] = {chain[k]: chain[k - 1]}
        column.update((extra[k] if extra is not None else {}))
        pred_map.append(column)
    return beat_octave_term(
        metre=metre, onsets=onsets, p=len(chain),
        end=end if end is not None else onsets[-1] + Fraction(1, 16),
        state=chain[-1], pred_map=pred_map,
        leader_pl=leader_pl, follower_pl=follower_pl, leader_degrees=_DEGREES,
        follower_degrees=_DEGREES, config=_cfg(),
    )


class CheckBeatOctaveTermPrices:
    def check_contrary_octaves_on_adjacent_beats(self) -> None:
        """Beat 1 leader 7 / follower 0 (an octave), beat 2 leader 8 / follower -6 (two octaves),
        contrary. Beat 2 of 4/4 is a beat classify_beat calls MODERATE: the term reads the one
        beat model, not the strong beats."""
        assert _term(onsets=[Fraction(0), Fraction(1, 4)], chain=[(7, 7, 0, 0)],
                     leader_pl=8, follower_pl=-6) == _PRICE

    def check_passing_notes_between_are_read_through_the_backpointers(self) -> None:
        """The class-defining case: leader sixteenths 7-8-9-8 between the beats while the
        follower holds 0, then leader 8 / follower -6 on beat 2. At merged position p - 1 the
        vertical is 8 / 0 -- no octave -- so only the walk back to beat 1 (7 / 0) finds it."""
        onsets: list[Fraction] = [Fraction(i, 16) for i in range(5)]
        chain: list[PairState] = [(7, 7, 0, 0), (7, 8, 0, 0), (8, 9, 0, 0), (9, 8, 0, 0)]
        assert _term(onsets=onsets, chain=chain, leader_pl=8, follower_pl=-6) == _PRICE

    def check_the_walk_follows_the_state_extended_not_its_neighbours(self) -> None:
        """Two paths meet the same leader pitch at p - 1. The one whose beat-2 vertical was an
        octave (leader 7 / follower 0) pays; the one whose beat 2 was a seventh (leader 6 /
        follower 0) does not -- though at p - 1 the two states sound the same leader pl 8."""
        onsets: list[Fraction] = [Fraction(0), Fraction(1, 4), Fraction(5, 16),
                                  Fraction(3, 8), Fraction(7, 16), Fraction(1, 2)]
        octave_path: list[PairState] = [
            (5, 5, 0, 0), (5, 7, 0, 0), (7, 8, 0, 0), (8, 9, 0, 0), (9, 8, 0, 0)]
        seventh_path: list[PairState] = [
            (5, 5, 0, 0), (5, 6, 0, 0), (6, 8, 0, 0), (8, 10, 0, 0), (10, 8, 0, 0)]
        extra_for_octave: list[dict[PairState, PairState]] = [
            {}] + [{seventh_path[k]: seventh_path[k - 1]} for k in range(1, 5)]
        extra_for_seventh: list[dict[PairState, PairState]] = [
            {}] + [{octave_path[k]: octave_path[k - 1]} for k in range(1, 5)]
        assert _term(onsets=onsets, chain=octave_path, leader_pl=8, follower_pl=-6,
                     extra=extra_for_octave) == _PRICE
        assert _term(onsets=onsets, chain=seventh_path, leader_pl=8, follower_pl=-6,
                     extra=extra_for_seventh) == 0.0

    def check_an_oblique_octave_leap_is_motion(self) -> None:
        """The leader holds pl 7; the follower leaps 0 -> -7, an octave down. Both follower pitch
        levels are degree 1, so a motion test on DEGREES reads this as held; on pitch levels it
        is oblique motion and it pays (the fixture that refutes the spec's degree test, R6b)."""
        assert _DEGREES[0] == _DEGREES[-7]
        assert _term(onsets=[Fraction(0), Fraction(1, 4)], chain=[(7, 7, 0, 0)],
                     leader_pl=7, follower_pl=-7) == _PRICE

    def check_a_sustained_octave_through_the_previous_beat_counts(self) -> None:
        """Both voices sustain the beat-1 octave across beat 2 (no attack there) and move into
        an octave on beat 3: the previous BEAT (1/4) sounds the octave by sustain, exactly as
        the checker's sounding walk samples it."""
        assert _term(onsets=[Fraction(0), Fraction(1, 2)], chain=[(7, 7, 0, 0)],
                     leader_pl=8, follower_pl=-6) == _PRICE

    def check_both_voices_syncopated_across_the_beat(self) -> None:
        """Beat 1 an octave (7 / 0); on the off-beat eighth BOTH voices move into two octaves
        (8 / -6) and sustain it across beat 2, the next attack at 3/8. No voice attacks on beat 2,
        yet the checker's sounding walk reads it -- so the transition into 1/8 pays for it. The
        same holds at the solve's last position, whose span runs to `end`."""
        assert _term(onsets=[Fraction(0), Fraction(1, 8), Fraction(3, 8)], chain=[(7, 7, 0, 0)],
                     leader_pl=8, follower_pl=-6) == _PRICE
        assert _term(onsets=[Fraction(0), Fraction(1, 8)], chain=[(7, 7, 0, 0)],
                     leader_pl=8, follower_pl=-6, end=Fraction(3, 8)) == _PRICE

    def check_compound_metre_beats_are_dotted(self) -> None:
        """6/8: the beats are 0 and 3/8. Octave to octave across them pays."""
        assert _term(onsets=[Fraction(0), Fraction(3, 8)], chain=[(7, 7, 0, 0)],
                     leader_pl=8, follower_pl=-6, metre=(6, 8)) == _PRICE

    def check_an_absolute_frame_away_from_the_origin(self) -> None:
        """A solve that opens in bar 3 (onset 2) prices its beats on the piece's own frame."""
        assert _term(onsets=[Fraction(2), Fraction(9, 4)], chain=[(7, 7, 0, 0)],
                     leader_pl=8, follower_pl=-6) == _PRICE


class CheckBeatOctaveTermIsSilent:
    def check_not_an_octave_now(self) -> None:
        """Beat 1 an octave, beat 2 a sixth (leader 8 / follower 3): no price."""
        assert _term(onsets=[Fraction(0), Fraction(1, 4)], chain=[(7, 7, 0, 0)],
                     leader_pl=8, follower_pl=3) == 0.0

    def check_held_through_a_neighbour_figure(self) -> None:
        """The same octave re-struck on beat 2 after a leader neighbour note (7-8-7 over a held
        0): the pitches at the two beats are identical, so nothing moved between them (T3's
        `held`)."""
        onsets: list[Fraction] = [Fraction(0), Fraction(1, 8), Fraction(1, 4)]
        chain: list[PairState] = [(7, 7, 0, 0), (7, 8, 0, 0)]
        assert _term(onsets=onsets, chain=chain, leader_pl=7, follower_pl=0) == 0.0

    def check_off_the_beat(self) -> None:
        """Octave to octave landing on the second eighth of 4/4, and on the third eighth of 6/8
        (onset 1/4: a quarter-note beat under a simple reading, not a beat of 6/8's dotted
        quarters) -- each left again before the next beat, so no beat sounds it."""
        assert _term(onsets=[Fraction(0), Fraction(1, 8)], chain=[(7, 7, 0, 0)],
                     leader_pl=8, follower_pl=-6) == 0.0
        assert _term(onsets=[Fraction(0), Fraction(1, 4)], chain=[(7, 7, 0, 0)],
                     leader_pl=8, follower_pl=-6, metre=(6, 8)) == 0.0

    def check_the_next_onset_precedes_the_next_beat(self) -> None:
        """Beat 1 an octave; both voices move into two octaves on the off-beat eighth (1/8) and a
        voice moves on again at 3/16, before beat 2: the octave never sounds on a beat. At the
        solve's last position the same span closes at `end` (3/16) -- equally short of beat 2."""
        assert _term(onsets=[Fraction(0), Fraction(1, 8), Fraction(3, 16)],
                     chain=[(7, 7, 0, 0)], leader_pl=8, follower_pl=-6) == 0.0
        assert _term(onsets=[Fraction(0), Fraction(1, 8)], chain=[(7, 7, 0, 0)],
                     leader_pl=8, follower_pl=-6, end=Fraction(3, 16)) == 0.0

    def check_two_beats_apart(self) -> None:
        """Octave on beat 1, a third on beat 2 (leader 9 / follower 0), octave on beat 3: the
        chain breaks at beat 2, so beat 3 pays nothing."""
        onsets: list[Fraction] = [Fraction(0), Fraction(1, 4), Fraction(1, 2)]
        chain: list[PairState] = [(7, 7, 0, 0), (7, 9, 0, 0)]
        assert _term(onsets=onsets, chain=chain, leader_pl=8, follower_pl=-6) == 0.0

    def check_a_position_after_the_first_voice_stops_prices_nothing(self) -> None:
        """One voice has stopped at `end` (15/4) and the merged grid still carries the other's
        onset at 31/8 -- duetto C/1001's own numbers, which asserted before: one voice left, no
        vertical, nothing priced (never a refusal)."""
        onsets: list[Fraction] = [Fraction(3), Fraction(13, 4), Fraction(7, 2), Fraction(31, 8)]
        chain: list[PairState] = [(7, 7, 0, 0), (7, 7, 0, 0), (7, 7, 0, 0)]
        assert _term(onsets=onsets, chain=chain, leader_pl=8, follower_pl=-6,
                     end=Fraction(15, 4)) == 0.0

    def check_a_span_the_first_voice_ends_closes_there(self) -> None:
        """Beat 1 an octave; both move into two octaves at 1/8, the next merged onset is at 3/8,
        but the first voice stops at 3/16 -- the span closes at `end`, before beat 2 (1/4), so the
        octave never sounds on a beat against the other voice."""
        assert _term(onsets=[Fraction(0), Fraction(1, 8), Fraction(3, 8)],
                     chain=[(7, 7, 0, 0)], leader_pl=8, follower_pl=-6,
                     end=Fraction(3, 16)) == 0.0

    def check_no_previous_beat_inside_the_solve(self) -> None:
        """A solve opening off the beat (1/8): its first beat (1/4) has no previous beat inside
        the solve, whatever sounded before it."""
        assert _term(onsets=[Fraction(1, 8), Fraction(1, 4)], chain=[(7, 7, 0, 0)],
                     leader_pl=8, follower_pl=-6) == 0.0


class CheckBeatOctaveTermRefusesABrokenChain:
    def check_a_none_backpointer_past_the_seed_is_refused(self) -> None:
        """pred_map that is not the DP's own -- a None backpointer at position 1 -- is refused
        loudly rather than read as 'no previous beat'."""
        onsets: list[Fraction] = [Fraction(0), Fraction(1, 16), Fraction(1, 4)]
        pred_map: list[dict[PairState, PairState | None]] = [
            {(7, 7, 0, 0): None}, {(7, 8, 0, 0): None}]
        with pytest.raises(AssertionError, match="backpointer"):
            beat_octave_term(
                metre=(4, 4), onsets=onsets, p=2, end=Fraction(1, 2), state=(7, 8, 0, 0),
                pred_map=pred_map,
                leader_pl=8, follower_pl=-6, leader_degrees=_DEGREES,
                follower_degrees=_DEGREES, config=_cfg(),
            )


# --- behaviour on solve_episode_pair ---------------------------------------------------------

_QUARTERS3: list[tuple[Fraction, Fraction]] = [(Fraction(i, 4), Fraction(1, 4)) for i in range(3)]


def _knot(onset: Fraction, pl: int) -> EpisodeKnot:
    return EpisodeKnot(onset=onset, degree=_DEGREES[pl], pitch_level=pl)


def _pinned_contrary_octaves() -> tuple[PairVoiceInput, PairVoiceInput]:
    """Every knot pinned: leader 7 -> 8, follower 0 -> -6 -- an octave on beat 1, two octaves on
    beat 2, contrary motion (so no HC3 parallel and no HC6 similar leap can refuse it)."""
    grid: list[tuple[Fraction, Fraction]] = _QUARTERS3[:2]
    leader = PairVoiceInput(
        rhythm_grid=grid, knots=[_knot(Fraction(0), 7), _knot(Fraction(1, 4), 8)],
        pl_low=-7, pl_high=14, opening_degree=1, is_above=True, base_pos=0,
    )
    follower = PairVoiceInput(
        rhythm_grid=grid, knots=[_knot(Fraction(0), 0), _knot(Fraction(1, 4), -6)],
        pl_low=-7, pl_high=7, opening_degree=1, is_above=False, base_pos=0,
    )
    return leader, follower


def _free_follower_on_beat_two() -> tuple[PairVoiceInput, PairVoiceInput]:
    """Leader pinned 7 -> 13 -> 10 (a sixth up, a fourth down); follower pinned 0 on beat 1 and
    -2 on beat 3, FREE on beat 2. Its cheapest note there is the step -1: contrary to the
    leader's leap and a step each side -- but 13 / -1 is two octaves, after the beat-1 octave
    7 / 0. Every other candidate costs a leap or a forbidden repeat."""
    leader = PairVoiceInput(
        rhythm_grid=_QUARTERS3,
        knots=[_knot(Fraction(0), 7), _knot(Fraction(1, 4), 13), _knot(Fraction(1, 2), 10)],
        pl_low=-7, pl_high=14, opening_degree=1, is_above=True, base_pos=0,
    )
    follower = PairVoiceInput(
        rhythm_grid=_QUARTERS3,
        knots=[_knot(Fraction(0), 0), _knot(Fraction(1, 2), -2)],
        pl_low=-7, pl_high=7, opening_degree=1, is_above=False, base_pos=0,
    )
    return leader, follower


def _solve(
    voices: tuple[PairVoiceInput, PairVoiceInput], *, price: float,
) -> tuple[SolverResult, SolverResult]:
    leader, follower = voices
    out = solve_episode_pair(
        leader=leader, follower=follower, metre=(4, 4), mode="major",
        config=replace(load_solver_config(), beat_octave_cost=price),
    )
    assert out is not None, "the pair must solve: the beat octave is priced, never vetoed"
    return out


class CheckSolveEpisodePairPricesBeatOctaves:
    def check_pinned_contrary_octaves_still_solve_and_pay_once(self) -> None:
        """Priced, never vetoed: with no alternative the octave is kept, and the path costs
        exactly one beat_octave_cost more than the same solve with the price disarmed."""
        armed_l, armed_f = _solve(_pinned_contrary_octaves(), price=_PRICE)
        free_l, _free_f = _solve(_pinned_contrary_octaves(), price=0.0)
        assert armed_l.pitch_levels == (7, 8) and armed_f.pitch_levels == (0, -6)
        assert armed_l.total_cost - free_l.total_cost == pytest.approx(_PRICE)

    def check_free_follower_avoids_the_octave_only_while_priced(self) -> None:
        """Disarmed, the free follower takes the step into two octaves on beat 2; armed at the
        shipped price, it routes to a non-octave vertical there. Both directions are asserted,
        so the fixture cannot pass by never offering the octave."""
        shipped: float = load_solver_config().beat_octave_cost
        assert shipped > 0.0
        l_free, f_free = _solve(_free_follower_on_beat_two(), price=0.0)
        l_armed, f_armed = _solve(_free_follower_on_beat_two(), price=shipped)
        assert f_free.pitch_levels[1] == -1, f_free.pitch_levels
        assert (f_free.pitch_levels[1] - l_free.pitch_levels[1]) % 7 == 0
        assert (f_armed.pitch_levels[1] - l_armed.pitch_levels[1]) % 7 != 0, f_armed.pitch_levels
