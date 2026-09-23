"""The beat-octave price of the joint pair solve (W4) -- `beat_octave_term`.

An octave or unison on two consecutive BEATS with a voice moving between them is the class the
checker reports as `beat_octaves` (`checker.piece_checker_beat_octaves`, a warning). This term is
its price in `solve_episode_pair`, the one live path that co-solves an episode's two voices: the
solver takes any consonant alternative before it and takes it rather than refuse (priced, never
vetoed -- `beat_octave_cost` sits above a hidden octave and below an unprepared strong
dissonance, `data/episode/solver_config.yaml`). Spec: `docs/Tier4_Specs/fingerprints_w4_octaves.md`
section 4.1.

THE ONE BEAT MODEL. The beats are the multiples of `theory.metre.beat_length` on the absolute
frame -- exactly the onsets `theory.metre_beats.beat_onsets_in_range` / `is_beat_onset` yield, the
checker's own -- never `classify_beat`'s strong beats. Onsets are absolute whole-note units from
the piece's bar-1 downbeat, which both production callers pass (their grids are laid from the rep's
or the tail's absolute onset); like `classify_beat`, the term is right only on such a frame.

EVERY BEAT IS PRICED, ATTACKED OR NOT. The checker's sounding walk samples each beat whether or not
a voice attacks on it, so a beat both voices sustain across is a vertical like any other. Merged
position p is sounding over [onsets[p], its next onset) -- onsets[p + 1], or the solve's `end` at
the last position -- so the beat the transition into p decides is the FIRST beat at or after
onsets[p], when it falls inside that span; later beats in the span sound the same state as it and
are `held` against it. Each beat of the solve is therefore priced at exactly one position.

THE PREVIOUS BEAT IS READ ALONG THE BACKPOINTERS. The pair state holds each voice's pitch at the
previous MERGED onset only, so comparing position p with p - 1 would see two beats only when
neither voice attacks between them -- and the class-defining case, a passing note between the two
octaves, would be invisible. The state at the previous beat is therefore recovered by walking
`pred_map` back from the state being extended. That read is NON-MARKOV: it prices the best path
INTO the state, not every path that reaches it (Chaz judges it). The rejected alternative, the last
beat's pitches carried in the state, multiplies the state space under the fixed 500-state beam.

Consistent, not optimal: the chain read is the one the backtrack reconstructs, so a returned path's
cost is exact; but when a voice attacks twice or more after the previous beat, its pitch there is
no longer in the state key, histories with different previous-beat verticals merge at `state`, and
an unpriced twin can be discarded before the price is seen -- the same class of approximation as
the 500-state beam.

MOTION IS ON PITCH LEVELS, the vertical class on DEGREES. Degrees wrap every 7, so an octave leap
keeps its degree: a motion test on degrees would read one voice leaping an octave against a held
note as no motion at all. The degree-unison class is diatonic, so it does not see a raised 6th/7th
that the checker's MIDI class does (the solver works before `spell_line`).

Pure: no module-level mutable state, no argument mutation. Re-exported through the
`episode.solver_costs` facade.
"""
from __future__ import annotations

from fractions import Fraction
from math import ceil

from common.constants import DIATONIC_DEGREE_COUNT
from common.constants_piece import PIECE_OCTAVE_CLASS
from theory.metre import beat_length

from episode.solver_types import PairState, SolverConfig


def _state_at(
    *,
    pred_map: list[dict[PairState, PairState | None]],
    onsets: list[Fraction],
    p: int,
    prior_t: Fraction,
    state: PairState,
) -> PairState:
    """The state that the best path into *state* -- a state at merged position p - 1 -- held at
    *prior_t*: at merged position q, the last onset at or before it (`bisect_right(onsets,
    prior_t) - 1`), read back along the DP's backpointers. The walk finds q itself, one onset
    per backpointer, so the hot loop pays no separate search; the caller guarantees
    onsets[0] <= prior_t < onsets[p]."""
    held: PairState = state
    k: int = p - 1
    while onsets[k] > prior_t:
        prior: PairState | None = pred_map[k][held]
        assert prior is not None, (
            f"beat_octave_term: the backpointer at merged position {k} is None -- only the seed "
            f"(position 0) has no predecessor, so pred_map is not the pair DP's own backpointer "
            f"table for positions 0..{p - 1}, or {prior_t} lies before the solve's first onset")
        held = prior
        k -= 1
    return held


def beat_octave_term(
    *,
    metre: tuple[int, int],
    onsets: list[Fraction],
    p: int,
    end: Fraction,
    state: PairState,
    pred_map: list[dict[PairState, PairState | None]],
    leader_pl: int,
    follower_pl: int,
    leader_degrees: dict[int, int],
    follower_degrees: dict[int, int],
    config: SolverConfig,
) -> float:
    """`config.beat_octave_cost` when the transition from *state* (at merged position p - 1) to
    (*leader_pl*, *follower_pl*) at merged position *p* sounds an octave/unison on the first beat
    of p's span -- the first beat at or after onsets[p], before the next onset -- whose previous
    beat, on the best path into *state*, sounded an octave/unison too, and at least one voice's
    PITCH LEVEL differs between the two beats; else 0.0.

    *onsets* is the merged grid (sorted, absolute), *end* the solve's end (where the last merged
    position stops sounding), *pred_map* the DP's backpointers for positions 0..p - 1, and the
    degree maps are each voice's pitch level -> scale degree. Guards run cheapest first: the
    current vertical, the beat inside the span, the solve's opening, then the backpointer walk."""
    if ((follower_degrees[follower_pl] - leader_degrees[leader_pl])
            % DIATONIC_DEGREE_COUNT != PIECE_OCTAVE_CLASS):  # lawcheck: L028 a degree identity
        return 0.0
    # *end* is where the FIRST voice stops sounding: a merged position at or past it has one voice
    # left and no vertical to price, and a span it cuts short closes there (duetto C/1001's
    # 31/8 against an end of 15/4 asserted here before).
    if onsets[p] >= end:
        return 0.0
    beat: Fraction = beat_length(metre=metre)
    beat_t: Fraction = ceil(onsets[p] / beat) * beat
    next_onset: Fraction = min(onsets[p + 1], end) if p + 1 < len(onsets) else end
    assert next_onset > onsets[p], (
        f"beat_octave_term: merged position {p} at {onsets[p]} is not followed by a later onset "
        f"({next_onset}) -- the merged grid must be strictly increasing")
    if beat_t >= next_onset:
        return 0.0
    prior_t: Fraction = beat_t - beat
    if prior_t < onsets[0]:
        return 0.0
    prior: PairState = _state_at(
        pred_map=pred_map, onsets=onsets, p=p, prior_t=prior_t, state=state)
    if ((follower_degrees[prior[3]] - leader_degrees[prior[1]])
            % DIATONIC_DEGREE_COUNT != PIECE_OCTAVE_CLASS):  # lawcheck: L028 a degree identity
        return 0.0
    if (prior[1], prior[3]) == (leader_pl, follower_pl):
        return 0.0
    return config.beat_octave_cost
