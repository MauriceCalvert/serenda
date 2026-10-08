"""The merged load pass (E17): parse, identify, segment, elide, write -- per file.

What used to be phases 0, 1 and 2. The chain `tNote -> tActuator -> tMovement -> tFile
-> tWork` with `tFile.work` NOT NULL means a note cannot be stored until its file has
been identified and segmented, so the three cannot be separate passes over a growing
database. The catalogue is read ONCE before the loop (E11); after that the DB is
authoritative and nothing joins back to the file.

The judgement is all in `file_plan` (pure) and the writing all in `file_writer`
(imperative). This module is the loop between them, and the only thing it decides for
itself is which collection a file belongs to.
"""
from __future__ import annotations

import dataclasses
import logging
import os
import re
import sqlite3
from dataclasses import dataclass

from corpus.tools.canonical.canonical_constants import (DCML_FILE_PREFIX, FILE_SOURCE_BWV,
                                                        FILE_SOURCE_DCML, FILE_SOURCE_NAMED)
from corpus.tools.canonical.canonical_dbio import mint_derivation
from corpus.tools.canonical.file_plan import FilePlan, FileReject, plan_file
from corpus.tools.canonical.file_writer import write_file, write_reject
from corpus.tools.canonical.instrument_map import InstrumentMap
from corpus.tools.canonical.midi_load.source_reader import read_source
from corpus.tools.canonical.score_annotation_load import write_score_facts
from corpus.tools.canonical.source_roots import COMMITTED_TOKEN
from corpus.tools.canonical.source_identity import (SourceIdentity, assert_roster_real,
                                                    reidentify)
from corpus.tools.canonical.source_names import (MovementRules, SourceName,
                                                 parse_source_name)
from corpus.tools.canonical.work_identify import (catalogue_movements,
                                                  populate_instruments, populate_works,
                                                  resolve_foreign, resolve_work)

logger = logging.getLogger("load_pass")

LOAD_PASS = "load"
LOAD_VERSION = "2.4.0"          # 2.x: the merged pass (E17); 2.1: the DCML score family; 2.2: its annotations; 2.3: metre at the origin; 2.4: roots load in rank order

_BWV_STYLE = re.compile(r"^bwv\d", re.IGNORECASE)
_FOREIGN_MINTED = ("Wq", "H", "F")


@dataclass(frozen=True)
class LoadReport:
    derivation: int
    files: int
    movements: int
    actuators: int
    notes: int
    rejects: tuple[str, ...]
    disagreements: tuple[str, ...]
    notes_reported: tuple[str, ...]


def _shift_groups(names) -> frozenset[str]:
    """Works whose filenames number from ZERO, and which therefore shift +1.

    Measured: the `_00` series (BWV 988 and 989, whose 00 is the Aria or the theme).
    `tMovement.ordinal >= 1`, so the WHOLE work's ordinals move together -- shifting only
    the offending file would renumber it into its neighbour and destroy the identity the
    filenames state. The decision is made ACROSS the roster and before the loop, because
    the merged pass sees one file at a time and this is the one judgement that is not a
    property of the file in front of it.
    """
    return frozenset(n.shift_group for n in names
                     if n.ordinal == 0 and n.shift_group)


def _family(path: str) -> str:
    stem = os.path.splitext(os.path.basename(path))[0]
    if stem.startswith(DCML_FILE_PREFIX):
        return FILE_SOURCE_DCML
    return FILE_SOURCE_BWV if _BWV_STYLE.match(stem) else FILE_SOURCE_NAMED


def _load_order(path: str) -> tuple[int, str]:
    """Committed root first, then the played roster, then the DCML scores; each root by path.

    Ids are minted in load order, so the order is the roots' RANK, never the sort of their
    absolute paths: that put a DCML root spelled `D:` before an `E:` roster and one spelled `d:`
    after it, renumbering every played movement on a drive letter's case (dcml_programme.md S4).
    The rank is the one the corpus already stood on: committed first (2026-09-23), the DCML
    family appended (S1), so a played movement keeps its id across both."""
    if path.startswith(COMMITTED_TOKEN):
        return 0, path
    return (2 if _family(path) == FILE_SOURCE_DCML else 1), path


def _work_of(conn: sqlite3.Connection, name: SourceName):
    """The file's work, by the route its own filename supports."""
    if name.catalog in _FOREIGN_MINTED and name.number:
        return resolve_foreign(conn, catalog=name.catalog, number=name.number,
                               title=name.title)
    if not name.number:
        return None
    return resolve_work(conn, catalog=name.catalog or "BWV", number=name.number,
                        letter=name.letter)


def load_paths(conn: sqlite3.Connection, *, sources: dict[str, str], ran_at: str,
               rules: MovementRules, instruments: InstrumentMap, catalogue_path: str,
               identities: dict[str, SourceIdentity]) -> LoadReport:
    """Load every source: `sources` maps the path the corpus STORES to the file on disk.

    Two spellings because a committed source is stored under its checkout-free root token
    and read from the running checkout (`source_roots`); a played source is both at once."""
    assert sources, ("load_paths got an empty source roster -- point the build at the "
                     "source roots' .mid files.")
    derivation = mint_derivation(conn, pass_name=LOAD_PASS, version=LOAD_VERSION,
                                 ran_at=ran_at)
    populate_works(conn, catalogue_path=catalogue_path)
    roster = populate_instruments(conn, instruments=instruments)
    records = catalogue_movements(catalogue_path)
    conn.commit()
    rejects: list[str] = []
    disagreements: list[str] = []
    notes_reported: list[str] = []
    # The declared re-pointings are applied BEFORE anything reads a work key, so every
    # consumer below sees one answer (#0275). Checked against the roster and the catalogue
    # first: a statement about a file that is gone, or a work that is gone, stops the build.
    assert_roster_real(identities,
                       source_names=frozenset(os.path.basename(p) for p in sources),
                       catalogue_keys=frozenset(
                           (str(c), str(n)) for c, n in conn.execute(
                               "SELECT catalog, catalog_number FROM tWork")))
    parsed = {path: reidentify(parse_source_name(path, rules=rules),
                               identities=identities) for path in sorted(sources, key=_load_order)}
    names = {path: name for path, (name, _note) in parsed.items()}
    notes_reported += [note for _name, note in parsed.values() if note]
    shifted = _shift_groups(names.values())
    for path, name in names.items():
        parse = dataclasses.replace(read_source(path=sources[path]), path=path)
        work = _work_of(conn, name)
        if work is not None and work.note:
            notes_reported.append(work.note)
        key = (name.catalog or "BWV", name.number + name.letter)
        plan = plan_file(parse=parse, name=name,
                         work_id=None if work is None else work.work_id,
                         catalog_number=name.number + name.letter, rules=rules,
                         instruments=instruments,
                         catalogue_movements=records.get(key, {}),
                         source_family=_family(path),
                         work_key=None if work is None else work.work_key,
                         work_genre=None if work is None else work.work_genre,
                         ordinal_shift=int(bool(name.shift_group)
                                           and name.shift_group in shifted))
        if isinstance(plan, FileReject):
            write_reject(conn, reject=plan, sha256=parse.sha256, derivation=derivation)
            rejects.append(f"{plan.kind}: {os.path.basename(path)} -- {plan.detail}")
        else:
            _write(conn, plan=plan, parse=parse, imported=ran_at,
                   derivation=derivation, roster=roster)
            disagreements += [f"{os.path.basename(path)}/{m.ordinal}: {m.disagreement}"
                              for m in plan.movements if m.disagreement]
        conn.commit()
    return _report(conn, derivation=derivation, rejects=tuple(rejects),
                   disagreements=tuple(disagreements),
                   notes_reported=tuple(notes_reported))


def _write(conn: sqlite3.Connection, *, plan: FilePlan, parse, imported: str,
           derivation: int, roster: dict[str, int]) -> None:
    file_id = write_file(conn, plan=plan, sha256=parse.sha256, ppq=parse.ppq,
                         midi_format=parse.midi_format, imported=imported,
                         derivation=derivation, instruments=roster)
    if plan.source != FILE_SOURCE_DCML:
        return
    # A DCML score's annotations are facts of its file (dcml_programme.md S2); the file is one
    # movement, its ordinal stated by its name, so they belong to that movement whole.
    movements = [int(r[0]) for r in conn.execute("SELECT ID FROM tMovement WHERE file = ?",
                                                 (file_id,))]
    assert len(movements) == 1, (
        f"{plan.path}: a DCML source is one movement, but it planned {len(movements)}")
    write_score_facts(conn, movement_id=movements[0], parse=parse)


def _report(conn: sqlite3.Connection, *, derivation: int, rejects: tuple[str, ...],
            disagreements: tuple[str, ...],
            notes_reported: tuple[str, ...]) -> LoadReport:
    counts = {t: int(conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0])
              for t in ("tFile", "tMovement", "tActuator", "tNote")}
    logger.info("load: %d files, %d movements, %d actuators, %d notes; %d refused, "
                "%d track-name disagreements", counts["tFile"], counts["tMovement"],
                counts["tActuator"], counts["tNote"], len(rejects), len(disagreements))
    return LoadReport(derivation=derivation, files=counts["tFile"],
                      movements=counts["tMovement"], actuators=counts["tActuator"],
                      notes=counts["tNote"], rejects=rejects,
                      disagreements=disagreements, notes_reported=notes_reported)
