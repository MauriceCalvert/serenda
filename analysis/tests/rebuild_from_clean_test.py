"""Falsifiable tests for the clean-corpus repoint gate (E007, #0201).

The gate exists because repointing a workset at ``bach_clean.db`` is NOT a mechanical
substitution: the clean corpus holds 882 of bach.db's 1883 pieces, filtered to JSB-only,
in-period, 2-to-4-voice. Each check below is a real counter-example from the corpus, so a
naive "any workset can be repointed" implementation fails all three.
"""
from __future__ import annotations

import pytest

from analysis.io.worksets import Workset
from analysis.rebuild_from_clean import Delta, verdict

_REGEX = ("Well_tempered.*BWV(\\d+) - 1\\.Prelude",)


def _delta(*, db: str, before: int, after: int, route: str, pieces=()) -> Delta:
    ws = Workset(name="fixture", db=db,
                 index_patterns=() if pieces else _REGEX, pieces=pieces)
    return Delta(workset=ws, before=before, after=after, route=route)


def check_bach_regex_family_is_repointable_even_when_it_loses_pieces() -> None:
    # wtc_prelude: 48 -> 41. A regex re-evaluates against whatever pieces exist, so the
    # loss is visible in the descriptor and the set stays meaningful.
    d = _delta(db="bach.db", before=48, after=41, route="regex")
    assert d.repointable
    assert verdict(delta=d) == "repoint, LOSING 7"


def check_other_composers_are_refused_despite_matching():
    # THE TRAP: telemann_fantaisie's regex matches 24 BACH files in bach_clean.db. It looks
    # like a healthy repoint and would quietly analyse the wrong composer. Route and count
    # alone cannot catch this -- only the source-db gate can.
    d = _delta(db="telemann.db", before=34, after=24, route="regex")
    assert not d.repointable, "a non-bach workset must never be repointed at a Bach corpus"
    assert "another composer" in verdict(delta=d)


def check_explicit_id_family_is_refused() -> None:
    # bach_prelude: 47 of 54 ids survive. Plenty left, but the ids are bach.db row ids and
    # picking a replacement set is re-curation, not arithmetic.
    d = _delta(db="bach.db", before=54, after=47, route="ids", pieces=(45, 1496))
    assert not d.repointable
    assert "re-curation" in verdict(delta=d)


def check_empty_result_is_refused() -> None:
    # bach_concerto: 0 of 7 survive -- concerti are exactly what the 2-4-voice filter removes.
    d = _delta(db="bach.db", before=7, after=0, route="ids", pieces=(1241, 1249))
    assert not d.repointable
    assert "selects nothing" in verdict(delta=d)


def check_a_regex_family_that_selects_nothing_is_refused() -> None:
    # The empty-result gate must not depend on the ids route: a regex family matching zero
    # pieces is equally useless, and .repointable must catch it on its own.
    d = _delta(db="bach.db", before=12, after=0, route="regex")
    assert not d.repointable, "an empty regex family must be refused, not emitted"


def check_verdict_table_is_total() -> None:
    # Every combination the driver can construct must produce a verdict; the catch-all is
    # what guarantees it, and losing it would surface here rather than at run time.
    for db in ("bach.db", "bach_clean.db", "telemann.db"):
        for route in ("regex", "ids"):
            for before, after in ((10, 10), (10, 4), (10, 0)):
                d = _delta(db=db, before=before, after=after, route=route)
                assert verdict(delta=d), f"no verdict for {db}/{route}/{before}->{after}"


def check_delta_rejects_an_unknown_route() -> None:
    # A typo'd route must not silently read as "not regex, therefore ids-like".
    d = _delta(db="bach.db", before=10, after=10, route="rgex")
    assert not d.repointable
    assert verdict(delta=d) == "repoint, no loss"


@pytest.mark.parametrize("after,expected", [(10, "repoint, no loss"), (4, "repoint, LOSING 6")])
def check_lossless_and_lossy_repoints_read_differently(after: int, expected: str) -> None:
    assert verdict(delta=_delta(db="bach.db", before=10, after=after, route="regex")) == expected
