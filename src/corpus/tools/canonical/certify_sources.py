"""Certify invariants 1 and 19: the build's sources, both roots of them.

    inv 1   every offered source is a tFile or a tFileReject -- never both, never neither
    inv 19  the committed root is the source of truth for every work its manifest claims

Invariant 1 moved here from `canonical_certify` when the roster gained its second root
(violin_prelude.md S5.4): both invariants ask what the build was OFFERED, and both read the
one listing `source_roots.offered_sources` gives the build itself.

Invariant 19 is S5.5. The committed root replaces the played copies of BWV 1001-1012 with
repaired, merged and folded files, so what the corpus holds for those works must be exactly
what the manifest says was committed -- and nothing else:

  * the manifest and the folder name the same files, and the manifest's `supersedes` list is
    the exclusion roster's `superseded_by_committed` set, name for name;
  * each manifest movement has exactly one `tFile`, stored under the root token, at the
    manifest's sha256, holding one movement of the claimed work and ordinal whose metre, key,
    note count and bar count are the manifest's;
  * that movement is ONE actuator (the merge ruling, 2026-09-23: each work merged onto one
    instrument) naming the manifest's instrument -- and NO instrument row where the manifest
    names none (1011 scordatura, 1012 five strings, the instrument-free ruling), so a loader
    that split a channel or defaulted a GM program cannot pass;
  * no file of a claimed work comes from another root (a played duplicate left on the roster);
  * no fold leaves a repeat: a folded section is not still written twice -- and its pass-1
    window holds notes, or the fold map does not describe the file.
"""
from __future__ import annotations

import os
import sqlite3

from corpus.tools.canonical.canonical_inputs import (SUPERSEDED_BY_COMMITTED,
                                                     exclusion_reasons)
from corpus.tools.canonical.certify_types import COMMITTED_INVARIANT, Violation
from corpus.tools.canonical.committed_manifest import (CommittedManifest, FoldSection,
                                                       ManifestMovement, read_manifest)
from corpus.tools.canonical.source_roots import (COMMITTED_TOKEN, SourceRoots, midi_names,
                                                 offered_sources)

_FILE_SQL = ("SELECT f.ID, f.sha256, w.catalog, w.catalog_number FROM tFile f "
             "JOIN tWork w ON w.ID = f.work WHERE f.path = ?")
_MOVEMENT_SQL = """
    SELECT m.ID, m.ordinal, m.time_num, m.time_den, m.origin_tick, m.key, COUNT(n.ID),
           MAX(n.bar)
    FROM tMovement m JOIN tActuator a ON a.movement = m.ID JOIN tNote n ON n.actuator = a.ID
    WHERE m.file = ? GROUP BY m.ID"""
_METRE_SQL = "SELECT at_tick, num, den FROM tMovementMetre WHERE movement = ? ORDER BY at_tick"
# Each actuator's instrument, NULL where it has no tActuatorInstrument row -- the absence the
# instrument-free ruling asserts, which the manifest reads as None.
_ACTUATORS_SQL = ("SELECT i.name FROM tActuator a "
                  "LEFT JOIN tActuatorInstrument ai ON ai.actuator = a.ID "
                  "LEFT JOIN tInstrument i ON i.ID = ai.instrument "
                  "WHERE a.movement = ? ORDER BY a.ordinal")
_ONE_ACTUATOR = 1           # the merge ruling (2026-09-23): each work merged onto ONE actuator
_NOTES_SQL = ("SELECT n.onset_tick, n.midiNote FROM tActuator a "
              "JOIN tNote n ON n.actuator = a.ID WHERE a.movement = ?")
_WORKS_SQL = ("SELECT f.path, w.catalog, w.catalog_number FROM tFile f "
              "JOIN tWork w ON w.ID = f.work ORDER BY f.ID")


def check_roster(conn: sqlite3.Connection, *, roots: SourceRoots,
                 excluded: frozenset[str], **_) -> list[Violation]:
    """Inv 1. A source is loaded or declared refused. A file that vanishes between the
    roster and the corpus is the failure the reject table exists to prevent."""
    on_disk = {os.path.basename(p) for p in offered_sources(roots, excluded=excluded)}
    held = {os.path.basename(str(p)) for p, in conn.execute("SELECT path FROM tFile")}
    refused = {os.path.basename(str(p))
               for p, in conn.execute("SELECT path FROM tFileReject")}
    missing = sorted(on_disk - held - refused)
    both = sorted(held & refused)
    out = []
    if missing:
        out.append(Violation(invariant=1, subject="roster", message=(
            f"{len(missing)} source(s) neither loaded nor refused, e.g. {missing[:5]}")))
    if both:
        out.append(Violation(invariant=1, subject="roster", message=(
            f"{len(both)} source(s) both loaded and refused: {both[:5]}")))
    return out


def check_committed(conn: sqlite3.Connection, *, roots: SourceRoots,
                    exclusions_path: str) -> list[Violation]:
    """Inv 19 -- the committed root is what the corpus holds for every work it claims. A corpus
    with no committed root (`canonical_profile.SCARLATTI`, dcml_programme.md S7) has none to hold."""
    if not roots.committed_dir:
        return []
    manifest = read_manifest(roots.committed_dir)
    found = _listing(manifest, roots=roots, exclusions_path=exclusions_path)
    found += _foreign(conn, manifest)
    for movement in manifest.movements:
        found += _held(conn, movement)
    return [Violation(invariant=COMMITTED_INVARIANT, subject=subject, message=message)
            for subject, message in found]


def _listing(manifest: CommittedManifest, *, roots: SourceRoots,
             exclusions_path: str) -> list[tuple[str, str]]:
    listed = {m.file for m in manifest.movements}
    on_disk = set(midi_names(roots.committed_dir))
    superseded = {name for name, reason in exclusion_reasons(exclusions_path).items()
                  if reason == SUPERSEDED_BY_COMMITTED}
    found = [(n, "in the committed root but not in its manifest")
             for n in sorted(on_disk - listed)]
    found += [(n, "in the manifest but not in the committed root")
              for n in sorted(listed - on_disk)]
    found += [(n, f"superseded by the manifest but not excluded as {SUPERSEDED_BY_COMMITTED}"
                  f" -- the played duplicate stays on the roster") for n in
              sorted(manifest.supersedes - superseded)]
    found += [(n, f"excluded as {SUPERSEDED_BY_COMMITTED} but the manifest supersedes no "
                  f"such file -- its music is lost, not replaced") for n in
              sorted(superseded - manifest.supersedes)]
    return found


def _foreign(conn: sqlite3.Connection, manifest: CommittedManifest) -> list[tuple[str, str]]:
    claimed = {(m.catalog, m.number) for m in manifest.movements}
    return [(str(path), f"a file of {catalog} {number} from another root: the committed root "
                        f"is that work's source of truth, so exclude this copy as "
                        f"{SUPERSEDED_BY_COMMITTED}")
            for path, catalog, number in conn.execute(_WORKS_SQL)
            if (str(catalog), str(number)) in claimed
            and not str(path).startswith(COMMITTED_TOKEN)]


def _held(conn: sqlite3.Connection, movement: ManifestMovement) -> list[tuple[str, str]]:
    label = f"{movement.catalog} {movement.number}/{movement.ordinal} ({movement.file})"
    files = conn.execute(_FILE_SQL, (COMMITTED_TOKEN + movement.file,)).fetchall()
    if len(files) != 1:
        return [(label, f"{len(files)} tFile row(s) stored as {COMMITTED_TOKEN}"
                        f"{movement.file}; the committed root must supply exactly one")]
    file_id, sha, catalog, number = files[0]
    rows = conn.execute(_MOVEMENT_SQL, (int(file_id),)).fetchall()
    if len(rows) != 1:
        return [(label, f"the file holds {len(rows)} movement(s); a committed file is one")]
    found = [] if str(sha) == movement.sha256 else [
        (label, f"sha256 {sha} is not the manifest's {movement.sha256}")]
    held = _facts(conn, (str(catalog), str(number)), rows[0])
    wanted = {"work": (movement.catalog, movement.number), "ordinal": movement.ordinal,
              "metre": movement.metre, "key": movement.key, "notes": movement.notes,
              "bars": movement.bars, "actuators": _ONE_ACTUATOR,
              "instruments": (movement.instrument,)}
    found += [(label, f"{fact}: the corpus holds {held[fact]!r}, the manifest {wanted[fact]!r}")
              for fact in wanted if held[fact] != wanted[fact]]
    return found + _repeats(conn, label, rows[0], movement.folds)


def _facts(conn: sqlite3.Connection, work: tuple[str, str], row: tuple) -> dict:
    """What the corpus holds for one committed movement. `instruments` is the distinct
    instruments over its actuators in ordinal order, None for an actuator with no row."""
    movement_id, ordinal, num, den, origin, key, notes, bars = row
    metre = ((0, int(num), int(den)),) if num is not None else ()
    metre += tuple((int(tick) - int(origin), int(n), int(d))
                   for tick, n, d in conn.execute(_METRE_SQL, (int(movement_id),)))
    names = [name for name, in conn.execute(_ACTUATORS_SQL, (int(movement_id),))]
    return {"work": work, "ordinal": int(ordinal), "metre": metre, "key": key,
            "notes": int(notes), "bars": bars, "actuators": len(names),
            "instruments": tuple(dict.fromkeys(names))}


def _repeats(conn: sqlite3.Connection, label: str, row: tuple,
             folds: tuple[FoldSection, ...]) -> list[tuple[str, str]]:
    """A folded section still written twice: the window after pass 1 repeats it exactly.

    Onset and pitch only -- the fold map records pass 2's gates and velocities as played
    differences, so a repeat is the same notes at the same places, however they were bowed.
    Ticks are counted from the movement's origin, the frame `_facts` reads the metre in and
    the manifest writes both in (a committed file opens bar 1 at tick 0). A pass-1 window that
    holds no notes is refused: the fold map does not describe this file, and an empty window
    would repeat nothing and pass unseen."""
    movement_id, origin = int(row[0]), int(row[4])
    notes = [(int(t) - origin, p) for t, p in conn.execute(_NOTES_SQL, (movement_id,))]
    found = []
    for fold in folds:
        end = fold.start + fold.lag
        first = sorted((t - fold.start, p) for t, p in notes if fold.start <= t < end)
        second = sorted((t - end, p) for t, p in notes if end <= t < end + fold.lag)
        if not first:
            found.append((label, f"section {fold.label}: its pass-1 window [{fold.start}, "
                                 f"{end}) holds no notes -- the fold map does not describe "
                                 f"this file"))
        elif first == second:
            found.append((label, f"section {fold.label} is still written twice: the fold "
                                 f"left a repeat the manifest says is gone"))
    return found
