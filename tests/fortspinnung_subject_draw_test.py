"""Falsifiable tests for the fortspinnung seatable-subject draw (#0164).

`draw_seatable_subject` re-draws the subject DETERMINISTICALLY when its kopfmotiv
over-reaches the spun HEAD seat, so the Form composes for the ~10% of seeds whose natural
subject would abort the seat -- while an already-seating seed is byte-identical (drawn once,
no offset) and an all-over-reaching config asserts rather than silently degrading (L021).

A fake SubjectSource returns a controllable pair per seed, so the loop logic is exercised
without the heavy real generator.
"""
from fractions import Fraction

import pytest

from common.domain import GeneratedSubjectPair, ResolvedBrief
from common.testing.dto_builders import a_brief, a_pair, a_zones
from composition_model.fortspinnung_subject_draw import draw_seatable_subject
from figuration.melody_core.head_from_subject import kopfmotiv_seats
from tracer import NULL_TRACER

_Q: Fraction = Fraction(1, 4)


def _over_reach() -> GeneratedSubjectPair:
    """A pair whose kopfmotiv reach is 6 (a diatonic seventh) -- over the seat budget."""
    return a_pair(
        subject_pitch_levels=[0, 6], subject_durations=[_Q, _Q],
        zones=a_zones(kopfmotiv_end=2),
    )


def _seating() -> GeneratedSubjectPair:
    """A pair whose kopfmotiv reach is 2 -- well inside the seat budget."""
    return a_pair(
        subject_pitch_levels=[0, 2], subject_durations=[_Q, _Q],
        zones=a_zones(kopfmotiv_end=2),
    )


class _FakeSource:
    """A SubjectSource that returns an over-reaching pair for one seed and a seating pair
    for every other seed, recording the seeds it was asked for (to assert re-draw behaviour)."""

    def __init__(self, *, over_at: int, over: GeneratedSubjectPair,
                 seating: GeneratedSubjectPair) -> None:
        self._over_at: int = over_at
        self._over: GeneratedSubjectPair = over
        self._seating: GeneratedSubjectPair = seating
        self.seeds_seen: list[int] = []

    def generate(self, *, brief: ResolvedBrief,
                 max_attempts: int | None = None) -> GeneratedSubjectPair:
        self.seeds_seen.append(brief.seed)
        return self._over if brief.seed == self._over_at else self._seating


def check_over_reaching_seed_is_redrawn_to_a_seatable_subject():
    """A seed whose NATURAL kopfmotiv over-reaches is re-drawn at an offset seed until it
    seats; the returned subject seats and is the seating draw. Falsifiable: a no-op draw
    (return the first pair) would return the over-reaching one, which does not seat."""
    seating = _seating()
    src = _FakeSource(over_at=1003, over=_over_reach(), seating=seating)
    result = draw_seatable_subject(
        brief=a_brief(seed=1003), subject_source=src, tracer=NULL_TRACER,
    )
    assert kopfmotiv_seats(pair=result), "the drawn subject must seat"
    assert result is seating
    assert len(src.seeds_seen) == 2, src.seeds_seen        # natural draw over-reached -> one re-draw
    assert src.seeds_seen[0] == 1003                       # the natural seed is tried first
    assert src.seeds_seen[1] != 1003                       # the re-draw uses a different (offset) seed


def check_seating_seed_is_drawn_once_and_unchanged():
    """A seed whose natural kopfmotiv already seats is drawn EXACTLY once, at its own seed --
    no offset, so the selection is byte-identical to the pre-#0164 first-draw-wins behaviour.
    Falsifiable: a draw that re-seeded unconditionally would show an offset seed / >1 draw."""
    seating = _seating()
    src = _FakeSource(over_at=-1, over=_over_reach(), seating=seating)  # base seed never over-reaches
    result = draw_seatable_subject(
        brief=a_brief(seed=1000), subject_source=src, tracer=NULL_TRACER,
    )
    assert result is seating
    assert src.seeds_seen == [1000], src.seeds_seen        # exactly one draw, the natural seed


def check_exhausting_the_redraw_budget_asserts_with_a_fix_message():
    """If EVERY draw over-reaches, the bounded loop asserts (never a silent fallback, L021;
    bounded, L011) with a message naming the fix. Falsifiable: an unbounded or fallback-y
    draw would loop forever or return an unseatable pair."""
    over = _over_reach()

    class _AllOver:
        def generate(self, *, brief: ResolvedBrief,
                     max_attempts: int | None = None) -> GeneratedSubjectPair:
            return over

    with pytest.raises(AssertionError, match="seatable kopfmotiv"):
        draw_seatable_subject(
            brief=a_brief(seed=7), subject_source=_AllOver(), tracer=NULL_TRACER,
        )
