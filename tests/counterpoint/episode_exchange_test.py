"""Construct-and-select for D3 episode voice-exchange (S15 step 2): both directions.

An invertible fragment offers a certified exchange and the ranking deploys it
before plain; a bare fifth's exchange is refused at the octave but clean at the
tenth/twelfth -- the distance-selective falsifier that pins episode_exchange to
certify's authority (invertibility_profile agrees).

The seated ranking prices W4 (octaves on consecutive beats, a warning that steers and never
gates): fewest beat octaves first, then the objective; counted on the pair that will be SEATED
(the interval lift when one seats) at the rep's own beat phase. Every fixture below is authored
by hand, its MIDI and the counts derived on paper in its comment -- none is taken from composed
output (E008).
"""
from fractions import Fraction

from common.constants import FULL_MIDI_RANGE
from counterpoint.diminish import diminish_candidates
from counterpoint.duration_window import CORPUS_NOTE_VALUE_SHARE, default_window
from counterpoint.episode_exchange import (
    candidate_arrangements,
    certified_exchanges,
    rank_seated,
    rank_seated_refusing,
    seated_at_interval,
)
from episode.render_exchange_interval import exchange_cs_options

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
    seated = rank_seated(pairs, _KEY, _METRE, generous, interval=None, onset=Fraction(0))
    assert seated, "a stepwise fragment over a held tonic offered no seat-clean pairing"
    keys = [(e.beat_octaves, -e.score) for e in seated]
    assert keys == sorted(keys), f"not ranked fewest beat octaves first, then best objective: {keys}"
    tight = {0: (0, 40), 1: (0, 40)}     # nothing above MIDI 40 -- the subject (octave 4) is out
    assert rank_seated(pairs, _KEY, _METRE, tight, interval=None, onset=Fraction(0)) == [], (
        "the range gate admitted a pairing whose subject is out of its compass"
    )


# --- W4: the seated ranking prices octaves on consecutive beats -------------------------------

_GENEROUS: dict[int, tuple[int, int]] = dict.fromkeys((0, 1), FULL_MIDI_RANGE)
_E: Fraction = Fraction(1, 8)

# One subject over two countersubjects, 4/4 in quarters. Subject C5 E5 D5 C5 (72 76 74 72).
_OCT_SUBJ = ([1, 3, 2, 1], [_Q] * 4, [0, 2, 1, 0], 5)
# OCTAVE-BEARING, HIGHER objective: C4 E3 F3 A3 (60 52 53 57). Beat verticals 12, 24, 21, 15 --
# an octave on beat 1 then another on beat 2 in contrary motion (72->76 over 60->52): ONE beat
# octave, and D013 exempts it (contrary). Every step is contrary, so the objective is 380
# (subject 130 + bass 115 + contrary 90 + imperfect 45).
_OCT_CS = ([1, 3, 4, 6], [_Q] * 4, [0, -5, -4, -2], 4)
# CLEAN, LOWER objective: C4 C4 B3 A3 (60 60 59 57). Verticals 12, 16, 15, 15 -- the beat-1 octave
# is followed by a third: NO beat octave. Oblique then similar motion earns no contrary reward, so
# the objective is 280 (subject 130 + bass 90 + imperfect 60).
_CLEAN_CS = ([1, 1, 7, 6], [_Q] * 4, [0, 0, -1, -2], 4)


def check_a_clean_seat_outranks_an_octave_bearing_seat_with_a_higher_objective() -> None:
    """MUST REJECT the objective-only order: the octave-bearing pairing scores HIGHER, so the old
    `-score` key ranks it first; the W4 key must rank the beat-clean pairing first anyway."""
    seated = rank_seated(
        [(_OCT_SUBJ, _OCT_CS), (_OCT_SUBJ, _CLEAN_CS)], _KEY, _METRE, _GENEROUS,
        interval=None, onset=Fraction(0))
    assert len(seated) == 2, f"both authored pairings are seat-clean by construction: {seated}"
    octave = next(e for e in seated if e.cs == _OCT_CS)
    clean = next(e for e in seated if e.cs == _CLEAN_CS)
    assert (octave.beat_octaves, clean.beat_octaves) == (1, 0), (octave, clean)
    assert (octave.score, clean.score) == (380, 280), (
        f"the fixture's paper objective no longer holds: {octave.score}, {clean.score}")
    assert seated[0] is clean, (
        f"a seat with {octave.beat_octaves} beat octave (objective {octave.score}) outranked a "
        f"beat-clean seat (objective {clean.score}) -- the ranking is not (beat_octaves, -score)")


def check_octave_only_seats_are_still_returned() -> None:
    """Priced, never vetoed (the 2026-09-18 ruling): a pairing whose only seat carries the class is
    returned, and nothing is refused on its account."""
    seated, refused = rank_seated_refusing(
        [(_OCT_SUBJ, _OCT_CS)], _KEY, _METRE, _GENEROUS, interval=None, onset=Fraction(0))
    assert [e.beat_octaves for e in seated] == [1], seated
    assert "beat_octaves" not in refused, refused


# Phase: subject C5 D5 E5 D5 (72 74 76 74) over C4 G3 E3 F3 (60 55 52 53), all eighths; verticals
# 12, 19, 24, 21, every step contrary. Placed ON the beat (onset 0) the beats sample eighths 1 and 3
# -- octave, octave: ONE beat octave. Placed an eighth late (onset 1/8) the piece's beats fall on
# eighths 2 and 4 -- a fifth, then a sixth: NONE.
_PHASE_SUBJ = ([1, 2, 3, 2], [_E] * 4, [0, 1, 2, 1], 5)
_PHASE_CS = ([1, 5, 3, 4], [_E] * 4, [0, -3, -5, -4], 4)


def check_the_count_reads_the_rep_at_its_own_beat_phase() -> None:
    """The count is taken where the rep lands in the piece (*onset*), never on the fragment's own
    beats: the same pairing carries one beat octave on the beat and none an eighth late."""
    counts = [
        rank_seated([(_PHASE_SUBJ, _PHASE_CS)], _KEY, _METRE, _GENEROUS,
                    interval=None, onset=onset)[0].beat_octaves
        for onset in (Fraction(0), _E)
    ]
    assert counts == [1, 0], f"beat octaves on the beat / an eighth late: {counts}"


# Interval lift: subject E4 G4 F4 E4 (64 67 65 64) over C4 E3 F3 C4 (60 52 53 60). The PLAIN pair's
# beat verticals are 4, 15, 12, 4 -- a third, a tenth, an octave, a third: no beat octave. At the
# TENTH a third inverts to an octave, so the lifted CS (degrees +2: E G A E, seated above the
# subject) opens octave, then unison/octave in contrary motion: ONE beat octave on the pair the
# duetto's carrier seats first.
_LIFT_SUBJ = ([3, 5, 4, 3], [_Q] * 4, [0, 2, 1, 0], 4)
_LIFT_CS = ([1, 3, 4, 1], [_Q] * 4, [0, -5, -4, 0], 4)


def check_with_an_interval_the_count_reads_the_lifted_countersubject() -> None:
    """MUST REJECT counting the ranked plain pair when the carrier will seat the lift: the plain
    pair is beat-clean, the lifted pair carries one beat octave, so a count on the wrong pair reads 0.
    The seat carries the lift it priced, and the carrier offers exactly that lift first."""
    plain = rank_seated(
        [(_LIFT_SUBJ, _LIFT_CS)], _KEY, _METRE, _GENEROUS, interval=None, onset=Fraction(0))
    lifted = rank_seated(
        [(_LIFT_SUBJ, _LIFT_CS)], _KEY, _METRE, _GENEROUS, interval=10, onset=Fraction(0))
    assert [(e.lifted, e.beat_octaves) for e in plain] == [(None, 0)], plain
    assert len(lifted) == 1 and lifted[0].lifted is not None, (
        f"the authored tenth-invertible pairing did not seat its lift: {lifted}")
    assert list(lifted[0].lifted[0]) == [3, 5, 6, 3], lifted[0].lifted
    assert lifted[0].beat_octaves == 1, (
        f"the count read {lifted[0].beat_octaves} beat octaves: it did not read the LIFTED "
        "countersubject the carrier seats")
    assert lifted[0].lifted == seated_at_interval(
        _LIFT_SUBJ, _LIFT_CS, 10, _KEY, _METRE, _GENEROUS), "the seat carries a different lift"
    assert exchange_cs_options(lifted=lifted[0].lifted, cs=lifted[0].cs) == [
        lifted[0].lifted, _LIFT_CS], "the carrier does not offer the priced lift first"
    assert exchange_cs_options(lifted=None, cs=_LIFT_CS) == [_LIFT_CS]
