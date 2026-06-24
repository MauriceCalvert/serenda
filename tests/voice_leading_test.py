"""Falsifiable guard for the shared voice-leading primitives (#0090).

`episode/voice_leading.py` promotes two judgements that were open-coded
independently in the renderer and the solver to single sources of truth:

* `is_crossed` -- the voice-crossing / side-of predicate the renderer's
  `_uncrossed_opening_knots` (negated as its `uncrossed` test), the renderer's
  `was_crossed` in `_render_repetition`, and the solver's `voice_crossing_cost`
  all consume.
* `dissonance_class` -- the diatonic interval-class classifier the renderer's
  `_decouple_locked_knots`/`knot_safe` and the solver's `dissonance_at_departure`
  consume.

This test pins both to the EXACT boundary of the logic they replaced, swept
across the position / degree space, so an off-by-one flip (`<` vs `<=`) or a
mis-categorised interval (a fourth labelled consonant) would fail. Per the
CLAUDE.md validator rule each guard ships with a `check_*_rejects_*` fixture it
MUST reject, proving the comparison is live rather than vacuous.
"""
from __future__ import annotations

from episode.voice_leading import (
    TRITONE_PAIRS_MAJOR,
    TRITONE_PAIRS_MINOR,
    DissonanceClass,
    dissonance_class,
    is_crossed,
)

# The position space the renderer/solver realise verticals over. Wide enough to
# straddle the boundary from both sides and to include equality (the off-by-one
# trap: equality must NOT be a crossing).
_POS_RANGE: range = range(-10, 11)
_DEGREES: range = range(1, 8)


# ---------------------------------------------------------------------------
# Open-coded references -- copied VERBATIM from the sites is_crossed replaced.
# ---------------------------------------------------------------------------


def _ref_uncrossed_opening(open_pos: int, leader_pos: int, above: bool) -> bool:
    """The `uncrossed` test from `_uncrossed_opening_knots` (and its `cand_ok`
    twin), before the rewire. `uncrossed == not is_crossed`."""
    return open_pos >= leader_pos if above else open_pos <= leader_pos


def _ref_was_crossed(open_pos: int, leader_pos: int, follower_above: bool) -> bool:
    """The `was_crossed` test from `_render_repetition`, before the rewire."""
    return (
        open_pos < leader_pos if follower_above
        else open_pos > leader_pos
    )


def _ref_crossing_cost_applies(
    follower_pl: int, leader_pl: int, leader_above: bool
) -> bool:
    """Whether `voice_crossing_cost` returned a NONZERO cost, before the
    rewire. `is_above` there is the LEADER's side."""
    if leader_above and follower_pl > leader_pl:
        return True
    if not leader_above and follower_pl < leader_pl:
        return True
    return False


# ---------------------------------------------------------------------------
# is_crossed boundary equivalence
# ---------------------------------------------------------------------------


def check_is_crossed_matches_uncrossed_opening_knots() -> None:
    for above in (True, False):
        for open_pos in _POS_RANGE:
            for leader_pos in _POS_RANGE:
                got: bool = not is_crossed(
                    pos=open_pos, other_pos=leader_pos, pos_is_above=above,
                )
                want: bool = _ref_uncrossed_opening(
                    open_pos=open_pos, leader_pos=leader_pos, above=above,
                )
                assert got == want, (
                    f"is_crossed disagrees with _uncrossed_opening_knots at "
                    f"open_pos={open_pos} leader_pos={leader_pos} above={above}: "
                    f"got uncrossed={got}, want {want}"
                )


def check_is_crossed_matches_was_crossed() -> None:
    for follower_above in (True, False):
        for open_pos in _POS_RANGE:
            for leader_pos in _POS_RANGE:
                got: bool = is_crossed(
                    pos=open_pos, other_pos=leader_pos,
                    pos_is_above=follower_above,
                )
                want: bool = _ref_was_crossed(
                    open_pos=open_pos, leader_pos=leader_pos,
                    follower_above=follower_above,
                )
                assert got == want, (
                    f"is_crossed disagrees with was_crossed at "
                    f"open_pos={open_pos} leader_pos={leader_pos} "
                    f"follower_above={follower_above}: got {got}, want {want}"
                )


def check_is_crossed_matches_voice_crossing_cost() -> None:
    for leader_above in (True, False):
        for follower_pl in _POS_RANGE:
            for leader_pl in _POS_RANGE:
                got: bool = is_crossed(
                    pos=follower_pl, other_pos=leader_pl,
                    pos_is_above=not leader_above,
                )
                want: bool = _ref_crossing_cost_applies(
                    follower_pl=follower_pl, leader_pl=leader_pl,
                    leader_above=leader_above,
                )
                assert got == want, (
                    f"is_crossed disagrees with voice_crossing_cost at "
                    f"follower_pl={follower_pl} leader_pl={leader_pl} "
                    f"leader_above={leader_above}: got {got}, want {want}"
                )


def check_is_crossed_equality_is_not_a_crossing() -> None:
    # The off-by-one trap: two voices on the SAME position have not crossed.
    for pos in _POS_RANGE:
        for above in (True, False):
            assert not is_crossed(
                pos=pos, other_pos=pos, pos_is_above=above,
            ), f"equality must not be a crossing at pos={pos} above={above}"


def check_is_crossed_rejects_off_by_one_flip() -> None:
    """Falsifiability: a `<=`/`>=` (off-by-one) variant of is_crossed must
    DISAGREE with the real predicate somewhere -- proving the boundary sweep
    above would catch such a flip, not pass vacuously."""

    def flipped(pos: int, other_pos: int, pos_is_above: bool) -> bool:
        # The off-by-one mutant: equality counted as a crossing.
        if pos_is_above:
            return pos <= other_pos
        return pos >= other_pos

    disagreed: bool = False
    for above in (True, False):
        for pos in _POS_RANGE:
            for other in _POS_RANGE:
                if is_crossed(
                    pos=pos, other_pos=other, pos_is_above=above,
                ) != flipped(pos=pos, other_pos=other, pos_is_above=above):
                    disagreed = True
    assert disagreed, (
        "an off-by-one flip of is_crossed was indistinguishable from the real "
        "predicate over the swept space -- the boundary guard is vacuous"
    )


# ---------------------------------------------------------------------------
# dissonance_class category equivalence
# ---------------------------------------------------------------------------

# The reference taxonomy, stated independently of the implementation: keyed on
# the diatonic interval class (upper - lower) % 7 plus the mode's tritone set.
# class 0 unison/octave, 2 third, 4 fifth, 5 sixth -> consonant; 1 second,
# 6 seventh -> second/seventh; 3 fourth; tritone overrides by degree pair.
_CONSONANT_CLASSES: frozenset[int] = frozenset({0, 2, 4, 5})


def _ref_dissonance_class(
    upper: int, lower: int, mode: str
) -> DissonanceClass:
    pairs: frozenset[frozenset[int]] = (
        TRITONE_PAIRS_MAJOR if mode == "major" else TRITONE_PAIRS_MINOR
    )
    if frozenset({upper, lower}) in pairs:
        return DissonanceClass.TRITONE
    ic: int = (upper - lower) % 7
    if ic in _CONSONANT_CLASSES:
        return DissonanceClass.CONSONANCE
    if ic in (1, 6):
        return DissonanceClass.SECOND_SEVENTH
    return DissonanceClass.FOURTH


def check_dissonance_class_matches_reference_taxonomy() -> None:
    for mode in ("major", "minor"):
        for upper in _DEGREES:
            for lower in _DEGREES:
                got: DissonanceClass = dissonance_class(
                    upper_degree=upper, lower_degree=lower, mode=mode,
                )
                want: DissonanceClass = _ref_dissonance_class(
                    upper=upper, lower=lower, mode=mode,
                )
                assert got == want, (
                    f"dissonance_class({upper},{lower},{mode}) = {got}, "
                    f"want {want}"
                )


def check_dissonance_class_known_intervals() -> None:
    # A unison and an octave-class interval are consonant.
    assert dissonance_class(
        upper_degree=1, lower_degree=1, mode="major",
    ) == DissonanceClass.CONSONANCE
    # A third (degrees 3 over 1, class 2) is consonant.
    assert dissonance_class(
        upper_degree=3, lower_degree=1, mode="major",
    ) == DissonanceClass.CONSONANCE
    # A fifth (5 over 1, class 4) is consonant.
    assert dissonance_class(
        upper_degree=5, lower_degree=1, mode="major",
    ) == DissonanceClass.CONSONANCE
    # A sixth (6 over 1, class 5) is consonant.
    assert dissonance_class(
        upper_degree=6, lower_degree=1, mode="major",
    ) == DissonanceClass.CONSONANCE
    # A second (2 over 1, class 1) is a second/seventh dissonance.
    assert dissonance_class(
        upper_degree=2, lower_degree=1, mode="major",
    ) == DissonanceClass.SECOND_SEVENTH
    # A seventh (7 over 1, class 6) is a second/seventh dissonance.
    assert dissonance_class(
        upper_degree=7, lower_degree=1, mode="major",
    ) == DissonanceClass.SECOND_SEVENTH
    # A bare fourth (4 over 1, class 3) is its own FOURTH class, NOT consonant.
    assert dissonance_class(
        upper_degree=4, lower_degree=1, mode="major",
    ) == DissonanceClass.FOURTH
    # The major 4-over-7 (and 7-over-4) tritone overrides the bare class.
    assert dissonance_class(
        upper_degree=4, lower_degree=7, mode="major",
    ) == DissonanceClass.TRITONE
    assert dissonance_class(
        upper_degree=7, lower_degree=4, mode="major",
    ) == DissonanceClass.TRITONE
    # The minor 2-over-6 tritone: interval class 4 (a fifth) by raw class, yet
    # the pair forces TRITONE -- the precedence the solver relied on.
    assert dissonance_class(
        upper_degree=2, lower_degree=6, mode="minor",
    ) == DissonanceClass.TRITONE


def check_dissonance_class_rejects_fourth_labelled_consonant() -> None:
    """Falsifiability: a mutant that folds the FOURTH into CONSONANCE (the
    classic mis-categorisation -- treating the bare fourth as consonant) must
    DISAGREE with the real classifier, proving the taxonomy sweep would catch
    it."""

    def mutant(upper: int, lower: int, mode: str) -> DissonanceClass:
        cls: DissonanceClass = dissonance_class(
            upper_degree=upper, lower_degree=lower, mode=mode,
        )
        if cls == DissonanceClass.FOURTH:
            return DissonanceClass.CONSONANCE
        return cls

    disagreed: bool = False
    for mode in ("major", "minor"):
        for upper in _DEGREES:
            for lower in _DEGREES:
                if dissonance_class(
                    upper_degree=upper, lower_degree=lower, mode=mode,
                ) != mutant(upper=upper, lower=lower, mode=mode):
                    disagreed = True
    assert disagreed, (
        "a fourth-as-consonant mutant was indistinguishable from the real "
        "classifier -- the taxonomy guard is vacuous"
    )
