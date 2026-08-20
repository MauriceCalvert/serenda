# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""Fragment diminution (design S16): both directions.

The stepwise walk is all diatonic steps (a leap would break it) yet reaches its target and
oscillates (a static line would break it); the diminution fills the whole rep span exactly (no
rest), keeps the structural pitches on their onsets, is deterministic per token, and NEVER leaps
within an all-step fragment's fill (the #0313-safety property -- a leap off a second is what the
detector catches, and the diminution emits none). Integration: the cross-variant ranker admits
only certify-clean arrangements.
"""
from fractions import Fraction

from counterpoint.diminish import _EXCURSION, diminish_candidates, dovetail_candidates
from counterpoint.diminish_walk import derived_degrees, running_walk, stepwise_walk
from counterpoint.duration_window import (
    CORPUS_NOTE_VALUE_SHARE,
    CS_NOTE_VALUE_SHARE,
    default_window,
)
from counterpoint.episode_exchange import ranked_over_variants

_METRE: tuple[int, int] = (4, 4)
_KEY: str = "C"
_Q: Fraction = Fraction(1, 4)
_H: Fraction = Fraction(1, 2)
_WINDOW = default_window()

# A stepwise 2-note fragment (degree 3 -> 2) budget 1/2, diminished to fill a whole-note span:
# the tail (3/4 of the span) is the fill under test.
_FRAG = ([3, 2], [_Q, _Q], [0, -1], 4)
_SPAN: Fraction = Fraction(1)


def _onsets(durs: list[Fraction]) -> list[Fraction]:
    out: list[Fraction] = []
    acc: Fraction = Fraction(0)
    for d in durs:
        out.append(acc)
        acc += d
    return out


def check_stepwise_walk_is_all_diatonic_steps() -> None:
    for pl_from, target, n in ((0, 3, 5), (0, 0, 4), (2, -2, 3), (-1, 4, 8)):
        w = stepwise_walk(pl_from, target, n)
        assert len(w) == n and w[0] == pl_from, w
        assert all(abs(b - a) == 1 for a, b in zip(w, w[1:])), (pl_from, target, n, w)


def check_stepwise_walk_reaches_target_then_oscillates() -> None:
    assert stepwise_walk(0, 3, 5) == [0, 1, 2, 3, 2], stepwise_walk(0, 3, 5)
    assert stepwise_walk(2, 2, 4) == [2, 1, 2, 1], stepwise_walk(2, 2, 4)   # a neighbour turn


def check_stepwise_walk_single_onset_is_the_anchor() -> None:
    assert stepwise_walk(5, 5, 1) == [5]
    assert stepwise_walk(5, -3, 1) == [5]     # n == 1 ignores the target


def check_running_walk_is_stepwise_and_stays_in_band() -> None:
    for pl_from, n, hw, direction in ((0, 12, 4, 1), (5, 20, 3, -1), (-2, 8, 2, 1)):
        w = running_walk(pl_from, n, hw, direction)
        assert len(w) == n and w[0] == pl_from, w
        assert all(abs(b - a) == 1 for a, b in zip(w, w[1:])), w        # a running scale
        assert min(w) >= pl_from - hw and max(w) <= pl_from + hw, w     # reflects, never a cap


def check_running_walk_does_not_loop_a_short_cell() -> None:
    # the literal_repeat fix: a long reflected scale must not repeat a <=4-event cell 3x.
    w = running_walk(0, 24, 4, 1)
    cells = [tuple(w[i:i + 4]) for i in range(len(w) - 3)]
    assert max(cells.count(c) for c in cells) < 3, (
        "the running walk looped a 4-event cell 3x -- literal_repeat is back"
    )


def check_derived_degrees_wrap() -> None:
    assert derived_degrees(3, 0, [0, -1, 0, 1]) == [3, 2, 3, 4]
    assert derived_degrees(1, 0, [0, -1]) == [1, 7]     # a step below the tonic wraps to 7


def check_every_variant_fills_the_span_exactly() -> None:
    for v in diminish_candidates(_FRAG, _SPAN, _WINDOW, CORPUS_NOTE_VALUE_SHARE, "tok", 4):
        _, durs, pls, _ = v
        assert sum(durs, Fraction(0)) == _SPAN, (durs, sum(durs, Fraction(0)))
        assert len(durs) == len(pls), v
        assert all(d in CORPUS_NOTE_VALUE_SHARE for d in durs), durs


def check_structural_pitches_stay_on_their_onsets() -> None:
    struct_onsets = _onsets(_FRAG[1])          # [0, 1/4]
    for v in diminish_candidates(_FRAG, _SPAN, _WINDOW, CORPUS_NOTE_VALUE_SHARE, "tok", 4):
        _, durs, pls, _ = v
        at = dict(zip(_onsets(durs), pls))
        for onset, pl in zip(struct_onsets, _FRAG[2]):
            assert at.get(onset) == pl, (onset, pl, at)


def check_tail_run_stays_born_in_compass() -> None:
    # the physical_leap fix: every pitch level lies within _EXCURSION of a structural anchor, so
    # the figure never wanders out of tessitura and the seam leap stays small.
    anchors = _FRAG[2]
    for v in diminish_candidates(_FRAG, _SPAN, _WINDOW, CORPUS_NOTE_VALUE_SHARE, "tok", 4):
        _, _, pls, _ = v
        assert all(min(abs(pl - a) for a in anchors) <= _EXCURSION for pl in pls), pls


def check_minimal_variant_keeps_interior_onsets() -> None:
    minimal = diminish_candidates(_FRAG, _SPAN, _WINDOW, CORPUS_NOTE_VALUE_SHARE, "tok", 4)[0]
    _, durs, _, _ = minimal
    # variant 0 leaves the interior structural notes unsubdivided: the first onset is the whole
    # first structural duration, only the terminal is filled.
    assert durs[0] == _FRAG[1][0], durs


def check_diminish_is_deterministic_and_varies_across_the_set() -> None:
    a = diminish_candidates(_FRAG, _SPAN, _WINDOW, CORPUS_NOTE_VALUE_SHARE, "tok", 4)
    b = diminish_candidates(_FRAG, _SPAN, _WINDOW, CORPUS_NOTE_VALUE_SHARE, "tok", 4)
    assert a == b, "same token must reproduce the candidates byte-for-byte (A005)"
    rhythms = {tuple(v[1]) for v in a}
    assert len(rhythms) > 1, "the candidate set carried a single rhythm -- no variety to select from"


def check_all_step_fragment_never_leaps_within_its_fill() -> None:
    # _FRAG's only structural interval is a step (pl 0 -> -1), so a correct stepwise diminution
    # is stepwise EVERYWHERE: every delta is a step (+/-1) or a boundary repeat (0), never a leap.
    # A leap off a held second is exactly the #0313 shape; emitting none is the safety property.
    for v in diminish_candidates(_FRAG, _SPAN, _WINDOW, CORPUS_NOTE_VALUE_SHARE, "tok", 4):
        _, _, pls, _ = v
        assert all(abs(b - a) <= 1 for a, b in zip(pls, pls[1:])), (
            f"the diminution leapt within an all-step fragment's fill: {pls}"
        )


def check_dovetail_pairs_interlock_one_carrier_one_support() -> None:
    # S16.3: every pair has exactly ONE voice carrying a running fill and ONE supporting its
    # structural line held -- so two 16ths never attack together. Both lines fill the span (no
    # rest), and the carrier role alternates across the set.
    subj = ([3, 2], [_Q, _Q], [0, -1], 4)
    cs = ([1, 1], [_Q, _Q], [0, 0], 3)
    span = Fraction(1)
    pairs = dovetail_candidates(
        subj, cs, span, _WINDOW, CORPUS_NOTE_VALUE_SHARE, CS_NOTE_VALUE_SHARE, "tok", 3,
    )
    assert pairs, "no dovetail pairs"
    saw_subj_support = saw_cs_support = False
    for s, c in pairs:
        assert sum(s[1], Fraction(0)) == span and sum(c[1], Fraction(0)) == span, (s, c)
        s_support = len(s[1]) == len(subj[1])     # support adds no onset
        c_support = len(c[1]) == len(cs[1])
        assert s_support != c_support, (len(s[1]), len(c[1]))   # exactly one supports
        saw_subj_support |= s_support
        saw_cs_support |= c_support
    assert saw_subj_support and saw_cs_support, "the carrier role never alternated"


def check_ranker_over_variants_admits_only_clean_arrangements() -> None:
    # a stepwise fragment over a held tonic (a pedal) must offer at least one clean arrangement,
    # and the cross-variant ranker must return ONLY clean ones, sorted by the objective. The held
    # tonic is passed raw (a single-variant list) so the fixture is robust; the subject is
    # diminished across the full candidate set.
    from theory.harmony import realise_statement_voices
    from counterpoint.objective_realised import objective_score
    subjects = diminish_candidates(_FRAG, _SPAN, _WINDOW, CORPUS_NOTE_VALUE_SHARE, "S", 4)
    held_tonic = [([1], [Fraction(1)], [0], 3)]
    ranked = ranked_over_variants(subjects, held_tonic, _KEY, _METRE)
    assert ranked, "a stepwise fragment over a held tonic offered no clean arrangement"
    assert all(a.clean for a in ranked), ranked
    scores = [objective_score(realise_statement_voices(voices=a.voices, key=_KEY, metre=_METRE), _METRE)
              for a in ranked]
    assert scores == sorted(scores, reverse=True), list(zip([a.kind for a in ranked], scores))
