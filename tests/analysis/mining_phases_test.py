"""Phases 9-12 mine into `data/mined/<slice>/`, and never into `data/grammars/`.

Two operator rulings shaped this file, and both replaced a MECHANISM with its absence.

**One directory** (2026-08-02): *"all data input and output by the analysis pipeline must
live together in data/mined/[slice]. src/analysis may not contain any data that changes at
each mining run."* `src/analysis/runs/` is gone; a slice's digests and its mined grammars sit
together, committed, because they are one claim about one corpus generation and separating
them is how half of it goes stale unnoticed.

**The slice is the category** (same day): `classify()` sorted every piece into one of five
PRELUDE types by an if-chain over device presence. Closed (no sixth bucket without editing
Python), total (`figural` was the else-branch), order-dependent (a piece with both D.imitate
and D.solo took whichever line the cascade tested first). Fifteen inventions, selected BY
catalogue genre, came out wearing prelude labels in files that would have overwritten the
prelude-mined ones by name. Now: one grammar per slice, named and stamped for it.

`data/grammars/` is the thing the mine must never touch -- what composition EXECUTES at
runtime, as against the evidence mined here. That was once protected by an AST guard against
calling `build_grammars` without `out_dir`; the default it guarded is DELETED, so the guard
is gone too. A default you cannot forget beats a check that catches forgetting it.

The end-to-end check is corpus-gated like the rest of this package (absent DBs are the
worktree case, not a fault). It asserts the positive -- one directory holding both the mined
artefacts and the agent-step digests, dated by provenance -- and the negative, that
`data/grammars/` is byte-identical afterwards, in one pass, because either alone is satisfied
by a mine that silently did nothing.
"""
from __future__ import annotations

import hashlib
import inspect
import json
from pathlib import Path

import pytest

import analysis.device.extract_type_grammars as _MINE
import tools.analysis.analysis_engine as _ENGINE
from analysis.io.selection import Slice

# What the mine must never write into: the grammars composition EXECUTES at runtime.
_COMPOSED_GRAMMARS = Path(_MINE.__file__).resolve().parents[3] / "data" / "grammars"

_ENGINE_PATH = Path(_ENGINE.__file__).resolve()

# The mining phases the operator ruled belong in the pipeline, in the order they must run:
# decorate writes phase 11's input, both grammar mines read phase 6's discovery, and the cell
# mine (12, added 2026-08-04 with the cell-law rescope) reads the corpus note surface directly.
_EXPECTED_TAIL = ((9, "decorate"), (10, "grammar"), (11, "figure"), (12, "cells"))


def _tree_digest(root: Path) -> dict[str, str]:
    """{relative path: sha256} for every file under `root` -- the untouched-ness probe."""
    assert root.is_dir(), f"expected a directory to fingerprint at {root}"
    return {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(root.rglob("*")) if p.is_file()}


class CheckMiningPhasesAreWired:

    def check_the_mining_phases_run_after_the_payload(self) -> None:
        tail = tuple((p.number, p.name) for p in _ENGINE.PHASES[-len(_EXPECTED_TAIL):])
        assert tail == _EXPECTED_TAIL, (
            f"the mining legs must be the last {len(_EXPECTED_TAIL)} phases, in this "
            f"order: {_EXPECTED_TAIL}; got {tail}")

    def check_phase_numbers_never_decrease(self) -> None:
        numbers = [p.number for p in _ENGINE.PHASES]
        assert numbers == sorted(numbers), f"phases out of order: {numbers}"

    def check_the_mine_has_no_default_output_path(self) -> None:
        """The hazard is DELETED, not guarded -- which is why the old AST guard is gone.

        `build_grammars` used to take `out_dir` from `_DEFAULT_OUT_DIR`, pointing at
        `data/grammars/device_schedule/` -- the grammars composition executes at runtime --
        so a caller who forgot one keyword overwrote the composer. An AST check stood here
        to catch that call. A default you cannot forget is better than a check that catches
        forgetting it, so the default was removed and the check with it.
        """
        assert not hasattr(_MINE, "_DEFAULT_OUT_DIR"), (
            "extract_type_grammars grew a default output path again. It points at the "
            "grammars composition runs on; a mine must be told where to write.")
        params = inspect.signature(_MINE.build_grammar).parameters
        for required in ("out_dir", "slice_name"):
            assert params[required].default is inspect.Parameter.empty, (
                f"build_grammar.{required} acquired a default; both must be supplied by the "
                f"caller -- the out-dir because forgetting it once overwrote composed music, "
                f"the slice name because a grammar is named for the slice it was mined from")

    def check_every_composer_side_mine_argument_comes_from_mine_inputs(self) -> None:
        """`build_grammar` is fed from TWO sources: the slice/IO arguments each entry point
        names for itself, and the COMPOSER's, which only `mine_inputs()` knows (the authored
        base spans and the reserved opening head -- nothing under src/analysis may import
        either package). There are two entry points, so a composer-side argument added at one
        of them half-lands: that is exactly what `base_spans`/`reserved_bars` did, reaching
        `extract_type_grammars_cli` and not phase 10, which broke every full analysis run.

        Falsifiable: any required parameter of `build_grammar` that is neither an IO argument
        nor supplied by `mine_inputs()` fails here, whichever entry point its author remembered.
        """
        from composition_model.device_schedule_geometry import mine_inputs
        io_args = {"discovery", "corpus_dir", "db", "out_dir", "slice_name"}
        required = {n for n, p in inspect.signature(_MINE.build_grammar).parameters.items()
                    if p.default is inspect.Parameter.empty}
        assert required - io_args == set(mine_inputs()), (
            f"build_grammar's composer-side arguments are {sorted(required - io_args)} but "
            f"mine_inputs() supplies {sorted(mine_inputs())}. Add it to mine_inputs, which both "
            f"entry points splat, rather than to one call site.")

    def check_the_classifier_is_gone(self) -> None:
        """The slice is the category (operator ruling 2026-08-02).

        `classify()` sorted every piece into one of five PRELUDE types by an if-chain over
        device presence: closed (no sixth bucket without editing Python), total (`figural`
        was the else-branch), and order-dependent (a piece with both D.imitate and D.solo
        took whichever line came first). A slice selected by catalogue genre came out
        wearing another genre's labels, and its files collided by name with that genre's.
        """
        for gone in ("classify", "_TYPE_DEFAULT_R"):
            assert not hasattr(_MINE, gone), (
                f"{gone} is back: the five-type cascade sorts Bach into five buckets and "
                f"cannot name a sixth. Mine per SLICE and let the workflows discover "
                f"sub-families with evidence.")


class CheckOneDirectoryHoldsTheSlicesData:

    def check_one_dir_holds_everything_and_data_grammars_is_untouched(
            self, canonical_db: str, tmp_path: Path) -> None:
        """Operator ruling: ALL of a slice's data -- in and out -- lives in ONE directory.

        `out_dir` is redirected at `tmp_path`, which is also what keeps this test out of the
        repo. There is no separate override to remember any more: the run directory and the
        mined directory were collapsed into one when the ruling landed, so redirecting the
        single path redirects everything.
        """
        before = _tree_digest(_COMPOSED_GRAMMARS)
        assert before, f"nothing under {_COMPOSED_GRAMMARS} to protect -- the test is blind"

        mined = tmp_path / "mined" / "mining_phases_test"
        results = _ENGINE.run_engine(
            Slice(name="mining_phases_test", genre="invention", limit=2),
            canonical_db, str(mined))

        reports = {(p.number, p.name): r for p, r, _ in results}
        assert reports[(9, "decorate")]["pieces"] > 0, "phase 9 decorated nothing"
        assert reports[(10, "grammar")]["types"], "phase 10 mined no grammar"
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
        assert _tree_digest(_COMPOSED_GRAMMARS) == before, (
            f"a mining phase wrote into {_COMPOSED_GRAMMARS} -- that directory is what "
            f"composition runs on at runtime, and a run must never touch it")
