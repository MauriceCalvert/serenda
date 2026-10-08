"""Which suffix of the build chain is stale -- the smart build's one decision.

The corpus proves its own currency through `tDerivation`: every pass stamps
(pass, version), so comparing each pass's LATEST stamp against the version constant in the
code that would run it says exactly what a re-run must redo. The chain is ordered, so the
first stale pass decides the plan -- everything after it is rebuilt on the new input anyway:

    any INPUT changed, or unfingerprinted     ->  REBUILD (the roster, the catalogue or a
                                                   rule YAML moved under Tier 1)
    load / quantise / select stale or missing  ->  REBUILD (Tier 1 is built from scratch,
                                                   entire or not at all; the driver deletes
                                                   the file and starts over)
    decorate stale                             ->  DECORATE (phase 8, then 9 -- Tier 2's
                                                   input moved)
    interpret stale                            ->  INTERPRET (phase 9 alone; one pass, not
                                                   a re-import of 1,884 sources)
    everything matches                         ->  CURRENT (nothing to run)

The stamps used to be the WHOLE decision, and that was the blind spot #0473 named: they
record the CODE that ran, never what it ran ON. A source added to the roster, a source
edited in place, an edit to `bach_catalogue.yaml` or to any rule YAML left every version
matching, so the driver logged CURRENT over a corpus built from inputs that no longer
existed. `canonical_inputs` supplies the other half -- the roster read back out of
`tFile`/`tFileReject`, the rule files out of `tBuildInput` -- and any difference is
REBUILD, because Tier 1 reads those inputs and Tier 1 is built entire or not at all.

The plan trusts the stamps; it is not the proof. `canonical_certify` remains the mandatory
gate after every convergence, and a half-written corpus that kept its stamps fails THERE --
the driver's job is to converge versions, the gate's to prove the result.
"""
from __future__ import annotations

import sqlite3
from dataclasses import dataclass

from corpus.tools.canonical.canonical_decorate import DECORATE_PASS, DECORATE_VERSION
from corpus.tools.canonical.canonical_inputs import (INPUTS_PASS,
                                                     INPUTS_VERSION, excluded_names,
                                                     input_differences)
from corpus.tools.canonical.canonical_interpret import INTERPRET_PASS, INTERPRET_VERSION
from corpus.tools.canonical.canonical_quantise import QUANTISE_PASS, QUANTISE_VERSION
from corpus.tools.canonical.canonical_select import SELECT_PASS, SELECT_VERSION
from corpus.tools.canonical.load_pass import LOAD_PASS, LOAD_VERSION
from corpus.tools.canonical.canonical_profile import BACH, CorpusProfile
from corpus.tools.canonical.source_roots import SourceRoots

REBUILD = "rebuild"
DECORATE = "decorate"
INTERPRET = "interpret"
CURRENT = "current"


@dataclass(frozen=True)
class BuildPlan:
    action: str                  # REBUILD | DECORATE | INTERPRET | CURRENT
    reason: str                  # the stamp comparison that decided it, for the log


def latest_stamp(conn: sqlite3.Connection, pass_name: str) -> str | None:
    """The version of ``pass_name``'s most recent stamp, or None if it never ran.

    LATEST by id, not the only row: a converged DB accumulates one stamp per (pass,
    version) it has ever run at (interpret excepted -- `interpret_all` replaces its own),
    and the newest one is the code that last wrote the pass's tables."""
    row = conn.execute(
        "SELECT version FROM tDerivation WHERE pass = ? ORDER BY ID DESC LIMIT 1",
        (pass_name,)).fetchone()
    return None if row is None else str(row[0])


def build_plan(conn: sqlite3.Connection, *, roots: SourceRoots,
               profile: CorpusProfile = BACH) -> BuildPlan:
    """Compare every pass's stamp against its code version AND every input against disk.

    `roots` is not optional and has no default: a plan computed without the roster -- either
    root of it -- is the plan #0473 is about, and one that could be asked for by omitting an
    argument would be asked for."""
    has_derivation = conn.execute(
        "SELECT name FROM sqlite_master WHERE type = 'table' AND name = 'tDerivation'"
        ).fetchone()
    if has_derivation is None:
        return BuildPlan(REBUILD, "no tDerivation table: not a canonical corpus")
    stamped_inputs = latest_stamp(conn, INPUTS_PASS)
    if stamped_inputs != INPUTS_VERSION:
        return BuildPlan(REBUILD, (
            f"the input fingerprint is stamped {stamped_inputs or 'NEVER'} against code "
            f"{INPUTS_VERSION}: this corpus cannot say which catalogue and rule files it "
            f"was built from (#0473), so its currency cannot be judged and it is rebuilt"))
    changed = input_differences(conn, roots=roots, excluded=excluded_names(profile.exclusions_path),
                                profile=profile)
    if changed:
        return BuildPlan(REBUILD, (
            f"{len(changed)} build input(s) moved under the corpus: {'; '.join(changed[:3])}"
            f" -- Tier 1 reads the roster, the catalogue and the rule YAMLs, and it is "
            f"rebuilt entire or not at all"))
    for pass_name, version in ((LOAD_PASS, LOAD_VERSION), (QUANTISE_PASS, QUANTISE_VERSION),
                               (SELECT_PASS, SELECT_VERSION)):
        got = latest_stamp(conn, pass_name)
        if got != version:
            return BuildPlan(REBUILD, (
                f"Tier-1 pass '{pass_name}' stamped {got or 'NEVER'} against code "
                f"{version}: Tier 1 is rebuilt from scratch, entire or not at all"))
    got = latest_stamp(conn, DECORATE_PASS)
    if got != DECORATE_VERSION:
        return BuildPlan(DECORATE, (
            f"decoration stamped {got or 'NEVER'} against code {DECORATE_VERSION}: "
            f"phases 8 and 9 re-run (Tier 2 reads Tier 1's decoration)"))
    got = latest_stamp(conn, INTERPRET_PASS)
    if got != INTERPRET_VERSION:
        return BuildPlan(INTERPRET, (
            f"interpretation stamped {got or 'NEVER'} against code {INTERPRET_VERSION}: "
            f"phase 9 re-runs -- one pass, not a re-import"))
    return BuildPlan(CURRENT, "every pass's latest stamp matches its code version")
