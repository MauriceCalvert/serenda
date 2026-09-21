"""The DB and YAML shells for the coverage projection -- the one reader, for two callers.

`catalogue_coverage` is PURE (A008): it takes a movement roster and a record table and says
what genre the next rebuild would write. Somebody has to read those two out of the corpus
and the catalogue, and until now only `tools/corpus/catalogue_agreement_cli` did, privately.
Certify needs exactly the same two readings for invariant 18 (#0390), and a second copy of
the roster query would be a second source of truth -- the projection would then be gated
against a roster the authoring tool does not use, which is precisely the drift
`catalogue_coverage_test` exists to rule out on the rule side.

So: one shell, here, beside the pure rule it feeds.
"""
from __future__ import annotations

import sqlite3

from corpus.tools.canonical.catalogue_coverage import CorpusMovement
from corpus.tools.canonical.catalogue_parse import parse_catalogue

# `sole_in_file` is the corpus's own answer to "did this file plan exactly one movement?" --
# counted over tMovement, not vMovement, because a file's non-preferred readings are still
# movements it planned and vMovement hides them. It is one of #0252 rule 2's preconditions,
# and the rule fires on 189 movements, so getting it from the wrong table is not a detail.
_MOVEMENTS = """
    SELECT v.catalog, v.catalog_number, v.ordinal, v.ordinal_authority, v.genre,
           v.work_genre,
           (SELECT COUNT(*) FROM tMovement m2 WHERE m2.file = m.file)
    FROM vMovement v JOIN tMovement m ON m.ID = v.ID
"""


def corpus_movements(conn: sqlite3.Connection) -> tuple[CorpusMovement, ...]:
    """The PREFERRED movements, reduced to what the catalogue join reads."""
    return tuple(CorpusMovement(str(c), str(n), int(o), str(a), str(g or ""),
                                work_genre=str(wg or ""), sole_in_file=int(in_file) == 1)
                 for c, n, o, a, g, wg, in_file in conn.execute(_MOVEMENTS))


def catalogue_genres(path: str) -> dict[tuple[str, str, int], str]:
    """`{(catalog, number, ordinal) -> genre}` -- the join key `file_plan` uses (E16)."""
    return {(w.catalog, w.catalog_number, m.ordinal): m.genre
            for w in parse_catalogue(path).works for m in w.movements}
