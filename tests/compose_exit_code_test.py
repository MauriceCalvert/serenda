"""The compose driver's exit code is a STATUS, not a measurement (finding #0287).

It answers exactly one question -- was every requested piece produced? -- so a
shell can branch on it. A counterpoint fault is NOT a failure: D015 logs it and
generation continues, so a piece carrying parallel fifths still exits OK and
reports the faults on the dashboard.

Each check is the falsifiable counter-fixture for the OLD behaviour, which
returned the summed hard-fault count and so lied in both directions: a batch
whose every seed failed exited 0 (nothing composed, so nothing faulted), and a
good piece with two parallel fifths exited 2.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))

from compose_run import (  # noqa: E402
    EXIT_INCOMPLETE, EXIT_OK, _SeedResult, batch_exit_code,
)


def _result(*, seed: int, ok: bool, errors: int) -> _SeedResult:
    """A dashboard row with only the two fields the rule reads -- `ok` (was a
    piece produced) and `errors` (how many hard faults it carries)."""
    return _SeedResult(
        seed=seed, ok=ok, bars=16 if ok else 0, notes=200 if ok else 0,
        errors=errors, warnings=0, row=f"{seed} row", note_path=None,
        human_mid_path=None, consort=None,
    )


def check_all_produced_is_ok() -> None:
    """Every seed produced a piece -> 0."""
    results = [_result(seed=s, ok=True, errors=0) for s in (1000, 1001)]
    assert batch_exit_code(results) == EXIT_OK


def check_faults_are_not_a_failure() -> None:
    """A produced piece carrying hard faults still exits 0 (D015). The old
    fault-count exit returned 2 here."""
    results = [_result(seed=1000, ok=True, errors=2)]
    assert batch_exit_code(results) == EXIT_OK


def check_every_seed_failed_is_not_ok() -> None:
    """No piece was produced at all -> non-zero. The old fault-count exit
    returned 0 here, because a piece that never existed cannot fault."""
    results = [_result(seed=s, ok=False, errors=0) for s in (1000, 1001)]
    assert batch_exit_code(results) == EXIT_INCOMPLETE


def check_one_failed_seed_fails_the_batch() -> None:
    """A partial batch is not a success: one unproduced piece -> non-zero."""
    results = [
        _result(seed=1000, ok=True, errors=0),
        _result(seed=1001, ok=False, errors=0),
    ]
    assert batch_exit_code(results) == EXIT_INCOMPLETE
