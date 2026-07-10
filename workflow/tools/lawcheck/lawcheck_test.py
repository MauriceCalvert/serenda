"""Falsifiable tests for the cheap-tier law checkers (E007/N12).

Every checker ships a fixture it REJECTS (a bad source it must flag) and one it
PASSES (clean source it must not flag). A checker that never rejects proves
nothing; remove the detection and the reject-test fails.

Sibling imports (flat script dir, no package __init__), matching findings_lib_test.
"""
from pathlib import Path

import check_a001
import check_a009
import check_ascii_only
import check_frozen_dataclass
import check_l018
import check_m006
import check_m008
import check_no_print
import check_no_try
import gitdate
import lawcheck_run


# ---- L001: no try -----------------------------------------------------------

def check_no_try_rejects_try_block() -> None:
    src = "def f(x):\n    try:\n        return g(x)\n    except ValueError:\n        return 0\n"
    vs = check_no_try.check(path="x.py", source=src)
    assert [v.law for v in vs] == ["L001"], vs


def check_no_try_passes_clean_source() -> None:
    src = "def f(x):\n    assert x is not None, 'x required'\n    return x + 1\n"
    assert check_no_try.check(path="x.py", source=src) == []


# ---- L019: ASCII only -------------------------------------------------------

def check_ascii_rejects_non_ascii_comment() -> None:
    arrow = chr(0x2192)  # built at runtime so THIS test file stays ASCII (L019)
    src = f"X = 1  # plain ascii line\nY = 2  # arrow {arrow} here\n"
    vs = check_ascii_only.check(path="x.py", source=src)
    assert any(v.law == "L019" and v.line == 2 for v in vs), vs


def check_ascii_passes_plain_ascii() -> None:
    src = "X = 1  # plain ascii comment\nY = 2\n"
    assert check_ascii_only.check(path="x.py", source=src) == []


# ---- L016: no print in library code -----------------------------------------

def check_print_rejects_library_print() -> None:
    src = "def f():\n    print('hello')\n    return 1\n"
    vs = check_no_print.check(path="x.py", source=src)
    assert [v.law for v in vs] == ["L016"], vs


def check_print_passes_main_guard_and_stderr() -> None:
    src = (
        "import sys\n"
        "def f():\n"
        "    print('dbg', file=sys.stderr)\n"
        "if __name__ == '__main__':\n"
        "    print('cli output')\n"
    )
    assert check_no_print.check(path="x.py", source=src) == []


# ---- L022: frozen dataclasses -----------------------------------------------

def check_frozen_rejects_unfrozen_dataclass() -> None:
    src = "from dataclasses import dataclass\n@dataclass\nclass Spec:\n    x: int\n"
    vs = check_frozen_dataclass.check(path="x.py", source=src)
    assert [v.law for v in vs] == ["L022"], vs


def check_frozen_passes_frozen_and_exempt() -> None:
    src = (
        "from dataclasses import dataclass\n"
        "@dataclass(frozen=True)\n"
        "class A:\n    x: int\n"
        "# L022-exempt: local mutable scratch\n"
        "@dataclass\n"
        "class B:\n    y: int\n"
    )
    assert check_frozen_dataclass.check(path="x.py", source=src) == []


# ---- A009: import direction -------------------------------------------------

def check_a009_rejects_executor_importing_planner() -> None:
    src = "from planner import build_plan\ndef go():\n    return build_plan()\n"
    vs = check_a009.check(path="entry/entry_renderer.py", source=src)
    assert [v.law for v in vs] == ["A009"], vs


def check_a009_passes_infra_import() -> None:
    src = "from common import constants\ndef go():\n    return constants.X\n"
    assert check_a009.check(path="entry/entry_renderer.py", source=src) == []


def check_a009_rejects_src_importing_analysis() -> None:
    src = "from analysis.corpus_reader import load_piece\ndef go():\n    return load_piece\n"
    vs = check_a009.check(path="src/planner/foo.py", source=src)
    assert [v.law for v in vs] == ["A009"], vs


def check_a009_rejects_gestures_importing_analysis() -> None:
    vs = check_a009.check(path="gestures/tools/x.py", source="import analysis.features\n")
    assert [v.law for v in vs] == ["A009"], vs


def check_a009_passes_analysis_importing_gestures() -> None:
    src = "from gestures.pipeline import notesload\n"
    assert check_a009.check(path="analysis/features.py", source=src) == []


# ---- M008: SLOC (new files only) --------------------------------------------

def check_m008_rejects_oversized_new_function(monkeypatch) -> None:
    monkeypatch.setenv("SERENDA_LAWCHECK_NEW", "newmod.py")
    body = "".join(f"    x{i} = {i}\n" for i in range(33))
    src = "def big():\n" + body + "    return x0\n"  # 34 statements > 30 cap
    vs = check_m008.check(path="newmod.py", source=src)
    assert any(v.law == "M008" for v in vs), vs


def check_m008_passes_under_cap_and_grandfathered(monkeypatch) -> None:
    src = '"""doc."""\nimport os\ndef small():\n    x = 1\n    return x\n'
    monkeypatch.setenv("SERENDA_LAWCHECK_NEW", "newmod.py")
    assert check_m008.check(path="newmod.py", source=src) == []  # new, under cap
    monkeypatch.delenv("SERENDA_LAWCHECK_NEW", raising=False)
    assert check_m008.check(path="oldmod.py", source=src) == []  # grandfathered


# ---- M006: duplicate basename (cross-file, new files only) -------------------

def check_m006_rejects_duplicate_basename(monkeypatch) -> None:
    monkeypatch.setenv("SERENDA_LAWCHECK_NEW", "helper.py")
    vs = check_m006.check_paths(paths=["src/a/helper.py", "src/b/helper.py"])
    assert any(v.law == "M006" for v in vs), vs


def check_m006_passes_distinct_basenames(monkeypatch) -> None:
    monkeypatch.setenv("SERENDA_LAWCHECK_NEW", "helper")
    assert check_m006.check_paths(
        paths=["src/a/foo_helper.py", "src/b/bar_helper.py"]) == []


# ---- L018: __init__ must not re-export --------------------------------------

def check_l018_rejects_reexport_init() -> None:
    vs = check_l018.check(path="pkg/__init__.py", source="from .foo import Bar\n")
    assert [v.law for v in vs] == ["L018"], vs


def check_l018_passes_docstring_and_registry_seam() -> None:
    assert check_l018.check(path="pkg/__init__.py", source='"""pkg."""\n') == []
    seam = '"""models."""\nMODELS = {}\ndef get_model(name):\n    return MODELS[name]\n'
    assert check_l018.check(path="composition_model/__init__.py", source=seam) == []


# ---- A001: registry-dispatch if-chains --------------------------------------

def check_a001_rejects_registry_dispatch_chain() -> None:
    src = (
        "def pick(name):\n"
        "    if name == 'a':\n        return A\n"
        "    elif name == 'b':\n        return B\n"
        "    elif name == 'c':\n        return C\n"
        "    elif name == 'd':\n        return D\n"
        "    return None\n"
    )
    vs = check_a001.check(path="x.py", source=src)
    assert any(v.law == "A001" for v in vs), vs


def check_a001_passes_heterogeneous_chain() -> None:
    src = (
        "def f(x, y):\n"
        "    if x > 0:\n        return 1\n"
        "    elif y < 0:\n        return 2\n"
        "    return 0\n"
    )
    assert check_a001.check(path="x.py", source=src) == []


# ---- vendored opt-out (runner-level) ----------------------------------------

# One fixture that trips three categorical laws at once: unfrozen @dataclass
# (L022), a try block (L001), a library print (L016).
_VENDORED_BAD = (
    "from dataclasses import dataclass\n"
    "@dataclass\n"
    "class S:\n"
    "    x: int\n"
    "def f():\n"
    "    try:\n"
    "        print('hi')\n"
    "    except ValueError:\n"
    "        return 0\n"
    "    return 1\n"
)


def check_lint_source_flags_without_vendored_marker() -> None:
    laws = {v.law for v in lawcheck_run.lint_source(path="x.py", source=_VENDORED_BAD)}
    assert {"L001", "L016", "L022"} <= laws, laws


def check_vendored_marker_exempts_whole_file() -> None:
    src = "# lawcheck: vendored -- copied from BarokV4\n" + _VENDORED_BAD
    assert lawcheck_run.lint_source(path="x.py", source=src) == []


def check_vendored_marker_in_string_does_not_self_exempt() -> None:
    # The marker only counts as a leading comment; the same text inside an
    # assignment string must NOT exempt the file (else any mention would).
    src = 'MARK = "# lawcheck: vendored"\n' + _VENDORED_BAD
    assert lawcheck_run.lint_source(path="x.py", source=src) != []


# ---- gitdate: repo-relative pathspec must resolve (finding #0127 secondary) --

def check_add_date_resolves_repo_relative_path(monkeypatch) -> None:
    # A repo-root-relative path to a known post-cutoff file must resolve to its
    # real git add-date. The pre-fix add_date anchored git in the file's own
    # subdirectory yet passed the repo-relative pathspec, which matched nothing
    # and fell open (None) -- grandfathering a file that should be size-checked.
    # This FAILS against the old code (add_date -> None) and passes against the
    # fix. gitdate.py itself was added 2026-06-30 (> the 2026-06-29 cutoff).
    monkeypatch.delenv("SERENDA_LAWCHECK_NEW", raising=False)
    repo_root = Path(gitdate.__file__).resolve().parents[3]
    monkeypatch.chdir(repo_root)
    rel = "workflow/tools/lawcheck/gitdate.py"
    date = gitdate.add_date(path=rel)
    assert date is not None and date > gitdate.CUTOFF, (
        f"add_date({rel!r}) = {date!r}; expected the file's real post-cutoff "
        "add-date. A repo-root-relative pathspec must resolve regardless of the "
        "git -C anchor (finding #0127 secondary sub-item)."
    )


def check_is_new_true_for_post_cutoff_file_via_repo_relative_path(monkeypatch) -> None:
    # End-to-end: is_new must classify a post-cutoff file as NEW when handed a
    # repo-root-relative path (the form lawcheck_run.py passes), exercising the
    # real git query rather than the SERENDA_LAWCHECK_NEW seam.
    monkeypatch.delenv("SERENDA_LAWCHECK_NEW", raising=False)
    repo_root = Path(gitdate.__file__).resolve().parents[3]
    monkeypatch.chdir(repo_root)
    assert gitdate.is_new(path="workflow/tools/lawcheck/gitdate.py") is True
