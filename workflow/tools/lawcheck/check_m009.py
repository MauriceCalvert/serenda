"""M009 checker: no module is named for a genre (operator ruling 2026-08-06, laws.md M009).

A genre is DATA -- one file in `data/genres/` -- and composes by SELECTING techniques; code
names techniques, not genres. So a module whose filename carries a genre's name is the
violation. The candidate set is mechanical: the single-word stems of `data/genres/*.yaml`,
matched against a module filename's own `_`-split SEGMENTS -- never a raw substring, or
`canonical_reader` reads as a `canon` violation and `plan_invariants` as an `aria` one.
A compound genre-preset file (e.g. `prelude_arch`) contributes NO key: its atomic genre word
is already a single-word stem where it is a genre (`prelude`), and a compound whose first
segment is NOT a genre (an instrument or qualifier) must not become a key. So a genre stem is a
single-segment `data/genres/` filename, and only those match.

The one judgement the checker CANNOT make is whether a word names a technique or a genre:
`canon.yaml` is a genre named after a technique -- the legal direction -- indistinguishable
from the illegal one by any syntactic test. That classification is a named review-gate
(E007), carried by `data/lawcheck/technique_names.yaml` exactly as `r1_units.yaml` carries
L028's. A genre-stem segment the allowlist declares a technique PASSES.

NOT retroactive (A007: reuse `gitdate`, as M006/M008 do) -- a pre-existing genre-named module
is grandfathered by its git add-date, which `gitdate` follows across renames. Since finding
#0279 a module absent from HEAD is NEW, so an uncommitted genre-named module is caught;
`gitdate.is_new` fails OPEN only on genuinely unknown provenance (no resolvable HEAD, a
dateless shallow clone), and there a green run proves nothing -- verify the new module's name
by hand.

SCOPE GAP (written down per #0281, not assumed closed): the checker reads a module's FILENAME
stem only. M009 also governs `form:` values and registry keys (`data/genres/*.yaml`,
`composition_model/__init__.py`) and package-directory names; those are not filenames and are
out of this checker's reach today.
"""
import os
from pathlib import Path

import gitdate
import pathroot
import yaml
from violation import Violation

_LAW = "M009"
# workflow/tools/lawcheck/check_m009.py -> parents[3] is the repo root (as r1_units does).
_ROOT: Path = Path(__file__).resolve().parents[3]
_CACHE: dict[str, frozenset[str]] = {}


def _genre_stems() -> frozenset[str]:
    """The single-word `data/genres/*.yaml` stems -- the atomic genre words a module may not
    take. A compound stem (`prelude_arch`) is excluded: its genre word is already atomic, and
    its other segments (`arch`) are not genres."""
    if "genres" not in _CACHE:
        genres = _ROOT / "data" / "genres"
        _CACHE["genres"] = frozenset(
            p.stem for p in genres.glob("*.yaml") if "_" not in p.stem)
    return _CACHE["genres"]


def _technique_allowlist() -> frozenset[str]:
    """The E007-classified technique names that PASS despite coinciding with a genre stem."""
    if "allow" not in _CACHE:
        path = _ROOT / "data" / "lawcheck" / "technique_names.yaml"
        doc = yaml.safe_load(path.read_text(encoding="utf-8"))
        assert isinstance(doc, dict) and doc.get("schema_version") == 1, (
            f"{path}: expected a mapping with schema_version: 1")
        techniques = doc.get("techniques")
        assert isinstance(techniques, dict) and techniques, (
            f"{path}: 'techniques' must be a non-empty mapping of name -> justification")
        _CACHE["allow"] = frozenset(techniques)
    return _CACHE["allow"]


def check(*, path: str, source: str) -> list[Violation]:
    """Return one violation when a NEW `src/` module's filename names a genre.

    `source` is unread -- M009 is a fact about the filename -- but the (path, source) signature
    is the per-file checker contract `lawcheck_run` calls.
    """
    if pathroot.is_test(path=path) or not gitdate.is_new(path=path):
        return []
    if pathroot.first_segment(path=path) != "src":
        return []
    stem = os.path.splitext(os.path.basename(path))[0]
    offending = sorted((set(stem.split("_")) & _genre_stems()) - _technique_allowlist())
    if not offending:
        return []
    genre = offending[0]
    return [Violation(
        law=_LAW, path=path, line=1, scope=genre,
        message=(f"module '{stem}' is named for the genre '{genre}' (data/genres/{genre}"
                 f".yaml). Code names techniques, not genres: rename it for the technique it "
                 f"implements, or -- if '{genre}' names a technique here -- add it to "
                 f"data/lawcheck/technique_names.yaml with its justification (M009)."))]
