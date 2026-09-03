"""The per-attack objective (Stage I) and its A/B switch.

The attack objective must (a) be selectable through the environment switch without leaking to
other solves, (b) leave the feasible set exactly the legal set -- it still solves -- and (c) keep
the SUBJECT (voice 0) on the soprano profile (moving, no re-articulated wall). The countersubject's
bass profile (repeats un-priced) and per-attack continuity are ear-gated tendencies, not unit
invariants, so they are validated by the A/B render, not asserted here.
"""
import os

import pytest

from counterpoint.objective import objective_mode, set_objective_mode
from counterpoint.solve import solve_best
from tests.counterpoint.support import make_frame


@pytest.fixture(autouse=True)
def _reset_objective_mode():
    """Never let a test's mode leak into the next solve (the switch is a process env var)."""
    yield
    os.environ.pop("SG_OBJECTIVE_MODE", None)


def _rearticulations(voice) -> int:
    return sum(1 for i in range(1, len(voice.midis)) if voice.midis[i] == voice.midis[i - 1])


def check_default_mode_is_cell() -> None:
    assert objective_mode() == "cell", "the per-cell objective is the untouched default"


def check_set_objective_mode_roundtrips() -> None:
    set_objective_mode("attack")
    assert objective_mode() == "attack"
    set_objective_mode("cell")
    assert objective_mode() == "cell"


def check_bad_mode_is_refused() -> None:
    with pytest.raises(AssertionError):
        set_objective_mode("bogus")
    assert objective_mode() == "cell", "a refused mode must not have changed the environment"


def check_attack_objective_still_solves_and_subject_moves() -> None:
    # The objective only REORDERS the legal set: attack mode must still return a legal pair, and
    # the subject (soprano profile, unchanged) must move and never re-articulate a wall.
    set_objective_mode("attack")
    pairs = solve_best(frame=make_frame(n_bars=1), limit=1)
    assert pairs, "attack-mode objective must still solve the legal set"
    subject = pairs[0].voices[0]
    assert _rearticulations(subject) == 0, f"subject walls under attack mode: {subject.midis}"
    assert len(set(subject.midis)) >= 4, f"subject barely moves under attack mode: {subject.midis}"


def check_attack_and_cell_both_solve_the_same_frame() -> None:
    # Feasibility is objective-independent: both modes return a solved pair for the same frame.
    frame = make_frame(n_bars=1)
    set_objective_mode("cell")
    assert solve_best(frame=frame, limit=1), "cell mode must solve"
    set_objective_mode("attack")
    assert solve_best(frame=frame, limit=1), "attack mode must solve the same legal set"
