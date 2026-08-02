"""Phases 9-11 run the mining legs, and write ONLY into the run directory.

The grammar- and figure-mining legs sat unwired for months behind a stated reason that was
wrong on its facts. It said re-mining would silently revert hand-edited work; it would not
-- `extract_type_grammars` writes `out_dir / f"{type}.yaml"` and the hand-edit was to
`base_recipes.yaml`, which that expression never names. The actual obstacle was
`_DEFAULT_OUT_DIR`: a DEFAULT ARGUMENT pointing at `data/grammars/device_schedule/`, the five
grammars composition runs on at runtime. Nothing about the code was frozen. A caller that
passes `out_dir` mines safely, and a caller that forgets overwrites the composer.

So the invariant worth a test is not "does the mine work" -- phase 11 reports its own
coverage -- but **where it writes**. `check_the_engine_never_names_the_composed_grammar_dir`
is the regression guard: it fails the moment someone calls `build_grammars` without
`out_dir`, which is the one mistake that reaches composed music.

The end-to-end check is corpus-gated like the rest of this package (absent DBs are the
worktree case, not a fault). It asserts the positive (the run directory fills) and the
negative (`data/` is byte-identical afterwards) in one pass, because either alone is
satisfiable by a mine that silently did nothing.
"""
from __future__ import annotations

import ast
import hashlib
from pathlib import Path

import pytest

import tools.analysis.analysis_engine as _ENGINE
from analysis.device.extract_type_grammars import _DEFAULT_OUT_DIR
from analysis.io.selection import Slice

_ENGINE_PATH = Path(_ENGINE.__file__).resolve()

# The three phases the operator ruled belong in the pipeline, in the order they must run:
# decorate writes phase 11's input, and both mines read phase 6's discovery.
_EXPECTED_TAIL = ((9, "decorate"), (10, "grammar"), (11, "figure"))


def _calls_without_out_dir(source: str) -> list[int]:
    """Line numbers of every `build_grammars(...)` call that omits `out_dir`."""
    return [node.lineno for node in ast.walk(ast.parse(source))
            if isinstance(node, ast.Call)
            and _called_name(node.func) == "build_grammars"
            and "out_dir" not in {kw.arg for kw in node.keywords}]


def _called_name(func: ast.expr) -> str:
    """`f(...)` -> 'f'; `mod.f(...)` -> 'f'; anything else -> ''."""
    if isinstance(func, ast.Name):
        return func.id
    if isinstance(func, ast.Attribute):
        return func.attr
    return ""


def _tree_digest(root: Path) -> dict[str, str]:
    """{relative path: sha256} for every file under `root` -- the untouched-ness probe."""
    assert root.is_dir(), f"expected a directory to fingerprint at {root}"
    return {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(root.rglob("*")) if p.is_file()}


class CheckMiningPhasesAreWired:

    def check_the_mining_phases_run_after_the_payload(self) -> None:
        tail = tuple((p.number, p.name) for p in _ENGINE.PHASES[-3:])
        assert tail == _EXPECTED_TAIL, (
            f"the mining legs must be the last three phases, in this order: "
            f"{_EXPECTED_TAIL}; got {tail}")

    def check_phase_numbers_never_decrease(self) -> None:
        numbers = [p.number for p in _ENGINE.PHASES]
        assert numbers == sorted(numbers), f"phases out of order: {numbers}"

    def check_every_build_grammars_call_passes_out_dir(self) -> None:
        """THE regression guard: the one mistake that reaches composed music.

        `build_grammars(out_dir=...)` is keyword-only, so omitting it is SILENT -- it takes
        `_DEFAULT_OUT_DIR` and overwrites the five grammars the composer runs on at runtime.

        Read the source as a SYNTAX TREE, not as text. The first version of this check
        grepped for the constant's name and failed on the FLAGS comment that explains why
        the constant is dangerous -- a check that cannot tell a call from a comment reports
        prose as a defect and would be silenced by deleting the explanation.
        """
        naked = _calls_without_out_dir(_ENGINE_PATH.read_text(encoding="utf-8"))
        assert naked == [], (
            f"build_grammars called without out_dir at line(s) {naked} of {_ENGINE_PATH.name} "
            f"-- it then writes {_DEFAULT_OUT_DIR}, the grammars composition runs on. Pass a "
            f"path under the run directory.")

    def check_the_guard_rejects_a_naked_call(self) -> None:
        """Falsifiability: the guard must fail on the call it exists to prevent (E008)."""
        assert _calls_without_out_dir(
            "build_grammars(discovery=d, corpus_dir=c, db=x)") == [1], "naked call accepted"
        assert _calls_without_out_dir(
            "build_grammars(discovery=d, corpus_dir=c, db=x, out_dir=o)") == [], \
            "a correct call was reported as naked"
        assert _calls_without_out_dir("# build_grammars(discovery=d) in a comment") == [], \
            "a comment was read as a call -- the check is scanning text, not syntax"

    def check_the_composed_grammar_dir_is_where_we_think(self) -> None:
        """Falsifier for the guard above: if this path moves, the guard guards nothing."""
        assert _DEFAULT_OUT_DIR.parts[-3:] == ("data", "grammars", "device_schedule"), (
            f"_DEFAULT_OUT_DIR moved to {_DEFAULT_OUT_DIR}; the source-scan guard in this "
            f"file is keyed to the old location and must be re-pointed")


class CheckMiningWritesOnlyIntoTheRun:

    def check_a_run_fills_the_run_dir_and_leaves_data_untouched(
            self, canonical_db: str, tmp_path: Path) -> None:
        before = _tree_digest(_DEFAULT_OUT_DIR)
        assert before, f"nothing under {_DEFAULT_OUT_DIR} to protect -- the test is blind"

        out_dir = tmp_path / "run"
        results = _ENGINE.run_engine(
            Slice(name="mining_phases_test", genre="invention", limit=2),
            canonical_db, str(out_dir))

        reports = {(p.number, p.name): r for p, r, _ in results}
        assert reports[(9, "decorate")]["pieces"] > 0, "phase 9 decorated nothing"
        assert reports[(10, "grammar")]["types"], "phase 10 mined no type grammar"
        assert reports[(11, "figure")]["figures"] > 0, "phase 11 mined no figure"

        # POSITIVE: the artefacts are in the run, not somewhere else.
        for produced in ("decorated", "grammars", "grammar.json", "figure_recipes.yaml"):
            assert (out_dir / produced).exists(), (
                f"phase 9-11 artefact {produced!r} is missing from the run dir {out_dir}")

        # NEGATIVE: and the composer's grammars did not move a byte.
        assert _tree_digest(_DEFAULT_OUT_DIR) == before, (
            f"a mining phase wrote into {_DEFAULT_OUT_DIR} -- that directory is what "
            f"composition runs on at runtime, and a run must never touch it")
