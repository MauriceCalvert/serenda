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

import yaml

from corpus.tools import canonical as _canonical_pkg
from corpus.tools.canonical import canonical_dbio, canonical_schema, canonical_views
from corpus.tools.canonical.canonical_decorate import decorate_all
from corpus.tools.canonical.canonical_interpret import interpret_all
from corpus.tools.canonical.canonical_quantise import quantise_all
from corpus.tools.canonical.canonical_select import select_preferred
from corpus.tools.canonical.instrument_map import load_instrument_map
from corpus.tools.canonical.load_pass import load_paths
from corpus.tools.canonical.movement_quality import measure_quality
from corpus.tools.canonical.source_identity import load_identities
from corpus.tools.canonical.source_rules_load import load_movement_rules

logger = logging.getLogger("canonical_build")

# The canonical/ package owns its rule YAMLs and sits four levels under the repo root;
# both are read off the INSTALLED package, not off this script's location.
_PKG = os.path.dirname(os.path.abspath(_canonical_pkg.__file__))
_CATALOGUE = os.path.normpath(os.path.join(
    _PKG, "..", "..", "..", "..", "docs", "Tier6_Reference", "bach_catalogue.yaml"))


def source_roster(*, sources_dir: str, exclusions_path: str) -> tuple[str, ...]:
    """Every .mid under sources_dir minus the declared exclusions."""
    assert os.path.isdir(sources_dir), f"source directory not found: {sources_dir!r}"
    with open(exclusions_path, encoding="utf-8") as handle:
        raw = yaml.safe_load(handle)
    assert isinstance(raw, dict) and isinstance(raw.get("exclusions"), list), (
        f"{exclusions_path}: expected a mapping with an 'exclusions' list")
    excluded = {str(e["file"]) for e in raw["exclusions"]}
    names = sorted(n for n in os.listdir(sources_dir) if n.lower().endswith(".mid"))
    missing = excluded - set(names)
    assert not missing, (
        f"{exclusions_path} excludes files absent from {sources_dir}: "
        f"{sorted(missing)} -- fix the roster, it must mirror reality.")
    return tuple(os.path.join(sources_dir, n) for n in names if n not in excluded)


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


def build(*, sources_dir: str, db_path: str) -> None:
    ran_at = datetime.datetime.now().isoformat(timespec="seconds")
    paths = source_roster(sources_dir=sources_dir,
                          exclusions_path=os.path.join(_PKG, "source_exclusions.yaml"))
    logger.info("load: %d sources, catalogue %s", len(paths), _CATALOGUE)
    conn = canonical_dbio.create_db(db_path=db_path)
    canonical_schema.create_schema(conn)
    report = load_paths(
        conn, paths=paths, ran_at=ran_at,
        rules=load_movement_rules(os.path.join(_PKG, "movement_rules.yaml")),
        instruments=load_instrument_map(os.path.join(_PKG, "gm_instruments.yaml")),
        catalogue_path=_CATALOGUE,
        identities=load_identities(os.path.join(_PKG, "source_identity.yaml")))
    _report_load(report)
    conn.commit()
    logger.info("quantise")
    quantise_all(conn, ran_at=ran_at)
    conn.commit()
    logger.info("quality")
    quality = measure_quality(conn)
    sel = select_preferred(conn, rules_path=os.path.join(_PKG, "selection_rules.yaml"),
                           pins_path=os.path.join(_PKG, "operator_pins.yaml"),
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
