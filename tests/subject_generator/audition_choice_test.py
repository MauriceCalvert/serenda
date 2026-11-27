"""Device gating and ranking for one sample per subject."""
from collections.abc import Sequence

import pytest

from subject_generator import subject_dcp_audition_choice as audition


def _take(name: str, *, quality: float = 0, overlap: float = 0,
          invertible: Sequence[int] = (), dovetail: int = 0, cs_notes: int = 4) -> dict:
    return {
        "stem": name, "invertible_at": list(invertible), "subject_durations": ["1/4"] * 4,
        "cs_durations": ["1/4"] * cs_notes, "cs_dovetail": dovetail,
        "stretto_offsets": [{"quality": quality, "overlap": overlap}] if quality else [],
    }


def check_direct_and_mirror_are_selected_independently() -> None:
    plain = _take("moving", dovetail=7)
    direct = _take("direct", quality=0.9, overlap=0.5)
    longer = _take("longer", quality=0.9, overlap=0.625)
    mirror = {**_take("mirror"), "inversion_stretto_offsets": [{"quality": 1.0, "overlap": 0.75}]}
    rows = [plain, direct, longer, mirror]
    assert audition.choose_audition(rows, frame={}, device="stretto") == longer
    assert audition.choose_audition(rows, frame={}, device="mirror-stretto") == mirror
    assert audition.choose_audition([direct], frame={}, device="mirror-stretto") is None


def check_a_recurring_countersubject_cell_wins_among_matching_takes() -> None:
    echo = {**_take("echo", quality=0.8), "cs_durations": ["1/8"] * 4 + ["1/2"],
            "cs_pitch_levels": [0, 1, 2, 3, 4]}
    plain = {**_take("plain", quality=0.9), "cs_durations": echo["cs_durations"],
             "cs_pitch_levels": [0, 1, 3, 2, 4]}
    frame = {"metre": [4, 4]}
    assert audition.choose_audition([plain, echo], frame=frame, device="stretto") == echo
    assert audition.choose_audition([plain, {**echo, "stretto_offsets": []}],
                                   frame=frame, device="stretto") == plain


def check_general_prefers_an_audible_device() -> None:
    plain = _take("a", dovetail=8)
    exchange = _take("b", invertible=(8,))
    assert audition.choose_audition([plain, exchange], frame={}, device=None) == exchange


def check_exchange_ranks_the_weaker_position_first(monkeypatch: pytest.MonkeyPatch) -> None:
    upright_only = _take("lopsided", invertible=(8,), dovetail=7)
    steady = _take("balanced", invertible=(8,), dovetail=1)
    unqualified = _take("twelfth", invertible=(12,))
    costs = {"lopsided": ((0, -4), (1, -3)), "balanced": ((0, -2), (0, -2))}
    monkeypatch.setattr(audition, "_exchange_costs", lambda row, **kwargs: costs[row["stem"]])
    assert audition.choose_audition([unqualified, upright_only, steady], frame={}, device="octave") == steady


def check_independence_is_a_rate_and_ties_are_stable() -> None:
    dense = _take("dense", dovetail=5, cs_notes=8)
    first = _take("a", dovetail=4)
    second = _take("b", dovetail=4)
    for rows in ([second, dense, first], [first, dense, second]):
        assert audition.choose_audition(rows, frame={}, device=None) == first
