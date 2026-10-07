"""The certified carriers RANK warning faults instead of dropping a candidate (operator ruling 2026-10-07,
`episode.render_certified_rank`).

MUST REJECT: a candidate with more faults outranking one with fewer; a later candidate winning a tie (the carriers'
order is the tie-break, so a clean seat stays the one the gates' first survivor was); a missing side beating a present
one.
"""
from fractions import Fraction

from episode.render_certified_rank import Priced, better
from episode.render_types import RepetitionResult, _RepetitionOutput


def _priced(path: str, faults: tuple[str, ...]) -> Priced:
    result = RepetitionResult(
        upper_degrees=(1,), upper_pitch_levels=(0,), lower_degrees=(1,), lower_pitch_levels=(0,),
        upper_grid=((Fraction(0), Fraction(1, 4)),), lower_grid=((Fraction(0), Fraction(1, 4)),),
        onset_offset=Fraction(0), total_cost=0.0, upper_opening_degree=1, upper_opening_octave=4,
        lower_opening_degree=1, lower_opening_octave=3)
    return Priced(output=_RepetitionOutput(result=result, leader_voice=0, advance=Fraction(1, 4)), path=path,
                  faults=faults)


def check_fewer_faults_rank_first() -> None:
    one = _priced("a", ("part_collision",))
    two = _priced("b", ("part_collision", "part_fusion"))
    assert better(two, one) is one
    assert better(one, two) is one


def check_the_earlier_candidate_wins_a_tie() -> None:
    first = _priced("first", ("part_collision",))
    second = _priced("second", ("part_fusion",))
    assert better(first, second) is first


def check_a_missing_side_never_wins() -> None:
    only = _priced("only", ("part_collision",))
    assert better(None, only) is only
    assert better(only, None) is only
    assert better(None, None) is None
