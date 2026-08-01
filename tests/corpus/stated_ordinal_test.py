"""An ASSUMED ordinal may not beat a STATED one (#0239).

`ordinal_authority = 'single'` does not mean "movement 1". It means the file yielded one
window and no source said where it sits -- equally true of a one-movement work and of a
WHOLE-WORK file the markers could not split. `file_plan` already knew that (it refuses to
join a `single` ordinal to the catalogue for exactly this reason); selection did not, so
ten WTC works preferred a file holding the prelude AND the fugue as the work's "prelude"
-- BWV 885 at 4,381 notes against 518 -- and the fugue was then counted twice, once fused
into ordinal 1 and once on its own at ordinal 2.

The rule ranks above `quantise_quality` on purpose: a beautifully typeset encoding of the
WRONG MUSIC is not a better reading. Establish what a candidate is, then rank how well it
is written.

Pure: the engine takes candidate dicts and returns a winner, no DB.
"""
from __future__ import annotations

import os

import pytest

from corpus.tools.canonical.canonical_constants import (PREFERENCE_REASONS,
                                                        UNATTESTED_ORDINAL)
from corpus.tools.canonical.selection_engine import load_rules

_RULES_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
    "src", "corpus", "tools", "canonical", "selection_rules.yaml")

_STATED = "stated_ordinal"


def _candidate(movement: int, *, stated: bool, file: int | None = None,
               displaced: int = 0) -> dict:
    """A candidate identical to every other but for its ordinal provenance, so nothing
    except the rule under test can decide the outcome."""
    return {"ID": movement, "file": movement if file is None else file,
            "path": f"named_{movement}.mid", "pinned": False, "preferred": 0,
            "preference_reason": None, "ordinal_stated": int(stated),
            "notes": 1000, "actuators": 2, "grid_class": "coarse",
            "onsets_displaced": displaced, "duration_doubt": 0, "metre_reliable": 1,
            "onset_dispersion": 0.0, "nonbinary_durations": 0, "is_junk": 0}


def _choose(*candidates: dict) -> tuple[dict, str]:
    from corpus.tools.canonical.selection_engine import choose
    return choose(list(candidates), rules=load_rules(_RULES_PATH))


def check_a_stated_ordinal_beats_an_assumed_one() -> None:
    """REJECT FIXTURE, and the shape of all ten: the fused whole-work file is the ASSUMED
    one, the prelude-only reading states its position in its name."""
    fused = _candidate(1201, stated=False)
    prelude_only = _candidate(1199, stated=True)
    winner, reason = _choose(fused, prelude_only)
    assert winner["ID"] == 1199, winner
    assert reason == _STATED, reason


def check_the_order_of_the_candidates_does_not_decide_it() -> None:
    """The last rule is a lowest-file-id tiebreak, so a rule that failed to fire would
    still return SOMETHING. Both orderings must give the same winner or this fixture is
    reading the fallback."""
    for pair in ((_candidate(1201, stated=False), _candidate(1199, stated=True)),
                 (_candidate(1199, stated=True), _candidate(1201, stated=False))):
        winner, reason = _choose(*pair)
        assert (winner["ID"], reason) == (1199, _STATED)


def check_it_outranks_encoding_quality() -> None:
    """The assumed candidate is given the BETTER quantise quality. It must still lose:
    the right music badly typeset beats the wrong music typeset well."""
    fused = _candidate(1201, stated=False, displaced=0)
    prelude_only = _candidate(1199, stated=True, displaced=400)
    winner, reason = _choose(fused, prelude_only)
    assert (winner["ID"], reason) == (1199, _STATED)


def check_it_is_a_no_op_when_every_candidate_is_assumed() -> None:
    """102 of the 505 competition sets are all-assumed -- a genuinely single-movement work
    encoded twice. The rule must pass the pool straight through to quality, not pick one."""
    poor = _candidate(10, stated=False, displaced=400)
    good = _candidate(11, stated=False, displaced=0)
    winner, reason = _choose(poor, good)
    assert winner["ID"] == 11, "quality should decide when provenance cannot"
    assert reason != _STATED, reason


def check_it_is_a_no_op_when_every_candidate_is_stated() -> None:
    """BWV 1080: a filename and a MIDI marker both name Contrapunctus 1. Neither claim
    outranks the other, so the pool goes on to quality."""
    poor = _candidate(20, stated=True, displaced=400)
    good = _candidate(21, stated=True, displaced=0)
    winner, reason = _choose(poor, good)
    assert winner["ID"] == 21 and reason != _STATED


def check_an_operator_pin_still_wins() -> None:
    """A pin is immune to recomputation (SPEC section 6 clause 4), and this rule sits below
    it. A pinned assumed reading must not be overturned by provenance."""
    pinned = _candidate(1201, stated=False)
    pinned["pinned"] = True
    winner, reason = _choose(pinned, _candidate(1199, stated=True))
    assert (winner["ID"], reason) == (1201, "operator")


def check_the_reason_is_declared_so_the_ddl_admits_it() -> None:
    """`preference_reason` is CHECKed against this roster, so a rule whose reason is not in
    it writes a row the schema refuses -- at the end of a full build."""
    assert _STATED in PREFERENCE_REASONS


def check_the_rule_file_names_the_column_the_selector_projects() -> None:
    """A ranked key naming an unknown column compares every candidate equal and vanishes
    without a word. The engine refuses that at load; this pins the pairing for the key this
    finding adds, and with it the constant the projection derives it from."""
    keys = [k.column for rule in load_rules(_RULES_PATH) for k in rule.keys]
    assert "ordinal_stated" in keys
    assert UNATTESTED_ORDINAL == "single"


def check_an_unknown_ranked_column_is_still_refused() -> None:
    """The guard that makes the check above meaningful."""
    from corpus.tools.canonical.selection_engine import _rank_key
    with pytest.raises(AssertionError, match="not a column the selector reads"):
        _rank_key(raw={"column": "ordinal_authority"}, path="<fixture>")
