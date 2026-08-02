"""Every `_readme.md` under `src/analysis/` names its package's modules (#0262, E007).

A folder readme is a CONTRACT, and `io/_readme.md` proved what a wrong one costs: it
described the canonical read as `tNote JOIN tTrack` inside a half-open tick window -- a
table `canonical.db` does not have and a column `tMovement` does not have -- and the record
of a reader following that contract is in the tree, at `device/deco_context.py:17`: *"This
module called `load_piece` directly, whose SQL joins `tTrack.piece` -- a column
`canonical.db` does not have -- so the WHOLE device leg crashed on the live Bach corpus."*
Seventeen files reach that read edge and there is no second path.

The checker is deliberately narrow, because the failure it prevents is narrow: a bullet
naming a `*.py` must name a file that EXISTS, and every module must be named by some
bullet. Both directions, because one alone degenerates -- "no phantom bullets" is satisfied
by a readme with no bullets at all, and "every module documented" by a readme listing
everything and describing nothing.

It does NOT impose one-bullet-per-file. A readme may group modules under a prose heading
and name several in one bullet; what it may not do is name a module that is not there, or
leave one out.
"""
from __future__ import annotations

import re
from pathlib import Path

_ANALYSIS = Path(__file__).resolve().parents[2] / "src" / "analysis"
_README = "_readme.md"
_MODULE = re.compile(r"`([A-Za-z_][A-Za-z0-9_]*\.py)`")
# Not modules: the package marker, and the run directory's gitignored working output.
_SKIP_FILES = frozenset({"__init__.py"})
_SKIP_DIRS = frozenset({"__pycache__", "runs"})


def _packages() -> list[Path]:
    return sorted(d for d in _ANALYSIS.iterdir()
                  if d.is_dir() and d.name not in _SKIP_DIRS)


def _named(readme: Path) -> set[str]:
    """Every `*.py` a readme names in backticks, wherever in the prose it sits."""
    return set(_MODULE.findall(readme.read_text(encoding="utf-8")))


def _present(package: Path) -> set[str]:
    return {f.name for f in package.glob("*.py") if f.name not in _SKIP_FILES}


def check_every_analysis_package_has_a_readme() -> None:
    """Commit 777985fe's stated invariant: a `_readme.md` in every folder under src/.

    #0262 named `src/analysis/decoration/` and `src/analysis/interpret/` as the two live
    packages missing one. Both have since been DELETED -- the decorate and interpret passes
    live in `src/corpus/tools/canonical/` and run inside build_canonical.cmd -- so the
    finding's remedy for them is not to write two files but to record that their subject is
    gone. This check is what keeps the invariant true for whatever packages do exist.
    """
    missing = [p.name for p in _packages() if not (p / _README).is_file()]
    assert not missing, f"packages with no {_README}: {missing}"


def check_no_readme_names_a_module_that_is_not_there() -> None:
    """MUST REJECT the phantom bullet -- #0262 measured 11 across 5 files. A reader who
    follows a bullet to a module that does not exist writes the bug the bullet described."""
    phantom: dict[str, list[str]] = {}
    for package in _packages():
        readme = package / _README
        if not readme.is_file():
            continue
        gone = sorted(_named(readme) - _present(package))
        if gone:
            phantom[package.name] = gone
    assert not phantom, (
        f"{_README} names modules that do not exist: {phantom}. Delete the bullet, or "
        f"restore the module it describes.")


def check_no_module_is_undocumented() -> None:
    """MUST REJECT the silent module -- #0262 measured 13. The opposite direction, and it
    is what stops the check above being satisfied by a readme with no bullets."""
    undocumented: dict[str, list[str]] = {}
    for package in _packages():
        readme = package / _README
        if not readme.is_file():
            continue
        silent = sorted(_present(package) - _named(readme))
        if silent:
            undocumented[package.name] = silent
    assert not undocumented, (
        f"modules no {_README} names: {undocumented}. A folder readme is the contract for "
        f"its package; an undocumented module has none.")


def check_no_canonical_read_is_described_as_the_deleted_tick_window() -> None:
    """The grep-level guard #0262 asks for, and its second direction is what stops it being
    a blanket ban: `tTrack` is REAL on the legacy schema, so `corpus_reader.py` may name it
    and `canonical_reader.py` may not. The half-open tick window is gone everywhere -- it
    was a range predicate standing in for a key, and every consumer reimplemented it."""
    offenders: list[str] = []
    for path in sorted(_ANALYSIS.rglob("*")):
        if path.suffix not in (".py", ".md") or _SKIP_DIRS & set(path.parts):
            continue
        for line_no, line in enumerate(
                path.read_text(encoding="utf-8").splitlines(), start=1):
            window = "tick_lo" in line or "tick_hi" in line
            # The `tTrack`-beside-`canonical` clause is scoped to DOCUMENTATION. In a `.py`
            # the pairing is how the tree records the outage -- `device/deco_context.py`
            # says the module "joins `tTrack.piece`, a column `canonical.db` does not have,
            # so the WHOLE device leg crashed" -- and a guard that deleted that sentence
            # would delete the only account of what the readme cost. A README saying it is
            # PRESCRIBING it, which is the thing being banned.
            prescribed = path.suffix == ".md" and "tTrack" in line and (
                "canonical" in line.lower())
            if window or prescribed:
                offenders.append(f"{path.name}:{line_no}: {line.strip()[:70]}")
    assert not offenders, (
        "the canonical read is the FOREIGN KEY tNote.actuator -> tActuator.movement (E3); "
        f"the half-open tick window is gone. Offending lines: {offenders}")
