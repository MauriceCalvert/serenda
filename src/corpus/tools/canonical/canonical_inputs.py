"""What the build READ -- the half of currency the derivation stamps cannot see (#0473).

`tDerivation` records (pass, version): the CODE that ran. Nothing recorded what it ran ON,
so every one of the build's inputs was invisible both to the smart build's currency
decision and to the gate:

  * the source ROSTER -- a `.mid` added to, removed from or renamed in the sources
    directory, or a source edited in place;
  * `docs/Tier6_Reference/bach_catalogue.yaml` -- movement titles, genres, keys, ordinals;
  * the rule YAMLs this package owns, which decide what the load and select passes do.

With any of those changed and the code unchanged, `build_plan` read CURRENT and certify
then failed on whichever invariant the new values happened to break -- loudly, but as a
puzzle rather than a statement. On 2026-09-21 it did not even fail: a rebuild launched with
a forward-slashed `--sources` stored every path as `E:/Music/midi/Bach` plus a backslash and
the file name, and certify passed it GREEN because invariant 1 compares BASENAMES. Nothing
would have caught it until the next default-spelled run reported all 1,823 inputs changed.

TWO SOURCES, ONE QUESTION. The roster is NOT fingerprinted into a table: `tFile.sha256` and
`tFileReject.sha256` already record it file by file, so a stamp table would be a second
source of truth (#0261) -- the roster comparison below reads those columns, which means it
also works on a corpus built before this module existed. `tBuildInput` holds exactly the
files the chain reads that leave no other trace: the catalogue and the rule YAMLs.

`source_path` is the ONE spelling of a source path, and it is absolute-and-normalised
because that near-miss says it must be: the path a source is stored under may not depend on
how the operator spelled `--sources`.

COST, measured 2026-09-21 over the whole Bach roster (1,935 files, 33.4 MB): 121 ms to hash
every source, against 42 ms to merely stat them. The smart build is meant to be cheap to
run at any time, and it stays so.
"""
from __future__ import annotations

import hashlib
import os
import sqlite3

import yaml

from corpus.tools.canonical.canonical_dbio import mint_derivation
from corpus.tools.canonical.certify_types import INPUTS_INVARIANT, Violation

# The fingerprint is stamped as a PASS so the ordinary staleness machinery covers it: a
# corpus that predates it carries no stamp, `build_plan` reads that exactly as it reads a
# stale load pass, and bumping the version if the fingerprint's DEFINITION changes forces
# the rebuild that would then be owed.
INPUTS_PASS = "inputs"
INPUTS_VERSION = "1.0.0"

PACKAGE_DIR = os.path.dirname(os.path.abspath(__file__))
# The catalogue sits four levels up, under docs/. Read off the INSTALLED package, never off
# a script's location, for the same reason the rule YAMLs are.
CATALOGUE_PATH = os.path.normpath(os.path.join(
    PACKAGE_DIR, "..", "..", "..", "..", "docs", "Tier6_Reference", "bach_catalogue.yaml"))
EXCLUSIONS_PATH = os.path.join(PACKAGE_DIR, "source_exclusions.yaml")

# Every file the chain reads whose content the corpus does not otherwise hold. Adding a
# rule YAML without adding it here is the failure this list exists to prevent, and certify
# invariant 17 makes the omission loud: a stamped name with no file, or a file with no
# stamp, is a violation rather than a silence.
RULE_FILES: tuple[str, ...] = (
    "movement_rules.yaml",        # load: marker junk, movement naming
    "selection_rules.yaml",       # select: the ranking over a (work, ordinal) set
    "operator_pins.yaml",         # select: the operator's own verdicts
    "source_identity.yaml",       # load: files re-pointed onto another work
    "gm_instruments.yaml",        # load: GM program -> instrument
    "source_exclusions.yaml",     # the roster itself -- which files are not offered
    "genre_vocabulary.yaml",      # create_schema: the tGenre seed
)

_SHOWN = 5                        # differences named in a message; the count carries the rest


def source_path(sources_dir: str, name: str) -> str:
    """The one spelling of a source's path: absolute, normalised, separator-canonical."""
    return os.path.abspath(os.path.join(sources_dir, name))


def input_paths() -> dict[str, str]:
    """Basename -> absolute path, for every input `tBuildInput` fingerprints."""
    paths = {name: os.path.join(PACKAGE_DIR, name) for name in RULE_FILES}
    paths[os.path.basename(CATALOGUE_PATH)] = CATALOGUE_PATH
    return paths


def digest_of(path: str) -> str:
    """A file's sha256, hex -- the same digest `tFile.sha256` holds for a source."""
    assert os.path.isfile(path), (
        f"build input not found: {path!r}. Every input the corpus names must be readable "
        f"for its currency to be judged -- restore the file or correct the path in "
        f"canonical_inputs.RULE_FILES; never drop the stamp.")
    with open(path, "rb") as handle:
        return hashlib.sha256(handle.read()).hexdigest()


def disk_digests() -> dict[str, str]:
    """What the catalogue and rule YAMLs hash to RIGHT NOW."""
    return {name: digest_of(path) for name, path in input_paths().items()}


def excluded_names(path: str) -> frozenset[str]:
    """The `source_exclusions.yaml` roster -- the one reader of that file's shape (A007)."""
    assert os.path.isfile(path), f"exclusion roster not found: {path!r}"
    with open(path, encoding="utf-8") as handle:
        raw = yaml.safe_load(handle)
    assert isinstance(raw, dict) and isinstance(raw.get("exclusions"), list), (
        f"{path}: expected a mapping with an 'exclusions' list")
    return frozenset(str(entry["file"]) for entry in raw["exclusions"])


def stamp_inputs(conn: sqlite3.Connection, *, ran_at: str) -> None:
    """Record what this build read. Once per from-scratch build, beside the load pass."""
    derivation = mint_derivation(conn, pass_name=INPUTS_PASS, version=INPUTS_VERSION,
                                 ran_at=ran_at)
    conn.executemany(
        "INSERT INTO tBuildInput (name, sha256, derivation) VALUES (?, ?, ?)",
        [(name, digest, derivation) for name, digest in sorted(disk_digests().items())])


def roster_on_disk(*, sources_dir: str, excluded: frozenset[str]) -> dict[str, str]:
    """Source path -> sha256 for every `.mid` the build would be offered."""
    assert os.path.isdir(sources_dir), f"source directory not found: {sources_dir!r}"
    names = sorted(n for n in os.listdir(sources_dir) if n.lower().endswith(".mid"))
    offered = [source_path(sources_dir, n) for n in names if n not in excluded]
    return {path: digest_of(path) for path in offered}


def roster_in_db(conn: sqlite3.Connection) -> dict[str, str]:
    """Source path -> sha256 for every source the corpus LOADED or REFUSED.

    Both tables, because both are answers the build gave about a source it was offered. A
    path in both is invariant 1's business, not this one's.
    """
    held = {str(p): str(s) for p, s in conn.execute("SELECT path, sha256 FROM tFile")}
    refused = {str(p): str(s) for p, s in conn.execute(
        "SELECT path, sha256 FROM tFileReject")}
    return {**refused, **held}


def _differences(disk: dict[str, str], stamped: dict[str, str], *, noun: str) -> list[str]:
    """The three ways two digest maps can disagree, named so each one can be acted on."""
    out = [f"{key}: present on disk, absent from the corpus's {noun}"
           for key in sorted(set(disk) - set(stamped))]
    out += [f"{key}: in the corpus's {noun}, no longer on disk"
            for key in sorted(set(stamped) - set(disk))]
    out += [f"{key}: content changed since the build"
            for key in sorted(set(disk) & set(stamped)) if disk[key] != stamped[key]]
    return out


def rule_differences(conn: sqlite3.Connection) -> list[str]:
    """The catalogue and rule YAMLs, against the digests the build stamped."""
    present = conn.execute("SELECT name FROM sqlite_master WHERE type = 'table' "
                           "AND name = 'tBuildInput'").fetchone()
    if present is None:
        return ["tBuildInput: the corpus holds no record of the catalogue or rule files it "
                "was built from -- it predates the input stamp, so its currency cannot be "
                "judged at all and it must be rebuilt"]
    stamped = {str(n): str(d) for n, d in conn.execute(
        "SELECT name, sha256 FROM tBuildInput")}
    return _differences(disk_digests(), stamped, noun="tBuildInput")


def input_differences(conn: sqlite3.Connection, *, sources_dir: str,
                      excluded: frozenset[str]) -> tuple[str, ...]:
    """Every way this corpus's inputs differ from the ones on disk now. Empty means current."""
    roster = _differences(roster_on_disk(sources_dir=sources_dir, excluded=excluded),
                          roster_in_db(conn), noun="roster")
    return tuple(roster + rule_differences(conn))


def check_inputs(conn: sqlite3.Connection, *, sources_dir: str,
                 excluded: frozenset[str], **_) -> list[Violation]:
    """Invariant 17 -- the corpus's inputs are still the ones it was built from.

    STRONGER than invariant 1 and deliberately overlapping it: invariant 1 asks whether
    every source NAME is accounted for, this asks whether the corpus was built from the
    bytes that are there now. A source edited in place, a catalogue edit, a rule-YAML edit
    and a re-spelled source path are all invisible to the first question.
    """
    found = input_differences(conn, sources_dir=sources_dir, excluded=excluded)
    if not found:
        return []
    tail = "" if len(found) <= _SHOWN else f", and {len(found) - _SHOWN} more"
    return [Violation(
        invariant=INPUTS_INVARIANT, subject="build inputs",
        message=f"{len(found)} build input(s) differ from the ones this corpus was built "
                f"from: {'; '.join(found[:_SHOWN])}{tail}. Every fact the corpus states "
                f"rests on inputs that have moved under it -- delete the DB and rebuild.")]
