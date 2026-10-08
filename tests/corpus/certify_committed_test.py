"""Certify invariant 19 -- the committed root is the source of truth -- and its rejects.

violin_prelude.md S5.5: each manifest movement has exactly one `tFile`, from the committed root,
at the manifest's sha; no claimed work comes from another root; the manifest's facts equal
`tMovement`; no fold leaves a repeat. The spec names four must-reject fixtures -- a sha mismatch,
a duplicate from the played roster, a bar count off by one, an unfolded repeat -- and each is here,
beside the GREEN corpus they are all built from, so a gate that refused everything could not pass.

Beyond the spec's four, Chaz's N1: the movement is ONE actuator (the merge ruling) naming the
manifest's instrument, or none where the manifest names none (the instrument-free ruling for
1011 and 1012) -- a split channel and a defaulted GM program are each refused. And a fold
section over silence: a pass-1 window with no notes repeats nothing, so it is refused outright
rather than passed by the repeat check.

The corpus is built by the real merged load pass (`canonical_fixture.load_into`) over a synthetic
committed file, then stored under the root token exactly as `source_roots` stores one: the load
pass reads the file on disk and stores the path the roster names.

CHECKOUT INDEPENDENCE has two halves and both are here: the ROSTER (a committed file's path is the
root token, so the same bytes elsewhere are current) and the FINGERPRINTED INPUTS (a text input is
hashed as git stores it, so the same content with the other checkout's line endings is current).
"""
from __future__ import annotations

import hashlib
import os
import shutil
import sqlite3

import mido
import pytest
import yaml

from canonical_fixture import load_into, make_file, off, on, prefer_all
from certify_fixture import catalogue_path
from corpus.tools.canonical import canonical_inputs, canonical_views
from corpus.tools.canonical.canonical_certify import certify
from corpus.tools.canonical.canonical_inputs import (EXCLUSIONS_PATH,
                                                     SUPERSEDED_BY_COMMITTED, TEXT_SUFFIXES,
                                                     digest_of, excluded_names,
                                                     exclusion_reasons, input_differences,
                                                     input_paths, rule_differences,
                                                     text_digest_of)
from corpus.tools.canonical.canonical_quantise import quantise_all
from corpus.tools.canonical.canonical_schema import DDL, seed_genres
from corpus.tools.canonical.certify_types import COMMITTED_INVARIANT
from corpus.tools.canonical.committed_manifest import read_manifest
from corpus.tools.canonical.source_roots import (COMMITTED_DIR, COMMITTED_TOKEN,
                                                 MANIFEST_NAME, SourceRoots)

_PLAYED = "Sonata No.1 for Solo Violin in G_BWV1001 - 1.Adagio.mid"
_COMMITTED = "bwv1001_01.mid"
_BAR = 1920                                  # one 4/4 bar at ppq 480
_FIRST = [60, 62, 63, 65]
_SECOND = [67, 65, 63, 62]                   # differs from the first: the fold left no repeat
_VIOLIN = {"name": "violin", "gm_program": 40, "flag": ""}     # GM 40, gm_instruments.yaml
_NAMES_NONE = {"name": "none", "gm_program": None, "flag": "instrument-free (fixture)"}


def _quarters(pitches: list[int]) -> list:
    out: list = []
    for pitch in pitches:
        out += [on(pitch), off(pitch, t=480)]
    return out


def _manifest_row(sha: str, *, bars: int, notes: int) -> dict:
    """One committed movement as `solo_strings_commit.py` writes it -- the facts the gate reads."""
    return {"triple": {"catalog": "BWV", "number": "1001", "ordinal": 1},
            "committed": {"file": _COMMITTED, "sha256": sha, "notes": notes, "ppq": 480},
            "key": "G minor", "bars": {"committed_bars": bars}, "instrument": dict(_VIOLIN),
            "metre": {"time_signatures": ["0: 4/4"]},
            "fold": {"state": "folded", "sections": [
                {"label": "A", "committed_start": 0, "lag": _BAR}]}}


def _corpus(tmp_path, *, second: list[int] = _SECOND) -> tuple[str, SourceRoots, str, dict]:
    """A GREEN corpus whose one work comes from the committed root.

    Returns (db, roots, exclusions, manifest). The played copy sits on the played roster and is
    excluded as superseded; the committed file holds a folded section A (bar 1) and bar 2."""
    sources, committed = tmp_path / "sources", tmp_path / "committed"
    sources.mkdir()
    committed.mkdir()
    played = make_file(str(sources / _PLAYED), tracks=[_quarters(_FIRST * 3)])
    path = make_file(str(committed / _COMMITTED), tracks=[
        [mido.MetaMessage("time_signature", numerator=4, denominator=4),
         mido.Message("program_change", program=_VIOLIN["gm_program"])]
        + _quarters(_FIRST + second)])
    db_path = str(tmp_path / "canonical.db")
    conn = sqlite3.connect(db_path)
    conn.executescript(DDL)
    seed_genres(conn)
    load_into(conn, path, number="1001", title="Sonata", work_key="G minor")
    conn.execute("UPDATE tFile SET path = ?", (COMMITTED_TOKEN + _COMMITTED,))
    # `load_into` short-circuits identification, so it never reads a catalogue key; the real
    # pass would (`plan_key`: the catalogue first), and BWV 1001's is G minor.
    conn.execute("UPDATE tMovement SET key = 'G minor', key_authority = 'catalogue'")
    quantise_all(conn, ran_at="2026-01-01T00:00:00")
    prefer_all(conn)
    canonical_views.ensure_vmovement(conn)
    conn.commit()
    conn.close()
    exclusions = str(tmp_path / "exclusions.yaml")
    _dump(exclusions, {"exclusions": [{"file": _PLAYED, "reason": "superseded_by_committed",
                                       "detail": f"superseded by {_COMMITTED}"}]})
    manifest = {"movements": [_manifest_row(_sha(path), bars=2, notes=8)],
                "supersedes": [{"path": played, "sha256": _sha(played), "by": _COMMITTED}]}
    _dump(str(committed / MANIFEST_NAME), manifest)
    return db_path, SourceRoots(sources_dir=str(sources), committed_dir=str(committed)), \
        exclusions, manifest


def _sha(path: str) -> str:
    with open(path, "rb") as handle:
        return hashlib.sha256(handle.read()).hexdigest()


def _dump(path: str, data: dict) -> None:
    with open(path, "w", encoding="utf-8") as handle:
        yaml.safe_dump(data, handle, sort_keys=False)


def _certify(tmp_path, db_path: str, roots: SourceRoots, exclusions: str):
    return certify(db_path=db_path, roots=roots, exclusions_path=exclusions,
                   catalogue_path=catalogue_path(tmp_path))


def _named(result, phrase: str) -> bool:
    found = [v for v in result.violations if v.invariant == COMMITTED_INVARIANT]
    assert found, ("invariant 19 stayed silent; violations were "
                   f"{[(v.invariant, v.message) for v in result.violations]}")
    return any(phrase in v.message for v in found)


def _retouch(roots: SourceRoots, manifest: dict, **facts) -> None:
    row = manifest["movements"][0]
    row["committed"]["sha256"] = facts.get("sha", row["committed"]["sha256"])
    row["bars"]["committed_bars"] = facts.get("bars", row["bars"]["committed_bars"])
    _dump(os.path.join(roots.committed_dir, MANIFEST_NAME), manifest)


def check_a_committed_source_certifies_green(tmp_path) -> None:
    """The accept half every reject below is measured against: the committed file is held once,
    under the token, at the manifest's sha, bars, metre, key and note count, its section A
    folded -- and every OTHER invariant, 3 and 17 re-reading it through the token, agrees."""
    db_path, roots, exclusions, _ = _corpus(tmp_path)
    result = _certify(tmp_path, db_path, roots, exclusions)
    assert result.green, [f"{v.invariant} {v.subject}: {v.message}" for v in result.violations]


def check_inv19_rejects_a_sha_mismatch(tmp_path) -> None:
    """The committed file is not the one the manifest names: re-written without a rebuild."""
    db_path, roots, exclusions, manifest = _corpus(tmp_path)
    _retouch(roots, manifest, sha="0" * 64)
    assert _named(_certify(tmp_path, db_path, roots, exclusions), "sha256")


def check_inv19_rejects_a_duplicate_from_the_played_roster(tmp_path) -> None:
    """A played copy of a claimed work loaded beside the committed one -- two sources of one
    truth. Cloned in as the build would store it: absolute, with the work the name resolves to."""
    db_path, roots, exclusions, _ = _corpus(tmp_path)
    conn = sqlite3.connect(db_path)
    conn.execute("INSERT INTO tFile (path, work, source, sha256, ppq, midi_format, imported, "
                 "derivation) SELECT ?, work, 'named', sha256, ppq, midi_format, imported, "
                 "derivation FROM tFile", (os.path.join(roots.sources_dir, _PLAYED),))
    conn.commit()
    conn.close()
    assert _named(_certify(tmp_path, db_path, roots, exclusions), "another root")


def check_inv19_rejects_a_bar_count_off_by_one(tmp_path) -> None:
    db_path, roots, exclusions, manifest = _corpus(tmp_path)
    _retouch(roots, manifest, bars=3)
    assert _named(_certify(tmp_path, db_path, roots, exclusions), "bars:")


def check_inv19_rejects_an_unfolded_repeat(tmp_path) -> None:
    """The manifest says section A is folded; the file still writes it twice (bar 2 = bar 1)."""
    db_path, roots, exclusions, _ = _corpus(tmp_path, second=_FIRST)
    assert _named(_certify(tmp_path, db_path, roots, exclusions), "written twice")


def check_inv19_rejects_a_fold_section_over_silence(tmp_path) -> None:
    """A fold section whose pass-1 window holds no notes -- here bar 3, after the file's last
    note -- repeats nothing, so the repeat check alone would pass it unseen. The fold map does
    not describe the file, and the gate says so."""
    db_path, roots, exclusions, manifest = _corpus(tmp_path)
    manifest["movements"][0]["fold"]["sections"][0]["committed_start"] = 2 * _BAR
    _dump(os.path.join(roots.committed_dir, MANIFEST_NAME), manifest)
    assert _named(_certify(tmp_path, db_path, roots, exclusions), "holds no notes")


def check_inv19_rejects_an_unmanifested_committed_file(tmp_path) -> None:
    db_path, roots, exclusions, _ = _corpus(tmp_path)
    shutil.copy(os.path.join(roots.committed_dir, _COMMITTED),
                os.path.join(roots.committed_dir, "bwv1001_02.mid"))
    assert _named(_certify(tmp_path, db_path, roots, exclusions), "not in its manifest")


def check_inv19_rejects_an_exclusion_no_manifest_supersedes(tmp_path) -> None:
    """Excluded as superseded, but nothing supersedes it: the music is lost, not replaced."""
    db_path, roots, exclusions, manifest = _corpus(tmp_path)
    manifest["supersedes"] = []
    _dump(os.path.join(roots.committed_dir, MANIFEST_NAME), manifest)
    assert _named(_certify(tmp_path, db_path, roots, exclusions), "lost, not replaced")


def check_inv19_rejects_a_metre_the_corpus_does_not_hold(tmp_path) -> None:
    """Alla breve stored as 2/2 is a manifest fact; a corpus holding 4/4 disagrees with it."""
    db_path, roots, exclusions, manifest = _corpus(tmp_path)
    manifest["movements"][0]["metre"]["time_signatures"] = ["0: 2/2"]
    _dump(os.path.join(roots.committed_dir, MANIFEST_NAME), manifest)
    assert _named(_certify(tmp_path, db_path, roots, exclusions), "metre:")


def check_inv19_rejects_a_movement_split_across_actuators(tmp_path) -> None:
    """N1, the merge ruling: a committed movement is ONE actuator. A loader that split its
    channel -- here bar 2 moved onto a second actuator -- is refused, notes and bars unchanged."""
    db_path, roots, exclusions, _ = _corpus(tmp_path)
    conn = sqlite3.connect(db_path)
    split = conn.execute("INSERT INTO tActuator (movement, ordinal, derivation) "
                         "SELECT movement, 2, derivation FROM tActuator").lastrowid
    conn.execute("UPDATE tNote SET actuator = ? WHERE onset_tick >= ?", (split, _BAR))
    conn.commit()
    conn.close()
    assert _named(_certify(tmp_path, db_path, roots, exclusions), "actuators:")


def check_inv19_rejects_an_instrument_where_the_manifest_names_none(tmp_path) -> None:
    """N1, the instrument-free ruling (1011, 1012): the manifest names no instrument, and a
    corpus holding one -- a GM program the loader defaulted -- is refused."""
    db_path, roots, exclusions, manifest = _corpus(tmp_path)
    manifest["movements"][0]["instrument"] = dict(_NAMES_NONE)
    _dump(os.path.join(roots.committed_dir, MANIFEST_NAME), manifest)
    assert _named(_certify(tmp_path, db_path, roots, exclusions), "instruments:")


def check_inv19_rejects_a_missing_instrument_the_manifest_names(tmp_path) -> None:
    """N1, the other direction: the manifest names the violin and the corpus holds no row."""
    db_path, roots, exclusions, _ = _corpus(tmp_path)
    conn = sqlite3.connect(db_path)
    conn.execute("DELETE FROM tActuatorInstrument")
    conn.commit()
    conn.close()
    assert _named(_certify(tmp_path, db_path, roots, exclusions), "instruments:")


def check_the_manifest_refuses_an_instrument_that_contradicts_its_program(tmp_path) -> None:
    """The manifest is external data: `none` with a GM program, or a name with none, is a
    row that contradicts itself, and the reader refuses it whole rather than guess."""
    _db, roots, _exclusions, manifest = _corpus(tmp_path)
    for instrument in ({"name": "none", "gm_program": 40}, {"name": "violin", "gm_program": None}):
        manifest["movements"][0]["instrument"] = instrument
        _dump(os.path.join(roots.committed_dir, MANIFEST_NAME), manifest)
        with pytest.raises(AssertionError, match="gm_program"):
            read_manifest(roots.committed_dir)


def check_the_roster_does_not_depend_on_the_checkout(tmp_path) -> None:
    """The reason for the root token. The same committed bytes in another folder -- the main
    checkout after a worktree built the DB -- leave the corpus CURRENT; one changed byte does not.
    """
    db_path, roots, _, _ = _corpus(tmp_path)
    elsewhere = str(tmp_path / "main-checkout" / "corpus" / "sources" / "bach")
    shutil.copytree(roots.committed_dir, elsewhere)
    moved = SourceRoots(sources_dir=roots.sources_dir, committed_dir=elsewhere)
    conn = sqlite3.connect(db_path)
    excluded = excluded_names(str(tmp_path / "exclusions.yaml"))
    assert input_differences(conn, roots=moved, excluded=excluded) == ()
    # reject: the committed file re-written in the other checkout is an input change.
    make_file(os.path.join(elsewhere, _COMMITTED), tracks=[_quarters(_SECOND)])
    changed = input_differences(conn, roots=moved, excluded=excluded)
    assert any(COMMITTED_TOKEN + _COMMITTED in d and "content changed" in d for d in changed)
    conn.close()


def _flipped(raw: bytes) -> bytes:
    """The same text with the OTHER checkout's line endings: CRLF where this one is LF, LF
    where it is CRLF -- what git writes where a tool wrote, and the reverse."""
    lf = raw.replace(b"\r\n", b"\n")
    return lf if b"\r\n" in raw else lf.replace(b"\n", b"\r\n")


def check_a_text_input_is_hashed_as_git_stores_it(tmp_path) -> None:
    """B1's digest: an LF and a CRLF copy of one text stamp the same; one changed byte does
    not; a lone CR is content (git folds only CRLF), and a raw `.mid` digest is untouched."""
    lf, crlf = tmp_path / "lf.yaml", tmp_path / "crlf.yaml"
    lf.write_bytes(b"a: 1\nb: [2, 3]\n")
    crlf.write_bytes(b"a: 1\r\nb: [2, 3]\r\n")
    assert text_digest_of(str(lf)) == text_digest_of(str(crlf))
    assert digest_of(str(lf)) != digest_of(str(crlf))           # the raw bytes do differ
    crlf.write_bytes(b"a: 2\r\nb: [2, 3]\r\n")                  # reject: one changed byte
    assert text_digest_of(str(lf)) != text_digest_of(str(crlf))
    crlf.write_bytes(b"a: 1\rb: [2, 3]\r\n")                    # reject: a lone CR is not LF
    assert text_digest_of(str(lf)) != text_digest_of(str(crlf))
    midi = tmp_path / "x.mid"
    midi.write_bytes(b"MThd\r\n")
    with pytest.raises(AssertionError, match="not a text input"):   # the rule is CLOSED
        text_digest_of(str(midi))


def check_every_fingerprinted_input_is_text_by_the_closed_rule() -> None:
    """Text is decided by suffix, never by content: every input `tBuildInput` stamps carries
    one, so none can fall back to a raw digest by being unlisted."""
    assert all(path.lower().endswith(TEXT_SUFFIXES) for path in input_paths().values())


def check_the_build_inputs_do_not_depend_on_the_checkout(tmp_path, monkeypatch) -> None:
    """The tBuildInput half of checkout independence (Chaz B1). Every fingerprinted input --
    the catalogue, the rule YAMLs, the committed manifest -- copied into another checkout with
    its line endings flipped, as git and a tool write them, leaves the corpus CURRENT; one
    changed byte in the manifest does not. Raw digests made the worktree DB a REBUILD in main."""
    db_path, roots, exclusions, _ = _corpus(tmp_path)
    elsewhere = tmp_path / "main-checkout-inputs"
    elsewhere.mkdir()
    copies = {name: str(elsewhere / name) for name in input_paths()}
    for name, path in input_paths().items():
        with open(path, "rb") as source, open(copies[name], "wb") as copy:
            copy.write(_flipped(source.read()))
        assert digest_of(copies[name]) != digest_of(path), f"{name}: the flip moved no byte"
    monkeypatch.setattr(canonical_inputs, "input_paths", lambda profile=None: copies)
    conn = sqlite3.connect(db_path)
    assert input_differences(conn, roots=roots, excluded=excluded_names(exclusions)) == ()
    with open(copies[MANIFEST_NAME], "r+b") as copy:                # reject: one changed byte
        first = copy.read(1)
        copy.seek(0)
        copy.write(first.swapcase())
    assert rule_differences(conn) == [f"{MANIFEST_NAME}: content changed since the build"]
    conn.close()


def check_the_real_exclusions_supersede_exactly_the_real_manifest() -> None:
    """The checked-in pair agrees name for name -- the half of invariant 19 that needs no DB."""
    superseded = {n for n, r in exclusion_reasons(EXCLUSIONS_PATH).items()
                  if r == SUPERSEDED_BY_COMMITTED}
    assert superseded == set(read_manifest(COMMITTED_DIR).supersedes)
