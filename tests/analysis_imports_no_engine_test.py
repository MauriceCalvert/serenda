"""The A009 boundary fixture: `src/analysis/` imports no engine package.

Moved here 2026-09-15 from `tests/roundtrip_vm_test.py`, when the VM round-trip (T5a) it shared a
file with was retired by operator ruling; the boundary outlives that harness. It is the cheapest
thing keeping the analysis harness independent of the engine.
"""
from __future__ import annotations

import pathlib
import re

# The COMPOSING engine: the packages that turn a plan into notes. This list is what
# `check_analysis_imports_no_engine_module` forbids `src/analysis/` to import.
#
# `checker` is DELIBERATELY ABSENT -- a RULED EXEMPTION, not an oversight, and it will look
# like one to anyone who has not read `analysis/proof/corpus_check.py`. Two independent
# grounds, both checked rather than assumed:
#
#   1. The checker is that module's SUBJECT, not a dependency of convenience. Its docstring:
#      "Run the engine's own hard-fault checker over a REAL corpus movement... before asking
#      why the engine does not decide as Bach did, establish that its constraint set PERMITS
#      what Bach did." You cannot measure the engine's constraint set without importing it;
#      removing the import would delete the measurement.
#   2. `src/checker/` is a LEAF -- it imports none of the packages below -- so the import
#      drags in no engine, and the coupling A009 exists to prevent (the harness breaking when
#      the engine moves) is bounded to the one thing under study.
#
# Note this fixture is STRICTER than A009's own text, which groups "renderers, checker" as
# the executor. The exemption is what keeps that strictness honest rather than absolute. No
# checker can decide whether a module is shared judgement or downstream engine, so this is a
# named review gate in the M009/M010 style: adding a package here is a ruling, not an edit.
_ENGINE_PACKAGES = (
    "realizer", "composition_model", "planner", "figuration", "driver",
    "brief", "register", "emission", "device_schedule",
)


class CheckA009Boundary:
    def check_analysis_imports_no_engine_module(self) -> None:
        """The cheapest thing keeping the harness independent of the engine: A009 is enforced
        by import DIRECTION, so a plan or a role reaches the harness only as DATA.

        `note_reader.py` states the rule in its own words -- importing an engine parser
        "would make the UPSTREAM harness depend on downstream engine code, which A009 exists
        to prevent". This fixture is what stops that eroding one convenient import at a time.
        """
        pattern = re.compile(
            rf"^\s*(?:from|import)\s+({'|'.join(_ENGINE_PACKAGES)})\b", re.M)
        offenders: list[str] = []
        for path in pathlib.Path("src/analysis").rglob("*.py"):
            for match in pattern.finditer(path.read_text(encoding="utf-8", errors="ignore")):
                offenders.append(f"{path.as_posix()}: imports {match.group(1)}")
        assert not offenders, (
            "src/analysis/ must import no engine package (A009). Offenders:\n  "
            + "\n  ".join(offenders)
            + "\nIf a plan or a role must reach the harness, it crosses as DATA -- a "
              "serialised sidecar -- exactly as #0292's provenance stamp does.")
