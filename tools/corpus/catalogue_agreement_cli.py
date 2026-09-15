"""Check `bach_catalogue.yaml` against the corpus, and project the coverage it would give.

Invoke it through its WRAPPER, never as a bare script:

    tools\\corpus\\catalogue_agreement.cmd
        [--catalogue docs/Tier6_Reference/bach_catalogue.yaml] [--corpus <dir>] [--db canonical.db]

The wrapper exists for the reason `analyse.cmd` and `build_canonical.cmd` do: this module
imports `analysis` and `corpus`, which resolve only through the checkout's editable install
(pyproject.toml), so a bare `python tools\\corpus\\catalogue_agreement_cli.py` dies on
`ModuleNotFoundError: No module named 'analysis'` whatever directory it is run from.

Two answers, because authoring a movement record raises two questions and they have
different failure modes:

  * AGREEMENT -- does every ordinal the corpus encodes for a COMPLETELY enumerated work
    have a record? Exit 1 naming the ones that do not. UNENCODED ordinals (the catalogue
    names a movement the corpus does not hold) are printed as a count only: they are legal,
    because the catalogue is a superset of the corpus by design (E11).
  * COVERAGE -- how many movements would carry a genre after the next rebuild, and WHICH
    would gain, lose or change one? A PROJECTION, computed by applying `file_plan`'s own
    join rule to the corpus in front of us. `canonical.db` is 1.4 GB and shared, so this is
    the honest way to measure an authoring pass without rebuilding it. A movement named as
    LOSING its genre with no catalogue edit since the build means the corpus holds a value
    the build never wrote (finding 0383) -- the rebuild restores the catalogue's answer.

This is an AUTHORING gate, not a build gate: it is what you run after writing movement
records and before asking for a rebuild. It reads the corpus READ-ONLY and never writes.
"""
from __future__ import annotations

import argparse
import collections
import logging
import os
import sqlite3

from analysis.io.selection import default_corpus
from corpus.tools.canonical.catalogue_agreement import (Disagreement, disagreements,
                                                        unnamed)
from corpus.tools.canonical.catalogue_coverage import CorpusMovement, project
from corpus.tools.canonical.catalogue_parse import parse_catalogue

logger = logging.getLogger("catalogue_agreement")

_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.normpath(os.path.join(_HERE, "..", ".."))
_CATALOGUE = os.path.join("docs", "Tier6_Reference", "bach_catalogue.yaml")
_SHOWN = 40                                   # enough to act on; the count carries the rest


def _catalogue_ordinals(path: str) -> dict[tuple[str, str], tuple[int, ...]]:
    """`{(catalog, number) -> ordinals}` for the works that enumerate movements."""
    return {(w.catalog, w.catalog_number): tuple(m.ordinal for m in w.movements)
            for w in parse_catalogue(path).works if w.movements}


def _catalogue_genres(path: str) -> dict[tuple[str, str, int], str]:
    """`{(catalog, number, ordinal) -> genre}` -- the join key `file_plan` uses (E16)."""
    return {(w.catalog, w.catalog_number, m.ordinal): m.genre
            for w in parse_catalogue(path).works for m in w.movements}


def _open(db_path: str) -> sqlite3.Connection:
    assert os.path.isfile(db_path), (
        f"corpus not found: {db_path!r}. The DBs are gitignored and live in the main "
        f"checkout only, so from a worktree set SERENDA_CORPUS or pass --corpus.")
    return sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)


def _corpus_ordinals(conn: sqlite3.Connection) -> dict[tuple[str, str], tuple[int, ...]]:
    """`{(catalog, number) -> ordinals}` off `vMovement` -- canonical readings only."""
    out: dict[tuple[str, str], list[int]] = collections.defaultdict(list)
    for catalog, number, ordinal in conn.execute(
            "SELECT catalog, catalog_number, ordinal FROM vMovement"):
        out[(str(catalog), str(number))].append(int(ordinal))
    return {key: tuple(sorted(ordinals)) for key, ordinals in out.items()}


def _corpus_movements(conn: sqlite3.Connection) -> tuple[CorpusMovement, ...]:
    """The roster the projection reads, with #0252 rule 2's two further preconditions.

    `sole_in_file` is the corpus's own answer to "did this file plan exactly one movement?"
    -- counted over `tMovement`, not `vMovement`, because a file's non-preferred readings are
    still movements it planned and `vMovement` hides them.
    """
    return tuple(CorpusMovement(str(c), str(n), int(o), str(a), str(g or ""),
                                work_genre=str(wg or ""), sole_in_file=int(in_file) == 1)
                 for c, n, o, a, g, wg, in_file in conn.execute("""
        SELECT v.catalog, v.catalog_number, v.ordinal, v.ordinal_authority, v.genre,
               v.work_genre,
               (SELECT COUNT(*) FROM tMovement m2 WHERE m2.file = m.file)
        FROM vMovement v JOIN tMovement m ON m.ID = v.ID"""))


def _names(what: str, names: tuple[str, ...]) -> None:
    """A count, then the first `_SHOWN` names: a projected change nobody can name cannot be
    acted on, and #0383's fall of 21 sat unexplained behind a bare number."""
    logger.info("%d movement(s) %s", len(names), what)
    for name in names[:_SHOWN]:
        logger.info("  %s", name)
    if len(names) > _SHOWN:
        logger.info("  ... and %d more", len(names) - _SHOWN)


def _report(found: tuple[Disagreement, ...]) -> int:
    bad = unnamed(found)
    logger.info("%d ordinal(s) named but not encoded (legal -- the catalogue is a superset)",
                len(found) - len(bad))
    if not bad:
        logger.info("AGREEMENT GREEN: every encoded ordinal of an enumerated work is named")
        return 0
    works = sorted({(d.catalog, d.number) for d in bad})
    logger.error("%d encoded ordinal(s) over %d work(s) the catalogue enumerates but does "
                 "NOT name -- each one silently loses its title, key and genre while its "
                 "siblings keep theirs:", len(bad), len(works))
    for entry in bad[:_SHOWN]:
        logger.error("  %s", entry.line())
    if len(bad) > _SHOWN:
        logger.error("  ... and %d more", len(bad) - _SHOWN)
    return 1


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--catalogue", default=os.path.join(_REPO, _CATALOGUE))
    ap.add_argument("--corpus", default=default_corpus())
    ap.add_argument("--db", default="canonical.db")
    ns = ap.parse_args()
    conn = _open(os.path.join(ns.corpus, ns.db))
    coverage = project(movements=_corpus_movements(conn),
                       catalogue=_catalogue_genres(ns.catalogue))
    found = disagreements(catalogue=_catalogue_ordinals(ns.catalogue),
                          corpus=_corpus_ordinals(conn))
    conn.close()
    logger.info("PROJECTED after the next rebuild -- %s", coverage.line())
    _names("would newly gain one", coverage.gained)
    _names("would LOSE the genre the built corpus carries -- a catalogue edit removed it, or "
           "the corpus holds a value the build never wrote (finding 0383)", coverage.lost)
    _names("would change genre", coverage.changed)
    return _report(found)


if __name__ == "__main__":                       # CLI entry (L016: output only here)
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    raise SystemExit(main())
