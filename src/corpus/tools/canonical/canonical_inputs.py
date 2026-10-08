"""What the build READ -- the half of currency the derivation stamps cannot see (#0473).

`tDerivation` records (pass, version): the CODE that ran. Nothing recorded what it ran ON,
so every one of the build's inputs was invisible both to the smart build's currency
decision and to the gate:

  * the source ROSTER -- a `.mid` added to, removed from or renamed in either source root
    (the played roster and the committed root, `source_roots`), or a source edited in place;
  * `docs/Tier6_Reference/bach_catalogue.yaml` -- movement titles, genres, keys, ordinals;
  * the rule YAMLs this package owns, which decide what the load and select passes do;
  * the committed root's `_manifest.yaml`, the facts certify invariant 19 holds the corpus
    to (violin_prelude.md S5.4).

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
files the chain reads that leave no other trace: the catalogue, the rule YAMLs and the
committed manifest.

The stored spelling of a source is `source_roots`': a played source absolute-and-normalised
(`source_path`), because that near-miss says the path may not depend on how the operator
spelled `--sources`; a committed source under the checkout-free root token, because the path
may not depend on WHICH checkout built the corpus either.

A TEXT INPUT IS HASHED AS GIT STORES IT. `.gitattributes` stores every text file LF
(`* text=auto`) and checks it out NATIVE (`core.eol`), so one input can sit in two checkouts
as two byte strings: the committed manifest and `source_exclusions.yaml` were LF where a tool
wrote them in a worktree, and would be CRLF wherever git next checks them out. Stamped raw,
the same content was two digests, and a DB built in the worktree read "content changed" in
the main checkout -- a REBUILD of a current corpus, while other sessions were reading it.
So a text input's digest reads every CRLF as LF, the form git keeps in the object store
(`text_digest_of`), and a source `.mid` -- `binary` in `.gitattributes` -- keeps its raw
digest (`digest_of`), the one `tFile.sha256` and `tFileReject.sha256` hold. Which files are
text is a CLOSED rule, never a sniff of the content: a suffix in TEXT_SUFFIXES, and every
input `tBuildInput` fingerprints must carry one.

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
from corpus.tools.canonical.canonical_profile import BACH, PACKAGE_DIR, CorpusProfile
from corpus.tools.canonical.certify_types import INPUTS_INVARIANT, Violation
from corpus.tools.canonical.source_roots import MANIFEST_NAME, SourceRoots, offered_sources

# The fingerprint is stamped as a PASS so the ordinary staleness machinery covers it: a
# corpus that predates it carries no stamp, `build_plan` reads that exactly as it reads a
# stale load pass, and bumping the version if the fingerprint's DEFINITION changes forces
# the rebuild that would then be owed. 1.1.0: the committed manifest joined the inputs, and
# a text input is hashed as git stores it (`text_digest_of`) -- one version, because both
# landed before 1.1.0 was committed; the one DB stamped under the first alone, the
# violin-sources rehearsal, is rebuilt.
INPUTS_PASS = "inputs"
INPUTS_VERSION = "1.1.0"

# The catalogue sits under docs/ and the manifest under corpus/sources/bach/. Both are read
# off the INSTALLED package's checkout, never off a script's location, for the same reason
# the rule YAMLs are. They are the BACH profile's (`canonical_profile`, dcml_programme.md S7);
# every function below takes a profile and defaults to Bach's.
CATALOGUE_PATH = BACH.catalogue_path
MANIFEST_PATH = BACH.manifest_path
EXCLUSIONS_PATH = BACH.exclusions_path

# Why a played source is kept off the roster. The first two are the strict-unreadable files
# (measured 2026-07-28); the third is a file whose music the committed root now owns, named
# by the manifest's `supersedes` list and gated by certify invariant 19.
SUPERSEDED_BY_COMMITTED = "superseded_by_committed"
EXCLUSION_REASONS: tuple[str, ...] = ("malformed_key_signature", "data_byte_out_of_range",
                                      SUPERSEDED_BY_COMMITTED)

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

# The closed rule for TEXT: a file with one of these suffixes is hashed as git stores it
# (`text_digest_of`). Every input `tBuildInput` fingerprints is one; a `.mid` never is. `.json` is text too
# (`.gitattributes`: `* text=auto`); the corpus build fingerprints none, the census tools pin one
# (`data/cadences/bach_finals.json`, nvoice_finals_census) -- adding it moves no build digest.
TEXT_SUFFIXES: tuple[str, ...] = (".yaml", ".json")


def input_paths(profile: CorpusProfile = BACH) -> dict[str, str]:
    """Basename -> absolute path, for every input `tBuildInput` fingerprints: the rule YAMLs,
    the profile's catalogue, and its committed manifest where the corpus has a committed root."""
    paths = {name: os.path.join(PACKAGE_DIR, name) for name in RULE_FILES}
    paths[os.path.basename(profile.catalogue_path)] = profile.catalogue_path
    if profile.manifest_path:
        paths[MANIFEST_NAME] = profile.manifest_path
    return paths


def _read_input(path: str) -> bytes:
    assert os.path.isfile(path), (
        f"build input not found: {path!r}. Every input the corpus names must be readable "
        f"for its currency to be judged -- restore the file or correct the path in "
        f"canonical_inputs.RULE_FILES; never drop the stamp.")
    with open(path, "rb") as handle:
        return handle.read()


def digest_of(path: str) -> str:
    """A BINARY file's sha256, hex, of its raw bytes -- the digest `tFile.sha256` holds."""
    return hashlib.sha256(_read_input(path)).hexdigest()


def text_digest_of(path: str) -> str:
    """A TEXT file's sha256, hex, as git stores it: every CRLF read as LF, so an LF and a
    CRLF checkout of one content are one digest. Text is a suffix in TEXT_SUFFIXES."""
    assert path.lower().endswith(TEXT_SUFFIXES), (
        f"{path!r} is not a text input: text is decided by suffix, {TEXT_SUFFIXES}, never by "
        f"reading the content. Hash a binary file with digest_of, or add its suffix here "
        f"(and check .gitattributes stores it as text) if it genuinely is one.")
    return hashlib.sha256(_read_input(path).replace(b"\r\n", b"\n")).hexdigest()


def disk_digests(profile: CorpusProfile = BACH) -> dict[str, str]:
    """What the catalogue, the rule YAMLs and the manifest hash to RIGHT NOW, as text."""
    return {name: text_digest_of(path) for name, path in input_paths(profile).items()}


def exclusion_reasons(path: str) -> dict[str, str]:
    """The `source_exclusions.yaml` roster, name -> reason -- the one reader of that file's
    shape (A007). A reason outside EXCLUSION_REASONS is refused: the reason is what tells a
    lost unreadable file from one the committed root replaced, and invariant 19 reads it."""
    assert os.path.isfile(path), f"exclusion roster not found: {path!r}"
    with open(path, encoding="utf-8") as handle:
        raw = yaml.safe_load(handle)
    assert isinstance(raw, dict) and isinstance(raw.get("exclusions"), list), (
        f"{path}: expected a mapping with an 'exclusions' list")
    entries = raw["exclusions"]
    assert all(isinstance(e, dict) and {"file", "reason", "detail"} <= set(e)
               for e in entries), f"{path}: every exclusion needs a file, a reason, a detail"
    out = {str(e["file"]): str(e["reason"]) for e in entries}
    assert len(out) == len(entries), f"{path}: a file is excluded twice"
    unknown = sorted(set(out.values()) - set(EXCLUSION_REASONS))
    assert not unknown, (f"{path}: exclusion reason(s) {unknown} are not one of "
                         f"{EXCLUSION_REASONS} -- add a reason here, with its gate, first")
    return out


def excluded_names(path: str) -> frozenset[str]:
    """The names `source_exclusions.yaml` keeps off the played roster, whatever the reason.
    '' -- a corpus with no played roster (`CorpusProfile.exclusions_path`) -- excludes nothing."""
    return frozenset(exclusion_reasons(path)) if path else frozenset()


def stamp_inputs(conn: sqlite3.Connection, *, ran_at: str, profile: CorpusProfile = BACH) -> None:
    """Record what this build read. Once per from-scratch build, beside the load pass."""
    derivation = mint_derivation(conn, pass_name=INPUTS_PASS, version=INPUTS_VERSION,
                                 ran_at=ran_at)
    conn.executemany(
        "INSERT INTO tBuildInput (name, sha256, derivation) VALUES (?, ?, ?)",
        [(name, digest, derivation) for name, digest in sorted(disk_digests(profile).items())])


def roster_on_disk(*, roots: SourceRoots, excluded: frozenset[str]) -> dict[str, str]:
    """Stored path -> sha256 for every `.mid` either root would offer the build."""
    offered = offered_sources(roots, excluded=excluded)
    return {stored: digest_of(path) for stored, path in offered.items()}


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


def rule_differences(conn: sqlite3.Connection, profile: CorpusProfile = BACH) -> list[str]:
    """The catalogue and rule YAMLs, against the digests the build stamped."""
    present = conn.execute("SELECT name FROM sqlite_master WHERE type = 'table' "
                           "AND name = 'tBuildInput'").fetchone()
    if present is None:
        return ["tBuildInput: the corpus holds no record of the catalogue or rule files it "
                "was built from -- it predates the input stamp, so its currency cannot be "
                "judged at all and it must be rebuilt"]
    stamped = {str(n): str(d) for n, d in conn.execute(
        "SELECT name, sha256 FROM tBuildInput")}
    return _differences(disk_digests(profile), stamped, noun="tBuildInput")


def input_differences(conn: sqlite3.Connection, *, roots: SourceRoots,
                      excluded: frozenset[str], profile: CorpusProfile = BACH) -> tuple[str, ...]:
    """Every way this corpus's inputs differ from the ones on disk now. Empty means current."""
    roster = _differences(roster_on_disk(roots=roots, excluded=excluded),
                          roster_in_db(conn), noun="roster")
    return tuple(roster + rule_differences(conn, profile))


def check_inputs(conn: sqlite3.Connection, *, roots: SourceRoots,
                 excluded: frozenset[str], profile: CorpusProfile = BACH, **_) -> list[Violation]:
    """Invariant 17 -- the corpus's inputs are still the ones it was built from.

    STRONGER than invariant 1 and deliberately overlapping it: invariant 1 asks whether
    every source NAME is accounted for, this asks whether the corpus was built from the
    bytes that are there now. A source edited in place, a catalogue edit, a rule-YAML edit
    and a re-spelled source path are all invisible to the first question.
    """
    found = input_differences(conn, roots=roots, excluded=excluded, profile=profile)
    if not found:
        return []
    tail = "" if len(found) <= _SHOWN else f", and {len(found) - _SHOWN} more"
    return [Violation(
        invariant=INPUTS_INVARIANT, subject="build inputs",
        message=f"{len(found)} build input(s) differ from the ones this corpus was built "
                f"from: {'; '.join(found[:_SHOWN])}{tail}. Every fact the corpus states "
                f"rests on inputs that have moved under it -- delete the DB and rebuild.")]
