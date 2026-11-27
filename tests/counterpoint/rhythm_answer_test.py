"""The invertible countersubject's ANSWERING rhythm (`counterpoint.rhythm_answer`, design
docs/Tier3_Design/countersubject/design_cs_character.md): drawn beat by beat from Bach's mined figures against its subject,
never the subject's own beat pattern where the mine offers another, closing with the subject.

Must-reject (E007): a rhythm that misses the downbeat, does not fill the frame, does not close with the subject's
last value, or copies the subject's pattern on a beat where another exists."""
import random
from fractions import Fraction

from counterpoint.cs_build_rhythm import beat_patterns_of
from counterpoint.cs_motif_cells import recurring_cells
from counterpoint.duration_window import DurationWindow
from counterpoint.rhythm_answer import answering_durations, countersubject_durations

_SUBJECT: tuple[Fraction, ...] = (Fraction(1, 8),) * 2 + (Fraction(1, 16),) * 4 + (Fraction(1, 8),) * 3 + (
    Fraction(1, 8),)   # 1 bar of 4/4: 1/4 + 1/4 + 3/8 + 1/8


def _draws(n: int, **kw) -> list[list[Fraction]]:
    rng = random.Random(7)
    return [answering_durations(subject_durations=_SUBJECT, metre=(4, 4), n_bars=1, rng=rng, **kw) for _ in range(n)]


def check_the_answer_fills_the_bar_strikes_the_downbeat_and_closes_with_the_subject() -> None:
    for durations in _draws(40):
        assert sum(durations, Fraction(0)) == Fraction(1)
        assert durations[-1] == _SUBJECT[-1], "the close is struck with the subject's last note and held"
        assert all(d > 0 for d in durations)


def check_no_beat_copies_the_subject_where_the_mine_offers_another() -> None:
    subject = beat_patterns_of(_SUBJECT, 4)
    for durations in _draws(40):
        mine = beat_patterns_of(tuple(durations), 4)
        # beat 3 holds the close cut (the close rule, not the draw); beats 0-2 are free draws
        assert all(mine[b] != subject[b] for b in range(3) if subject[b] != (0, 2)), (mine, subject)


def check_cs2_keeps_clear_of_cs1_too() -> None:
    cs1 = tuple(_draws(1)[0])
    taken = beat_patterns_of(cs1, 4)
    for durations in _draws(40, avoid=cs1):
        mine = beat_patterns_of(tuple(durations), 4)
        assert sum(mine[b] == taken[b] for b in range(3) if mine[b]) <= 1, (mine, taken)


def check_an_answering_cell_can_return_without_copying_the_subject() -> None:
    subject = beat_patterns_of(_SUBJECT, 4)
    echoed = [d for d in _draws(16, echo_cells=True) if list(recurring_cells(d, metre=(4, 4)))]
    assert echoed
    for durations in echoed:
        mine = beat_patterns_of(tuple(durations), 4)
        assert all(mine[b] != subject[b] for b in range(3) if subject[b] != (0, 2))
        assert durations[-1] == _SUBJECT[-1]


def check_a_fine_subject_or_cs1_in_duple_metre_uses_the_fine_grid() -> None:
    unit = Fraction(1, 32)
    close = Fraction(1, 4)
    fine = (unit, close - unit, close)
    coarse = (close, close)
    window = DurationWindow(longest=close, ratiospan=unit / close)
    for subject, avoid in ((fine, ()), (coarse, fine)):
        out = countersubject_durations(subject_durations=subject, metre=(2, 4), n_bars=1,
                                       budget=2 * close, window=window, rng=random.Random(1), avoid=avoid)
        assert sum(out) == 2 * close and out[-1] == close
        assert all(not value % unit for value in out)


def check_a_non_crotchet_beat_keeps_the_pooled_draw() -> None:
    """6/8 has no mined table: the pooled per-note draw (rhythm_draw) still serves an imported subject there."""
    window = DurationWindow(longest=Fraction(3, 4), ratiospan=Fraction(1, 12))
    out = countersubject_durations(subject_durations=(Fraction(3, 8), Fraction(3, 8)), metre=(6, 8), n_bars=1,
                                   budget=Fraction(3, 4), window=window, rng=random.Random(1))
    assert sum(out, Fraction(0)) == Fraction(3, 4) and out[-1] == Fraction(3, 8)
