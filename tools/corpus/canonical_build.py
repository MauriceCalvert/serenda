"""The canonical-corpus build chain (run via build_canonical.cmd).

The phase table changed with E17. Load, identify and segment were three passes over a
growing database; the entity chain makes that unexecutable, because a note cannot be
stored until its file has been identified and segmented. They are now ONE per-file pass,
and what follows it is:

    load      parse -> identify -> segment -> elide -> write, or refuse   (E17)
    quantise  the derived tNote columns, movement-scoped                  (E2/E13)
    quality   the selection vector -- computed, never stored              (E14)
    select    tMovement.preferred over the (work, ordinal) sets           (E14/E18)
    views     vMovement / vMovementStrict / vNoteStrict
    certify   a SEPARATE mandatory invocation the driver runs last

Certify is invoked separately so the gate can never be "included" and quietly weakened.
The wall clock is read HERE and only here (A008): every pass below receives ran_at as
data.
"""
from __future__ import annotations

import argparse
import datetime
import logging
import os

import yaml

from corpus.tools import canonical as _canonical_pkg
from corpus.tools.canonical import canonical_dbio, canonical_schema, canonical_views
from corpus.tools.canonical.canonical_quantise import quantise_all
from corpus.tools.canonical.canonical_select import select_preferred
from corpus.tools.canonical.instrument_map import load_instrument_map
from corpus.tools.canonical.load_pass import load_paths
from corpus.tools.canonical.movement_quality import measure_quality
from corpus.tools.canonical.source_names import load_movement_rules

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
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


def build(*, sources_dir: str, db_path: str, adopt: bool) -> None:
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
        catalogue_path=_CATALOGUE)
    _report_load(report)
    conn.commit()
    logger.info("quantise")
    quantise_all(conn, ran_at=ran_at)
    conn.commit()
    logger.info("quality")
    quality = measure_quality(conn)
    sel = select_preferred(conn, rules_path=os.path.join(_PKG, "selection_rules.yaml"),
                           pins_path=os.path.join(_PKG, "operator_pins.yaml"),
                           ran_at=ran_at, quality=quality, adopt=adopt)
    for entry in sel.would_change:
        logger.info("  would change: %s", entry)
    canonical_views.ensure_vmovement(conn)
    conn.commit()
    conn.close()
    logger.info("built %s -- run canonical_certify next (mandatory gate)", db_path)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Build canonical.db from scratch.")
    parser.add_argument("--sources", required=True, help="MIDI source directory")
    parser.add_argument("--db", required=True, help="target canonical.db path")
    parser.add_argument("--adopt", action="store_true",
                        help="adopt changed selection winners")
    args = parser.parse_args()
    build(sources_dir=args.sources, db_path=args.db, adopt=args.adopt)
