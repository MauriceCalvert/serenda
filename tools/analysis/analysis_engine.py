"""The analysis engine, start to finish: one phase-ordered, fail-fast run (`tools/analyse.cmd`).

The engine had no driver. Its legs were reachable only as a dozen `python -m` invocations whose
order was folklore, which is how `analysis/decoration/` and `analysis/interpret/` could sit inert
for two months without anything noticing. This is that driver, and it answers one question the
operator asked directly: **which parts of `src/analysis/` does the engine actually exercise, and
for the rest, WHY not?**

That answer is MEASURED, never asserted (operator, 2026-07-30): `--coverage` runs every phase
below under coverage.py over `src/analysis/`, then prints every file at 0%. A module that appears
there and is not in `FLAGS` is an unexercised module nobody declared -- which is the whole point of
measuring rather than reasoning.

PHASE ORDER IS A DEPENDENCY ORDER and the run is fail-fast: a phase whose input is missing stops
the run rather than reporting a partial analysis as a complete one. The corpus phases (decorate,
interpret) are NOT run here -- they WRITE the corpus and belong to `build_canonical.cmd`; this
driver only reads, and phase 1 refuses a corpus that has not had them run over it.

    tools\\analyse.cmd                       the whole corpus
    tools\\analyse.cmd --catalog BWV --numbers 846,847
    tools\\analyse.cmd --genre allemande     one movement-genre family
    tools\\analyse.cmd --work-genre suite    one work-genre family
    tools\\analyse.cmd --list-genres         what those two flags accept, and how thin each is
    tools\\analyse.cmd --coverage            + the coverage report and the flag list

A genre slice is addressed against the CATALOGUE's genre, never a title (see
`analysis.io.selection`), so it is a lower bound wherever the catalogue is thin; phase 2
carries that bound into the run record as `genre_bound` rather than leaving it to be
noticed.

Phase 2 also drops the movements the corpus could not BAR (`analysis.io.barring`): 116
canonical movements carry NULL bar/beat throughout because their metre map was unusable,
and every phase below is bar-anchored. The drop is reported as `unbarred` beside the
slice's own `selected` count -- a genre slice that analyses 17 of 21 allemandes says so.
"""
from __future__ import annotations

import argparse
import json
import logging
import os
import sqlite3
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

logger = logging.getLogger("analyse")

# tools/analysis/<this file> -> THREE hops to the repo root. No sys.path bootstrap: the engine imports resolve
# from this checkout's editable install (pyproject.toml, A010/#0216), and a bootstrap would bind the
# driver to whichever checkout the path happened to name.
_REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from analysis.io.paths import mined_dir
from analysis.io.selection import (DEFAULT_DB, Slice, add_slice_args,
                                   default_corpus, select_movements, slice_from_ns)

# EVERY OTHER ANALYSIS IMPORT IS INSIDE ITS PHASE, and that is a measurement requirement rather
# than a style: coverage starts after this module is imported, so anything imported at the top
# would have run its module-level statements BEFORE measurement began and would then be reported at
# 0% while being fully exercised. The first coverage run said exactly that about four files. A
# lazy import also means each phase declares its own dependency, so the flag list below is a
# statement about the ENGINE and not about this module's import block.
#
# Modules the engine does NOT exercise, each with the reason. Prefixes are repo-relative, matching
# what the coverage report prints. Anything reported at 0% and not matched here is an UNDECLARED
# gap -- the list is a declaration for the measurement to falsify, never a summary of it. The
# report also marks a prefix that no longer names any Python, so a declaration cannot quietly
# outlive its subject: several entries were pruned when the A010 packaging refactor moved those
# CLIs into `tools/`, which is outside the measured tree -- a tools/ script is exercised by
# whoever runs it, not by this driver.
FLAGS: tuple[tuple[str, str], ...] = (
    ("src/analysis/contract/",
     "the MODEL-INTERPRETATION leg's schemas. Exercised by the CHAIN but not by this driver, "
     "and the distinction is the whole entry: phase 8 writes the agent step's input and "
     "`tools/analysis/dossier.py` validates its output through these on the way out, so they "
     "do run -- one step later, either side of an agent. No deterministic caller sits inside "
     "the engine because there is no result to validate until the workflow has returned. (The "
     "`workflows/` half is JavaScript and `dossier` is a tools/ entry point, so neither is "
     "inside the measured tree at all -- which is why `--coverage` cannot see this happen.)"),
    # SEVEN entries stood here until 2026-08-02: discovery_io, device_relations,
    # extract_type_grammars, figure_gates, figure_measure, figure_mine, figure_recipes -- the
    # grammar- and figure-mining legs. Phases 9-11 now run them (operator ruling: "the 11
    # flagged should have been run directly after the 8 phases, as part of the analyse
    # pipeline"), so the declarations are deleted rather than reworded: a reason for not
    # running something that now runs is not a reason, it is drift.
    #
    # Worth recording WHY they sat here, because the stated reason was wrong on its facts. It
    # said a blind re-mine would silently revert 978fcc6a's hand-edit -- but that commit edited
    # `base_recipes.yaml`, and `extract_type_grammars` writes `out_dir / f"{type}.yaml"`, which
    # never includes it. The five type grammars were regenerated from canonical.db at 2ee8bcf3
    # and are untouched since. The real obstacle was never a property of the code at all: it
    # was `_DEFAULT_OUT_DIR`, a DEFAULT ARGUMENT pointing at the files composition runs on.
    # Phase 10 passes `out_dir` and the objection disappears. The figure leg's obstacle was
    # equally mechanical -- a missing decorated `.txt` set, which phase 9 now writes.
    ("src/analysis/device/device_recover.py",
     "the round-trip acceptance gate: recovers the device chain from a GENERATED .note, so it "
     "needs a composed piece as input rather than a corpus read. This is not a gap in the "
     "analysis pipeline -- it belongs to the COMPOSE pipeline, whose output is its input. "
     "Driven by tools/analysis/device_recover_cli.py."),
    ("src/analysis/device/db_structured.py",
     "the DB-structured decoration path, an alternative to device_probe's .txt route. The engine "
     "takes one of the two (deco_context is shared); this is the other, and phase 9 having made "
     "device_probe's route a standing phase settles which. Running both would be a CROSS-CHECK "
     "(do the two routes agree?), which is a new purpose and an operator decision, not a gap."),
    # --- the DIVERGENCE-STUDY leg and its two readers (measured 2026-08-02) ---
    #
    # These four were UNDECLARED until the operator asked what they were. They are one
    # cluster, not four gaps: `canonical_stream` is imported by exactly one module
    # (proof/corpus_check; proof/opening_cell_pin was retired 2026-09-15) and
    # `ornament_collapse` by exactly one (canonical_stream itself), so the readers exist to
    # serve the study and have no other consumer. Nothing here is a stage of "analyse a corpus slice".
    ("src/analysis/proof/",
     "the DIVERGENCE STUDY: pin a real Bach movement into the COMPOSER and measure how far "
     "the engine's own output falls from it (corpus_check is rung R6; the prelude rung, "
     "opening_cell_pin, was retired 2026-09-15). Its subject is the composer, not the corpus -- "
     "the corpus movement is the ruler, not the thing analysed -- so it is driven per-question by "
     "tools/analysis/corpus_check_cli.py. `roundtrip` is the grammar->notes->grammar GATE and sits here for "
     "a sharper reason: phase 10 now mines a grammar, but the proof executor "
     "(tools/analysis/grammar_executor.py) wants a CONCRETE grammar -- one key, 4/4, two voices "
     "-- and a mined <type>.yaml is a key-agnostic AGGREGATE. Executing imitative.yaml (8 pieces, "
     "5 major + 3 minor) raises KeyError 'tonic', correctly: an aggregate over eight keys has no "
     "tonic, and inventing one would be the kind of fix this repo forbids. Closing that loop "
     "needs a SAMPLING step -- walk the schedule with a seed, choose a key -- which does not "
     "exist. `tests/analysis/roundtrip_gate_test.py` is the gate proper meanwhile."),
    ("src/analysis/io/canonical_stream.py",
     "the divergence study's reader: a movement as per-actuator streams with ornaments already "
     "signed. 'The ONE place the corpus becomes engine-shaped notes' means the COMPOSER's note "
     "shape; the harness reads the corpus through corpus_reader/canonical_reader into its own "
     "Row/Piece, so the two are different targets and not a DRY breach. Imported by "
     "proof/corpus_check (proof/opening_cell_pin was retired 2026-09-15) -- see "
     "src/analysis/proof/ above -- and by gesture/gesture_signed_region, which reads Bach in the "
     "composer's vocabulary for the gesture floor (see gesture_floor below)."),
    ("src/analysis/io/ornament_collapse.py",
     "re-encodes written-out ornaments as one structural note plus a sign. Imported only by "
     "canonical_stream (the reference in common/constants_cadence.py is a comment, not an "
     "import), so it runs exactly when canonical_stream's two consumers run -- see above."),
    # --- the `.note`-READING route ---
    ("src/analysis/io/note_reader.py",
     "reads a `.note` file into Piece/Row -- the COMPOSED-OUTPUT path, as its own docstring "
     "says. The engine WRITES .note text (phase 8 dumps openings for the agent step) and never "
     "reads one back: its input is the corpus DB, per the 2026-07-10 ruling. A reader for "
     "composed output has no place in a corpus-slice pipeline; the gesture floor reads "
     "composed sets through it (see gesture_floor below)."),
    ("src/analysis/io/note_metre.py",
     "recovers a HEADERLESS .note file's metre from its bar/beat columns -- the samples dialect "
     "carries `## timenum`/`## timeden` and needs no recovery. Same route as note_reader, and "
     "one step further from the engine: it exists for .note files the harness did not write."),
    ("src/analysis/series_null.py",
     "the trajectory NULL: does a series have a direction, or is it a walk that merely looks "
     "smooth? An INSTRUMENT applied to a series when that question is asked (the per-bar "
     "register trajectory is the live case), not a stage every slice runs. Wiring it would "
     "make the engine assert a question rather than answer one, and it is a floor test -- a "
     "series passing it is not thereby shaped."),
    ("src/analysis/gesture/gesture_ruler.py",
     "the composer-CHARACTER ruler compares TWO composers' regions. canonical.db is Bach alone, "
     "so the ruler needs a second corpus (a legacy composer DB) and is run per PAIR rather than "
     "per corpus: `tools/analysis/gesture_ruler_cli.py <corpus_dir> A B`."),
    # --- the gesture FLOOR (SG Session 4, 2026-09-16) ---
    ("src/analysis/gesture/gesture_floor.py",
     "judges a COMPOSED set against Bach's region (docs/Tier3_Design/gesture_floor.md). Its "
     "input is compose output, not a corpus slice, so it runs per question: "
     "`tools/analysis/gesture_floor_cli.py --corpus <dir> --composed <compose --out> --against ...`."),
    ("src/analysis/gesture/gesture_note_set.py",
     "the floor's composed-set reader (every .note in a compose --out, tonic from its .brief) -- "
     "compose output again, so it runs with the floor, never with a corpus slice."),
    ("src/analysis/gesture/gesture_signed_region.py",
     "Bach's two-voice region with his written-out ornaments signed, which the floor compares a "
     "composed set against. It serves the floor's question, not a slice's, and runs with it."),
    ("src/analysis/io/movement_genre.py",
     "every movement's catalogue genre in one read, for the floor's genre bound; a slice already "
     "names its genre through selection.py, so the engine has no caller for it."),
)

# The TABLE-level twin of FLAGS (#0258). Phase 1 gates eighteen phase-8/9 tables and its
# message used to claim the engine read them; it reads five. `FLAGS` exists precisely so a
# non-consumption is DECLARED and then MEASURED rather than asserted, and there was no
# equivalent for tables -- so the layers were unread, undeclared, and invisible to the same
# discipline. `tests/analysis/table_reads_test.py` traces the SQL a run issues and refuses
# BOTH directions: a table declared read that only the gate touches, and a table a phase
# reads that is absent here.
#
# Empty reason = the engine READS it, and the string names where.
TABLE_READS: tuple[tuple[str, str], ...] = (
    ("tKeyArea", ""),        # corpus_key.stated_key (Tier-2 fallback) + phase 5b
    ("tCadence", ""),        # phase 5b
    ("tSection", ""),        # phase 5b
    ("tMovementClass", ""),  # phase 5b
    ("tHarmony", ""),        # phase 5b -- counted, never dumped
    ("tNoteDeco",
     "the per-note Tier-1 decoration. The device leg builds its OWN labels from the notes "
     "(device_labels), deliberately: detect_eval_workset runs the same detector over the DB-free "
     "decorated .txt route with no connection, so a detector reading this table could not "
     "be evaluated on the route it is evaluated on."),
    ("tNoteRole", "see tNoteDeco -- the same leg, the same route constraint."),
    ("tSlice", "the Tier-1 slice grid, a decoration surface; no longer an input to tHarmony "
               "(the section-5.7 identifier windows the notes + metre map directly)."),
    ("tCell", "the corpus-wide interval-cell aggregate. The gesture leg mines its own "
              "vocabulary from the slice's notes, which is what makes it a SLICE's "
              "vocabulary; this table is the whole corpus's."),
    ("tCellOccurrence", "see tCell."),
    ("tTheme", ""),          # phase 5b -- analysis.form.tier2_report reads the thematic-return
                             # layer (theme roles subject/answer/head) to answer "does the head
                             # come back?"; #0259's open half landed, and #0267's trace-checker
                             # caught this line still saying "NOT read yet".
    ("tVertical", "phase-8 vertical intervals; the piece digest measures its own texture."),
    ("tMotion", "phase-8 part motion; same."),
    ("tStreamSpan", "phase-8 stream extents; the reader gives the actuators directly."),
    ("tMovementMetric", "phase-8 per-movement metrics, superseded by features.json."),
    ("tDurHist", "phase-8 duration histogram, superseded by Feat.dur_profile."),
    ("tFigureShape", "the corpus's own figure shapes. The figure leg RUNS now (phase 11) but "
                     "does not read this: it mines from the decorated .txt set phase 9 writes, "
                     "the same DB-free route detect_eval_workset evaluates it on."),
    ("tSequenceCand", "phase-8 sequence candidates; same leg, same reason."),
)


@dataclass(frozen=True)
class Phase:
    number: int
    name: str
    run: Callable[["Context"], dict]


@dataclass(frozen=True)
class Context:
    conn: sqlite3.Connection
    slice: Slice
    db_path: str
    # `data/mined/<slice>/` -- the slice's ONE data directory, in and out (see
    # `analysis.io.selection.mined_dir`). It was two directories for a day: a gitignored
    # `src/analysis/runs/<name>/` for the digests and a committed `data/mined/<slice>/` for
    # the mined artefacts, with a `mined_root` override on this dataclass to keep tests out
    # of the repo. The operator ruled the split away -- "all data input and output by the
    # analysis pipeline must live together" -- and the override went with it: a test now
    # redirects `out_dir` like any other caller, because there is only one path to redirect.
    out_dir: str
    movements: tuple[int, ...] = ()
    # Movements the AGENT phase profiles (#0277). It bounds phase 8's `sample` list and
    # NOTHING else: every deterministic phase still reads the whole slice, because they are
    # free and the mine's precision comes from the full set. `None` means the payload's own
    # default -- the cap lives in `analysis.workflow_args` beside the loader that checks it,
    # and naming it here would be a second copy of a constant (and a top-level analysis
    # import, which the note above forbids).
    sample: int | None = None


def phase_1_corpus(ctx: Context) -> dict:
    """Identity BEFORE membership: a stale id is PRESENT in the new corpus, merely pointing at a
    different movement, so asking whether it belongs is meaningless until the corpus is
    identified.

    The layer check is a BUILD PRECONDITION, and #0258 is that it used to say otherwise. Its
    message read "the analysis engine READS those layers" while a full 77-movement run
    executed 5,119 SQL statements of which TEN touched a layer -- nine being this gate's own
    COUNT(*). What the gate legitimately asserts is that phases 8 and 9 have been run over
    this DB, so that is what it now says; which layers are read, and why the rest are not, is
    `TABLE_READS` below, and a test measures the declaration rather than trusting it.

    The gated set is `DECO_TABLES + INTERPRET_TABLES`, read from the schema modules that
    define them. It named nine of eighteen and returned GREEN on a corpus whose `tSection`,
    `tVertical` and `tMotion` were empty -- `tSection` holds 3,666 rows in the live corpus and
    was not counted at all. Taking the set from the writer's own schema is what stops the two
    drifting again: a table added to phase 8 is gated the day it is added.
    """
    from analysis.io.corpus_provenance import (is_canonical_schema,
                                               require_current_interpret, stamp_of, to_json)
    from corpus.tools.canonical.certify_snapshot import interpret_stamps
    from corpus.tools.canonical.decorate_schema import DECO_TABLES
    from corpus.tools.canonical.interpret_schema import INTERPRET_TABLES
    assert is_canonical_schema(ctx.conn), (
        f"{ctx.db_path} is not the canonical schema. The engine reads the decoration and "
        f"Tier-2 layers, which exist only on canonical.db; a legacy composer DB has neither. "
        f"Point --db at canonical.db, or run the single-composer legs (gesture_ruler) directly.")
    # The currency gate: a Tier-2 layer the interpret code has moved past reads as
    # yesterday's calibration wearing today's labels; the mine refuses it rather than
    # silently consuming it (operator ruling 2026-08-04).
    require_current_interpret(ctx.conn, ctx.db_path)
    stamp = to_json(stamp_of(ctx.conn, ctx.db_path))
    layers = {name: _table_rows(ctx.conn, name)
              for name in tuple(DECO_TABLES) + tuple(INTERPRET_TABLES)}
    missing = sorted(name for name, rows in layers.items() if rows == 0)
    assert not missing, (
        f"this corpus has not had phases 8 and 9 run over it: {missing} is/are EMPTY. That "
        f"is a build precondition, not a statement that the engine reads them (see "
        f"TABLE_READS for what it does read). Writing them is build_canonical.cmd's job; or "
        f"run canonical_decorate/canonical_interpret over this DB, then re-run this driver.")
    # The interpret stamp sits BESIDE the identity, not in it: identity says whose ids
    # these are (Tier-1 generations); this says which Tier-2 calibration the mine read.
    # The gate above already guarantees it is the current one.
    return {"db": os.path.basename(ctx.db_path), "stamp": stamp,
            "interpret": interpret_stamps(ctx.conn),
            "layers": {name: rows for name, rows in sorted(layers.items())}}


def phase_2_selection(ctx: Context) -> dict:
    """Catalogue-addressed selection, then the membership gate.

    Raw ids do not survive a rebuild, which is exactly how the six legacy work-sets died -- so a
    slice names a catalogue and resolves to ids against the corpus in front of it. Those ids are
    therefore an artefact of THIS corpus, which is why its own stamp is passed as the artefact
    stamp: the identity half of the gate is satisfied by construction here, and what is actually
    being exercised is the membership half (every id resolves in the membership view). The gate's
    identity half is for ids arriving from OUTSIDE -- a discovery JSON, a frozen work-set -- and
    that is precisely the case `FLAGS` records as refused.
    """
    from analysis.io.barring import barring_note, partition_barrable
    from analysis.io.membership import assert_pieces_present
    from analysis.io.corpus_provenance import stamp_of
    from analysis.io.selection import coverage_note
    label = os.path.basename(ctx.db_path)
    chosen = sorted(select_movements(ctx.conn, ctx.slice).values())
    assert_pieces_present(ctx.conn, chosen, db_label=label,
                          source=f"slice {ctx.slice.name!r}",
                          artefact=stamp_of(ctx.conn, label))
    # Every phase below is bar-anchored, and 116 canonical movements carry no bar numbers
    # at all because the corpus refused to invent their metre. They are dropped HERE, once,
    # and the drop is REPORTED: analysing the barrable subset in silence would be the same
    # class of error as the (4,4) fallback the corpus exists to retire -- a quiet,
    # plausible, wrong answer.
    barring = partition_barrable(ctx.conn, tuple(chosen))
    assert barring.barrable, (
        f"slice {ctx.slice.name!r}: all {len(chosen)} selected movements are unbarred, so "
        f"there is nothing a bar-anchored phase can read. The corpus could not determine "
        f"their metre and declined to invent one; pick a slice that holds barrable "
        f"movements, or repair the metre at source in "
        f"docs/Tier6_Reference/bach_catalogue.yaml and rebuild.")
    report = {"movements": len(barring.barrable), "selected": len(chosen),
              "first": barring.barrable[0], "last": barring.barrable[-1],
              "_ids": barring.barrable}
    unbarred = barring_note(barring, slice_name=ctx.slice.name)
    if unbarred:
        report["unbarred"] = unbarred
        logger.warning("%s", unbarred)
    # A genre slice's lower bound belongs IN the run record, not only in the log: the run
    # dir is what a later reader has, and "247 gigues" with no bound beside it reads as
    # the whole family.
    bound = coverage_note(ctx.conn, ctx.slice)
    if bound:
        report["genre_bound"] = bound
    return report


def phase_3_piece(ctx: Context) -> dict:
    """The per-movement digest: surface, streams, texture, landmarks, recurrence."""
    from analysis.piece.piece_digest import digest as piece_digest
    written = _write_each(ctx, "piece", ".txt",
                          lambda pid: piece_digest(ctx.conn, pid))
    return {"digests": written}


def phase_4_features(ctx: Context) -> dict:
    """The superset feature table -- one row per movement, the numeric surface every later
    judgement is thresholded against.

    It PARTITIONS the slice on whether each opening window holds a treble AND a bass, the
    same way phase 2 partitions on barrability and for the same reason (#0256). The feature
    reader now REFUSES a single-stream window instead of emitting a fabricated
    0.0/0.0/0.0 bass profile, and a driver that met that refusal one movement at a time
    would abort the whole slice on the first organ prelude whose opening 128 notes sit in
    one manual. The drop is REPORTED, never silent.
    """
    from analysis.features.features import features
    from analysis.io.stream_window import partition_splittable, splitting_note
    split = partition_splittable(ctx.conn, ctx.movements, limit=_OPENING)
    assert split.splittable, (
        f"slice {ctx.slice.name!r}: every movement exposes ONE stream in its first "
        f"{_OPENING} notes, so no feature row has a treble/bass pair to measure. Widen the "
        f"opening window, or pick a slice whose movements carry more than one actuator.")
    rows = [features(ctx.conn, i, pid, limit=_OPENING, roles=ctx.slice.voice_roles)
            for i, pid in enumerate(split.splittable, start=1)]
    path = os.path.join(ctx.out_dir, "features.json")
    _write(path, json.dumps([_asdict(r) for r in rows], indent=1))
    report = {"rows": len(rows), "path": path}
    note = splitting_note(split, slice_name=ctx.slice.name, limit=_OPENING)
    if note:
        report["single_stream"] = note
        logger.warning("%s", note)
    return report


def phase_5_form(ctx: Context) -> dict:
    """The whole-piece structural digest. The baroque corpus holds FULL movements, so form is
    already present -- there is no extraction step."""
    from analysis.form.form_digest import digest as form_digest
    written = _write_each(ctx, "form", ".txt",
                          lambda pid: form_digest(ctx.conn, pid, pid))
    return {"digests": written}


def phase_5b_tier2(ctx: Context) -> dict:
    """What the CORPUS states about each movement's tonal and formal architecture (#0258).

    Between form and device because it answers the same questions form does, from the other
    direction: the digest DERIVES a tonal path by heuristic and this READS the one the corpus
    holds. Every value carries `method` and `confidence` -- see `analysis.form.tier2_report`
    for why that is the module's whole discipline and for what the layers do NOT buy.
    """
    from analysis.form.tier2_report import report
    written = _write_each(ctx, "tier2", ".txt", lambda pid: report(ctx.conn, pid))
    return {"reports": written}


def phase_6_device(ctx: Context) -> dict:
    """DETECT: the device labels, with NO model step. `docs/detect_pass.md` documents this pass
    as producing byte-compatible labels deterministically, which is what makes the device leg
    part of a .cmd at all."""
    from analysis.device.detect_slice import analyse_piece
    from analysis.device.discovery_io import write_discovery
    from analysis.io.corpus_provenance import stamp_of
    detected = [analyse_piece(ctx.conn, pid) for pid in ctx.movements]
    _stamp_mined(ctx)
    path = os.path.join(ctx.out_dir, DETECTED)
    # STAMPED with the corpus these ids came from (#0201/#0204). Movement ids are assigned by
    # the build, and an unstamped discovery read against a later corpus does not fail -- every
    # id is present, pointing at different music. The stamp is what makes that detectable.
    write_discovery(Path(path), pieces=detected,
                    stamp=stamp_of(ctx.conn, os.path.basename(ctx.db_path)))
    return {"pieces": len(detected), "path": path}


def phase_7_gesture(ctx: Context) -> dict:
    """The gesture region: the 29-d vector of every clean two-voice movement.

    Selection is by CHANNEL count (the actuator count; `tracks` is posterity only) and the tonic
    is the catalogue key, falling back to the Tier-2 detected opening area -- both replacing
    `vPiece.Tracks`/`InferPitch`, which canonical does not have and which were measured
    unreliable. A region of zero is a legal state for a narrow slice, so it is REPORTED rather
    than asserted: the whole corpus is what makes this leg meaningful.

    The slice reaches both legs as a FILTER, not only as a label (#0228). It used to reach the
    miner as `composer` -- a naming argument -- and the region not at all, so a four-movement
    slice wrote the whole corpus's 247-piece grammar into the slice's own run directory, beside
    `piece/`, `form/` and `features.json`, which really were the slice's. Nothing in the
    directory said which file answered a different question.
    """
    from analysis.gesture.gesture_mine import mine_composer, save_grammar
    from analysis.gesture.gesture_regions import load_region
    from analysis.gesture.gesture_stats import zscore
    region = load_region(ctx.db_path, movements=ctx.movements)
    grammar = mine_composer(ctx.db_path, ctx.slice.name, movements=ctx.movements)
    _stamp_mined(ctx)
    path = os.path.join(ctx.out_dir, "gesture_grammar.yaml")
    # THROUGH `save_grammar`, the module's own writer (#0260). This wrote
    # `json.dumps(grammar["imitation"])` -- 2 of the mine's 236 numbers, under the whole
    # thing's filename. What it discarded was `marginals` + `succession` +
    # `conversation`: the per-voice figure vocabulary, the succession bigrams and
    # P(bass_rhythm | melody_rhythm), which IS the vocabulary tier the gesture leg exists
    # to extract, and the two keys (`composer`, `pieces`) that disclose an empty mine.
    # Every gesture_grammar.yaml in the checkout -- 8 of 8, across five slices -- held the
    # same 2-key fragment, and 25 of 68 addressable slices wrote a byte-identical
    # 40-character file whose reader could not tell "imitation degree 0.0" from "mined
    # nothing". Two writers for one artefact, and the one in use was not the one that
    # documents itself as the writer (A007/L017).
    save_grammar(grammar, path)
    return {"vectors": len(region),
            "dimensions": len(region[0]) if region else 0,
            "scaled": len(zscore([region])[0]) if region else 0,
            "grammar_pieces": grammar["pieces"], "grammar": path,
            "mined_from": len(ctx.movements)}


def phase_8_payload(ctx: Context) -> dict:
    """The hand-off to the model-interpretation leg: openings as .note text, form digests,
    Tier-2 reports and the projected feature rows under `payload/`, plus the roster and the
    feature table as args.json. This is where the deterministic engine stops and the agent
    step begins -- so the driver's job is to make that boundary explicit, not to pretend it
    runs the whole way.

    `prepare` writes args.json itself and reads it straight back through
    `workflow_args.load_args`, so the phase reports a payload that has already been proved
    complete against its own folder. This used to serialise the returned dict here -- a
    second writer for one artefact, and neither writer checked what it wrote.
    """
    from analysis.io.corpus_reader import note_text
    from analysis.io.reader import load_any
    from analysis.run import prepare
    from analysis.workflow_args import args_path
    payload = prepare(ctx.slice, ctx.db_path, ctx.out_dir, limit=_OPENING,
                      sample=ctx.sample)
    head = note_text(load_any(ctx.conn, ctx.movements[0], limit=8))
    return {"pieces": len(payload["feats"]), "path": args_path(ctx.out_dir),
            "sampled": len(payload["sample"]), "note_lines": len(head.splitlines())}


def phase_9_decorate(ctx: Context) -> dict:
    """DECORATE the slice to `.txt` -- the device analyser's Part 1, and the input the figure
    mine has been missing.

    This is the phase whose ABSENCE kept four modules dark. `figure_mine` reads a decorated
    `.txt` set, the committed `src/analysis/discovery/<workset>/decorated/` trees were deleted
    with the corpus rebuild, and nothing in the engine rebuilt them -- so `--decorated` had
    nowhere to point and the whole figure leg was declared unwireable. It was never
    unwireable: `device_probe.decorate` produces those exact bytes from an open connection,
    and `piece_key` takes the tonic from what the corpus STATES rather than guessing it
    (#0232). Deterministic, corpus-read-only, and it writes into the run directory.
    """
    from analysis.device.device_probe import decorate, piece_key
    written = _write_each(ctx, _DECORATED, ".txt",
                          lambda pid: decorate(ctx.conn, pid, *piece_key(ctx.conn, pid)),
                          root=ctx.out_dir)
    return {"pieces": written, "dir": os.path.join(ctx.out_dir, _DECORATED)}


def phase_10_grammar(ctx: Context) -> dict:
    """MINE the device grammar from phase 6's discovery: the relation graph + the per-type
    schedules.

    Wired on one condition, which is the whole reason it was not wired before: it writes into
    the RUN directory and never into `data/grammars/device_schedule/`. The freeze this leg sat
    under was never a property of the code -- it was `extract_type_grammars._DEFAULT_OUT_DIR`,
    a default argument pointing at the five grammars composition runs on at runtime. Passing
    `out_dir` makes the mine a read, and promoting a mined grammar into `data/` stays a
    separate, deliberate operator act with a diff to look at.

    The mine also measures each device's SPAN (`extract_span_bars`), which needs the composer's
    authored fallback spans to solve the ground device's residual.
    Nothing under src/analysis imports src/device_schedule or src/composition_model, so the
    ENTRY POINTS hand them down -- from `mine_inputs()`, the one map both this phase and
    `extract_type_grammars_cli` splat, so a new composer-side argument cannot reach one and miss
    the other (L017; it half-landed here first time and broke every full run).
    """
    from analysis.device.device_relations import grammar
    from analysis.device.discovery_io import load_discovery
    from analysis.device.extract_type_grammars import build_grammar
    from composition_model.device_schedule_geometry import mine_inputs
    discovery = Path(ctx.out_dir) / DETECTED
    pieces = load_discovery(discovery)
    assert pieces, (
        f"{discovery} holds no discovery pieces, so the grammar mine would report success "
        f"over nothing. Phase 6 must run before phase 10.")
    relations = os.path.join(ctx.out_dir, "grammar.json")
    _write(relations, json.dumps(grammar(pieces, ctx.conn), indent=1, ensure_ascii=False))
    out_dir = Path(ctx.out_dir) / _GRAMMARS
    summary = build_grammar(**mine_inputs(), discovery=discovery,
                            corpus_dir=os.path.dirname(ctx.db_path),
                            db=os.path.basename(ctx.db_path), out_dir=out_dir,
                            slice_name=ctx.slice.name)
    return {"pieces": len(pieces), "relations": relations,
            "grammars": str(out_dir), "types": summary}


def phase_12_cells(ctx: Context) -> dict:
    """MINE each source movement's INVARIANT CELL -- its identity-bearing rhythm + contour
    (+ seat evidence) -- into the slice's `cell_vocabulary.yaml`.

    The vocabulary the composer's cell draw consumes (operator ruling 2026-08-04: a
    prelude cell is a FIGURE from the slice's mined vocabulary, not a generated subject).
    Same rule as phases 10/11: into `data/mined/<slice>/` only; promoting a vocabulary
    into `data/grammars/` stays a deliberate operator act.
    """
    import json as _json

    from analysis.device.extract_cell_vocab import emit, mine_slice_cells
    from analysis.io.corpus_provenance import stamp_of, to_json
    vocab = mine_slice_cells(ctx.conn, list(ctx.movements))
    stamp = _json.dumps(to_json(stamp_of(ctx.conn, os.path.basename(ctx.db_path))))
    path = _write(os.path.join(ctx.out_dir, "cell_vocabulary.yaml"),
                  emit(ctx.slice.name, vocab, stamp_json=stamp))
    return {"pieces": len(ctx.movements), "cells": len(vocab.cells),
            "excluded": dict(sorted(vocab.excluded.items())), "path": path}


def phase_11_figure(ctx: Context) -> dict:
    """MINE the figure realisation recipes from the discovery + the decorated set.

    Same rule as phase 10: into the slice's own `data/mined/<slice>/`, never into the live
    `data/grammars/`. `mine_figure_recipes.run` already wrote its deliverable beside the rest of
    the slice's data, so this leg's only real blocker was the missing decorated set that phase 9
    now produces. The library is called directly rather
    than through that CLI: the engine is itself an entry point, and one tools/ script
    importing another would put an entry point on a library's import path (A009/A010).
    """
    from analysis.device import figure_mine, figure_recipes
    from analysis.device.discovery_io import load_decorated, load_discovery
    discovery = Path(ctx.out_dir) / DETECTED
    decorated = load_decorated(Path(ctx.out_dir) / _DECORATED)
    recipes, evidence = figure_mine.mine(load_discovery(discovery), decorated)
    _write(os.path.join(ctx.out_dir, "figure_recipes.yaml"),
           figure_recipes.emit_yaml(recipes))
    _write(os.path.join(ctx.out_dir, "figure_recipes.evidence.json"),
           json.dumps(evidence, indent=1, ensure_ascii=True))
    coverage = evidence["_global"]["coverage"]
    return {"decorated": len(decorated), "figures": len(recipes),
            "coverage_pct": coverage["coverage_pct"],
            "covered_cells": coverage["covered_cells"],
            "residue_cells": coverage["residue_cells"]}


PHASES: tuple[Phase, ...] = (
    Phase(1, "corpus", phase_1_corpus),
    Phase(2, "selection", phase_2_selection),
    Phase(3, "piece", phase_3_piece),
    Phase(4, "features", phase_4_features),
    Phase(5, "form", phase_5_form),
    # 5b, not 6: the numbers are cited in findings, run records and the operator's notes, so
    # renumbering the four phases after it would silently re-point every reference.
    Phase(5, "tier2", phase_5b_tier2),
    Phase(6, "device", phase_6_device),
    Phase(7, "gesture", phase_7_gesture),
    Phase(8, "payload", phase_8_payload),
    # The MINING legs, after the payload because they consume phase 6 and phase 9 rather than
    # feeding the agent step. They run every time and write only into the run directory
    # (operator ruling 2026-08-02: "the 11 flagged should have been run directly after the 8
    # phases, as part of the analyse pipeline").
    Phase(9, "decorate", phase_9_decorate),
    Phase(10, "grammar", phase_10_grammar),
    Phase(11, "figure", phase_11_figure),
    Phase(12, "cells", phase_12_cells),
)
_OPENING = 128          # notes of a movement's opening the feature/payload legs read
_DECORATED = "decorated"    # phase 9's .txt set, phase 11's input
_GRAMMARS = "grammars"      # phase 10's per-type schedules, NEVER data/grammars/
DETECTED = "detected_raw.json"


RUN_RECORD = "run.json"


def run_engine(slice_: Slice, db_path: str, out_dir: str, *,
               sample: int | None = None) -> list[tuple[Phase, dict, float]]:
    """Every phase in order, fail-fast. Returns (phase, report, seconds) per phase.

    It also PERSISTS the phase reports as `run.json` (#0260). A run directory carried no
    run record at all, so `genre_bound`, `unbarred`, the corpus stamp and `grammar_pieces:
    0` existed only in terminal scrollback -- which is what turned a phase report that
    honestly disclosed an empty mine into an undisclosed empty file on disk. D003: the
    trace must debug without the source.
    """
    os.makedirs(out_dir, exist_ok=True)
    from analysis.io.corpus_reader import open_ro
    conn = open_ro(db_path)
    ctx = Context(conn=conn, slice=slice_, db_path=db_path, out_dir=out_dir, sample=sample)
    results: list[tuple[Phase, dict, float]] = []
    for phase in PHASES:
        started = time.monotonic()
        report = phase.run(ctx)
        results.append((phase, report, time.monotonic() - started))
        if "_ids" in report:
            ctx = Context(conn=conn, slice=slice_, db_path=db_path, out_dir=out_dir,
                          movements=report.pop("_ids"), sample=sample)
    conn.close()
    _write(os.path.join(out_dir, RUN_RECORD), json.dumps(_run_record(slice_, results),
                                                         indent=2))
    return results


def _run_record(slice_: Slice, results: list[tuple[Phase, dict, float]]) -> dict:
    """The self-describing record of one run: what was asked for, and what each phase said.

    The SLICE is recorded as the operator named it, not as the ids it resolved to: ids do
    not survive a rebuild (#0226) and a record pinning them would go stale silently, which
    is how the six legacy work-sets died. The corpus stamp travels in phase 1's own report.
    """
    return {
        "slice": {"name": slice_.name, "catalog": slice_.catalog,
                  "numbers": list(slice_.numbers), "ordinals": list(slice_.ordinals),
                  "genre": slice_.genre, "work_genre": slice_.work_genre,
                  "limit": slice_.limit, "max_actuators": slice_.max_actuators,
                  "voice_roles": slice_.voice_roles,
                  "admit_solo_string": slice_.admit_solo_string},
        "phases": [{"number": phase.number, "name": phase.name,
                    "seconds": round(seconds, 3), "report": report}
                   for phase, report, seconds in results],
    }


def _stamp_mined(ctx: Context) -> str:
    """Create `data/mined/<slice>/` and date it. Idempotent; every mining phase calls it.

    A committed mined set is a claim about a corpus GENERATION, and movement ids do not
    survive a rebuild (#0226) -- so a permanent home makes the stamp MORE load-bearing, not
    less. Without it a later reader has an `imitative.yaml` mined from 8 pieces and no way to
    learn which 8, or from which corpus. The slice is recorded as the QUERY the operator
    named, never as the ids it resolved to: ids rot, queries re-resolve.
    """
    from analysis.io.corpus_provenance import stamp_of, to_json
    os.makedirs(ctx.out_dir, exist_ok=True)
    path = os.path.join(ctx.out_dir, "provenance.json")
    _write(path, json.dumps({
        "slice": {"name": ctx.slice.name, "catalog": ctx.slice.catalog,
                  "numbers": list(ctx.slice.numbers), "ordinals": list(ctx.slice.ordinals),
                  "genre": ctx.slice.genre, "work_genre": ctx.slice.work_genre,
                  "limit": ctx.slice.limit, "max_actuators": ctx.slice.max_actuators,
                  "voice_roles": ctx.slice.voice_roles,
                  "admit_solo_string": ctx.slice.admit_solo_string},
        "corpus": to_json(stamp_of(ctx.conn, os.path.basename(ctx.db_path))),
        "movements": list(ctx.movements),
    }, indent=2))
    return path


def _write_each(ctx: Context, name: str, suffix: str,
                render: Callable[[int], str], *, root: str = "") -> int:
    directory = os.path.join(root or ctx.out_dir, name)
    os.makedirs(directory, exist_ok=True)
    for pid in ctx.movements:
        _write(os.path.join(directory, f"{pid}{suffix}"), render(pid))
    return len(ctx.movements)


def _write(path: str, text: str) -> str:
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(text)
    return path


def _asdict(row: object) -> dict:
    from dataclasses import asdict
    return asdict(row)


def _table_rows(conn: sqlite3.Connection, table: str) -> int:
    present = conn.execute("SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = ?",
                           (table,)).fetchone()
    if present is None:
        return 0
    return int(conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0])


def _list_genres(db_path: str) -> int:
    """The addressable genre vocabulary -- what `--genre` / `--work-genre` may be given.

    Discoverability is not a nicety here: the vocabulary is the CATALOGUE's, not a
    general vocabulary of Baroque genres, so guessing at it produces a throw rather than
    an analysis. Printing the per-genre count with it also shows the operator, before any
    run, how thin a family is.
    """
    from analysis.io.corpus_reader import open_ro
    from analysis.io.selection import genre_coverage, genre_vocabulary
    conn = open_ro(db_path)
    for field, flag in (("genre", "--genre"), ("work_genre", "--work-genre")):
        carrying, total = genre_coverage(conn, field)
        logger.info(f"\n{flag}  ({carrying} of {total} movements carry a {field})")
        for name in genre_vocabulary(conn, field):
            count = conn.execute(
                f"SELECT COUNT(*) FROM vMovement WHERE {field} = ?", (name,)).fetchone()[0]
            logger.info(f"  {count:5d}  {name}")
    conn.close()
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Run the whole analysis engine over a slice.")
    ap.add_argument("--name", default="engine", help="slice name; names data/mined/<name>/")
    ap.add_argument("--db", default=DEFAULT_DB)
    ap.add_argument("--corpus", default=default_corpus())
    ap.add_argument("--out", default=None, help="the slice's data dir (default data/mined/<name>)")
    ap.add_argument("--sample", type=int, default=None,
                    help="movements the agent phase profiles (#0277); 0 = the whole roster")
    ap.add_argument("--coverage", action="store_true",
                    help="measure src/analysis coverage and print the 0%% flag list")
    ap.add_argument("--list-genres", action="store_true",
                    help="print the genres this corpus can be sliced by, and exit")
    add_slice_args(ap)
    ns = ap.parse_args()
    out_dir = ns.out or mined_dir(ns.name)
    db_path = os.path.join(ns.corpus, ns.db)
    slice_ = slice_from_ns(ns, name=ns.name)
    if ns.list_genres:
        return _list_genres(db_path)
    if ns.coverage:
        from analysis_coverage import run_measured
        return run_measured(slice_, db_path, out_dir, repo=_REPO, flags=FLAGS)
    for phase, report, seconds in run_engine(slice_, db_path, out_dir, sample=ns.sample):
        logger.info(f"phase {phase.number} {phase.name:10s} {seconds:7.1f}s  {report}")
    logger.info(f"ENGINE GREEN: {out_dir}")
    return 0


if __name__ == "__main__":                       # CLI entry (L016: output only here)
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    raise SystemExit(main())
