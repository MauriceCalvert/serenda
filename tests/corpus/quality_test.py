"""Guards for the junk gate (gesture_design.md sec.1.5).

Falsifiable: must REJECT repeated-note figures and ACCEPT real heads,
including a plain scale (which the distinctiveness term, not this gate,
demotes).
"""
from corpus.pipeline.quality import is_head_candidate, repeated_proportion


def check_rejects_pure_repeated_note() -> None:
    assert not is_head_candidate((0, 0))
    assert not is_head_candidate((0, 0, 0))


def check_rejects_majority_repeated() -> None:
    # two of three intervals are held -> 0.667 > 0.5
    assert not is_head_candidate((0, 0, 10))


def check_accepts_held_start_scalar_run() -> None:
    # one held note then two steps -> 0.333 <= 0.5 (a real gesture archetype)
    assert is_head_candidate((0, 10, 10))


def check_accepts_plain_scale_and_neighbor() -> None:
    assert is_head_candidate((10, 10, 10))
    assert is_head_candidate((-10, 10))
    assert is_head_candidate((30, -10, -10))


def check_repeated_proportion_values() -> None:
    assert repeated_proportion((0, 0, 10)) == 2 / 3
    assert repeated_proportion((10, 10)) == 0.0
