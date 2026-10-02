"""planner.spun_corun_tiers: the co-run's vetoes over a turn (design S3.4, S3.7). Hand-built two-bar
surfaces in 4/4, crotchets: the runner (v0) above, the co-runner (v1) below.

- a co-run a tenth under its runner is clean and prices nothing;
- MUST REJECT (vetoes): parallel octaves (the checker's D013); a co-run note above its runner (the order row) and one in
  unison with it; a co-run fused with its runner (parallel thirds in its rhythm) for longer than the formation allows;
- each price counts what it names: a barline leap beyond a fourth, a dissonant attack on the beat, a melodic
  augmented second, a perfect consonance on the beat, metric members and beat octaves.
"""
from fractions import Fraction

from common.domain import Note
from common.pair_relations_load import load_pair_relations
from planner.spun_corun_tiers import TurnSurface, first_veto

_Q = Fraction(1, 4)
_RUNNER = (72, 74, 76, 77, 79, 77, 76, 74)
_TENTHS = ((57, 6), (59, 7), (60, 1), (62, 2), (64, 3), (62, 2), (60, 1), (59, 7))


def _notes(pitches, voice: int) -> tuple[Note, ...]:
    return tuple(Note(pitch=p, onset=i * _Q, duration=_Q, voice=voice, degree=d) for i, (p, d) in enumerate(pitches))


def _surface(corun) -> TurnSurface:
    return TurnSurface(corun=_notes(corun, 1), runner=_notes([(p, 1) for p in _RUNNER], 0), metre=(4, 4),
                       bar_lines=(Fraction(0), Fraction(1), Fraction(2)))


def _veto(corun) -> str | None:
    return first_veto(surface=_surface(corun), relations=load_pair_relations(), fusion_max_bars=1)


def check_tenths_are_clean() -> None:
    assert _veto(_TENTHS) is None


def check_parallel_octaves_are_vetoed() -> None:
    assert _veto(((60, 1), (62, 2), *_TENTHS[2:])) == "d013"


def check_the_order_row_and_the_unison_are_vetoed() -> None:
    assert _veto(((57, 6), (75, 2), *_TENTHS[2:])) == "order"
    assert _veto(((72, 1), *_TENTHS[1:])) == "unison"


def check_a_fused_co_run_is_vetoed() -> None:
    thirds = tuple((p - 3, 1) for p in _RUNNER)
    assert _veto(thirds) == "fusion"
    assert first_veto(surface=_surface(thirds), relations=load_pair_relations(), fusion_max_bars=2) is None

