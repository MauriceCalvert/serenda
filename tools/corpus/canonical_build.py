"""The canonical-corpus build driver (run via build_canonical.cmd) -- SMART and IDEMPOTENT.

Run it any time (operator ruling 2026-08-04): `converge` reads the DB's own derivation
stamps (`canonical_currency.build_plan`) and redoes only the stale suffix of the chain --
nothing when everything is current, phase 9 alone for an interpret-code change, phases 8-9
for a decoration change, and a from-scratch rebuild (deleting the file first) only when
Tier 1 itself is stale or the file is not a canonical corpus. A `-journal`/`-wal` sidecar
is refused outright: it means another process is mid-write, or a crashed writer left a
corpse -- the operator adjudicates that, never this driver (the rebuild-collision hazard).

The from-scratch chain itself lives in `canonical_full_build` (split under M008); the
phases stay SEPARATELY INVOCABLE (`canonical_decorate`, `canonical_interpret_cli`), and
this driver is those entry points made automatic: the stamps decide, instead of the
operator remembering. The stamps record CODE versions; `canonical_inputs` records what that
code READ (#0473), so a source added, removed, renamed or edited in place, or an edit to
`bach_catalogue.yaml` or to a rule YAML, now plans REBUILD and says which input moved. It
used to plan CURRENT and leave certify to fail on whatever the new values happened to
break. **A corpus built before the input stamp existed cannot say what it read, so the
first run after that landed plans REBUILD once, by design.**

Two source roots (violin_prelude.md S5.4): `--sources`, the played roster, and `--committed`,
this checkout's own `corpus/sources/bach` -- the source of truth for BWV 1001-1012, stored
under a checkout-free root token (`source_roots`). `checkout_roots` refuses any other folder.

Certify is invoked separately (build_canonical.cmd runs it after EVERY convergence,
including a no-op one) so the gate can never be "included" and quietly weakened: the plan
trusts stamps, and certify is what proves the corpus behind them. The wall clock is read
at this edge only (A008): every pass receives ran_at as data.
"""
from __future__ import annotations

import argparse
import datetime
import logging
import os

from canonical_full_build import build

from corpus.tools.canonical import canonical_dbio
from corpus.tools.canonical.canonical_currency import (CURRENT, DECORATE, INTERPRET,
                                                       REBUILD, build_plan)
from corpus.tools.canonical.canonical_decorate import decorate_all
from corpus.tools.canonical.canonical_interpret import interpret_all
from corpus.tools.canonical.canonical_profile import BACH, CorpusProfile, profile_named
from corpus.tools.canonical.source_roots import SourceRoots, checkout_roots

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
logger = logging.getLogger("canonical_build")


def converge(*, roots: SourceRoots, db_path: str, profile: CorpusProfile = BACH) -> None:
    """Make ``db_path`` current with the code, redoing only the stale suffix (idempotent).

    The decision is `canonical_currency.build_plan` over the DB's own stamps; the only
    branch that deletes is REBUILD, and it deletes only a corpus whose Tier 1 is provably
    stale or that is not a canonical corpus at all -- a current DB is never touched. A
    journal sidecar stops everything: it is either another session mid-write or a crashed
    writer's corpse, and the operator adjudicates that, never this driver."""
    if not os.path.exists(db_path):
        logger.info("no corpus at %s -- building from scratch", db_path)
        build(roots=roots, db_path=db_path, profile=profile)
        return
    sidecars = [db_path + s for s in ("-journal", "-wal", "-shm")
                if os.path.exists(db_path + s)]
    assert not sidecars, (
        f"{sidecars} exist(s): another process is mid-write, or a crashed build left a "
        f"corpse. Converging over either would be the rebuild-collision hazard -- if no "
        f"other session is running, delete {db_path} AND its sidecars, then re-run.")
    conn = canonical_dbio.connect(db_path)
    plan = build_plan(conn, roots=roots, profile=profile)
    logger.info("corpus state: %s -- %s", plan.action.upper(), plan.reason)
    if plan.action == REBUILD:
        conn.close()
        os.remove(db_path)
        build(roots=roots, db_path=db_path, profile=profile)
        return
    if plan.action == CURRENT:
        conn.close()
        logger.info("nothing to run -- certify remains the proof and runs next")
        return
    ran_at = datetime.datetime.now().isoformat(timespec="seconds")
    if plan.action == DECORATE:
        decorate_all(conn, ran_at=ran_at)
        conn.commit()
    assert plan.action in (DECORATE, INTERPRET), f"unknown build plan {plan.action!r}"
    reports = interpret_all(conn, run_date=ran_at[:10])
    logger.info("  reports: %s", reports)
    conn.commit()
    conn.close()
    logger.info("converged %s -- run canonical_certify next (mandatory gate)", db_path)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Converge canonical.db to the current code (smart, idempotent).")
    # Which corpus (dcml_programme.md S7): `bach` builds canonical.db from three roots; `scarlatti`
    # builds scarlatti.db from its DCML root alone, against its own catalogue.
    parser.add_argument("--profile", default="bach", help="bach | scarlatti")
    parser.add_argument("--sources", default="", help="played MIDI source directory")
    # Required for a corpus that has one, never defaulted: a Bach build without its committed root
    # would load BWV 1001-1012 from nowhere, because the exclusions retire their played copies.
    parser.add_argument("--committed", default="",
                        help="this checkout's committed source root (corpus/sources/bach)")
    # The DCML score root (dcml_programme.md S1). Required for the reason --committed is: a
    # build that could skip it would silently prefer the played files of 806-817 and 1013.
    parser.add_argument("--dcml", required=True,
                        help="the DCML score root (tools/corpus/dcml_to_midi.py --out <dir>/canonical)")
    parser.add_argument("--db", required=True, help="target canonical.db path")
    args = parser.parse_args()
    profile = profile_named(args.profile)
    assert bool(args.sources) == bool(profile.exclusions_path), (
        f"profile {profile.name!r} {'needs' if profile.exclusions_path else 'has no'} played roster: "
        f"{'pass' if profile.exclusions_path else 'drop'} --sources")
    assert bool(args.committed) == bool(profile.manifest_path), (
        f"profile {profile.name!r} {'needs' if profile.manifest_path else 'has no'} committed root: "
        f"{'pass' if profile.manifest_path else 'drop'} --committed")
    converge(roots=checkout_roots(sources_dir=args.sources, committed_dir=args.committed,
                                  dcml_dir=args.dcml),
             db_path=args.db, profile=profile)
