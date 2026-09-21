"""Corpus identity: which corpus generation an id-carrying artefact was derived from.

Piece ids used to be PORTABLE between the legacy corpus and its derived fork (that build
copied then deleted, so a survivor kept its row id), and the membership gate rested on
exactly that -- an id either meant the same piece or was ABSENT, never a different one.
`canonical.db`
ends it: spec S13 *"ids do not survive"*, movement ids are assigned afresh by the build.
A bach.db id read against canonical.db therefore resolves to a DIFFERENT movement, and
membership cannot catch that, because the id is present.

So the gate is re-founded on IDENTITY, checked before membership (`membership.py`). A
corpus stamps itself from its own tables; an artefact records the stamp of the corpus it
was mined from; a mismatch is refused.

Identity is `(schema, db_label, derivations)`:
  * `schema` -- which id space, and so which reader ('legacy' | 'canonical');
  * `db_label` -- the DB BASENAME, so one corpus stamps identically from a worktree and
    from the main checkout, while telemann.db and corelli.db stay distinguishable. For
    legacy that basename is the ONLY discriminator: those DBs carry no derivation rows;
  * `derivations` -- every `tDerivation` row as `pass@version@ran_at`. `ran_at` is IN the
    identity deliberately, and it is deliberately CONSERVATIVE: what actually reassigns a
    movement id is a ROSTER change (#0523 -- the 2026-09-17 cello split loaded 42 movements
    and shifted every id above ~375 by +37), while a SAME-ROSTER rebuild was measured to
    preserve them -- 598 of 598 staged ids re-selected to the same id across the 2026-09-21
    rebuild. A stamp cannot distinguish the two, so it refuses both rather than let one
    roster change silently outlive an artefact. DO NOT read this as "every rebuild
    scrambles the ids": a stamp mismatch is a reason to CHECK the roster, not a proof that
    the ids moved. Relax the gate only if the build is ever made id-reproducible BY
    CONTRACT rather than in practice.

The DB path beyond its basename is NOT identity (S13 says "DB path"; a path would make
the same corpus stamp differently per checkout, which is a false mismatch).

Named corpus_provenance, not provenance: `src/annotation/provenance.py` already holds that
basename, and M006 requires filenames unique across the project. The suffix is the
descriptive one M006 asks for -- this module stamps a CORPUS, that one an annotation.
"""
from __future__ import annotations

import os
import sqlite3
from dataclasses import dataclass

_SCHEMAS = ("legacy", "canonical")
# The membership surface per schema. canonical.db deliberately exposes no `vPiece`: the
# name is poisoned so a stale legacy reader fails loudly rather than misjoining ids (S12).
MEMBERSHIP_VIEW = {"legacy": "vPiece", "canonical": "vMovement"}


@dataclass(frozen=True)
class CorpusStamp:
    schema: str                   # 'legacy' | 'canonical'
    db_label: str                 # the DB basename, not its path
    derivations: tuple[str, ...]  # 'pass@version@ran_at', sorted; () for legacy


def is_canonical_schema(conn: sqlite3.Connection) -> bool:
    """True when `conn` speaks the canonical schema (a `tMovement` table exists).

    Lets a CLI pick its reader from the DB rather than from a flag the caller can get
    wrong. Lives here rather than in `canonical_reader` because "which corpus is this"
    is the question this module answers, and `stamp_of` asks it first.
    """
    found = conn.execute(
        "SELECT COUNT(*) FROM sqlite_master WHERE type = 'table' AND name = 'tMovement'"
    ).fetchone()
    return int(found[0]) > 0


def require_current_interpret(conn: sqlite3.Connection, db_path: str) -> None:
    """Refuse a canonical corpus whose Tier-2 layer predates the interpret code.

    The layer's `tDerivation` stamp (pass 'interpret', replaced on every run) names the
    code version that last wrote it; a mine over a mismatch would read yesterday's
    calibration as today's -- the exact hole through which a re-interpreted-in-code but
    never-re-run corpus served 8.37 salami spans per bar to whoever asked. Callers gate
    canonical DBs only; a legacy DB has no Tier-2 layer to be stale."""
    # Imported HERE, not at module top: this module is on every artefact-gate path, and
    # only this one gate needs the interpret pass's constants -- a top-level import would
    # drag the whole Tier-2 machinery into every legacy-DB provenance read.
    from corpus.tools.canonical.canonical_interpret import INTERPRET_PASS, INTERPRET_VERSION
    assert is_canonical_schema(conn), (
        f"{db_path}: require_current_interpret on a non-canonical DB -- the caller's "
        f"schema check must come first")
    row = conn.execute(
        "SELECT version FROM tDerivation WHERE pass = ? ORDER BY ID DESC LIMIT 1",
        (INTERPRET_PASS,)).fetchone()
    assert row is not None, (
        f"{db_path}: no interpret stamp. Its Tier-2 layer either predates layer stamping "
        f"or was never written; mining it would consume labels no current code stands "
        f"behind. Run tools\\corpus\\build_canonical.cmd -- it redoes only what is stale "
        f"and ends on the certify gate.")
    assert str(row[0]) == INTERPRET_VERSION, (
        f"{db_path}: Tier-2 layer stamped interpret/{row[0]} but the code is "
        f"interpret/{INTERPRET_VERSION} -- the labels no longer mean what this code means "
        f"by them. Run tools\\corpus\\build_canonical.cmd (one interpret pass, about 13 "
        f"minutes, then certify), then re-run this mine.")


def stamp_of(conn: sqlite3.Connection, db_path: str) -> CorpusStamp:
    """The stamp a corpus computes for itself; `db_path` contributes its basename only.

    THE INTERPRET PASS IS EXCLUDED FROM THE IDENTITY, deliberately. Identity answers one
    question -- do this artefact's PIECE IDS address this corpus? -- and ids and the note
    surface are moved only by the Tier-1 passes. The interpret pass rewrites Tier-2
    LABELS and replaces its own `tDerivation` stamp on every run; including it would
    invalidate every id-carrying artefact each time Tier 2 is re-run, when their ids are
    untouched. Tier-2 CURRENCY is the other axis and has its own instrument:
    `require_current_interpret` refuses a stale layer at mine time, and the engine
    records the interpret stamp in the run record beside this identity."""
    label = os.path.basename(db_path)
    assert label, f"stamp_of: db_path {db_path!r} has no basename to identify the corpus"
    if not is_canonical_schema(conn):
        return CorpusStamp(schema="legacy", db_label=label, derivations=())
    rows = conn.execute(
        "SELECT pass, version, ran_at FROM tDerivation WHERE pass != 'interpret'"
        ).fetchall()
    assert rows, (
        f"{label}: canonical schema but tDerivation carries no Tier-1 stamps, so the "
        f"corpus cannot identify its own build. A canonical DB is written only by the "
        f"src/corpus/tools/canonical/ pipeline; this one was not, or its build did not "
        f"reach the end (canonical_certify is the mandatory final gate)."
    )
    return CorpusStamp(schema="canonical", db_label=label,
                       derivations=tuple(sorted(f"{p}@{v}@{r}" for p, v, r in rows)))


def to_json(stamp: CorpusStamp) -> dict[str, object]:
    """The artefact-side record, written into every id-carrying artefact it produces."""
    return {"schema": stamp.schema, "db_label": stamp.db_label,
            "derivations": list(stamp.derivations)}


def from_json(raw: object, *, source: str) -> CorpusStamp:
    """Read a stamp back off an artefact. External data, so every field is checked."""
    assert isinstance(raw, dict), (
        f"{source}: corpus stamp must be a mapping, got {type(raw).__name__}")
    schema, label = raw.get("schema"), raw.get("db_label")
    assert schema in _SCHEMAS, (
        f"{source}: corpus stamp schema must be one of {_SCHEMAS}, got {schema!r}")
    assert isinstance(label, str) and label, (
        f"{source}: corpus stamp needs a non-empty db_label naming the corpus it came from")
    derivations = raw.get("derivations", [])
    assert isinstance(derivations, list) and all(isinstance(d, str) for d in derivations), (
        f"{source}: corpus stamp derivations must be a list of 'pass@version@ran_at' "
        f"strings, got {derivations!r}")
    return CorpusStamp(schema=schema, db_label=label,
                       derivations=tuple(sorted(derivations)))
