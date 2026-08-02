"""A FRAGMENT may not beat the movement's own music (#0253/#0254).

The sibling of `stated_ordinal_test`, and the second half of the same principle:
establish what a candidate IS before ranking how well it is written. `stated_ordinal`
asks whether the candidate's POSITION was stated; this asks whether the candidate is the
movement's music at all.

`quantise_quality` cannot answer that, and its failure mode is perverse -- a five-note
marker window quantises PERFECTLY, so the smaller the fragment the better it scores. That
is how BWV 995's "Prelude" came to be five notes against a 1,690-note sibling, and how
thirty-two notes of a canon from BWV 1087 came to stand as the Goldberg Aria.

Pure: the engine takes candidate dicts and returns a winner, no DB. `substantial` is
projected by `canonical_select._with_substance` over the set, which is tested against a
real two-file competition in `canonical_select_test`.
"""
from __future__ import annotations

import os

from corpus.tools.canonical.canonical_constants import (PREFERENCE_REASONS,
                                                        SUBSTANTIAL_SHARE_MIN)
from corpus.tools.canonical.canonical_select import _with_substance
from corpus.tools.canonical.selection_engine import choose, load_rules

_RULES_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
    "src", "corpus", "tools", "canonical", "selection_rules.yaml")

_SUBSTANTIAL = "substantial"


def _candidate(movement: int, *, notes: int, stated: bool = True,
               displaced: int = 0) -> dict:
    """A candidate identical to every other but for its note count, so nothing except the
    rule under test can decide the outcome."""
    return {"ID": movement, "file": movement, "path": f"named_{movement}.mid",
            "pinned": False, "preferred": 0, "preference_reason": None,
            "ordinal_stated": int(stated), "notes": notes, "actuators": 2,
            "grid_class": "coarse", "onsets_displaced": displaced, "duration_doubt": 0,
            "metre_reliable": 1, "onset_dispersion": 0.0, "nonbinary_durations": 0,
            "is_junk": 0}


def _choose(*candidates: dict) -> tuple[dict, str]:
    return choose(_with_substance(list(candidates)), rules=load_rules(_RULES_PATH))


def check_a_fragment_loses_to_the_movements_own_music() -> None:
    """REJECT FIXTURE -- BWV 995 ordinal 1 to the note: a five-note marker window against
    a 1,690-note prelude. HEAD before this rule preferred the five."""
    fragment = _candidate(1, notes=5)
    prelude = _candidate(2, notes=1690)
    winner, reason = _choose(fragment, prelude)
    assert (winner["ID"], reason) == (2, _SUBSTANTIAL)


def check_the_order_of_the_candidates_does_not_decide_it() -> None:
    """The table ends in a lowest-file-id tiebreak, so a rule that failed to fire would
    still return SOMETHING. Both orderings must agree or this is reading the fallback."""
    for pair in ((_candidate(1, notes=5), _candidate(2, notes=1690)),
                 (_candidate(2, notes=1690), _candidate(1, notes=5))):
        winner, reason = _choose(*pair)
        assert (winner["ID"], reason) == (2, _SUBSTANTIAL)


def check_it_outranks_encoding_quality() -> None:
    """The fragment is given the BETTER quantise quality, which is not a contrived case:
    a short window quantises perfectly BECAUSE it is short. It must still lose."""
    fragment = _candidate(1, notes=32, displaced=0)
    aria = _candidate(2, notes=2108, displaced=400)
    winner, reason = _choose(fragment, aria)
    assert (winner["ID"], reason) == (2, _SUBSTANTIAL)


def check_a_stated_ordinal_still_outranks_it() -> None:
    """MUST NOT REJECT, and this is the fixture that pins the rule ORDER rather than its
    content. BWV 815/1: a per-movement file's 416-note Allemande legitimately beats a
    9,065-note whole-suite file, 4.6% of it -- the #0239 fix. A substance rule placed
    above `stated_ordinal` would undo exactly that, and this check is what would say so."""
    allemande = _candidate(1, notes=416, stated=True)
    whole_suite = _candidate(2, notes=9065, stated=False)
    winner, reason = _choose(allemande, whole_suite)
    assert (winner["ID"], reason) == (1, "stated_ordinal")


def check_a_written_out_repeat_is_not_a_fragment() -> None:
    """MUST NOT REJECT -- the case SPEC section 14 protects, measured rather than
    imagined: BWV 813's Allemande has two encodings differing 2.01x because one writes
    its repeat out. Both are substantial, so the rule is a no-op and quality decides."""
    once = _candidate(1, notes=499, displaced=400)
    written_out = _candidate(2, notes=1004, displaced=0)
    winner, reason = _choose(once, written_out)
    assert reason != _SUBSTANTIAL, "a repeat is not a fragment"
    assert winner["ID"] == 2, "quality should decide when substance cannot"


def check_it_is_a_no_op_on_a_single_candidate() -> None:
    """The largest candidate passes by construction, so the rule can never empty a set."""
    lone = _candidate(1, notes=5)
    assert _with_substance([lone])[0]["substantial"] == 1


def check_the_floor_is_where_the_constant_says() -> None:
    """The boundary itself, both sides, so a change to the constant cannot pass silently.
    `>=` is inclusive: a candidate exactly at the floor is substantial."""
    largest = 1000
    at_floor = int(largest * SUBSTANTIAL_SHARE_MIN)
    marked = {c["ID"]: c["substantial"] for c in _with_substance([
        _candidate(1, notes=largest), _candidate(2, notes=at_floor),
        _candidate(3, notes=at_floor - 1)])}
    assert marked == {1: 1, 2: 1, 3: 0}


def check_the_reason_is_declared_so_the_ddl_admits_it() -> None:
    """`preference_reason` is CHECKed against this roster, so a rule whose reason is not
    in it writes a row the schema refuses -- at the end of a full build."""
    assert _SUBSTANTIAL in PREFERENCE_REASONS


def check_the_rule_file_names_the_column_the_selector_projects() -> None:
    """A ranked key naming an unknown column compares every candidate equal and vanishes
    without a word. The engine refuses that at load; this pins the pairing."""
    keys = [k.column for rule in load_rules(_RULES_PATH) for k in rule.keys]
    assert _SUBSTANTIAL in keys
