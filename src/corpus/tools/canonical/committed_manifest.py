"""The committed root's `_manifest.yaml`, read for the gate (violin_prelude.md S5.5).

The manifest is written by `tools/corpus/solo_strings_commit.py`, never by hand, and read here
ONCE into the facts certify invariant 19 holds the corpus to (A007: one reader of the file's
shape). Only those facts are read -- identity, bytes, note count, bars, metre, key, instrument,
the fold map and the played files the root supersedes. The rest (repairs with their NBA
readings, marks, open items) is provenance for a reader, not a claim about the corpus, and is
not a reason to refuse.

The instrument is the manifest's `instrument.name`: `violin` or `cello`, or `none` where the
committed file names no instrument (1011 scordatura, 1012 five strings -- operator ruling
2026-09-23). It is read as None there, the corpus's own spelling of "no tActuatorInstrument row":
the absence is the fact, never a default.

External data is assumed faulty: every fact is type-checked, and a manifest that fails is
refused whole with the row it failed on, never read in part.
"""
from __future__ import annotations

import os
import re
from dataclasses import dataclass

import yaml

from corpus.tools.canonical.source_roots import MANIFEST_NAME

_FILE = re.compile(r"bwv\d{4}_\d{2}\.mid")        # the FILE_SOURCE_BWV form, flat
_SHA = re.compile(r"[0-9a-f]{64}")
_METRE = re.compile(r"(\d+): (\d+)/(\d+)")          # "<committed tick>: <num>/<den>"
_FOLDED = "folded"
_UNFOLDED = ("none", "volta", "reprise")            # stays as played, so no fold section
_ROW_KEYS = frozenset({"triple", "committed", "fold", "metre", "bars", "key", "instrument"})
_NO_INSTRUMENT = "none"                              # the manifest's "the file names none"


@dataclass(frozen=True)
class FoldSection:
    """One folded repeat: the committed file keeps pass 1 at `start`; pass 2 began `lag`
    ticks later in the played source and is gone."""
    label: str
    start: int
    lag: int


@dataclass(frozen=True)
class ManifestMovement:
    catalog: str
    number: str
    ordinal: int
    file: str
    sha256: str
    notes: int
    bars: int
    key: str
    metre: tuple[tuple[int, int, int], ...]     # (committed tick, num, den), first at tick 0
    folds: tuple[FoldSection, ...]
    instrument: str | None                      # None: the file names none (no row)


@dataclass(frozen=True)
class CommittedManifest:
    movements: tuple[ManifestMovement, ...]
    supersedes: frozenset[str]                  # basenames of the played files replaced


def read_manifest(committed_dir: str) -> CommittedManifest:
    path = os.path.join(committed_dir, MANIFEST_NAME)
    assert os.path.isfile(path), (
        f"committed manifest not found: {path!r}. The committed root is read as the source of "
        f"truth only with its manifest -- re-run tools/corpus/solo_strings_commit.py.")
    with open(path, encoding="utf-8") as handle:
        raw = yaml.safe_load(handle)
    assert isinstance(raw, dict) and isinstance(raw.get("movements"), list) and isinstance(
        raw.get("supersedes"), list), f"{path}: expected 'movements' and 'supersedes' lists"
    movements = tuple(_movement(row, where=f"{path} movement {i + 1}")
                      for i, row in enumerate(raw["movements"]))
    files = [m.file for m in movements]
    assert len(set(files)) == len(files), f"{path}: a committed file is listed twice"
    return CommittedManifest(movements=movements, supersedes=frozenset(
        _played_name(row, where=path) for row in raw["supersedes"]))


def _movement(row: dict, *, where: str) -> ManifestMovement:
    assert isinstance(row, dict) and _ROW_KEYS <= set(row) and isinstance(row["key"], str), (
        f"{where}: a movement row needs {sorted(_ROW_KEYS)}, the key as text")
    triple, committed, fold = row["triple"], row["committed"], row["fold"]
    assert _FILE.fullmatch(str(committed["file"])), f"{where}: bad file {committed['file']!r}"
    assert _SHA.fullmatch(str(committed["sha256"])), f"{where}: sha256 is not 64 hex digits"
    metre = tuple(_METRE.fullmatch(str(m)) for m in row["metre"]["time_signatures"])
    assert metre and all(metre) and int(metre[0].group(1)) == 0, (
        f"{where}: time_signatures must read '<tick>: <num>/<den>' and start at tick 0")
    assert fold["state"] == _FOLDED if fold["sections"] else fold["state"] in _UNFOLDED, (
        f"{where}: fold state {fold['state']!r} disagrees with {len(fold['sections'])} section(s)")
    return ManifestMovement(instrument=_instrument(row["instrument"], where=where),
        catalog=str(triple["catalog"]), number=str(triple["number"]),
        ordinal=int(triple["ordinal"]), file=str(committed["file"]),
        sha256=str(committed["sha256"]), notes=int(committed["notes"]),
        bars=int(row["bars"]["committed_bars"]), key=str(row["key"]),
        metre=tuple((int(m.group(1)), int(m.group(2)), int(m.group(3))) for m in metre),
        folds=tuple(FoldSection(label=str(s["label"]), start=int(s["committed_start"]),
                                lag=int(s["lag"])) for s in fold["sections"]))


def _instrument(raw: dict, *, where: str) -> str | None:
    """The instrument the committed file names, or None where it names none. A program with no
    name, or a name with no program, is a manifest that contradicts itself -- refused."""
    assert isinstance(raw, dict) and isinstance(raw.get("name"), str) and raw["name"], (
        f"{where}: instrument must be a mapping naming one, or {_NO_INSTRUMENT!r}: {raw!r}")
    named = raw["name"] != _NO_INSTRUMENT
    assert named == (raw.get("gm_program") is not None), (
        f"{where}: instrument {raw['name']!r} with gm_program {raw.get('gm_program')!r} -- a "
        f"named instrument carries its program and {_NO_INSTRUMENT!r} carries none")
    return str(raw["name"]) if named else None


def _played_name(row: dict, *, where: str) -> str:
    """The basename a `supersedes` path names, on either separator (the manifest is written
    on Windows, and the exclusion roster it must agree with is keyed by basename)."""
    name = str(row["path"]).replace("\\", "/").rsplit("/", 1)[-1]
    assert name.lower().endswith(".mid") and _SHA.fullmatch(str(row["sha256"])), (
        f"{where}: supersedes entry {row!r} must name a .mid and its sha256")
    return name
