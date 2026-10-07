"""planner.spun_corun_tiers: the co-run's judgement over a turn (design S3.4, S3.7; out of the rut, 2026-10-07).
Hand-built two-bar surfaces in 4/4, crotchets: the runner (v0) above, the co-runner (v1) below.

- a co-run a tenth under its runner is clean: no hard rule broken, no cost;
- MUST REJECT: a co-run note above its runner (the ORDER, his ruling 3) passed; parallel octaves (the checker's D013),
  a unison with the runner, or a co-run fused with its runner (parallel thirds in its rhythm) for longer than the
  formation allows made HARD, or left unreported.
"""
from fractions import Fraction

from common.domain import Note
from common.pair_relations_load import load_pair_relations
from planner.spun_corun_tiers import Judgement, TurnSurface, judge

_Q = Fraction(1, 4)
_RUNNER = (72, 74, 76, 77, 79, 77, 76, 74)
_TENTHS = ((57, 6), (59, 7), (60, 1), (62, 2), (64, 3), (62, 2), (60, 1), (59, 7))


def _notes(pitches, voice: int) -> tuple[Note, ...]:
    return tuple(Note(pitch=p, onset=i * _Q, duration=_Q, voice=voice, degree=d) for i, (p, d) in enumerate(pitches))


def _surface(corun) -> TurnSurface:
    return TurnSurface(corun=_notes(corun, 1), runner=_notes([(p, 1) for p in _RUNNER], 0), metre=(4, 4),
                       bar_lines=(Fraction(0), Fraction(1), Fraction(2)))


def _judge(corun, fusion_max_bars: int = 1) -> Judgement:
    return judge(surface=_surface(corun), relations=load_pair_relations(), fusion_max_bars=fusion_max_bars)


def check_tenths_are_clean() -> None:
    assert _judge(_TENTHS) == Judgement(hard=None, costs=())


def check_parallel_octaves_are_a_cost() -> None:
    assert _judge(((60, 1), (62, 2), *_TENTHS[2:])) == Judgement(hard=None, costs=("d013",))


def check_the_order_is_hard_and_the_unison_a_cost() -> None:
    assert _judge(((57, 6), (75, 2), *_TENTHS[2:])).hard == "order"
    assert _judge(((72, 1), *_TENTHS[1:])) == Judgement(hard=None, costs=("unison",))


def check_a_fused_co_run_is_a_cost() -> None:
    thirds = tuple((p - 3, 1) for p in _RUNNER)
    assert _judge(thirds) == Judgement(hard=None, costs=("fusion",))
    assert _judge(thirds, fusion_max_bars=2) == Judgement(hard=None, costs=())

