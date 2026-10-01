"""Falsifiable tests for the cheap-tier law checkers (E007/N12).

Every checker ships a fixture it REJECTS (a bad source it must flag) and one it
PASSES (clean source it must not flag). A checker that never rejects proves
nothing; remove the detection and the reject-test fails.

Sibling imports (flat script dir, no package __init__), matching findings_lib_test.
"""
import ast
import os
import subprocess
from pathlib import Path

import pytest

import baseline
import check_a001
import check_a009
import check_a010
import check_ascii_only
import check_frozen_dataclass
import check_l018
import check_l025
import check_l028
import check_l029
import check_l030
import check_m006
import check_m008
import check_m009
import check_m011
import check_no_print
import check_no_try
import gitdate
import gitrun
import lawcheck_run
import mainguard
import pathroot
from violation import Violation


# ---- L029: no hardcoded musical-decision parameters -------------------------
# The falsifiable half (a LITERAL on a governed field is rejected); whether a
# field is a musical decision, and whether a justification holds, are review-gates.

def check_l029_rejects_hardcoded_knob() -> None:
    """The exact shape that bit us: a literal subject_length_bars in a knob bundle."""
    src = "k = ModelKnobs(subject_length_bars=1, stretto='none')\n"
    vs = check_l029.check(path="src/m.py", source=src)
    assert sorted(v.scope for v in vs) == ["stretto", "subject_length_bars"], vs
    assert all(v.law == "L029" for v in vs), vs


def check_l029_rejects_a_constant_collection() -> None:
    src = "k = ModelKnobs(archetype_bias=['scalar'], inversion_distances=[7])\n"
    vs = check_l029.check(path="src/m.py", source=src)
    assert sorted(v.scope for v in vs) == ["archetype_bias", "inversion_distances"], vs


def check_l029_passes_a_drawn_value() -> None:
    """A draw (a Call) or a mined lookup (a Subscript) is exactly what the law wants."""
    src = (
        "def f(brief, rng, mined):\n"
        "    subject_length_bars = draw_subject_bars(brief, rng)\n"
        "    density = mined['density']\n"
        "    return subject_length_bars, density\n"
    )
    assert check_l029.check(path="src/m.py", source=src) == []


def check_l029_accepts_a_justified_constant() -> None:
    """The sanctioned case: an authored constant whose reason names why no draw exists."""
    src = "CONTINUO_SHARE = 0.25\ndensity = 0.25  # lawcheck: L029 authored, no corpus; ear-gated\n"
    assert check_l029.check(path="src/m.py", source=src) == []


def check_l029_rejects_a_bare_marker_with_no_reason() -> None:
    src = "subject_length_bars = 1  # lawcheck: L029\n"
    vs = check_l029.check(path="src/m.py", source=src)
    assert [v.law for v in vs] == ["L029"], vs


def check_l029_exempts_test_code() -> None:
    """A test builder constructs fixtures with literal fields -- not the law's target."""
    src = "k = ModelKnobs(subject_length_bars=1)\n"
    assert check_l029.check(path="tests/dto_builders_test.py", source=src) == []


# ---- L030: no degrade-and-continue (hard_constraints=False) -----------------
# The falsifiable half: a solver call passing hard_constraints=False is the one
# syntactic signal every degrade path (organum follower, leader-aware solo, free
# tail) routed through. Whether a throw fires for a genuinely-infeasible config
# is a review-gate.

def check_l030_rejects_hard_constraints_off_call() -> None:
    """THE reject fixture: the organum-follower shape -- a solo solve with the
    counterpoint hard constraints turned off, so a parallel line always renders."""
    src = "r = solver.solve_voice(knots=f_knots, hard_constraints=False)\n"
    vs = check_l030.check(path="src/episode/render_follower.py", source=src)
    assert [v.law for v in vs] == ["L030"], vs
    assert vs[0].line == 1, vs


def check_l030_passes_a_strict_solve() -> None:
    """The clean call: no relax keyword, or the keyword left at its True default."""
    strict = "r = solver.solve_voice(knots=f_knots)\n"
    explicit = "r = solver.solve_voice(knots=f_knots, hard_constraints=True)\n"
    assert check_l030.check(path="src/episode/render_follower.py", source=strict) == []
    assert check_l030.check(path="src/episode/render_follower.py", source=explicit) == []


def check_l030_exempts_test_code() -> None:
    """A test may construct the forbidden call as a reject fixture (this suite does).
    Falsifiable: the SAME call fires on a src/ path and is silent on the two test
    paths -- drop the pathroot.is_test gate and the two test paths start reporting."""
    src = "r = solver.solve_voice(hard_constraints=False)\n"
    assert [v.law for v in check_l030.check(path="src/x.py", source=src)] == ["L030"]
    assert check_l030.check(path="tests/episode_solver_test.py", source=src) == []
    assert check_l030.check(
        path="workflow/tools/lawcheck/lawcheck_test.py", source=src) == []


def check_l030_holds_across_the_source_tree() -> None:
    """The no-fallback build removed every production hard_constraints=False; the
    whole src/ tree must be clean under L030. The reject fixture above proves the
    checker fires; this proves nothing was left behind (and blocks a reintroduction)."""
    from pathlib import Path
    src_root = Path(lawcheck_run.__file__).parents[3] / "src"
    if not src_root.exists():
        return
    offenders: list[str] = []
    for module in sorted(src_root.rglob("*.py")):
        source = module.read_text(encoding="utf-8")
        offenders.extend(v.format() for v in check_l030.check(
            path=str(module), source=source))
    assert offenders == [], "\n".join(offenders)


# ---- L001: no try unless justified ------------------------------------------
# Relaxed by operator ruling 2026-08-02. The checker keeps the falsifiable half
# (an UNJUSTIFIED try is rejected); whether a justification holds is a review-gate.

def check_no_try_rejects_try_block() -> None:
    src = "def f(x):\n    try:\n        return g(x)\n    except ValueError:\n        return 0\n"
    vs = check_no_try.check(path="x.py", source=src)
    assert [v.law for v in vs] == ["L001"], vs


def check_no_try_passes_clean_source() -> None:
    src = "def f(x):\n    assert x is not None, 'x required'\n    return x + 1\n"
    assert check_no_try.check(path="x.py", source=src) == []


def check_no_try_accepts_a_justified_block() -> None:
    """The real case the ruling exists for: graphlib signals a cycle by raising."""
    src = (
        "def f(g):\n"
        "    try:  # lawcheck: L001 graphlib signals a cycle only by raising\n"
        "        graphlib.TopologicalSorter(g).prepare()\n"
        "    except graphlib.CycleError as exc:\n"
        "        return [exc.args[1]]\n"
        "    return []\n"
    )
    assert check_no_try.check(path="x.py", source=src) == []


def check_no_try_rejects_a_bare_marker_with_no_reason() -> None:
    """A marker with no reason is a silent bypass -- the one thing the
    relaxation must not become."""
    src = (
        "def f(x):\n"
        "    try:  # lawcheck: L001\n"
        "        return g(x)\n"
        "    except ValueError:\n"
        "        return 0\n"
    )
    vs = check_no_try.check(path="x.py", source=src)
    assert [v.law for v in vs] == ["L001"], vs


def check_no_try_justification_does_not_leak_to_the_next_block() -> None:
    """One marker exempts exactly its own try, never a later unmarked one."""
    src = (
        "def f(x):\n"
        "    try:  # lawcheck: L001 the API raises and offers no probe\n"
        "        return g(x)\n"
        "    except ValueError:\n"
        "        return 0\n"
        "def h(x):\n"
        "    try:\n"
        "        return g(x)\n"
        "    except ValueError:\n"
        "        return 0\n"
    )
    vs = check_no_try.check(path="x.py", source=src)
    assert [v.law for v in vs] == ["L001"], vs
    assert vs[0].line == 7, vs


def check_no_try_exempts_test_code() -> None:
    """Operator ruling 2026-08-22: test code is exempt (pathroot.is_test), like M008
    and L028. The very block x.py is rejected for passes under a *_test.py name and
    under tests/."""
    src = "def check_f():\n    try:\n        g()\n    except ValueError:\n        pass\n"
    assert [v.law for v in check_no_try.check(path="x.py", source=src)] == ["L001"]
    assert check_no_try.check(path="foo_test.py", source=src) == []
    assert check_no_try.check(path="tests/foo.py", source=src) == []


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


def check_print_rejects_library_print_outside_the_guard() -> None:
    # The shape A010 creates everywhere: argv handling in a main() the guard merely calls.
    # In src/ that is still library code and still a violation.
    src = 'def main():\n    print("hi")\n\n\nif __name__ == "__main__":\n    main()\n'
    vs = check_no_print.check(path="src/analysis/features/features.py", source=src)
    assert [v.law for v in vs] == ["L016"], vs


def check_print_passes_in_a_tools_entry_point() -> None:
    # Same source under tools/ is a program reporting its result, not library code.
    src = 'def main():\n    print("hi")\n\n\nif __name__ == "__main__":\n    main()\n'
    assert check_no_print.check(path="tools/analysis/features_cli.py", source=src) == []


def check_print_tools_exemption_is_front_anchored() -> None:
    # A "tools" directory nested inside the library is still the library.
    src = 'def f():\n    print("hi")\n'
    vs = check_no_print.check(path="src/corpus/tools/build_samples.py", source=src)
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


def check_a009_rejects_realizer_importing_planner() -> None:
    """The realizer is executor-layer (figure_memory.md S6): the planner calls its geometry, never the reverse."""
    src = "from planner.line_kernel import greedy_line\ndef go():\n    return greedy_line\n"
    vs = check_a009.check(path="realizer/spun_gesture.py", source=src)
    assert [v.law for v in vs] == ["A009"], vs


def check_a009_passes_infra_import() -> None:
    src = "from common import constants\ndef go():\n    return constants.X\n"
    assert check_a009.check(path="entry/entry_renderer.py", source=src) == []


def check_a009_rejects_src_importing_analysis() -> None:
    src = "from analysis.corpus_reader import load_piece\ndef go():\n    return load_piece\n"
    vs = check_a009.check(path="src/planner/foo.py", source=src)
    assert [v.law for v in vs] == ["A009"], vs


# ---- A009: the harness under src/ is still the harness ----------------------
# Two pre-collapse fixtures retired here with the tree they named: one asserted
# gestures/tools -> analysis was rejected, the other that analysis -> gestures/pipeline
# was allowed. Both still PASSED after the aliases were dropped -- "gestures" simply
# became an unknown package rather than an alias of corpus -- which is exactly why they
# had to go rather than be left as reassuring noise about a directory that is gone.
# THE FALSIFYING PAIR. Both FAIL against the pre-collapse checker, which keyed the
# upstream rule on `segs[0] in ("src", "gestures")` and so flagged every one of the
# harness's ~198 internal imports the moment it moved to src/analysis/. Every other
# fixture here passes under both spellings, so without these two the matrix is
# vacuous with respect to the defect the re-key exists to fix.

def check_a009_passes_analysis_importing_itself_under_src() -> None:
    src = "from analysis.io.corpus_reader import load_piece\n"
    assert check_a009.check(path="src/analysis/run.py", source=src) == []


def check_a009_passes_analysis_submodule_importing_sibling_under_src() -> None:
    assert check_a009.check(path="src/analysis/io/worksets.py",
                            source="import analysis.features\n") == []


def check_a009_passes_analysis_importing_corpus_under_src() -> None:
    src = "from corpus.pipeline import notesload\n"
    assert check_a009.check(path="src/analysis/features.py", source=src) == []


def check_a009_passes_analysis_importing_src_infra() -> None:
    # A real edge: analysis/device/figure_run.py imports common.constants today.
    src = "from common.constants import STEP_SEMITONES\n"
    assert check_a009.check(path="src/analysis/device/figure_run.py", source=src) == []


def check_a009_rejects_engine_importing_analysis_under_src() -> None:
    vs = check_a009.check(path="src/planner/foo.py", source="from analysis.features import x\n")
    assert [v.law for v in vs] == ["A009"], vs


def check_a009_rejects_corpus_importing_analysis_under_src() -> None:
    vs = check_a009.check(path="src/corpus/tools/build_samples.py",
                          source="import analysis.io.corpus_reader\n")
    assert [v.law for v in vs] == ["A009"], vs


# ---- A009: the vendored boundary, restated as a rule (finding #0196) --------
# `gestures/` was never on the engine's sys.path, so "the engine must not import the
# vendored library" needed no checker. One import root dissolves that, so it becomes
# a rule -- and a rule with no reject fixture would prove nothing.

def check_a009_rejects_engine_importing_vendor() -> None:
    vs = check_a009.check(path="src/planner/foo.py",
                          source="from vendor.barok.datalayer.db import open_database\n")
    assert [v.law for v in vs] == ["A009"], vs


def check_a009_rejects_publisher_importing_corpus() -> None:
    vs = check_a009.check(path="src/publisher/publish.py",
                          source="import corpus.pipeline.mine\n")
    assert [v.law for v in vs] == ["A009"], vs


def check_a009_passes_corpus_importing_vendor() -> None:
    src = "from vendor.barok.datalayer import db\n"
    assert check_a009.check(path="src/corpus/tools/build_samples.py", source=src) == []


def check_a009_passes_vendor_internal_analysis_subpackage() -> None:
    # vendor/barok/diatonic/analysis/ is third-party code that happens to contain a
    # directory called "analysis". A checker that asked "is 'analysis' anywhere in the
    # path" would flag this in both directions; prefix-anchoring is what keeps it clean.
    src = "from vendor.barok.diatonic.analysis.siatec import SIATEC\n"
    path = "src/vendor/barok/diatonic/analysis/extractor.py"
    assert check_a009.check(path=path, source=src) == []


def check_a009_passes_entry_point_tool_importing_analysis() -> None:
    # Repo-root tools/ drives the harness; a CLI is not composition.
    src = "from analysis.gesture import gesture_ruler\n"
    assert check_a009.check(path="tools/bach_ruler.py", source=src) == []


def check_a009_passes_test_importing_analysis() -> None:
    # A real edge: tests/gesture_ruler_test.py exercises the character ruler. The
    # suite must be able to import what it covers -- upstream packages included --
    # or the rule forbids testing the harness at all.
    src = "from analysis.gesture.gesture_figures import RHYTHM\n"
    assert check_a009.check(path="tests/gesture_ruler_test.py", source=src) == []


# ---- A010: no CLI entry under src/ ------------------------------------------

def check_a010_rejects_main_guard_under_src() -> None:
    src = 'def main() -> None:\n    pass\n\n\nif __name__ == "__main__":\n    main()\n'
    vs = check_a010.check(path="src/analysis/features/features.py", source=src)
    assert [v.law for v in vs] == ["A010"], vs


def check_a010_passes_the_same_guard_in_a_tools_entry_point() -> None:
    # The identical source is CORRECT once it lives in tools/ -- that is the whole point
    # of the law, so the pass fixture is the reject fixture at a different path.
    src = 'def main() -> None:\n    pass\n\n\nif __name__ == "__main__":\n    main()\n'
    assert check_a010.check(path="tools/analysis/features_cli.py", source=src) == []


def check_a010_passes_a_library_module_with_no_guard() -> None:
    src = "def features(conn, num, pid):\n    return []\n"
    assert check_a010.check(path="src/analysis/features/features.py", source=src) == []


def check_a010_is_front_anchored_not_substring() -> None:
    # A tools/ tree that merely CONTAINS a directory called src is not the library.
    src = 'if __name__ == "__main__":\n    main()\n'
    assert check_a010.check(path="tools/vendorsrc/src/thing.py", source=src) == []


def check_a010_ignores_a_guard_nested_inside_a_function() -> None:
    # Only a MODULE-level guard is an entry point; the checker walks tree.body, not the
    # whole tree, so a nested one must not be reported.
    src = 'def f():\n    if __name__ == "__main__":\n        pass\n'
    assert check_a010.check(path="src/planner/foo.py", source=src) == []


def check_a010_and_l016_agree_on_what_a_main_guard_is() -> None:
    # Both laws read the same syntax through mainguard. If they ever disagreed, a file
    # could be exempt from L016 for having a guard while A010 denied it had one.
    src = 'if __name__ == "__main__":\n    print("hi")\n'
    assert mainguard.main_guard_span(ast.parse(src)) is not None
    assert check_no_print.check(path="src/x.py", source=src) == []
    assert [v.law for v in check_a010.check(path="src/x.py", source=src)] == ["A010"]


# ---- pathroot: the boundary A010, L016 and M008 all read ---------------------
# Untested until 2026-08-06, which is how it came to answer an absolute path with
# its DRIVE letter. A010 asks `!= "src"` and so exempted everything; L016 asks
# `== "tools"` and so called every entry-point script library code. Same tree,
# same laws, two verdicts, decided by how the caller spelled the path.

def check_pathroot_answers_the_same_for_both_spellings_of_one_path() -> None:
    root = _repo_root()
    for top in ("src", "tools", "tests", "workflow"):
        absolute = str(root / top / "sub" / "x.py")
        assert pathroot.first_segment(path=absolute) == top, absolute
        assert pathroot.first_segment(path=f"{top}/sub/x.py") == top
        assert pathroot.first_segment(path=f"{top}\\sub\\x.py") == top


def check_pathroot_is_front_anchored_and_leaves_outside_paths_alone() -> None:
    """The module's own stated property, and the one case it must NOT relativise."""
    assert pathroot.first_segment(path="tools/vendorsrc/src/x.py") == "tools"
    assert pathroot.first_segment(path="src/vendor/barok/tools/x.py") == "src"
    assert pathroot.first_segment(path="C:/elsewhere/tools/x.py") == "C:"
    assert pathroot.first_segment(path="") == ""


def check_a009_answers_the_same_for_both_path_spellings() -> None:
    """A009 reads package identity from a path PREFIX, so the prefix must be real.

    `_package_of` strips a leading `src`; an absolute path has none, so every file's
    package resolved to its DRIVE letter, matched no _UPSTREAM_IMPORTERS entry, and
    every import of analysis/corpus/vendor was reported. 787 against 0 on one tree.
    """
    legal = "import analysis.io.paths\n"
    for spelling in (str(_repo_root() / "src" / "analysis" / "x.py"), "src/analysis/x.py"):
        assert check_a009.check(path=spelling, source=legal) == [], spelling
    illegal = "import analysis.io.paths\n"
    for spelling in (str(_repo_root() / "src" / "planner" / "x.py"), "src/planner/x.py"):
        assert [v.law for v in check_a009.check(path=spelling, source=illegal)] == ["A009"]


def check_a009_reads_the_layer_from_the_package_not_from_any_segment() -> None:
    """`publisher.planner.x` is the publisher's own module, not serenda's planner LAYER.

    The falsifier for front-anchoring `_layer_of`: when it scanned every segment it found
    `planner` at depth 2, made the edge (executor, planner), and reported a violation on
    a legal import. `publisher` is deliberately neither a LAYER_MAP key nor an upstream
    package, so rule 2 stays out of it and rule 1 is the only thing under test.
    """
    assert check_a009.check(path="src/entry/x.py", source="import publisher.planner.x\n") == []
    # ...and the edge it must still catch, where `planner` IS the package.
    vs = check_a009.check(path="src/entry/x.py", source="import planner.formal_planner\n")
    assert [v.law for v in vs] == ["A009"], vs


def check_a010_and_l016_agree_across_path_spellings() -> None:
    """The consequence fixture: the laws, not just the helper.

    Before the fix the absolute spelling returned [] from A010 -- a real violation
    silently exempt -- while the repo-relative spelling reported it.
    """
    src = 'if __name__ == "__main__":\n    print("hi")\n'
    absolute = str(_repo_root() / "src" / "x.py")
    assert [v.law for v in check_a010.check(path=absolute, source=src)] == ["A010"]
    assert [v.law for v in check_a010.check(path="src/x.py", source=src)] == ["A010"]
    entry = str(_repo_root() / "tools" / "x.py")
    assert check_no_print.check(path=entry, source=src) == []
    assert check_no_print.check(path="tools/x.py", source=src) == []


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


def check_m008_exempts_test_code(monkeypatch) -> None:
    """Test code is not size-checked (operator ruling 2026-08-06); other code still is.

    The same oversized source is asserted BOTH ways, which is what makes the exemption
    falsifiable: drop the `_is_test` gate and the two test paths start reporting; drop
    the cap and `src/big.py` stops. Both clauses are covered -- the `tests/` directory
    (including a support module carrying no `_test` in its name) and a `*_test.py` file
    living beside the code it checks.
    """
    body = "".join(f"    x{i} = {i}\n" for i in range(33))
    src = "def big():\n" + body + "    return x0\n"  # 34 statements > the 30 cap
    monkeypatch.setenv("SERENDA_LAWCHECK_NEW", ".py")   # force all three post-cutoff,
    # so the two clean results are the EXEMPTION and not grandfathering
    assert check_m008.check(path="tests/fixtures.py", source=src) == []
    assert check_m008.check(path="workflow/tools/lawcheck/big_test.py", source=src) == []
    assert [v.law for v in check_m008.check(path="src/big.py", source=src)] == ["M008"]


# ---- M009: no module is named for a genre (new files only) ------------------

def check_m009_rejects_a_genre_named_module(monkeypatch) -> None:
    """A new src/ module whose stem carries a single-word genre stem is flagged.

    `minuet` is a `data/genres/` genre and not in the technique allowlist, so a module
    named for it is the violation M009 forbids -- the tell that the checker fires at all.
    """
    monkeypatch.setenv("SERENDA_LAWCHECK_NEW", "minuet_helper.py")
    vs = check_m009.check(path="src/planner/minuet_helper.py", source="")
    assert [v.law for v in vs] == ["M009"], vs
    assert vs[0].scope == "minuet", vs


def check_m009_passes_a_technique_named_module_that_also_has_a_genre_yaml(monkeypatch) -> None:
    """The falsifier that matters: `canon` is a genre file AND a technique (allowlisted), so
    `src/canon/canon_cells.py` must PASS. Without this the checker is one allowlist lookup
    away from flagging all of src/canon/."""
    monkeypatch.setenv("SERENDA_LAWCHECK_NEW", "canon_cells.py")
    assert check_m009.check(path="src/canon/canon_cells.py", source="") == []


def check_m009_passes_a_substring_that_is_not_a_segment(monkeypatch) -> None:
    """`canonical` is not the segment `canon`; segment matching, never raw substring, is why
    `canonical_reader` is not a canon violation (nor `plan_invariants` an aria one)."""
    monkeypatch.setenv("SERENDA_LAWCHECK_NEW", ".py")   # force every path post-cutoff
    assert check_m009.check(path="src/analysis/io/canonical_reader.py", source="") == []
    assert check_m009.check(path="src/planner/plan_invariants.py", source="") == []


def check_m009_exempts_tests_and_non_src(monkeypatch) -> None:
    """A genre name is legal in a test (it composes that genre) and outside src/; the gate
    that lets the reject fixture fire must also let these two pass."""
    monkeypatch.setenv("SERENDA_LAWCHECK_NEW", ".py")
    assert check_m009.check(path="tests/minuet_test.py", source="") == []
    assert check_m009.check(path="tools/minuet_report.py", source="") == []


def check_m011_rejects_an_instrument_name_in_engine_code() -> None:
    """A src module spelling an instrument stem, or a keyboard hand, that the known sites do not admit is
    refused: the tell that the lint fires at all (laws.md M011)."""
    vs = check_m011.check(path="src/planner/new_voicing.py", source='HAND = "right_hand"\nINST = "violin"\n')
    assert sorted(v.scope for v in vs) == ["right_hand", "violin"] and {v.law for v in vs} == {"M011"}, vs


def check_m011_rejects_an_instrument_file_name_in_engine_code() -> None:
    """Naming an instrument's FILE is naming the instrument: `<stem>.yaml` alone, or ending a path in either
    separator, is refused (the exordium's `"harpsichord.yaml"` read passed the equality test until the lint was
    widened, 2026-09-29). A yaml that is not an instrument file, and a stem only CONTAINED in a longer name, pass."""
    source = ('A = "harpsichord.yaml"\nB = "data/instruments/organ.yaml"\nC = "data\\\\instruments\\\\violin.yaml"\n'
              'D = "q1_sets.yaml"\nE = "harpsichord_rh"\nF = "organ.yml"\n')
    vs = check_m011.check(path="src/planner/new_voicing.py", source=source)
    assert sorted(v.scope for v in vs) == [
        "data/instruments/organ.yaml", "data\\instruments\\violin.yaml", "harpsichord.yaml"], vs


def check_m011_admits_a_known_site_and_exempts_tests_and_tools(monkeypatch) -> None:
    """A known site passes for its own literals only, read from a FIXTURE list (the live list is empty since the
    parts core's K10); a module the list does not name is refused; a test's fixture and a tool may name one."""
    monkeypatch.setitem(check_m011._KNOWN, "known", {"src/fixture/known_site.py": frozenset({"right_hand"})})
    assert check_m011.check(path="src/fixture/known_site.py", source='A = "right_hand"\n') == []
    assert check_m011.check(path="src/fixture/known_site.py", source='B = "left_hand"\n') != []
    assert check_m011.check(path="src/fixture/known_site.py", source='C = "violin"\n') != []
    # A converted site leaves the list (K1 converted driver_capability's hands): it is refused from then on.
    assert check_m011.check(path="src/driver_capability.py", source='A = "right_hand"\n') != []
    assert check_m011.check(path="tests/scoring_test.py", source='X = "harpsichord"\n') == []
    assert check_m011.check(path="tools/report.py", source='X = "harpsichord"\n') == []


def check_m011_known_sites_are_empty_since_k10() -> None:
    """The live list is EMPTY -- the parts core's K10 converted its last two sites (nvoice_parts.md S10.6 items 120,
    128) -- and only ever shrinks, so the two modules it named are refused like any other."""
    assert check_m011._known() == {}, check_m011._known()
    assert check_m011.check(path="src/exordium/exordium_octave.py", source='A = "right_hand"\n') != []
    assert check_m011.check(path="src/annotation/build_header.py", source='A = "harpsichord"\n') != []


def check_m011_refuses_a_bare_sites_key(monkeypatch, tmp_path: Path) -> None:
    """An empty list is written `sites: {}`: a bare `sites:` parses as None, and the loader refuses it by name
    rather than reading it as no sites."""
    (tmp_path / "data" / "lawcheck").mkdir(parents=True)
    (tmp_path / "data" / "lawcheck" / "m011_known_sites.yaml").write_text("schema_version: 1\nsites:\n",
                                                                          encoding="utf-8")
    monkeypatch.setattr(check_m011, "_ROOT", tmp_path)
    monkeypatch.setattr(check_m011, "_KNOWN", {})
    with pytest.raises(AssertionError, match="a `sites` mapping"):
        check_m011._known()


def check_m011_does_not_flag_a_word_that_is_no_instrument() -> None:
    """Only exact instrument stems and keyboard hands: `breath` (a wind's actuator, and a rest cause) and a
    consort name are not instruments of the keyboard kind or stems."""
    assert check_m011.check(path="src/planner/x.py", source='A = "breath"\nB = "harpsichord3"\n') == []


def check_m009_grandfathers_an_existing_genre_named_module() -> None:
    """Not retroactive (as M006/M008): with no force-new env, a committed genre-named module
    is exempt. `constants_prelude.py` is such a module and is silent here -- #0282's rename,
    not this checker's job on the existing tree."""
    root = _repo_root()
    existing = str(root / "src" / "common" / "constants_prelude.py")
    if not gitdate.is_new(path=existing):
        assert check_m009.check(path=existing, source="") == []


# ---- M006: duplicate basename (cross-file, new files only) -------------------

def check_m006_rejects_duplicate_basename(monkeypatch) -> None:
    monkeypatch.setenv("SERENDA_LAWCHECK_NEW", "helper.py")
    vs = check_m006.check_paths(paths=["src/a/helper.py", "src/b/helper.py"])
    assert any(v.law == "M006" for v in vs), vs


def check_m006_passes_distinct_basenames(monkeypatch) -> None:
    monkeypatch.setenv("SERENDA_LAWCHECK_NEW", "helper")
    assert check_m006.check_paths(
        paths=["src/a/foo_helper.py", "src/b/bar_helper.py"]) == []


def check_m006_passes_new_colliding_with_grandfathered(monkeypatch) -> None:
    # The grant the law makes explicit: "existing duplicates are grandfathered". One
    # NEW file may take a name a pre-cutoff file already uses; only a SECOND new file
    # with that name violates. This is what the two hand-rolled src/ walkers ignored.
    monkeypatch.setenv("SERENDA_LAWCHECK_NEW", "src/a/helper.py")
    assert check_m006.check_paths(
        paths=["src/a/helper.py", "src/b/helper.py"]) == []


# ---- M006/L018 over the real tree (the guards the engine suite used to duplicate) --
# The M006 guard was two hand-rolled copies, in tests/key_journey_resolver_test.py and
# tests/sg_rhythm_enum_test.py, each walking src/ itself and asserting NO two basenames
# collide -- stricter than the law, which grandfathers pre-cutoff duplicates, and a
# straight A007 duplication of check_m006. One copy, calling the real checker, here
# where it is an importable sibling. (Their L018 companion asserted src/__init__.py was
# EMPTY; that file is now deliberately ABSENT -- src/ is the import root and must not
# also be a package -- so the assertion moved to tests/import_root_test.py.)
#
# The scope is the PROJECT, not src/ (#0211). It was left at src/ when this copy landed,
# which made M006's stated guarantee false: the pre-commit hook lints only STAGED files,
# so a collision between two files never staged together was evaluated by nothing at all.


def _repo_root() -> Path:
    return Path(gitdate.__file__).resolve().parents[3]


def _governed_py_paths() -> list[str]:
    """Every .py file the PROJECT governs, taken from git rather than a filesystem walk.

    M006 says "across the entire project", and until #0211 only `src/` was ever swept --
    so a collision involving `tools/`, `tests/` or `workflow/` could not be seen, which
    is how #0197 went green while a third member of the same colliding group sat outside
    the walk.

    `git ls-files` is the definition of project source, and it is the only basis that
    cannot drift. A walk has to enumerate its own exclusions, and the obvious ones
    (`.git`, `__pycache__`, `.pytest_cache`) are NOT enough: `output/lab/_shadow/` holds
    full copies of the tree, so a walk reports every basename in it as a duplicate of
    itself. Measured 2026-07-31 -- 3,257 files walked against 1,329 tracked, and 900
    "colliding" basenames against 14.
    """
    listed = subprocess.run(
        args=["git", "-C", str(_repo_root()), "ls-files", "*.py"],
        capture_output=True, text=True, check=True)
    return [str(_repo_root() / line) for line in listed.stdout.split() if line]


def check_the_m006_sweep_reaches_outside_src() -> None:
    """REJECT fixture for the WIDENING (#0211). Against the former `src/`-only walk this
    assertion is false, so it fails; it passes only once the sweep covers the project.
    Without it the widening is unfalsifiable -- a helper that quietly returned `src/`
    paths alone would keep the suite green forever, which is exactly how the gap survived
    #0197.

    The test is on the TOP-LEVEL directory, not on any path component: `src/` itself
    contains a `corpus/tools/`, so a naive "is 'tools' anywhere in the parts" check is
    satisfied by the src-only walk and proves nothing.
    """
    tops = {Path(path).relative_to(_repo_root()).parts[0]
            for path in _governed_py_paths()}
    for governed in ("tools", "tests", "workflow"):
        assert governed in tops, (
            f"the M006 sweep must cover the whole project, not just src/: no top-level "
            f"{governed}/ path is in the governed set (found {sorted(tops)})")


def check_m006_holds_across_the_project(monkeypatch) -> None:
    """M006: no two NEW .py files anywhere in the project share a basename."""
    monkeypatch.delenv("SERENDA_LAWCHECK_NEW", raising=False)
    violations = check_m006.check_paths(paths=_governed_py_paths())
    assert violations == [], "\n".join(v.message for v in violations)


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


# ---- gitdate: grandfathering must survive a rename (--follow) ----------------

_PRE_CUTOFF_DATE = "2026-01-15T12:00:00+00:00"
_POST_CUTOFF_DATE = "2026-07-29T12:00:00+00:00"


def _git(*args: str, cwd: Path, date: str | None = None) -> None:
    """Run a git command in *cwd*, optionally stamping both commit dates."""
    env = dict(os.environ)
    env.update({"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t",
                "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"})
    if date is not None:
        env.update({"GIT_AUTHOR_DATE": date, "GIT_COMMITTER_DATE": date})
    subprocess.run(args=["git", *args], cwd=str(cwd), env=env,
                   capture_output=True, text=True, check=True)


def _repo_with_renamed_file(*, root: Path) -> Path:
    """A repo where mod.py is added pre-cutoff then renamed post-cutoff."""
    _git("init", "-q", cwd=root)
    (root / "old_name.py").write_text("X = 1\n", encoding="utf-8")
    _git("add", "old_name.py", cwd=root)
    _git("commit", "-q", "-m", "add", cwd=root, date=_PRE_CUTOFF_DATE)
    _git("mv", "old_name.py", "new_name.py", cwd=root)
    _git("commit", "-q", "-m", "move", cwd=root, date=_POST_CUTOFF_DATE)
    return root / "new_name.py"


def check_add_date_follows_renames(tmp_path, monkeypatch) -> None:
    # A pure relocation must NOT restamp a file as new: the add-date is the
    # content's first appearance, not the current path's. Without --follow this
    # returns the MOVE commit's date (2026-07-29) and the assert fails -- which is
    # the whole point, since a root-collapse refactor renames ~1000 files at once
    # and would otherwise re-arm M008 over every one of them.
    monkeypatch.delenv("SERENDA_LAWCHECK_NEW", raising=False)
    moved = _repo_with_renamed_file(root=tmp_path)
    assert gitdate.add_date(path=str(moved)) == _PRE_CUTOFF_DATE[:10], (
        "add_date must follow renames; got the rename commit's date instead, so "
        "every moved file would lose its M006/M008 grandfathering"
    )


def check_is_new_false_for_grandfathered_file_after_rename(tmp_path, monkeypatch) -> None:
    # End-to-end companion: the classification, not just the date.
    monkeypatch.delenv("SERENDA_LAWCHECK_NEW", raising=False)
    moved = _repo_with_renamed_file(root=tmp_path)
    assert gitdate.is_new(path=str(moved)) is False


def check_is_new_true_for_genuinely_new_file(tmp_path, monkeypatch) -> None:
    # The falsifying partner: --follow must not blanket-grandfather. A file first
    # added AFTER the cutoff stays new, renamed or not.
    monkeypatch.delenv("SERENDA_LAWCHECK_NEW", raising=False)
    _git("init", "-q", cwd=tmp_path)
    (tmp_path / "fresh.py").write_text("Y = 2\n", encoding="utf-8")
    _git("add", "fresh.py", cwd=tmp_path)
    _git("commit", "-q", "-m", "add", cwd=tmp_path, date=_POST_CUTOFF_DATE)
    assert gitdate.is_new(path=str(tmp_path / "fresh.py")) is True


# ---- gitdate: a new module is NEW before its commit lands (finding #0279) -----
# is_new used to read `add_date` alone, and an uncommitted file has none -- so a module
# absent at HEAD was grandfathered at the one moment M008/M006 would help: while it is being
# written. The fix splits the no-add-date case -- absent from HEAD but on disk is NEW, only
# genuinely-unknown provenance (no HEAD to resolve) still fails open.

def _oversized_function_source() -> str:
    """A function of 34 counted statements -- over M008's 30-statement function cap."""
    body = "".join(f"    x{i} = {i}\n" for i in range(33))
    return "def big():\n" + body + "    return x0\n"


def _repo_with_one_commit(*, root: Path) -> None:
    """Init *root* and land a single post-cutoff commit, so HEAD resolves for the probe."""
    _git("init", "-q", cwd=root)
    (root / "seed.py").write_text("X = 1\n", encoding="utf-8")
    _git("add", "seed.py", cwd=root)
    _git("commit", "-q", "-m", "seed", cwd=root, date=_POST_CUTOFF_DATE)


def check_is_new_true_for_uncommitted_new_file(tmp_path, monkeypatch) -> None:
    """A module written but never added is NEW: HEAD resolves, it exists on disk, and it is
    absent from HEAD's tree. Against the pre-fix is_new (no add-date -> False) it is
    grandfathered and BOTH asserts fail -- the size cap is silent exactly while the module is
    being written."""
    monkeypatch.delenv("SERENDA_LAWCHECK_NEW", raising=False)
    _repo_with_one_commit(root=tmp_path)
    fresh = tmp_path / "oversize.py"
    src = _oversized_function_source()
    fresh.write_text(src, encoding="utf-8")
    assert gitdate.is_new(path=str(fresh)) is True
    assert [v.law for v in check_m008.check(path=str(fresh), source=src)] == ["M008"]


def check_is_new_true_for_staged_but_uncommitted_file(tmp_path, monkeypatch) -> None:
    """The staged variant: `git add` puts a file in the index, but ls-tree reads HEAD, not
    the index, so a staged-not-committed module is still absent at HEAD and still NEW. The
    pre-fix is_new grandfathers it (no add-date until it commits)."""
    monkeypatch.delenv("SERENDA_LAWCHECK_NEW", raising=False)
    _repo_with_one_commit(root=tmp_path)
    staged = tmp_path / "staged.py"
    staged.write_text("Z = 3\n", encoding="utf-8")
    _git("add", "staged.py", cwd=tmp_path)
    assert gitdate.is_new(path=str(staged)) is True


def check_is_new_false_when_head_unresolvable(tmp_path, monkeypatch) -> None:
    """THE falsifier that stops the fix becoming fail-CLOSED. An initialised repo with no
    commit has no HEAD to resolve, so provenance is genuinely unknown and is_new must fail
    OPEN (False) -- never flag a file whose age cannot be established. Drop the HEAD-resolves
    guard in `_absent_from_head` and this file is wrongly called NEW."""
    monkeypatch.delenv("SERENDA_LAWCHECK_NEW", raising=False)
    _git("init", "-q", cwd=tmp_path)
    (tmp_path / "orphan.py").write_text("W = 4\n", encoding="utf-8")
    assert gitdate.is_new(path=str(tmp_path / "orphan.py")) is False


def check_m006_flags_uncommitted_duplicate_basenames(tmp_path, monkeypatch) -> None:
    """M006's half of #0279: two NEW files sharing a basename collide the moment they are
    written, not only once they commit. check_paths gates on gitdate.is_new, so against the
    pre-fix (untracked -> not new) neither is flagged and this fails."""
    monkeypatch.delenv("SERENDA_LAWCHECK_NEW", raising=False)
    _repo_with_one_commit(root=tmp_path)
    (tmp_path / "a").mkdir()
    (tmp_path / "b").mkdir()
    first = tmp_path / "a" / "helper.py"
    second = tmp_path / "b" / "helper.py"
    first.write_text("Y = 2\n", encoding="utf-8")
    second.write_text("Z = 3\n", encoding="utf-8")
    vs = check_m006.check_paths(paths=[str(first), str(second)])
    assert {v.path for v in vs} == {str(first), str(second)}, vs
    assert all(v.law == "M006" for v in vs), vs


# ---- gitdate/baseline inside a worktree's pre-commit hook (finding #0369) -------
# git exports its repository-local variables to hooks. Measured with a capturing pre-commit
# hook (git 2.42, 2026-09-15): a commit in a LINKED WORKTREE runs the hook at the work-tree top
# with an absolute GIT_DIR (the worktree's `.git/worktrees/<name>`), an absolute GIT_INDEX_FILE
# and an empty GIT_PREFIX. With that GIT_DIR inherited, `git -C <file dir>` took the file's own
# directory as the work-tree top, so every committed module below the root read as NEW and the
# hook enforced M008/M006 on modules they grandfather. The fixture reproduces that environment;
# the module sits one directory down because at the root the -C anchor and the exported work
# tree coincide and the defect cannot show.

def _worktree_hook_fixture(*, root: Path, monkeypatch, source: str, date: str) -> Path:
    """`pkg/old.py` committed with *source* on *date*, checked out in a linked worktree, with
    the cwd and environment git gives that worktree's pre-commit hook. Returns the work-tree top."""
    main = root / "main"
    (main / "pkg").mkdir(parents=True)
    _git("init", "-q", cwd=main)
    (main / "pkg" / "old.py").write_text(source, encoding="utf-8")
    _git("add", "pkg/old.py", cwd=main)
    _git("commit", "-q", "-m", "add", cwd=main, date=date)
    tree = root / "wt"
    _git("worktree", "add", "-q", str(tree), cwd=main)
    git_dir = (main / ".git" / "worktrees" / tree.name).resolve()
    assert git_dir.is_dir(), f"git did not create the worktree admin dir {git_dir}"
    monkeypatch.chdir(tree)
    monkeypatch.setenv("GIT_DIR", git_dir.as_posix())
    monkeypatch.setenv("GIT_INDEX_FILE", (git_dir / "index").as_posix())
    monkeypatch.setenv("GIT_PREFIX", "")
    return tree


def check_worktree_hook_env_misleads_an_inherited_git_query(tmp_path, monkeypatch) -> None:
    """MUST-REJECT: the pre-#0369 add-date query is caught by this fixture, so the fixtures
    below cannot pass vacuously. Run in the INHERITED hook environment, `git -C <file dir> log
    --follow --diff-filter=A` finds no add-date for a module that is in HEAD; the same arguments
    through gitrun find its real date. If git stops honouring the exported GIT_DIR this way, the
    first assert fails and says the fixture no longer models the hook."""
    tree = _worktree_hook_fixture(root=tmp_path, monkeypatch=monkeypatch,
                                  source="X = 1\n", date=_PRE_CUTOFF_DATE)
    module = (tree / "pkg" / "old.py").resolve()
    args = ["-C", str(module.parent), "log", "--follow", "--diff-filter=A",
            "--format=%aI", "--", str(module)]
    inherited = subprocess.run(args=["git", *args], capture_output=True, text=True, check=False)
    assert inherited.stdout.strip() == "", (
        f"the inherited hook environment resolved the add-date ({inherited.stdout!r}); the "
        "fixture no longer reproduces #0369, so the checks below prove nothing")
    assert gitrun.run(args=args, text=True).stdout.strip()[:10] == _PRE_CUTOFF_DATE[:10]


def check_is_new_false_for_committed_module_under_worktree_hook_env(tmp_path, monkeypatch) -> None:
    """THE #0369 fixture: a module committed pre-cutoff is grandfathered inside a worktree's hook
    exactly as from a shell. Against the pre-fix gitdate add_date is None, the module reads as
    absent from HEAD, is_new is True -- and both asserts fail."""
    monkeypatch.delenv("SERENDA_LAWCHECK_NEW", raising=False)
    tree = _worktree_hook_fixture(root=tmp_path, monkeypatch=monkeypatch,
                                  source="X = 1\n", date=_PRE_CUTOFF_DATE)
    module = str(tree / "pkg" / "old.py")
    assert gitdate.add_date(path=module) == _PRE_CUTOFF_DATE[:10]
    assert gitdate.is_new(path=module) is False


def check_is_new_true_for_module_absent_from_head_under_worktree_hook_env(
        tmp_path, monkeypatch) -> None:
    """The falsifying partner: clearing the hook's variables must not make the gate fail OPEN.
    A module written in the worktree but absent from HEAD is still NEW inside the hook (#0279);
    a change that merely stopped git answering would grandfather it and fail here."""
    monkeypatch.delenv("SERENDA_LAWCHECK_NEW", raising=False)
    tree = _worktree_hook_fixture(root=tmp_path, monkeypatch=monkeypatch,
                                  source="X = 1\n", date=_PRE_CUTOFF_DATE)
    fresh = tree / "pkg" / "fresh.py"
    fresh.write_text("Y = 2\n", encoding="utf-8")
    assert gitdate.is_new(path=str(fresh)) is True


def check_new_only_grandfathers_a_committed_module_under_worktree_hook_env(
        tmp_path, monkeypatch) -> None:
    """The finding's repro in miniature, through the hook's own call: `lint_paths(new_only=True)`
    from the work-tree top on a repo-relative path. `pkg/old.py` was committed pre-cutoff already
    over M008's module cap, and the change grows it; M008 is not retroactive, so nothing is new.
    Pre-fix, the file AND its HEAD baseline read as NEW, 82 -> 84 is a worsened violation, and
    the hook refused the commit."""
    monkeypatch.delenv("SERENDA_LAWCHECK_NEW", raising=False)
    tree = _worktree_hook_fixture(root=tmp_path, monkeypatch=monkeypatch,
                                  source=_module_of(statements=82), date=_PRE_CUTOFF_DATE)
    (tree / "pkg" / "old.py").write_text(_module_of(statements=84), encoding="utf-8")
    assert lawcheck_run.lint_paths(paths=["pkg/old.py"], new_only=True, root=".") == []


def check_new_only_still_reports_a_post_cutoff_module_under_worktree_hook_env(
        tmp_path, monkeypatch) -> None:
    """REJECT partner of the test above: the same growth in a module committed AFTER the cutoff
    is still a new M008 violation inside the hook, so the fix cannot be a blanket exemption."""
    monkeypatch.delenv("SERENDA_LAWCHECK_NEW", raising=False)
    tree = _worktree_hook_fixture(root=tmp_path, monkeypatch=monkeypatch,
                                  source=_module_of(statements=82), date=_POST_CUTOFF_DATE)
    (tree / "pkg" / "old.py").write_text(_module_of(statements=84), encoding="utf-8")
    found = lawcheck_run.lint_paths(paths=["pkg/old.py"], new_only=True, root=".")
    assert [v.law for v in found] == ["M008"], found
    assert "84 statements" in found[0].message, found


def check_discovery_env_clears_git_local_variables_only(monkeypatch) -> None:
    """gitrun clears the names git itself calls repository-local -- GIT_COMMON_DIR and
    GIT_OBJECT_DIRECTORY included, not just the four a hook was seen to export -- and nothing
    else: GIT_EDITOR is not repository-local and must survive, or a blanket `GIT_*` strip would
    pass for the fix."""
    local = ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_PREFIX",
             "GIT_COMMON_DIR", "GIT_OBJECT_DIRECTORY")
    for name in local:
        monkeypatch.setenv(name, "hook-exported")
    monkeypatch.setenv("GIT_EDITOR", ":")
    env = gitrun.discovery_env()
    assert not set(local) & set(env), sorted(set(local) & set(env))
    assert env.get("GIT_EDITOR") == ":", "a non-local git variable was cleared"


def check_gitrun_refuses_a_local_env_list_without_git_dir() -> None:
    """MUST-REJECT for gitrun's guard: output that does not name GIT_DIR is not git's
    repository-local list, and clearing it would neutralise nothing."""
    with pytest.raises(AssertionError):
        gitrun.parse_local_env_vars(listed="GIT_EDITOR\nGIT_PAGER\n")
    assert "GIT_DIR" in gitrun.parse_local_env_vars(listed="GIT_WORK_TREE\nGIT_DIR\n")


# ---------------------------------------------------------------------------
# L025: no function may DERIVE an octave count and shift a pitch by it (#0229).
# ---------------------------------------------------------------------------

_THREAD_BAR_OCTAVE = '''
def _thread_bar_octave(*, fig_notes, prev_last_midi, inst_low, inst_high):
    first_midi = fig_notes[0][2]
    lo = min(m for _o, _d, m, _g in fig_notes)
    hi = max(m for _o, _d, m, _g in fig_notes)
    diff = prev_last_midi - first_midi
    k_ideal = (diff + 6) // 12
    k_min = -((lo - inst_low) // 12)
    k_max = (inst_high - hi) // 12
    k = max(k_min, min(k_max, k_ideal))
    shift = 12 * k
    return [(o, d, m + shift, g) for o, d, m, g in fig_notes]
'''


def check_l025_rejects_the_shape_that_landed() -> None:
    """THE reject fixture: `_thread_bar_octave` itself, the nine lines that violated all
    four of L025's clauses and survived seven weeks because nothing checked the law."""
    found = check_l025.check(path="src/f.py", source=_THREAD_BAR_OCTAVE)
    assert len(found) == 1, found
    assert found[0].law == "L025" and "_thread_bar_octave" in found[0].message


def check_l025_passes_ordinary_octave_arithmetic() -> None:
    """Either half alone is ordinary: folding to a pitch class, or converting a GIVEN
    octave count to semitones. Only measuring a distance in octaves and then moving by
    that many is the forbidden shape."""
    fold = "def pc(midi):\n    return midi % 12\n"
    given = "def at_octave(root, octave):\n    return root + 12 * octave\n"
    measure = "def octaves_apart(a, b):\n    return (a - b) // 12\n"
    for source in (fold, given, measure):
        assert check_l025.check(path="src/f.py", source=source) == [], source


def check_l025_is_live_against_the_real_module() -> None:
    """A checker is only worth having if it fires where the law is broken. The finding it
    was written for names `figuration_spun_bar._thread_bar_octave`, and until that function
    is deleted (the #0229 fix) this must keep reporting it -- if it stops without the
    function going away, the checker was narrowed rather than the code fixed."""
    module = Path(lawcheck_run.__file__).parents[3] / "src" / "figuration" / "figuration_spun_bar.py"
    if not module.exists():
        return
    source = module.read_text(encoding="utf-8")
    live = check_l025.check(path=str(module), source=source)
    assert bool(live) == ("def _thread_bar_octave(" in source), (
        "check_l025 and figuration_spun_bar disagree about whether the illegal "
        "octave-inference is still there")


# ---------------------------------------------------------------------------
# baseline: report only what the commit INTRODUCES (the 2026-08-05 hook fix).
#
# The defect these pin: the hook filtered FILES and called that "pre-existing violations
# never block a commit". On a merge, `git diff --cached` lists every file the OTHER parent
# changed, so 27 untouched files were linted and two of master's own violations blocked the
# commit; and a one-line docstring edit to a 102-statement module was blocked by the 102.
# ---------------------------------------------------------------------------

def _module_of(*, statements: int) -> str:
    """A module source with exactly *statements* counted logical statements."""
    return "".join(f"X{i} = {i}\n" for i in range(statements))


def _sized(*, path: str, count: int) -> Violation:
    return Violation(law="M008", path=path, line=1,
                     message=f"module has {count} statements (M008 cap 80)", magnitude=count)


def check_baseline_suppresses_what_a_parent_already_carries() -> None:
    """THE merge case: identical violation on both sides, so the commit introduced nothing."""
    already = _sized(path="m.py", count=82)
    assert baseline.introduced(staged=[already], baselines=[[already]]) == []


def check_baseline_suppresses_a_violation_present_in_EITHER_parent() -> None:
    """A merge has two parents. A violation the second parent carries is pre-existing even
    though the first parent is clean -- the merger authored neither side."""
    already = _sized(path="m.py", count=82)
    assert baseline.introduced(staged=[already], baselines=[[], [already]]) == []


def check_baseline_reports_a_worsened_size_violation() -> None:
    """REJECT fixture. Growing an already-oversized module is a NEW violation, or the
    suppression becomes a licence to inflate any file that is already over the cap."""
    found = baseline.introduced(staged=[_sized(path="m.py", count=83)],
                                baselines=[[_sized(path="m.py", count=82)]])
    assert [v.magnitude for v in found] == [83], found


def check_baseline_does_not_report_an_improved_size_violation() -> None:
    """The falsifying partner of the test above: 82 -> 81 is still over the cap but is an
    IMPROVEMENT. A plain set-difference on the message would report it and block the very
    commit that reduces the module, which is why identity excludes the count."""
    assert baseline.introduced(staged=[_sized(path="m.py", count=81)],
                               baselines=[[_sized(path="m.py", count=82)]]) == []


def check_baseline_reports_an_added_occurrence_of_a_categorical_law() -> None:
    """REJECT fixture. Categorical laws carry no magnitude, so a second `try` in a file that
    already had one is caught by COUNT. Without the count test one pre-existing violation
    would exempt every later one in the same file."""
    one = Violation(law="L001", path="m.py", line=3, message="unjustified try (L001)")
    two = Violation(law="L001", path="m.py", line=9, message="unjustified try (L001)")
    found = baseline.introduced(staged=[one, two], baselines=[[one]])
    assert [v.line for v in found] == [9], found


def check_baseline_keeps_two_functions_over_the_cap_distinct() -> None:
    """Identity is (law, path, scope). Two oversized functions in one file are two
    violations, so fixing one must not suppress the other, and adding a second must not be
    hidden by the first."""
    big = Violation(law="M008", path="m.py", line=1, message="f", scope="f", magnitude=31)
    other = Violation(law="M008", path="m.py", line=40, message="g", scope="g", magnitude=31)
    found = baseline.introduced(staged=[big, other], baselines=[[big]])
    assert [v.scope for v in found] == ["g"], found


def check_baseline_reports_everything_when_there_is_no_parent() -> None:
    """A brand-new file has no baseline, so all of its violations are new."""
    fresh = _sized(path="new.py", count=99)
    assert baseline.introduced(staged=[fresh], baselines=[]) == [fresh]


def _repo_with_oversized_module(*, root: Path) -> Path:
    """A git repo whose committed `big.py` is already 82 statements -- over M008's cap."""
    _git("init", "-q", cwd=root)
    module = root / "big.py"
    module.write_text(_module_of(statements=82), encoding="utf-8")
    _git("add", "big.py", cwd=root)
    _git("commit", "-q", "-m", "add", cwd=root, date=_POST_CUTOFF_DATE)
    return module


def check_lint_paths_new_only_suppresses_an_inherited_violation(tmp_path, monkeypatch) -> None:
    """End-to-end, and the exact shape that blocked the A5/A6 integration: the file is over
    the cap in the parent, this commit only adds a COMMENT, so the commit introduces nothing.
    Without --new-only the same call reports it -- which is asserted here too, so the test
    fails if the flag ever stops doing anything."""
    monkeypatch.delenv("SERENDA_LAWCHECK_NEW", raising=False)
    module = _repo_with_oversized_module(root=tmp_path)
    module.write_text("# a docstring correction\n" + _module_of(statements=82), encoding="utf-8")
    assert lawcheck_run.lint_paths(paths=[str(module)]) != []
    assert lawcheck_run.lint_paths(
        paths=[str(module)], new_only=True, root=str(tmp_path)) == []


def check_lint_paths_new_only_still_reports_a_worsened_module(tmp_path, monkeypatch) -> None:
    """REJECT fixture end-to-end: the same inherited violation, but this commit ADDS a
    statement. Suppression must not extend to making it worse."""
    monkeypatch.delenv("SERENDA_LAWCHECK_NEW", raising=False)
    module = _repo_with_oversized_module(root=tmp_path)
    module.write_text(_module_of(statements=84), encoding="utf-8")
    found = lawcheck_run.lint_paths(
        paths=[str(module)], new_only=True, root=str(tmp_path))
    assert [v.law for v in found] == ["M008"], found
    assert "84 statements" in found[0].message, found


def check_baseline_revisions_include_merge_head_while_merging(tmp_path) -> None:
    """`MERGE_HEAD` is what makes the merge case work, so its detection is pinned. The repo
    is left mid-conflict on a .txt file, which is the state a real blocked merge is in."""
    _git("init", "-q", cwd=tmp_path)
    (tmp_path / "note.txt").write_text("base\n", encoding="utf-8")
    _git("add", "note.txt", cwd=tmp_path)
    _git("commit", "-q", "-m", "base", cwd=tmp_path, date=_POST_CUTOFF_DATE)
    assert baseline.revisions(root=str(tmp_path)) == ["HEAD"]
    _git("checkout", "-q", "-b", "other", cwd=tmp_path)
    (tmp_path / "note.txt").write_text("theirs\n", encoding="utf-8")
    _git("commit", "-q", "-a", "-m", "theirs", cwd=tmp_path, date=_POST_CUTOFF_DATE)
    _git("checkout", "-q", "-", cwd=tmp_path)
    (tmp_path / "note.txt").write_text("ours\n", encoding="utf-8")
    _git("commit", "-q", "-a", "-m", "ours", cwd=tmp_path, date=_POST_CUTOFF_DATE)
    subprocess.run(args=["git", "merge", "other"], cwd=str(tmp_path), capture_output=True)
    assert baseline.revisions(root=str(tmp_path)) == ["HEAD", "MERGE_HEAD"]


def check_every_per_file_checker_is_wired() -> None:
    """A checker that exists but is not in `_CHECKERS` is SILENT, which reads as coverage
    while proving nothing -- exactly how check_l025 rejected `_thread_bar_octave` from the
    day it was written while every lawcheck run reported clean.

    The expected set is derived from the directory rather than listed here, so writing a
    new checker and forgetting to wire it fails immediately.
    """
    import importlib

    wired = {fn.__module__ for fn in lawcheck_run._CHECKERS}
    on_disk: set[str] = set()
    for path in sorted(Path(lawcheck_run.__file__).parent.glob("check_*.py")):
        module = importlib.import_module(path.stem)
        # A CROSS-FILE checker (M006's duplicate-basename scan) exposes `check_paths` and is
        # run by `lint_paths` over the whole governed set rather than per file. It is wired,
        # just elsewhere -- and this guard caught it on its first run, which is the guard
        # working rather than a special case being carved out for it.
        if hasattr(module, "check_paths"):
            assert path.stem not in wired, (
                f"{path.stem} is cross-file and must not also be in _CHECKERS")
            continue
        if hasattr(module, "check"):
            on_disk.add(path.stem)
    assert on_disk == wired, (
        f"per-file checkers on disk but not wired into lawcheck_run._CHECKERS: "
        f"{sorted(on_disk - wired)}; wired but absent: {sorted(wired - on_disk)}")


# ---- L028: no arithmetic across disjoint units ------------------------------
# The 23 reject fixtures of spec S3.7 and the 14 pass fixtures of S3.8. Each reject
# fixture asserts the rule id the checker REPORTS -- the first match in S3.4's table
# order -- so a wrong attribution is a failing test, not a comment. Per S3.7's STOP
# RULE, a disagreement between checker and fixture is a stop, never a rewrite.
#
# Every reject fixture is a real site QUOTED VERBATIM, with one declared exception
# (the b2 row, CONSTRUCTED). A paraphrase is not a fixture: the first revision of this
# block paraphrased two real sites, substituted names of a different unit, and made
# both rows unwitnessable while agreeing with a broken rule.

def _l028_ids(src: str) -> list[str]:
    """The reported rule ids, in order, for one source string."""
    return [v.message.split(":")[0] for v in check_l028.check(path="x.py", source=src)]


def check_l028_rejects_time_over_count() -> None:
    assert _l028_ids("x = bar_length / figure_note_count\n") == ["L028a"]


def check_l028_rejects_density_times_beats() -> None:
    assert _l028_ids("count = round(density * beats)\n") == ["L028a"]


def check_l028_rejects_density_driving_tempo() -> None:
    src = "raw = (reference_notes_per_bar - notes_per_bar_mid) * density_bpm_per_note\n"
    assert _l028_ids(src) == ["L028a"]


def check_l028_rejects_relief_modulus() -> None:
    assert _l028_ids("if bar % relief_period != 0:\n    pass\n") == ["L028a"]


def check_l028_rejects_shape_cycle_subscript() -> None:
    src = "shape = peer_shape_cycle[bar_index % len(peer_shape_cycle)]\n"
    assert _l028_ids(src) == ["L028b1"]


def check_l028_rejects_form_by_seed_modulus() -> None:
    assert _l028_ids("form = prelude_forms[seed % len(prelude_forms)]\n") == ["L028b1"]


def check_l028_rejects_variant_modulus() -> None:
    assert _l028_ids("ctype = allowed[variant % len(allowed)]\n") == ["L028b1"]


def check_l028_rejects_a_table_lookup_on_a_bar_clock() -> None:
    """`canon/canon_cells.py:55`, quoted verbatim. `(bar - 1)` carries unit `time` AND
    role `index` and propagates both; `len(...)` is unit `none`, so b1 fires and b2 is
    never asked (S3.4 on the subsumption)."""
    assert _l028_ids("cell = cells[((bar - 1) + cycle) % len(cells)]\n") == ["L028b1"]


def check_l028_rejects_a_bar_clock_indexing_a_cell_table() -> None:
    """The fixture that reaches b2, and CONSTRUCTED -- b2 fires zero times across `src/`
    and S3.7 declares it. `phrase_bars` is unit `time`, so b1's right-operand test
    declines; a does not fire because `bar_index` is unit `none`; the subscript position
    is all that is left."""
    assert _l028_ids("cell = cells[bar_index % phrase_bars]\n") == ["L028b2"]


def check_l028_rejects_slot_modulus_in_a_test() -> None:
    """The fixture that reaches b3: `i` is deliberately absent from the index span."""
    assert _l028_ids("xs = [i for i in range(slots) if i % 8 in shape]\n") == ["L028b3"]


def check_l028_rejects_an_unclassified_parity_clock() -> None:
    assert _l028_ids("if repeat % 2 == 0:\n    pass\n") == ["L028b3"]


def check_l028_rejects_siciliano_clock() -> None:
    assert _l028_ids("if (abs_bar + 1) % 4 == 0:\n    pass\n") == ["L028b1"]


def check_l028_rejects_press_bar_fraction() -> None:
    assert _l028_ids("press_bar = round(total_bars * 0.65)\n") == ["L028c1"]


def check_l028_rejects_named_fraction_of_total() -> None:
    assert _l028_ids("first = total_span * first_area_fraction\n") == ["L028c1"]


def check_l028_rejects_coda_fraction() -> None:
    assert _l028_ids("coda = round(body_end * 0.18)\n") == ["L028c1"]


def check_l028_rejects_budget_division() -> None:
    assert _l028_ids("budget = total_bars // cadence_budget_bars_per\n") == ["L028c2"]


def check_l028_rejects_arc_position() -> None:
    """R1's named construction (S3.4), in its minimal form."""
    assert _l028_ids("arc_pos = bar_index / total_bars\n") == ["L028c3"]


def check_l028_rejects_arc_position_past_the_climax() -> None:
    """`planner/arc_planner.py:146`, quoted verbatim -- the ONLY c3 site in `src/`, and
    it needs both S3.3 repairs to be seen at all: the left operand propagates role
    `index` from `bar` (independent propagation), and `_CLAMP_CALLS` lets the right
    reach `total_bars` through the `max`. a declines because both sides are unit `time`."""
    src = "frac = (bar - climax_bar) / max(1, total_bars - climax_bar)\n"
    assert _l028_ids(src) == ["L028c3"]


def check_l028_rejects_arc_position_via_a_fraction_call() -> None:
    """The fixture that reaches c4: `figuration/figuration_arpeggio_voicing.py:267` and
    `figuration/figuration_pedal_scale.py:68`, quoted verbatim. The first argument
    propagates role `index` from `bar`, and `_CLAMP_CALLS` lets the second reach
    `spec.bars` through the `max`."""
    src = "arc_pos = Fraction(bar - spec.start_bar, max(1, spec.bars - 1))\n"
    assert _l028_ids(src) == ["L028c4"]


def check_l028_rejects_an_augmented_scaling() -> None:
    """The fixture that proves AugAssign is walked."""
    assert _l028_ids("bar_length *= 0.65\n") == ["L028d"]


def check_l028_rejects_a_period_over_a_ratio() -> None:
    assert _l028_ids("swap = period / 2.27\n") == ["L028d"]


def check_l028_rejects_a_duration_over_a_ratio() -> None:
    assert _l028_ids("step = bar_length * 0.65\n") == ["L028d"]


def check_l028_rejects_a_bare_marker_with_no_reason() -> None:
    """A marker with no reason is a silent bypass."""
    src = "x = bar_length / figure_note_count  # lawcheck: L028\n"
    assert _l028_ids(src) == ["L028a"]


def check_l028_passes_bar_from_onset() -> None:
    assert _l028_ids("bar_number = int(onset // bar_length) + 1\n") == []


def check_l028_passes_tick_conversion() -> None:
    assert _l028_ids("ticks = duration * 4 * ticks_per_quarter\n") == []


def check_l028_passes_bar_length_from_metre() -> None:
    assert _l028_ids("bl = Fraction(metre[0], metre[1]) * 4\n") == []


def check_l028_passes_template_duration() -> None:
    assert _l028_ids("duration_beats = Fraction(template_string) * bar_length\n") == []


def check_l028_passes_onset_from_bar() -> None:
    assert _l028_ids("onset = (bar - 1) * bar_length + beat_offset\n") == []


def check_l028_passes_max_attacks() -> None:
    """`rhythm_budget.py:90`, the body of `_max_attacks` -- a feasibility bound."""
    assert _l028_ids("n = bar_length / min_duration\n") == []


def check_l028_passes_fraction_parts() -> None:
    assert _l028_ids("floor_n = n.numerator // n.denominator\n") == []


def check_l028_passes_metrical_position_test() -> None:
    assert _l028_ids("if onset % bar_length == 0:\n    pass\n") == []


def check_l028_passes_a_pitch_class_wrap() -> None:
    """The fixture that keeps L028 off the theory layer."""
    assert _l028_ids("pc = pcs[(root + interval) % 12]\n") == []


def check_l028_passes_a_degree_wrap_in_a_test() -> None:
    """b3 fires on the literal 7, so a legitimate wrap declares itself."""
    src = ("if (degree - 1) % 7 == 0:  # lawcheck: L028 diatonic degrees wrap at 7; "
           "this is a pitch-class identity, not a bar clock\n    pass\n")
    assert _l028_ids(src) == []


def check_l028_passes_a_list_position_parity() -> None:
    """The honest statement of b3's breadth: a net, and legitimate catches declare
    themselves (`src/theory/rhythm_order.py:23`)."""
    src = "if i % 2 == 0:  # lawcheck: L028 a list position, not a bar clock\n    pass\n"
    assert _l028_ids(src) == []


def check_l028_passes_a_justified_site() -> None:
    src = ("x = bar_length / figure_note_count"
           "  # lawcheck: L028 the corpus reads the IOI this way\n")
    assert _l028_ids(src) == []


def check_l028_passes_a_justified_multiline_expression() -> None:
    """The S3.5 anchor spans [node.lineno, node.end_lineno]; this fixture fails under
    a `node.lineno`-only read, because the marker sits on the OPERATOR's line."""
    src = (
        "x = (\n"
        "    bar_length\n"
        "    / figure_note_count  # lawcheck: L028 the corpus reads the IOI this way\n"
        ")\n"
    )
    assert _l028_ids(src) == []


def check_l028_exempts_test_code() -> None:
    """L028 does not govern test code (operator ruling 2026-08-13), the exemption M008 already
    carries. Falsifiable: the SAME cross-unit site fires on a `src/` path and is silent on the
    two test paths -- the `tests/` directory (incl. a support module carrying no `_test` in its
    name) and a `*_test.py` file living beside the code it checks. Drop the `pathroot.is_test`
    gate and the two test paths start reporting."""
    src = "x = bar_length / figure_note_count\n"
    assert [v.law for v in check_l028.check(path="src/foo.py", source=src)] == ["L028"]
    assert check_l028.check(path="tests/fixtures.py", source=src) == []
    assert check_l028.check(path="workflow/tools/lawcheck/foo_test.py", source=src) == []


def check_l028_justification_does_not_leak_to_the_next_statement() -> None:
    """The marker is scoped to its own expression's line span."""
    src = (
        "a = bar_length / figure_note_count  # lawcheck: L028 the corpus reads it so\n"
        "b = bar_length / figure_note_count\n"
    )
    assert _l028_ids(src) == ["L028a"]
