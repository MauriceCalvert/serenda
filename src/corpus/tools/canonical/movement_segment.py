"""Phase 2 (spec S8): tMovement rows and tEncoding tick windows.

Conservative by construction. The old splitter's failure was inventing boundaries
(spec S1.6: it fired 5 times in 877 files and nothing could reject a non-split), so
here a source with no evidence is loaded, left unsegmented, and RECORDED -- never
given a guessed window. Every claim carries its boundary_authority and
boundary_confidence, so a consumer can threshold on how well a boundary is known.

"Recorded" used to mean a log line, which dies with the build: afterwards the corpus
knew THAT 289 sources had no encoding and never why. Each of the three refusal paths
below now writes a tSegmentReject row, and certify gates its presence, so the refusal
is evidence in the artefact rather than a claim about a variable that no longer
exists.

Ordinals are IDENTITY, never sequence (S10.4): gaps are legal and nothing renumbers.
The single mapping is the measured _00 series (BWV988/989, whose 00 is the Aria or
theme): the WHOLE work's ordinals shift +1 so the schema's ordinal >= 1 holds without
destroying the identity the filename states.
"""
from __future__ import annotations

import logging
import sqlite3
from dataclasses import dataclass

from corpus.tools.canonical import segment_writer
from corpus.tools.canonical.canonical_constants import (SEGMENT_EMPTY_WINDOWS,
                                                 SEGMENT_UNIDENTIFIED,
                                                 SEGMENT_UNSEGMENTED)
from corpus.tools.canonical.canonical_dbio import mint_derivation
from corpus.tools.canonical.segment_index import SourceIndex, build_index
from corpus.tools.canonical.segment_plan import (Attestation, MarkerRow, SourcePlan,
                                          SourceReject, plan_marker_windows,
                                          plan_single, usable_markers)
from corpus.tools.canonical.source_names import MovementRules, SourceName, load_movement_rules

logger = logging.getLogger("movement_segment")

SEGMENT_PASS = "movement_segment"
SEGMENT_VERSION = "1.1.0"

_UNIDENTIFIED_DETAIL = "no catalogue work matches the filename"
_EMPTY_WINDOWS_DETAIL = "every planned window held no notes"


@dataclass(frozen=True)
class SegmentReport:
    derivation: int
    movements: int
    encodings: int
    unidentified: tuple[str, ...]
    unsegmented: tuple[str, ...]
    empty_windows: tuple[str, ...]
    ambiguities: tuple[str, ...]


def segment_all(conn: sqlite3.Connection, *, rules_path: str,
                ran_at: str) -> SegmentReport:
    rules = load_movement_rules(rules_path)
    derivation = mint_derivation(conn, pass_name=SEGMENT_PASS,
                                 version=SEGMENT_VERSION, ran_at=ran_at)
    index = build_index(conn, rules=rules)
    claims: dict[tuple[int, int], list[Attestation]] = {}
    windows: list[tuple[int, tuple[int, int], tuple[int, int]]] = []
    unidentified, unsegmented = [], []
    rejects: list[SourceReject] = []
    for source_id, name in index.ordered_sources():
        work_id = index.work_of(source_id)
        if work_id is None:
            unidentified.append(name.path)
            rejects.append(SourceReject(
                source_id=int(source_id), path=name.path,
                kind=SEGMENT_UNIDENTIFIED, detail=_UNIDENTIFIED_DETAIL))
            continue
        plan = _plan_source(conn, source_id=source_id, name=name, rules=rules,
                            work_id=work_id, index=index)
        if not plan.claims:
            unsegmented.append(f"{name.path}: {plan.unsegmented_reason}")
            rejects.append(SourceReject(
                source_id=int(source_id), path=name.path,
                kind=SEGMENT_UNSEGMENTED, detail=plan.unsegmented_reason))
            continue
        for claim in plan.claims:
            key = (work_id, claim.ordinal)
            claims.setdefault(key, []).append(
                Attestation(source_path=name.path, claim=claim))
            windows.append((source_id, key, (claim.tick_lo, claim.tick_hi)))
    written = segment_writer.write_plan(
        conn, claims=claims, windows=windows, derivation=derivation)
    empty_windows = tuple(index.names[source_id].path
                          for source_id in written.empty_sources)
    rejects += [SourceReject(source_id=source_id,
                             path=index.names[source_id].path,
                             kind=SEGMENT_EMPTY_WINDOWS,
                             detail=_EMPTY_WINDOWS_DETAIL)
                for source_id in written.empty_sources]
    segment_writer.write_rejects(conn, rejects=tuple(rejects),
                                 derivation=derivation)
    logger.info("phase 2: %d movements, %d encodings, %d unidentified, "
                "%d unsegmented, %d empty-window -- all %d in tSegmentReject",
                written.movements, written.encodings, len(unidentified),
                len(unsegmented), len(empty_windows), len(rejects))
    return SegmentReport(derivation=derivation, movements=written.movements,
                         encodings=written.encodings,
                         unidentified=tuple(unidentified),
                         unsegmented=tuple(unsegmented),
                         empty_windows=empty_windows,
                         ambiguities=index.ambiguities)


def _plan_source(conn: sqlite3.Connection, *, source_id: int, name: SourceName,
                 rules: MovementRules, work_id: int,
                 index: SourceIndex) -> SourcePlan:
    max_tick = segment_writer.source_max_tick(conn, source_id=source_id)
    if name.ordinal is not None:
        ordinal = name.ordinal + int(index.shifts_ordinals(name))
        return plan_single(name=name, ordinal=ordinal, authority=name.authority,
                           confidence=name.confidence, max_tick=max_tick)
    if index.is_single_movement(conn, work_id=work_id, source_id=source_id,
                                rules=rules):
        return plan_single(name=name, ordinal=1, authority="catalogue",
                           confidence=rules.confidence["single_movement"],
                           max_tick=max_tick)
    markers = usable_markers(tuple(
        MarkerRow(at_tick=tick, text=text)
        for tick, text in segment_writer.source_markers(
            conn, source_id=source_id, kinds=rules.label_kinds)), rules=rules)
    return plan_marker_windows(
        name=name, markers=markers, max_tick=max_tick,
        confidence=rules.confidence["midi_marker"],
        expected=index.attested_movement_count(work_id=work_id),
        cap=rules.max_label_windows)
