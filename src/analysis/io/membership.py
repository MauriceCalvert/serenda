"""The id-carrying-artefact gate: right corpus first, then membership.

Split out of `corpus_reader` because the gate is schema-agnostic and so does not belong
in the LEGACY reader, and re-founded on `provenance.CorpusStamp` because the id
portability the old gate rested on dies with `canonical.db` (spec S13).

Two failures, checked in this order because the second is meaningless without the first:

 1. **WRONG CORPUS** -- the artefact was mined from a different corpus generation, so its
    ids address a different id space and resolve to the wrong pieces *silently*. An
    UNSTAMPED artefact read against canonical is this case: unstamped means pre-repoint,
    which means bach.db piece ids. Legacy stays stamp-optional -- those DBs are untouched
    and live, their ids stable, so an unstamped legacy read is the status quo and not a
    hazard.
 2. **ABSENCE** -- the right corpus, but it does not hold these ids. Ungated, the first
    absent id surfaces downstream as `total_bars`' "missing/bad metre", which is a lie:
    the metre is fine, the piece is not in this corpus.
"""
from __future__ import annotations

import sqlite3

from analysis.io.corpus_provenance import MEMBERSHIP_VIEW, CorpusStamp, stamp_of

_NAMED = 12   # enough ids to recognise the set, few enough to read


def _describe(stamp: CorpusStamp) -> str:
    generation = ", ".join(stamp.derivations) if stamp.derivations else "no derivation rows"
    return f"{stamp.db_label} ({stamp.schema}; {generation})"


def assert_same_corpus(artefact: CorpusStamp | None, db: CorpusStamp, *,
                       source: str) -> None:
    """Refuse an artefact whose ids address a different corpus generation than `db`."""
    assert artefact is not None or db.schema == "legacy", (
        f"{source}: no corpus stamp, and {db.db_label} is canonical. Movement ids are "
        f"assigned by the build and do NOT survive it (spec S13), so an unstamped "
        f"artefact carries legacy piece ids that would resolve to DIFFERENT movements "
        f"here -- silently, because they are present. Regenerate the artefact against "
        f"{db.db_label} so it carries a stamp."
    )
    assert artefact is None or artefact == db, (
        f"{source}: corpus mismatch. The artefact was derived from {_describe(artefact)}, "
        f"but this is {_describe(db)}. Ids are not portable between corpus generations: "
        f"they resolve to different pieces rather than failing. Regenerate the artefact "
        f"against {db.db_label}."
    )


def assert_pieces_present(conn: sqlite3.Connection, piece_ids: list[int], *,
                          db_label: str, source: str,
                          artefact: CorpusStamp | None = None) -> None:
    """Every id must resolve in `conn`, and `conn` must be the corpus it was mined from.

    Guards the join between an id-carrying artefact (a discovery JSON, a work-set's
    explicit id list) and a corpus DB. `artefact` is the stamp the artefact carries;
    None means unstamped, which is allowed only against a legacy DB (see the module
    docstring).
    """
    assert piece_ids, (
        f"{source}: no piece ids to look up in {db_label}. An empty join analyses "
        f"nothing while reporting success; check the artefact selected any pieces."
    )
    db = stamp_of(conn, db_label)
    assert_same_corpus(artefact, db, source=source)
    # The view name comes from a fixed table keyed by the validated schema, never a caller.
    have = {int(r[0]) for r in conn.execute(f"SELECT ID FROM {MEMBERSHIP_VIEW[db.schema]}")}
    missing = sorted(set(piece_ids) - have)
    shown = ", ".join(str(m) for m in missing[:_NAMED])
    more = "" if len(missing) <= _NAMED else f", ... and {len(missing) - _NAMED} more"
    assert not missing, (
        f"{source}: {len(missing)} of {len(set(piece_ids))} pieces are not in "
        f"{db_label}: {shown}{more}. These corpora differ in MEMBERSHIP, not in "
        f"numbering -- an id absent here was filtered out of this corpus, so the "
        f"artefact covers pieces it does not contain. Re-derive the artefact against "
        f"{db_label}, or drop the absent pieces deliberately. Do NOT rename a DB to "
        f"satisfy the lookup (#0200)."
    )
