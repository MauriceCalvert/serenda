"""Construct-and-select for D3 episode voice-exchange (S15 step 2): both directions.

An invertible fragment offers a certified exchange and the ranking deploys it
before plain; a bare fifth's exchange is refused at the octave but clean at the
tenth/twelfth -- the distance-selective falsifier that pins episode_exchange to
certify's authority (invertibility_profile agrees).
"""
from fractions import Fraction

from common.constants import FULL_MIDI_RANGE
from counterpoint.diminish import diminish_candidates
from counterpoint.duration_window import CORPUS_NOTE_VALUE_SHARE, default_window
from counterpoint.episode_exchange import (
    candidate_arrangements,
    certified_exchanges,
    rank_seated,
)

_METRE: tuple[int, int] = (4, 4)
_KEY: str = "C"
_Q: Fraction = Fraction(1, 4)
_H: Fraction = Fraction(1, 2)

# third-over-pedal: 3-2-3 over a held tonic; invertible at 8/10/12 (certify fixture).
_SUBJ = ([3, 2, 3], [_Q, _Q, _H], [0, -1, 0], 4)
_CS = ([1, 1, 1], [_Q, _Q, _H], [0, 0, 0], 3)


def check_plain_always_a_clean_candidate() -> None:
    arrs = candidate_arrangements(_SUBJ, _CS, _KEY, _METRE)
    plains = [a for a in arrs if a.kind == "plain"]
    assert len(plains) == 1 and plains[0].clean, arrs


def check_invertible_fragment_offers_a_clean_exchange() -> None:
    arrs = candidate_arrangements(_SUBJ, _CS, _KEY, _METRE)
    assert any(a.kind.startswith("exchange") and a.clean for a in arrs), arrs


def check_certified_returns_clean_sorted_by_objective() -> None:
    from theory.harmony import realise_statement_voices
    from counterpoint.objective_realised import objective_score
    ranked = certified_exchanges(_SUBJ, _CS, _KEY, _METRE)
    assert ranked and all(a.clean for a in ranked), ranked
    scores = [objective_score(realise_statement_voices(voices=a.voices, key=_KEY, metre=_METRE), _METRE)
              for a in ranked]
    assert scores == sorted(scores, reverse=True), list(zip([a.kind for a in ranked], scores))


def check_distance_selective_octave_refused_tenth_twelfth_clean() -> None:
    # a bare strong-beat fifth inverts to a fourth at the octave (unprepared
    # dissonance) but to a sixth at the tenth and an octave at the twelfth.
    subj = ([5], [_H], [0], 4)
    cs = ([1], [_H], [0], 3)
    arrs = {a.kind: a for a in candidate_arrangements(subj, cs, _KEY, _METRE)}
    assert not arrs["exchange@8"].clean, arrs["exchange@8"]
    assert arrs["exchange@10"].clean and arrs["exchange@12"].clean, arrs


def check_rank_seated_keeps_seat_clean_ranked_and_gates_range() -> None:
    # S16.1: variants are seated at their own opening octaves and certified THERE. A stepwise
    # fragment over a held tonic offers seat-clean pairings, ranked by the objective; a compass
    # that excludes the subject's register rejects every pairing (the range gate is live).
    window = default_window()
    subjects = diminish_candidates(
        ([3, 2], [_Q, _Q], [0, -1], 4), Fraction(1), window, CORPUS_NOTE_VALUE_SHARE, "S", 3,
    )
    held_tonic = ([1], [Fraction(1)], [0], 3)
    pairs = [(s, held_tonic) for s in subjects]
    generous = dict.fromkeys((0, 1), FULL_MIDI_RANGE)
    seated = rank_seated(pairs, _KEY, _METRE, generous)
    assert seated, "a stepwise fragment over a held tonic offered no seat-clean pairing"
    assert [e.score for e in seated] == sorted([e.score for e in seated], reverse=True), seated
    tight = {0: (0, 40), 1: (0, 40)}     # nothing above MIDI 40 -- the subject (octave 4) is out
    assert rank_seated(pairs, _KEY, _METRE, tight) == [], (
        "the range gate admitted a pairing whose subject is out of its compass"
    )
