"""The from-scratch half of the canonical build (imported by canonical_build.py).

Split from `canonical_build` under M008 when the driver grew its convergence logic: this
module is the EXPENSIVE branch -- parse 1,884 sources through the merged load pass, then
quantise, quality, select, views, decorate and interpret over the fresh schema -- and the
driver is the decision about whether any of it needs to run.

The phase table changed with E17. Load, identify and segment were three passes over a
growing database; the entity chain makes that unexecutable, because a note cannot be
stored until its file has been identified and segmented. They are now ONE per-file pass:

    load      parse -> identify -> segment -> elide -> write, or refuse   (E17)
    quantise  the derived tNote columns, movement-scoped                  (E2/E13)
    quality   the selection vector -- computed, never stored              (E14)
    select    tMovement.preferred over the (work, ordinal) sets           (E14/E18)
    views     vMovement / vMovementStrict / vNoteStrict
    decorate  phase 8, the deterministic Tier-1 layer over the notes
    interpret phase 9, the calibrated Tier-2 layer over Tier 1

The wall clock is read at the driver's edge (A008): `build` receives no clock and reads
one only because it IS an edge -- both callers (the converge driver's two rebuild paths)
start a fresh chain whose every pass receives ran_at as data.
"""
from __future__ import annotations

import datetime
import logging
import os

from corpus.tools.canonical import canonical_dbio, canonical_schema, canonical_views
from corpus.tools.canonical.canonical_decorate import decorate_all
from corpus.tools.canonical.canonical_inputs import PACKAGE_DIR, excluded_names, stamp_inputs
from corpus.tools.canonical.canonical_profile import BACH, CorpusProfile
from corpus.tools.canonical.canonical_interpret import interpret_all
from corpus.tools.canonical.canonical_quantise import quantise_all
from corpus.tools.canonical.canonical_select import select_preferred
from corpus.tools.canonical.instrument_map import load_instrument_map
from corpus.tools.canonical.load_pass import load_paths
from corpus.tools.canonical.movement_quality import measure_quality
from corpus.tools.canonical.source_identity import load_identities
from corpus.tools.canonical.source_roots import (COMMITTED_TOKEN, SourceRoots, midi_names,
                                                 offered_sources)
from corpus.tools.canonical.source_rules_load import load_movement_rules

logger = logging.getLogger("canonical_build")

# The canonical/ package owns its rule YAMLs and the catalogue sits four levels under the
# repo root; both are anchored in `canonical_inputs`, off the INSTALLED package rather than
# this script's location, because the FINGERPRINT and the BUILD must read the same files or
# the fingerprint proves nothing (#0473).


def source_roster(*, roots: SourceRoots, exclusions_path: str) -> dict[str, str]:
    """Stored path -> file on disk: every .mid of both roots, minus the declared exclusions.

    Two roots (violin_prelude.md S5.4): the played roster and the committed source of truth,
    whose works' played copies the exclusions retire as `superseded_by_committed`. Stored
    spellings are `source_roots`': a played path absolute and normalised, so `tFile.path` does
    not depend on how the operator spelled `--sources` (a forward-slashed source directory
    once stored 1,823 paths in a form the default invocation would have read as 1,823 changed
    files, and certify passed it green because invariant 1 compares basenames); a committed
    path under its root token, so it does not depend on which checkout ran the build.
    """
    excluded = excluded_names(exclusions_path)
    missing = excluded - set(midi_names(roots.sources_dir) if roots.sources_dir else [])
    assert not missing, (
        f"{exclusions_path} excludes files absent from {roots.sources_dir}: "
        f"{sorted(missing)} -- fix the roster, it must mirror reality.")
    return offered_sources(roots, excluded=excluded)


def _report_load(report) -> None:
    """Print every legal-but-notable state the load pass recorded.

    Computing a report and then dropping it is the unfalsifiable-report pattern this
    design retired. The refusals also write tFileReject rows, which certify gates; this
    log is the readable running commentary, no longer the only record.
    """
    for label, entries in (("refused", report.rejects),
                           ("track-name disagreement", report.disagreements),
                           ("identity note", report.notes_reported)):
        for entry in entries:
            logger.info("  %s: %s", label, entry)


def build(*, roots: SourceRoots, db_path: str, profile: CorpusProfile = BACH) -> None:
    ran_at = datetime.datetime.now().isoformat(timespec="seconds")
    sources = source_roster(roots=roots, exclusions_path=profile.exclusions_path)
    logger.info("load [%s]: %d sources (%d from the committed root %s), catalogue %s",
                profile.name, len(sources), sum(p.startswith(COMMITTED_TOKEN) for p in sources),
                roots.committed_dir or "-", profile.catalogue_path)
    conn = canonical_dbio.create_db(db_path=db_path)
    canonical_schema.create_schema(conn)
    # BEFORE the load, not after: the stamp says what this build is about to read, and a
    # build that died mid-load must not leave a corpus claiming inputs it never finished
    # reading. It is written first so a half-built DB is refused by the fingerprint too.
    stamp_inputs(conn, ran_at=ran_at, profile=profile)
    report = load_paths(
        conn, sources=sources, ran_at=ran_at,
        rules=load_movement_rules(os.path.join(PACKAGE_DIR, "movement_rules.yaml")),
        instruments=load_instrument_map(os.path.join(PACKAGE_DIR, "gm_instruments.yaml")),
        catalogue_path=profile.catalogue_path,
        identities=load_identities(profile.identities_path) if profile.identities_path else {})
    _report_load(report)
    conn.commit()
    logger.info("quantise")
    quantise_all(conn, ran_at=ran_at)
    conn.commit()
    logger.info("quality")
    quality = measure_quality(conn)
    sel = select_preferred(conn,
                           rules_path=os.path.join(PACKAGE_DIR, "selection_rules.yaml"),
                           pins_path=os.path.join(PACKAGE_DIR, "operator_pins.yaml"),
                           ran_at=ran_at, quality=quality)
    # A build cannot have a PREVIOUS winner to differ from: create_db refuses an existing
    # target and create_schema demands an empty DB, so every tMovement here was written by
    # this run's load pass with `preferred = 0`. The report-don't-swap branch inside
    # select_preferred therefore cannot fire, and the `--adopt` flag that used to accept its
    # verdict was inert -- a flag that provably cannot do anything is a lie to the operator,
    # so it is gone (finding 0222). Asserted rather than dropped silently: a non-empty report
    # here means something wrote `preferred` before selection ran, and the selector's response
    # to that is to SKIP writing the winner, which surfaces far away as certify inv 5.
    assert not sel.would_change, (
        f"selection reports {len(sel.would_change)} movement(s) whose stored winner differs "
        f"from this run's: {list(sel.would_change[:3])}. This is a from-scratch build over an "
        f"empty schema, so nothing can have been preferred before phase 6 -- find the pass "
        f"that wrote tMovement.preferred early and fix it there.")
    canonical_views.ensure_vmovement(conn)
    conn.commit()
    logger.info("decorate")
    decorate_all(conn, ran_at=ran_at)
    conn.commit()
    logger.info("interpret")
    # Tier 2 is CALIBRATED, so its rows are dated rather than derivation-stamped (E008):
    # `run_date` is the day part of the same wall clock every other pass received.
    reports = interpret_all(conn, run_date=ran_at[:10])
    for layer, counts in reports.items():
        logger.info("  %s: %s", layer, counts)
    conn.commit()
    conn.close()
    logger.info("built %s -- run canonical_certify next (mandatory gate)", db_path)
