"""No tracked file cites a `<name>_analysis/` dossier directory that is gone (#0269, E007).

A citation whose source is deleted is not a broken link -- it is a number in the code or the
docs with nothing behind it, and the reader cannot tell an assertion someone measured from an
artefact of a corpus generation that no longer exists. #0269 measured the debris of the
canonical.db rebuild: references to `docs/Tier3_Design/<name>_analysis/` folders removed
because every number in them addressed the retired `bach.db`. This is the guard that stops
them coming back.

Falsifiable both ways, and the accept clause is the one that matters: a dossier directory that
merely EXISTS is not enough -- it must carry the `provenance.json` stamp (`analysis_harness.md`
S15a), or the checker would be satisfied by recreating an empty folder, which is exactly the
stale-by-construction state the convention forbids. So a citation PASSES only when its
`<name>_analysis/` directory exists AND is stamped; it is REJECTED when the directory is
missing OR unstamped.

Scope: the canonical DIRECTORY form `<name>_analysis/` (trailing slash), under `docs/`,
`data/` and `src/`. A `<name>_analysis.md` FILE citation (e.g. `bwv855_analysis.md`, which
exists) is a file, not a dossier directory, and is deliberately out of scope.
"""
from __future__ import annotations

import re
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[2]
_ROOTS = ("docs", "data", "src")
_TEXT_SUFFIXES = frozenset({".md", ".py", ".yaml", ".yml", ".json", ".txt"})
_SKIP_DIRS = frozenset({"__pycache__", "mined"})   # mined/: the live data/mined/<slice>/ output
_STAMP = "provenance.json"
# A directory citation: a lowercase `<name>_analysis` immediately followed by `/`, not part of
# a longer word and not a `<placeholder>_analysis/` template (the char before is not `<`).
_DIR_CITE = re.compile(r"(?<![<\w])([a-z][a-z0-9_]*_analysis)/")


def _stamped_dir_exists(*, name: str, tree_root: Path) -> bool:
    """True when a directory `<name>` exists anywhere under tree_root AND carries the stamp."""
    return any((d / _STAMP).is_file()
               for d in tree_root.rglob(name) if d.is_dir())


def dead_dossier_citations(*, text: str, tree_root: Path) -> set[str]:
    """The `<name>_analysis` directory names cited in *text* that do not resolve to a stamped
    dossier directory under tree_root."""
    return {name for name in _DIR_CITE.findall(text)
            if not _stamped_dir_exists(name=name, tree_root=tree_root)}


def _text_files() -> list[Path]:
    out: list[Path] = []
    for top in _ROOTS:
        root = _ROOT / top
        if not root.is_dir():
            continue
        for path in root.rglob("*"):
            if (path.is_file() and path.suffix in _TEXT_SUFFIXES
                    and not any(part in _SKIP_DIRS for part in path.parts)):
                out.append(path)
    return out


def check_no_dead_dossier_citation_in_the_tree() -> None:
    """Every `<name>_analysis/` directory cited under docs/, data/, src/ resolves to a stamped
    dossier. After #0269 there are none, so the set is empty; a reintroduced dead citation
    fails here."""
    offenders: list[str] = []
    for path in _text_files():
        dead = dead_dossier_citations(text=path.read_text(encoding="utf-8", errors="ignore"),
                                      tree_root=_ROOT)
        offenders += [f"{path.relative_to(_ROOT).as_posix()}: {name}/" for name in sorted(dead)]
    assert not offenders, (
        "citations point at a `<name>_analysis/` dossier directory that is missing or unstamped "
        "(#0269 -- delete the citation, restate the claim as authored, or re-derive the dossier "
        f"under data/mined/<slice>/ with its provenance.json):\n  " + "\n  ".join(offenders))


def check_rejects_a_citation_of_a_missing_dossier(tmp_path) -> None:
    text = "see the annex in [foo_analysis/](foo_analysis/) for the numbers."
    assert dead_dossier_citations(text=text, tree_root=tmp_path) == {"foo_analysis"}


def check_accepts_a_dossier_that_exists_with_its_stamp(tmp_path) -> None:
    dossier = tmp_path / "data" / "mined" / "bar" / "bar_analysis"
    dossier.mkdir(parents=True)
    (dossier / _STAMP).write_text("{}", encoding="utf-8")
    text = "measured; annex in [bar_analysis/](bar_analysis/)."
    assert dead_dossier_citations(text=text, tree_root=tmp_path) == set()


def check_rejects_an_existing_dossier_missing_its_stamp(tmp_path) -> None:
    """An empty folder must not satisfy the checker -- the stamp is the load-bearing part."""
    (tmp_path / "baz_analysis").mkdir()
    text = "annex in [baz_analysis/](baz_analysis/)."
    assert dead_dossier_citations(text=text, tree_root=tmp_path) == {"baz_analysis"}
