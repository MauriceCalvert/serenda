"""The canonical-corpus phase chain (spec S8 phase table; run via build_canonical.cmd).

Usage (from src/corpus/, python tools/corpus/canonical_build.py --sources E:/Music/midi/Bach
        --db ../corpus/canonical.db  [--adopt]

Phases 0-2 and 4-6 run here in order, then vMovement; phase 7 (certify) is a SEPARATE
mandatory invocation the driver runs last, so the gate can never be "included" and
quietly weakened. There is no phase 3: voice separation was excised (spec S4,
2026-07-29) after being built, measured and written off (finding 0209), and the
numbering keeps its gap rather than renumbering 4-7 -- the phase numbers are cited
across the spec, the population design and every certify message. The wall clock is
read HERE and only here (A008): every pass below receives ran_at as data.
"""
from __future__ import annotations

import argparse
import datetime
import logging
import os

import yaml

from corpus.tools import canonical as _canonical_pkg
from corpus.tools.canonical import canonical_dbio, canonical_schema, canonical_views
from corpus.tools.canonical.canonical_select import select_canonical
from corpus.tools.canonical.canonical_quantise import quantise_all
from corpus.tools.canonical.encoding_quality import measure_quality
from corpus.tools.canonical.midi_load.load_source import load_paths
from corpus.tools.canonical.movement_segment import segment_all
from corpus.tools.canonical.work_identify import populate_works

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
logger = logging.getLogger("canonical_build")

# The canonical/ package owns its rule YAMLs and sits four levels under the repo
# root; both are read off the INSTALLED package, not off this script's location.
_PKG = os.path.dirname(os.path.abspath(_canonical_pkg.__file__))
_CATALOGUE = os.path.normpath(os.path.join(
    _PKG, "..", "..", "..", "..", "docs", "Tier6_Reference", "bach_catalogue.yaml"))


def source_roster(*, sources_dir: str, exclusions_path: str) -> tuple[str, ...]:
    """Every .mid under sources_dir minus the declared exclusions (design S7)."""
    assert os.path.isdir(sources_dir), f"source directory not found: {sources_dir!r}"
    with open(exclusions_path, encoding="utf-8") as handle:
        raw = yaml.safe_load(handle)
    assert isinstance(raw, dict) and isinstance(raw.get("exclusions"), list), (
        f"{exclusions_path}: expected a mapping with an 'exclusions' list"
    )
    excluded = {str(e["file"]) for e in raw["exclusions"]}
    names = sorted(n for n in os.listdir(sources_dir) if n.lower().endswith(".mid"))
    missing = excluded - set(names)
    assert not missing, (
        f"{exclusions_path} excludes files absent from {sources_dir}: "
        f"{sorted(missing)} -- fix the roster, it must mirror reality."
    )
    return tuple(os.path.join(sources_dir, n) for n in names if n not in excluded)


def _report_phase2(report) -> None:
    """Print every legal-but-notable state phase 2 recorded.

    Computing a report and then dropping it is the unfalsifiable-report pattern the
    spec's own revision retired: if nobody can see the catalogue ambiguities, "the
    ambiguity is reported" is a claim about a variable, not about the build.

    Printing alone did not escape that criticism -- once build() returns, the claim is
    again about a variable, and the variable is gone. The three refusal paths now also
    write a tSegmentReject row, which certify gates; this log stays as the readable
    running commentary, no longer as the only record. Catalogue ambiguities are still
    log-only: they attach to a source that DID segment, so nothing is missing.
    """
    logger.info("phase 2: %d movements, %d encodings; %d unidentified, "
                "%d unsegmented, %d empty-window, %d catalogue ambiguities",
                report.movements, report.encodings, len(report.unidentified),
                len(report.unsegmented), len(report.empty_windows),
                len(report.ambiguities))
    for label, entries in (("unidentified", report.unidentified),
                           ("unsegmented", report.unsegmented),
                           ("empty-window", report.empty_windows),
                           ("ambiguous", report.ambiguities)):
        for entry in entries:
            logger.info("  %s: %s", label, entry)


def build(*, sources_dir: str, db_path: str, adopt: bool) -> None:
    ran_at = datetime.datetime.now().isoformat(timespec="seconds")
    exclusions = os.path.join(_PKG, "source_exclusions.yaml")
    rules = os.path.join(_PKG, "movement_rules.yaml")
    selection = os.path.join(_PKG, "selection_rules.yaml")
    pins = os.path.join(_PKG, "operator_pins.yaml")
    paths = source_roster(sources_dir=sources_dir, exclusions_path=exclusions)
    logger.info("phase 0: loading %d sources", len(paths))
    conn = canonical_dbio.create_db(db_path=db_path)
    canonical_schema.create_schema(conn)
    load_paths(conn, paths=paths, ran_at=ran_at)
    logger.info("phase 1: works from %s", _CATALOGUE)
    works = populate_works(conn, catalogue_path=_CATALOGUE)
    logger.info("phase 1: %d works", works)
    conn.commit()
    report = segment_all(conn, rules_path=rules, ran_at=ran_at)
    _report_phase2(report)
    conn.commit()
    logger.info("phase 4: quantise")
    quantise_all(conn, ran_at=ran_at)
    conn.commit()
    logger.info("phase 5: quality vector")
    measure_quality(conn, ran_at=ran_at)
    conn.commit()
    sel = select_canonical(conn, rules_path=selection, pins_path=pins,
                           ran_at=ran_at, adopt=adopt)
    logger.info("phase 6: %d canonical (%d pinned, %d would change)",
                sel.selected, sel.pinned, len(sel.would_change))
    canonical_views.ensure_vmovement(conn)
    conn.commit()
    conn.close()
    logger.info("built %s -- run canonical_certify next (mandatory gate)", db_path)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Build canonical.db from scratch.")
    parser.add_argument("--sources", required=True, help="MIDI source directory")
    parser.add_argument("--db", required=True, help="target canonical.db path")
    parser.add_argument("--adopt", action="store_true",
                        help="adopt changed selection winners (spec S6)")
    args = parser.parse_args()
    build(sources_dir=args.sources, db_path=args.db, adopt=args.adopt)
