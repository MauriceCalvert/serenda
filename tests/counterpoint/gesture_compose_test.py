# Degree convention: 1-based (tonic=1, leading tone=7)

"""Gesture-first subject composer: falsifiers (E007) + construction guarantees.

Covers the single-line legality checker (gesture_legal -- its must-reject fixtures), the head-class
quota schedule (gesture_class), head selection per class (gesture_head), the shape classifier
(gesture_source), and the composer itself (gesture_compose: legal, arrives broadened on a chord tone
of the frame's final slot, truthful zones, budget-exact, deterministic).
"""
import random
from fractions import Fraction

import pytest

from common.constants import HEAD_RHYTHM_CORPUS, HEAD_RHYTHM_DISTINCTIVE
from counterpoint.duration_window import default_window
from counterpoint.gesture_class import class_weights, schedule
from counterpoint.gesture_close import TONIC_ARRIVAL, close, triad_degrees
from counterpoint.gesture_compose import compose_batch, compose_subject
from counterpoint.gesture_rhythm import RhythmSource
from counterpoint.gesture_head import draw_head
from counterpoint.gesture_legal import arrives, is_legal
from counterpoint.gesture_source import (
    ARPEGGIO, HAMMER, HEAD_CLASSES, NEIGHBOUR, OCTAVE_FRAME, RESOLVED_LEAP, SCALE, classify)

_EIGHTH = Fraction(1, 8)
_SIXTEENTH = Fraction(1, 16)
_CROTCHET = Fraction(1, 4)


def _degrees(pls: tuple[int, ...], start: int = 1) -> tuple[int, ...]:
    return tuple(((start - 1 + pl) % 7) + 1 for pl in pls)


def _durs(n: int) -> tuple[Fraction, ...]:
    """A crotchet, then eighths: rhythmic variety before the close, so a fixture refused by one check is
    refused for that check alone (every fixture below has at least six notes for the same reason)."""
    return (_CROTCHET,) + tuple(_EIGHTH for _ in range(n - 1))


# ---- gesture_legal: must-reject fixtures (E007) ---------------------------------------------

def check_legal_rejects_four_note_oscillation() -> None:
    """A period-2 oscillation over four+ notes is refused (D006 asymmetry)."""
    pls = (0, 2, 0, 2, 0, 1)
    assert not is_legal(_degrees(pls), pls, _durs(6), key="C", metre=(4, 4))


def check_legal_rejects_palindrome() -> None:
    """A contour that reads the same reversed is refused (D006 asymmetry)."""
    pls = (0, 2, 4, 4, 2, 0)
    assert not is_legal(_degrees(pls), pls, _durs(6), key="C", metre=(4, 4))


def check_legal_rejects_over_ambitus() -> None:
    """A line spanning more than a twelfth is refused."""
    pls = (0, 3, 6, 9, 12, 11)
    assert not is_legal(_degrees(pls), pls, _durs(6), key="C", metre=(4, 4))


def check_legal_rejects_over_leap() -> None:
    """A single melodic leap wider than an octave is refused."""
    pls = (0, 8, 7, 6, 5, 4)
    assert not is_legal(_degrees(pls), pls, _durs(6), key="C", metre=(4, 4))


def check_legal_accepts_clean_line() -> None:
    """A compact, asymmetric, in-compass line passes."""
    pls = (0, 2, 4, 3, 2, 1)
    assert is_legal(_degrees(pls), pls, _durs(6), key="C", metre=(4, 4))


def check_legal_rejects_a_subject_of_fewer_than_six_notes() -> None:
    """FALSIFIABLE (operator ruling 2026-09-15): five notes are refused, and the same line with a sixth
    note passes -- the floor is the only reason for the refusal."""
    pls = (0, 2, 4, 3, 2, 1)
    assert not is_legal(_degrees(pls[:5]), pls[:5], _durs(5), key="C", metre=(4, 4))
    assert is_legal(_degrees(pls), pls, _durs(6), key="C", metre=(4, 4))


def check_legal_rejects_one_note_value_before_the_close() -> None:
    """FALSIFIABLE (operator ruling 2026-09-15, on subject_C_43_117's four crotchets: "unacceptable,
    shouldn't even be generated"): a line whose notes before its held close are all one value has no
    rhythm -- six 8ths running into a crotchet is refused, the same pitches with a varied opening pass --
    and the four crotchets themselves are refused."""
    pls = (0, 2, 4, 3, 2, 1, 0)
    running = tuple(_EIGHTH for _ in range(6)) + (_CROTCHET,)
    varied = (_CROTCHET, _EIGHTH, _EIGHTH, _EIGHTH, _SIXTEENTH, _SIXTEENTH, _CROTCHET)
    assert not is_legal(_degrees(pls), pls, running, key="C", metre=(4, 4))
    assert is_legal(_degrees(pls), pls, varied, key="C", metre=(4, 4))
    four = (0, 3, 5, 2)
    assert not is_legal(_degrees(four), four, (_CROTCHET,) * 4, key="C", metre=(4, 4))


# ---- gesture_source: the classifier ----------------------------------------------------------

def check_classifier_sorts_the_named_shapes() -> None:
    """Each class's canonical corpus shape classifies to that class."""
    assert classify((0, 1, 2)) == SCALE
    assert classify((0, -1, 0)) == NEIGHBOUR
    assert classify((0, 0, 0)) == HAMMER
    assert classify((0, 2, 4)) == ARPEGGIO
    assert classify((0, 3, 2)) == RESOLVED_LEAP
    assert classify((0, 7, 8)) == OCTAVE_FRAME


# ---- gesture_class: the quota schedule -------------------------------------------------------

def check_schedule_is_exact_and_spread() -> None:
    """Over N draws each class lands within +-1 of its ideal share, the sum is exactly N, and no
    positive-weight class is dropped."""
    n, archetype = 120, "mixed"
    seq = schedule(n, archetype)
    assert len(seq) == n
    weights = class_weights(archetype)
    for cls, weight in weights.items():
        count = seq.count(cls)
        assert abs(count - weight * n) < 1.0, f"{cls}: {count} vs ideal {weight * n}"
        assert count >= 1, f"positive-weight class {cls} dropped"


# ---- gesture_head: selection per class -------------------------------------------------------

def check_draw_head_matches_the_class() -> None:
    """A drawn head is of the requested class, on a window-legal distinctive rhythm, seated at
    the opening degree."""
    window = default_window()
    for cls in HEAD_CLASSES:
        head = draw_head(cls=cls, window=window, start_degree=1, rng=random.Random(3),
                         rhythm_policy=HEAD_RHYTHM_DISTINCTIVE)
        assert classify(head.pitch_levels) == cls
        assert all(d in window.legal_durations for d in head.durations)
        assert len(set(head.durations)) > 1                    # distinctive (non-uniform)
        assert head.degrees == _degrees(head.pitch_levels, start=1)


# ---- gesture_compose: the constructed subject ------------------------------------------------

def check_compose_subject_is_legal_and_arrives() -> None:
    """A composed subject is legal, arrives broadened on the tonic it was given, has truthful ordered
    zones, and fills the frame exactly."""
    subject = compose_subject(cls=RESOLVED_LEAP, metre=(4, 4), n_bars=2, home_key="C",
                              opening_degree=1, rng=random.Random(1000),
                              rhythm=RhythmSource(name="inventions", metre=(4, 4)),
                              arrival_degrees=TONIC_ARRIVAL,
                              head_rhythm_policy=HEAD_RHYTHM_DISTINCTIVE,
                              # The LIBRARY path: its rows are the ones an episode planner spins,
                              # so they carry #0496's zone refusal.
                              zones_must_spin=True)
    assert subject is not None
    assert is_legal(subject.degrees, subject.pitch_levels, subject.durations,
                    key="C", metre=(4, 4))
    assert subject.degrees[-1] == 1 and subject.durations[-1] >= Fraction(1, 8)
    zones = subject.zones
    assert 0 < zones.kopfmotiv_end <= zones.fortspinnung_end <= zones.kadenz_end
    assert zones.kadenz_end == len(subject.degrees)
    assert sum(subject.durations) == Fraction(2)


def check_compose_is_deterministic() -> None:
    """Same seed, same batch (A005/A008)."""
    kw = dict(n=12, metre=(4, 4), n_bars=1, home_key="C", opening_degree=1,
              archetype="mixed", seed=1,
              rhythm=RhythmSource(name="inventions", metre=(4, 4)),
              arrival_degrees=triad_degrees(1), head_rhythm_policy=HEAD_RHYTHM_CORPUS)
    first = compose_batch(**kw)
    second = compose_batch(**kw)
    assert [s.pitch_levels for s in first] == [s.pitch_levels for s in second]
    assert [s.durations for s in first] == [s.durations for s in second]


# ---- the close: a chord tone of the frame's final slot (4.2 step 4) ---------------------------

_INVENTIONS = RhythmSource(name="inventions", metre=(4, 4))


def _batch(*, n_bars: int, home_key: str, arrival: frozenset[int], n: int = 40,
           policy: str = HEAD_RHYTHM_DISTINCTIVE) -> list:
    return compose_batch(n=n, metre=(4, 4), n_bars=n_bars, home_key=home_key, opening_degree=1,
                         archetype="mixed", seed=1000, rhythm=_INVENTIONS, arrival_degrees=arrival,
                         head_rhythm_policy=policy)


def check_triad_degrees_name_root_third_and_fifth() -> None:
    assert triad_degrees(1) == frozenset({1, 3, 5})
    assert triad_degrees(5) == frozenset({5, 7, 2})


def check_legal_rejects_an_arrival_off_the_final_slot() -> None:
    """FALSIFIABLE: a line ending outside the final slot's chord is refused -- ^2 over the tonic slot,
    ^1 over a dominant slot -- and a chord-tone ending passes."""
    assert not arrives((1, 2, 3, 2), triad_degrees(1))
    assert not arrives((5, 4, 3, 1), triad_degrees(5))
    assert arrives((1, 2, 3, 5), triad_degrees(1))
    assert arrives((5, 6, 7), triad_degrees(5))


def check_close_refuses_an_empty_or_out_of_range_arrival() -> None:
    """FALSIFIABLE: the arrival set is the caller's contract -- empty, or a degree outside 1..7, is
    refused with the fix named rather than silently falling back to the tonic."""
    with pytest.raises(AssertionError, match="arrival degrees"):
        close(0, 1, 4, 4, arrival_degrees=frozenset(), rng=random.Random(1))
    with pytest.raises(AssertionError, match="arrival degrees"):
        close(0, 1, 4, 4, arrival_degrees=frozenset({8}), rng=random.Random(1))


def check_a_single_arrival_degree_is_not_a_draw() -> None:
    """The canon family passes the tonic alone: that close consumes no randomness, so its subjects
    stay what the unconditional tonic close composed. A three-degree slot does draw on the rng."""
    rng = random.Random(7)
    before = rng.getstate()
    notes = close(2, 1, 6, 4, arrival_degrees=TONIC_ARRIVAL, rng=rng)
    assert rng.getstate() == before, "a one-degree arrival must not touch the subject's rng"
    assert _degrees((notes[-1][0],))[0] == 1
    close(2, 1, 6, 4, arrival_degrees=triad_degrees(1), rng=rng)
    assert rng.getstate() != before, "a chord-tone arrival is drawn on the subject's rng (D018)"


def check_one_bar_subjects_arrive_on_the_tonic_triad_by_a_live_draw() -> None:
    """A 1-bar frame closes on its tonic slot: every composed subject ends on ^1, ^3 or ^5, and the
    arrival is DRAWN -- more than one of them occurs, never the tonic alone."""
    subjects = _batch(n_bars=1, home_key="C", arrival=triad_degrees(1))
    finals = {s.degrees[-1] for s in subjects}
    assert subjects and finals <= {1, 3, 5}, finals
    assert len(finals) > 1, f"the arrival never varied over {len(subjects)} subjects: {finals}"


def check_two_bar_subjects_arrive_on_the_dominant_triad() -> None:
    """A 2-bar frame's skeleton is I then V: every composed subject ends on ^5, ^7 or ^2."""
    subjects = _batch(n_bars=2, home_key="C", arrival=triad_degrees(5))
    finals = {s.degrees[-1] for s in subjects}
    assert subjects and finals <= {5, 7, 2}, finals
    assert len(finals) > 1, f"the arrival never varied over {len(subjects)} subjects: {finals}"


def check_a_minor_leading_tone_arrival_is_raised() -> None:
    """Over V in minor a ^7 arrival is the RAISED leading tone (G# in A minor): the last note is never
    left by a falling step, so the melodic rule raises it, and the line is still legal."""
    subjects = _batch(n_bars=2, home_key="Am", arrival=triad_degrees(5), n=60)
    sevenths = [s for s in subjects if s.degrees[-1] == 7]
    assert sevenths, f"no A-minor subject arrived on ^7 in {len(subjects)} composed"
    assert all(s.alteration is not None and s.alteration[-1] == 1 for s in sevenths), (
        [s.alteration for s in sevenths])


# ---- the head's opening-rhythm policy (operator ruling 2026-09-15) ----------------------------

def _uniform_share(policy: str) -> float:
    """The share of drawn heads whose opening rhythm is uniform (all one value), over 66 draws per class."""
    rng = random.Random(11)
    window = default_window()
    heads = [draw_head(cls=cls, window=window, start_degree=1, rng=rng, rhythm_policy=policy)
             for _ in range(66) for cls in HEAD_CLASSES]
    return sum(1 for h in heads if len(set(h.durations)) == 1) / len(heads)


def check_the_distinctive_policy_never_draws_a_uniform_rhythm() -> None:
    assert _uniform_share(HEAD_RHYTHM_DISTINCTIVE) == 0.0


def check_the_corpus_policy_draws_uniform_rhythms_near_their_listed_share() -> None:
    """FALSIFIABLE: about half of Bach's listed openings are uniform (all 8ths or all 16ths). The corpus
    draw admits them near that share -- neither the distinctive draw's none nor nothing else."""
    share = _uniform_share(HEAD_RHYTHM_CORPUS)
    assert 0.35 <= share <= 0.70, share


def check_an_unknown_head_rhythm_policy_is_refused() -> None:
    with pytest.raises(AssertionError, match="head rhythm policy"):
        draw_head(cls=SCALE, window=default_window(), start_degree=1, rng=random.Random(1),
                  rhythm_policy="bland")


# The 1-bar sweep's four cells (major/minor x tonic/dominant opening): a head policy is judged over the
# population the library is swept from, never one cell -- the tonic-opening major cell gains least.
_SWEEP_CELLS: tuple[tuple[str, int], ...] = (("C", 1), ("C", 5), ("Am", 1), ("Am", 5))


def _one_bar_population(policy: str, per_cell: int = 300) -> list:
    """*per_cell* composed 1-bar subjects per sweep cell, each cell on its own rng streams."""
    return [s for k, (key, opening) in enumerate(_SWEEP_CELLS)
            for s in compose_batch(n=per_cell, metre=(4, 4), n_bars=1, home_key=key,
                                   opening_degree=opening, archetype="mixed", seed=1000 + k * per_cell,
                                   rhythm=_INVENTIONS, arrival_degrees=triad_degrees(1),
                                   head_rhythm_policy=policy)]


def check_corpus_heads_leave_a_one_bar_subject_more_notes() -> None:
    """The ruling's purpose: on a 1-bar frame the corpus-weighted heads are shorter, so the subjects that
    follow them are denser than the distinctive draw's. Judged over 1,200 subjects per policy across the
    sweep's four cells: the gain is about 0.7 notes against a per-subject spread near 2, so a 60-subject
    single-cell sample (standard error about 0.35) cannot see it -- one read 7.82 against 7.95 while the
    promoted sweep's own population read 8.60 against 7.88. Since the six-note floor (gesture_legal,
    operator ruling 2026-09-15) neither policy composes a thin subject, so the mean alone separates them."""
    dense = _one_bar_population(HEAD_RHYTHM_CORPUS)
    sparse = _one_bar_population(HEAD_RHYTHM_DISTINCTIVE)

    def mean_notes(subjects: list) -> float:
        return sum(len(s.degrees) for s in subjects) / len(subjects)

    assert mean_notes(dense) > mean_notes(sparse), (mean_notes(dense), mean_notes(sparse))
    assert min(len(s.degrees) for s in dense + sparse) >= 6, "a composed subject below the note floor"
