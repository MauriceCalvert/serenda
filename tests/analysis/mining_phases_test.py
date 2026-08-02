"""Phases 9-11 run the mining legs, and write into `data/mined/<slice>/` -- never `data/grammars/`.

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

Operator ruling 2026-08-02 then gave the artefacts a PERMANENT home and, a step later,
collapsed the last split: *"all data input and output by the analysis pipeline must live
together in data/mined/[slice]. src/analysis may not contain any data that changes at each
mining run."* So `src/analysis/runs/` is gone and there is ONE directory per slice, committed
-- a mined grammar is weeks of corpus work, not scratch a worktree prune deletes, and the
digests that produced it are the same claim about the same corpus generation.

`data/grammars/` is the thing it must never touch: that is what composition EXECUTES at
runtime, and this is evidence.

The end-to-end check is corpus-gated like the rest of this package (absent DBs are the
worktree case, not a fault). It asserts the positive -- one directory holding both the mined
artefacts and the agent-step digests, dated by provenance -- and the negative, that
`data/grammars/` is byte-identical afterwards, in one pass, because either alone is satisfied
by a mine that silently did nothing.
"""
from __future__ import annotations

import ast
import json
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
            f"path under data/mined/<slice>/.")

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


class CheckOneDirectoryHoldsTheSlicesData:

    def check_one_dir_holds_everything_and_data_grammars_is_untouched(
            self, canonical_db: str, tmp_path: Path) -> None:
        """Operator ruling: ALL of a slice's data -- in and out -- lives in ONE directory.

        `out_dir` is redirected at `tmp_path`, which is also what keeps this test out of the
        repo. There is no separate override to remember any more: the run directory and the
        mined directory were collapsed into one when the ruling landed, so redirecting the
        single path redirects everything.
        """
        before = _tree_digest(_DEFAULT_OUT_DIR)
        assert before, f"nothing under {_DEFAULT_OUT_DIR} to protect -- the test is blind"

        mined = tmp_path / "mined" / "mining_phases_test"
        results = _ENGINE.run_engine(
            Slice(name="mining_phases_test", genre="invention", limit=2),
            canonical_db, str(mined))

        reports = {(p.number, p.name): r for p, r, _ in results}
        assert reports[(9, "decorate")]["pieces"] > 0, "phase 9 decorated nothing"
        assert reports[(10, "grammar")]["types"], "phase 10 mined no type grammar"
        assert reports[(11, "figure")]["figures"] > 0, "phase 11 mined no figure"

        # POSITIVE: the mined artefacts AND the agent-step digests share one directory, dated
        # by provenance. Asserting BOTH kinds is the ruling under test -- data in and data
        # out, together -- and it is what fails if a second directory reappears.
        for produced in ("decorated", "grammars", "grammar.json", "detected_raw.json",
                         "figure_recipes.yaml", "gesture_grammar.yaml", "provenance.json",
                         "piece", "form", "tier2", "features.json", "args.json", "run.json"):
            assert (mined / produced).exists(), (
                f"slice artefact {produced!r} is missing from {mined}")

        # The stamp is what makes the home permanent rather than merely durable: ids do not
        # survive a corpus rebuild, so an undated mined set cannot be read later.
        provenance = json.loads((mined / "provenance.json").read_text(encoding="utf-8"))
        assert provenance["slice"]["genre"] == "invention", "provenance lost the slice QUERY"
        assert provenance["corpus"]["derivations"], "provenance carries no corpus stamp"

        # NEGATIVE: and the composer's grammars did not move a byte.
        assert _tree_digest(_DEFAULT_OUT_DIR) == before, (
            f"a mining phase wrote into {_DEFAULT_OUT_DIR} -- that directory is what "
            f"composition runs on at runtime, and a run must never touch it")
