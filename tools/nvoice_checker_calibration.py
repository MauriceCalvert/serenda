# lawcheck: M008 analysis tool -- S0 checker tier calibration: a flat set of single-purpose readers and per-kind tallies building one report
"""nvoice_checker_calibration -- the production piece checker over BACH's own notes, at 2, 3 and 4 voices.

Design: `docs/Tier3_Design/prelude_voices.md` revision 4, sec 4.11 and sec 10 S0 ("Checker calibration on
Bach"); ruling R11(iv): the tier calibration on figural-13 and cleaned FIG_SOLO is REQUIRED before the first
N-voice audition, and any error kind firing on Bach beyond its 2-part calibration goes to the operator before S3.
The 2-part calibration it is compared against is the 2026-08-28 one (`common/constants_piece.py`,
`docs/Tier3_Design/checker_bach_calibration.md`), measured over the two-part inventions.

WHAT RUNS. `checker.piece_checker.check_piece`, imported, called the way the existing Bach calibration calls it
(`analysis.proof.corpus_check`): `spans=None` (no R016 span check, and no cadence windows, so every cadence-scoped
kind returns at WARNING), `harmonic_grid=None` (no chromatic warrant, no cross relation, no chord statement:
Bach's plan did not survive him), `voice_ranges=None` (`PIECE_DEFAULT_RANGE`, the harpsichord compass),
`voice_bodies=None` (every pair one shared keyboard body). Severity is the checker's own D012 tier; the
existing corpus rung re-tiers `literal_repeat` to warning (#0236) and that is recorded, not applied.

WHICH NOTES. The population is `nvoice_corpus`'s (selection, never separation): a voice is one selected stream --
an actuator (STREAMS, N=2/3) or the picked actuator of a merged organ doubling line (LINES, N=4). Stray actuators
and doubling copies are dropped and counted. Each voice's notes come through the corpus's one engine-shaped reader
`analysis.io.canonical_stream.signed_streams` (ornaments signed, #0235), exactly as the existing calibration reads
them; voice index = the one geometry's rank (0 = top). A co-onset group inside one voice is handed over whole: the
checker's own line reader (`theory.voice_line`) reads its LOWEST member and leaves the rest invisible to the
vertical checks; the count is recorded.

TWO READINGS OF LENGTH. `ioi` (primary, the existing calibration's): `tNote.Duration`, the inter-onset interval, so a
note sounds through any rest that follows it. `gate` (sensitivity): each non-ornament note clipped to its onset
group's MIDI gate (`release_tick`), floored at the one geometry's MIN_GATE -- nvoice_corpus's sounding end. A fault
present in one reading and absent in the other (same kind, onset, voices) is a length-reading artefact candidate,
listed per kind; `both` keeps only the faults found in both readings, the count no length reading manufactures.
Neither reading is notation: ioi sustains through written rests, and the gate carries the source file's
articulation (`gate_ioi_median` per movement).

CAVEAT #0471 (named in every output): the source MIDI stores a unison once, and some notes sit on another voice's
actuator, so `voice_unison` is a lower bound and a vertical fault can stand where a voice's note is missing.

  .venv\\Scripts\\python.exe tools\\nvoice_checker_calibration.py --db D:\\projects\\serenda\\corpus\\canonical.db
"""
from __future__ import annotations

import argparse
import collections
import math
import sqlite3
import statistics
import sys
from dataclasses import dataclass
from fractions import Fraction
from typing import Callable, Mapping, Sequence

import yaml

import nvoice_corpus as nc
from analysis.io.barring import partition_barrable
from analysis.io.canonical_grid import MovementGrid, movement_grid
from analysis.io.canonical_stream import signed_streams
from analysis.io.selection import Slice, select_movements
# `_GENERATOR_CALIBRATED` is private to corpus_check and imported anyway, deliberately: this table REPORTS which
# kinds the existing corpus rung re-tiers to warning (#0236), and copying that set here would give the fact two
# homes (L017) and let them drift apart silently -- the one thing the column exists to show. Reading the private
# name is the lesser fault, and the fix is OWED SRC WORK, recorded in the artefact (`OWED_SRC_WORK`): promote it in
# `analysis.proof.corpus_check` to a public name (or a `retiered_to_warning()` reader) and import that. This tool
# may not edit src/ (S0 scope), so it is reported, not done.
from analysis.proof.corpus_check import _GENERATOR_CALIBRATED, movement_notes, simultaneity_refusal
from checker.piece_checker import check_piece
from checker.piece_checker_faults import PieceFault
from common.constants import (
    PIECE_CADENCE_SCOPED_KINDS, PIECE_ERROR_KINDS, PIECE_VALID_METRE_DENOMINATORS, PIECE_WARNING_KINDS,
)
from common.domain import Note
from corpus.tools.canonical.quantise_grid import whole_notes

TOOL = "tools/nvoice_checker_calibration.py"
TOPIC = "checker_calibration"
CALIBRATION_FILE = "calibration.yaml"
FAULT_LINES_FILE = "listed_tier_faults.yaml"
READING_IOI = "ioi"
READING_GATE = "gate"
READING_BOTH = "both"
READINGS = (READING_IOI, READING_GATE)
STREAM_READINGS = READINGS + (READING_BOTH,)
TIER_ERROR = "error"
TIER_CADENCE = "cadence_scoped"
TIER_WARNING = "warning"
LISTED_TIERS = (TIER_ERROR, TIER_CADENCE)
PER_BARS = 100
RATE_DECIMALS = 3
MIN_GATE = Fraction(nc.MIN_GATE)
CHECK_DEGREE = 1   # `Note.degree` placeholder: no corpus fact, read only by the checks this call does not run
TARGETS = (nc.population("fig13"), nc.population("fig4_solo_clean"))
STREAM_REFERENCES = (nc.population("prel2fig"), nc.population("inv2fig"))
CALIBRATION = "calibration_inventions"
CALIBRATION_SLICE = Slice(name=CALIBRATION, catalog=nc.BWV, work_genre="invention")
CALIBRATION_VOICES = 2
CALIBRATION_CITE = ("the 2026-08-28 Bach tier calibration re-run on today's checker and corpus: "
                    "corpus_check_cli --catalog BWV --work-genre invention (barrable, simultaneity refusals out), "
                    "notes by analysis.proof.corpus_check.movement_notes")
# The 2026-08-28 record (laws.md D012, checker_bach_calibration.md sec 1), under THAT day's checker: a citation,
# shown beside today's re-run so drift is visible. Not a band.
CALIBRATION_RECORDED = {"parallel_perfect": 16, "voice_crossing": 10, "voice_unison": 5, "movements": 14}
TARGET_NAMES = tuple(p.name for p in TARGETS)
FAULT_LINES_SCOPE = ("every error and cadence-scoped fault on the target populations (fig13, fig4_solo_clean), and every "
                     "error fault on the references, in both length readings; warnings are tallied in calibration.yaml only")
IOI_REFERENCES = (nc.population("prel2fig").name, CALIBRATION)
GATE_REFERENCES = (nc.population("prel2fig").name,)   # the calibration re-run is its own ioi reading only (gate and both lists)
_GATE_SQL = ("SELECT n.onset_tick, n.release_tick FROM tNote n WHERE n.actuator = ? "
             "AND NOT EXISTS (SELECT 1 FROM tNoteJunk j WHERE j.note = n.ID)")
_ACTUATOR_ID_SQL = "SELECT ordinal, ID FROM tActuator WHERE movement = ?"
_ACTUATOR_COUNT_SQL = "SELECT COUNT(*) FROM tActuator WHERE movement = ?"
_YAML_WIDTH = 120              # calibration.yaml: the staged S0 width, as every other nvoice artefact
_YAML_WIDTH_FAULT_LINES = 200  # listed_tier_faults.yaml: one fault per line, and a fault line is longer
CAVEAT_SPANS = ("spans=None: no R016 span check and no cadence windows, so unprepared_dissonance, masked_resolution "
                "and exposed_second_over_sustain return at WARNING here; in production each is an ERROR inside an "
                "authentic-cadence span. Their counts are listed under tier cadence_scoped, not as errors fired")
CAVEAT_CHORDS = ("a co-onset group inside one voice is read by the checker as its LOWEST member (theory.voice_line); "
                 "its other members are invisible to every vertical check (chord_groups counts them)")
CAVEAT_LENGTH = ("ioi (primary) is tNote.Duration, the inter-onset interval: a note sounds through a following rest. "
                 "gate clips it to the MIDI gate, a performance length. length_reading_delta names faults that "
                 "exist in only one reading")
CAVEAT_BODIES = ("voice_bodies=None: every pair is one keyboard body, so an organ pedal line crossing a manual line "
                 "is reported as voice_crossing")
CAVEAT_KEYS = ("#0405 and #0404 do not reach this table: no key, chord or harmonic grid is read (harmonic_grid=None)")
LISTING_RULE = (
    "a kind is listed when its production tier is error or cadence_scoped (constants_piece.py) and, on a target "
    "population (fig13 at N=3, fig4_solo_clean at N=4), its ioi-reading count is > 0 and its rate per 100 checked "
    "bars exceeds that kind's rate on prel2fig OR on the calibration inventions. Rates per voice pair (or per voice) "
    "are shown beside it and are not used to list. The gate and both-readings lists compare against prel2fig's same "
    "reading only (the calibration re-run has one reading).")
# Bars: this table counts MOVEMENT bars (bars_of, the checker's own onsets). The census counts FULL bars, a
# different unit, so a population measured both ways carries both counts -- the reader must not compare a rate per
# 100 movement bars with a census share. Cited, one home, with its source.
# A007: the count is the population's OWN `design_bars`, read from `data/selection/populations.yaml`,
# where it is already stated in census full bars. Typing 158 again here was a second home for one
# measurement, and the two could part on a re-derivation without anything noticing.
CENSUS_FULL_BARS: Mapping[str, int] = {
    p.name: p.design_bars for p in nc.POPULATIONS
    if p.bar_measure == nc.BAR_MEASURE_CENSUS_FULL and p.design_bars and p in TARGETS}
CENSUS_FULL_BARS_CITE = "data/selection/populations.yaml (each population's own design_bars, in census full bars)"
BAR_UNIT_NOTE = ("checked_bars are MOVEMENT bars on the checker's own onsets; census_full_bars is the census's own "
                 f"unit for the same population, cited from {CENSUS_FULL_BARS_CITE}. Every rate here is per 100 "
                 "movement bars.")
RANGE_KIND = "range"
RANGE_EXPECTATION = (
    "PRE-STATED EXPECTATION (sec 4.11 / R11(iv)): voice_ranges=None, so every voice is judged against "
    "PIECE_DEFAULT_RANGE, the harpsichord compass -- Bach's own keyboard notes should sit inside it, so `range`, an "
    "unconditional ERROR kind, was expected to fire 0 times on every population here. BREACHED, on the prel2fig "
    "2-voice reference only (per_population below; 0 on both targets). The breach is reported, not tuned: the range "
    "is the production one and no band was moved. It is a CORPUS-SOURCE question, not a checker question (triage).")
RANGE_TRIAGE = (
    "TRIAGE NOTE, not a filed finding: every `range` firing in this run sits in ONE bar of one reference movement -- "
    "BWV 847.1 bar 30, top voice, four onsets, G6 and G#6 against the default compass top F6 (the lines are under "
    "per_population). sec 4.11 reads it as a probable source-MIDI OCTAVE DISPLACEMENT in that bar, which is a "
    "CORPUS-SOURCE question, not a checker or an engine one: it is settled by reading bar 30 of the source file "
    "against its neighbours, and filed against the corpus only if the displacement is real. Nothing in this "
    "calibration rests on it -- `range` fires 0 on both target populations, and prel2fig is a reference.")
# Kinds whose tier would list them, and which THIS call cannot exercise at all: named so the reader never reads
# their absence as evidence. `cannot_run_record` asserts each is a real kind and that none fired in the run.
CANNOT_RUN: Mapping[str, str] = {
    "span_boundary": "spans=None: there is no R016 structural span to bound",
    "unwarranted_chromatic": "harmonic_grid=None: no warranted chromatic to read a note against",
    "cross_relation": "harmonic_grid=None: no slot to read a pair of spellings against",
    "chord_not_stated": "harmonic_grid=None: no planned chord whose tones could go unstated",
    "unrooted_arrival": "harmonic_grid=None: no planned arrival whose root could be missing",
}
CANNOT_RUN_NOTE = ("these kinds are NOT measured by this calibration and their zero counts are not evidence: the call "
                   "gives the checker no spans and no harmonic grid, so the checks never run. R11(iv) must read them "
                   "as unmeasured, and S3's dark renders are where they first fire.")
REVISIONS: tuple[str, ...] = (
    "2026-09-17 post-run fixes (S0 verifier findings, prelude_voices.md sec 10 S0 'Calibration'); the corpus stamp, "
    "the populations and every measured count are unchanged -- the run is the same run, re-derived.",
    "ADDED to the artefact, nothing measured moved: census_full_bars beside checked_bars with the unit note (fig4's "
    "158 census full bars against its 308 movement bars); range_expectation, which states the pre-stated 0-firing "
    "expectation, says it was BREACHED on the prel2fig reference and stages every firing with its bar; the BWV 847.1 "
    "bar 30 triage note (a probable source-MIDI octave displacement, NOT a filed finding); kinds_that_cannot_run, "
    "naming span_boundary, unwarranted_chromatic, cross_relation, chord_not_stated and unrooted_arrival with why, so "
    "their absence is never read as evidence; owed_src_work for the private import.",
    "the corpus-shape guards are named functions with reject fixtures (require_single_metre, require_grid_metre, "
    "require_bar_agreement, require_calibration_voices), the 1-based bar arithmetic of fault_line is tested, and the "
    "actuator-count SQL and the two YAML widths are constants.",
)
OWED_SRC_WORK = (
    "`_GENERATOR_CALIBRATED` is imported from `analysis.proof.corpus_check` although it is private, so the "
    "corpus_check_retiers_to_warning column reads the SAME set the corpus rung applies (#0236) instead of a second "
    "copy (L017). OWED src work, outside S0's scope: promote it to a public name or a reader in that module and "
    "import that. Until then this column is exact but reads a private name.")


# --- pure core -----------------------------------------------------------------------------------------------

@dataclass(frozen=True)
class CheckedMovement:
    key: nc.MovementKey
    movement_id: int
    voices: int
    metre: tuple[int, int]
    bars: int
    notes: int
    dropped_notes: int                    # stray actuators and doubling copies not read as voices
    chord_groups: int                     # co-onset groups inside one voice (the checker reads their lowest member)
    collapse_refusals: int                # ornament groups the signing pass declined to name
    faults: Mapping[str, tuple[PieceFault, ...]]   # reading -> faults
    gate_ioi_median: float | None = None  # median gate/ioi over non-ornament notes (None: one reading only)


@dataclass(frozen=True)
class Refusal:
    key: nc.MovementKey
    movement_id: int
    reason: str


def metre_refusal(metre: tuple[int, int]) -> str:
    """Why `check_piece` cannot take this metre, or '' (it asserts the denominator; a refusal is recorded instead)."""
    if metre[1] in PIECE_VALID_METRE_DENOMINATORS:
        return ""
    return (f"metre {metre[0]}/{metre[1]}: check_piece takes denominators {sorted(PIECE_VALID_METRE_DENOMINATORS)} "
            f"only; re-notating the bar would invent its beats, so the movement is refused")


def onset_gates(rows: Sequence[tuple[int, int]], offset_of: Callable[[int], Fraction],
                ppq: int) -> dict[Fraction, Fraction]:
    """Onset (whole notes) -> the longest gate among the notes struck there. External data: a release before its
    onset is refused, never clamped."""
    gates: dict[Fraction, Fraction] = {}
    for onset_tick, release_tick in rows:
        assert release_tick >= onset_tick, (
            f"tNote onset_tick {onset_tick} has release_tick {release_tick} before it: a gate cannot be negative; "
            f"the load pass wrote a bad row, fix it at source")
        onset = offset_of(onset_tick)
        gates[onset] = max(gates.get(onset, Fraction(0)), whole_notes(tick=release_tick - onset_tick, ppq=ppq))
    return gates


def gate_reading(notes: Sequence[Note], gates: Mapping[int, Mapping[Fraction, Fraction]]) -> list[Note]:
    """Each non-ornament note clipped to its onset group's gate (floored at MIN_GATE); a signed ornament keeps its
    written span. Every clipped note must find its gate: a miss means the streams and the gate rows disagree."""
    out = []
    for n in notes:
        if n.ornament is not None:
            out.append(n)
            continue
        assert n.voice in gates and n.onset in gates[n.voice], (
            f"voice {n.voice} onset {n.onset}: no gate row for this note; the signed stream and tNote disagree")
        gate = max(gates[n.voice][n.onset], MIN_GATE)
        out.append(Note(pitch=n.pitch, onset=n.onset, duration=min(n.duration, gate), voice=n.voice,
                        degree=n.degree, ornament=n.ornament))
    return out


def gate_ioi_median(notes: Sequence[Note], gated: Sequence[Note]) -> float:
    """Median of gate-reading length over ioi length, non-ornament notes, pairwise in order."""
    assert len(notes) == len(gated), "gate_ioi_median: the two readings must hold the same notes"
    ratios = [float(g.duration / n.duration) for n, g in zip(notes, gated) if n.ornament is None]
    assert ratios, "gate_ioi_median: no non-ornament note to compare"
    return round(statistics.median(ratios), RATE_DECIMALS)


def both_readings(ioi: Sequence[PieceFault], gate: Sequence[PieceFault]) -> tuple[PieceFault, ...]:
    """The ioi faults the gate reading also finds (same kind, onset, voices)."""
    found = {fault_identity(f) for f in gate}
    return tuple(f for f in ioi if fault_identity(f) in found)


def chord_groups(notes: Sequence[Note]) -> int:
    """Co-onset groups of more than one note inside one voice."""
    counts = collections.Counter((n.voice, n.onset) for n in notes)
    return sum(1 for c in counts.values() if c > 1)


def bars_of(notes: Sequence[Note], metre: tuple[int, int]) -> int:
    """floor(last onset / bar) + 1, the one geometry's bar count, on the checker's own onsets."""
    assert notes, "bars_of: no notes"
    bar = Fraction(metre[0], metre[1])
    return math.floor(max(n.onset for n in notes) / bar) + 1


def tier_of(kind: str) -> str:
    """The production D012 tier of a fault kind (constants_piece.py). An unknown kind throws."""
    if kind in PIECE_ERROR_KINDS:
        return TIER_ERROR
    if kind in PIECE_CADENCE_SCOPED_KINDS:
        return TIER_CADENCE
    assert kind in PIECE_WARNING_KINDS, f"fault kind {kind!r} has no tier in constants_piece.py; add it there first"
    return TIER_WARNING


def units(voices: int, arity: int) -> int:
    """How many voice tuples a kind of this arity can fire on: pairs (2), voices (1), the piece (0)."""
    assert 0 <= arity <= voices, f"units: a {arity}-voice fault cannot occur among {voices} voices"
    return math.comb(voices, arity)


def run_checker(notes: Sequence[Note], metre: tuple[int, int]) -> tuple[PieceFault, ...]:
    """The production checker, called as the existing Bach calibration calls it."""
    return tuple(check_piece(notes=list(notes), metre=metre))


def rate(count: int, bars: int, unit_count: int = 1) -> float:
    assert bars > 0 and unit_count > 0, f"rate: bars {bars} and units {unit_count} must be positive"
    return round(PER_BARS * count / (bars * unit_count), RATE_DECIMALS)  # lawcheck: L028 a reporting rate (faults per 100 bars per voice tuple) measured on Bach, never a musical quantity


def fault_identity(f: PieceFault) -> tuple[str, Fraction, tuple[int, ...]]:
    return f.kind, f.onset, f.voices


def reading_delta(movements: Sequence[CheckedMovement], kind: str) -> dict[str, int]:
    """Faults of `kind` found under one length reading and not the other, summed over movements."""
    only_ioi = only_gate = 0
    for m in movements:
        ioi = {fault_identity(f) for f in m.faults[READING_IOI] if f.kind == kind}
        gate = {fault_identity(f) for f in m.faults.get(READING_GATE, ()) if f.kind == kind}
        only_ioi += len(ioi - gate)
        only_gate += len(gate - ioi)
    return {"ioi_only": only_ioi, "gate_only": only_gate}


def kind_table(movements: Sequence[CheckedMovement], voices: int, reading: str) -> dict[str, dict[str, object]]:
    """Per kind: tier, arity, count by severity, rate per 100 bars, per unit, movements firing."""
    bars = sum(m.bars for m in movements)
    faults = [(m, f) for m in movements for f in m.faults.get(reading, ())]
    table: dict[str, dict[str, object]] = {}
    for kind in sorted({f.kind for _, f in faults}):
        mine = [(m, f) for m, f in faults if f.kind == kind]
        arities = sorted({len(f.voices) for _, f in mine})
        count = len(mine)
        table[kind] = {
            "tier": tier_of(kind), "arity": arities, "count": count,
            "by_severity": dict(sorted(collections.Counter(f.severity for _, f in mine).items())),
            "rate_per_100_bars": rate(count, bars),
            "rate_per_100_bars_per_unit": rate(count, bars, units(voices, arities[0])) if len(arities) == 1 else None,
            "movements_firing": len({m.key for m, _ in mine}),
            "corpus_check_retiers_to_warning": kind in _GENERATOR_CALIBRATED}
    return table


def beyond(target: Mapping[str, object] | None, reference: Mapping[str, object] | None) -> bool:
    """Target fires, and above the reference's rate per 100 bars (a kind absent from the reference has rate 0)."""
    if target is None or not target["count"]:
        return False
    reference_rate = 0.0 if reference is None else float(reference["rate_per_100_bars"])
    return float(target["rate_per_100_bars"]) > reference_rate


def operator_list(tables: Mapping[str, Mapping[str, Mapping[str, object]]],
                  references: Sequence[str]) -> list[dict[str, object]]:
    """LISTING_RULE over one reading's tables ({population name: {kind: row}}) against the named references."""
    listed = []
    for target in (p.name for p in TARGETS):
        for kind, row in tables[target].items():
            if row["tier"] not in LISTED_TIERS:
                continue
            over = [ref for ref in references if beyond(row, tables[ref].get(kind))]
            if not over:
                continue
            listed.append({"population": target, "kind": kind, "tier": row["tier"], "count": row["count"],
                           "rate_per_100_bars": row["rate_per_100_bars"],
                           "rate_per_100_bars_per_unit": row["rate_per_100_bars_per_unit"],
                           "beyond": over, "references": {
                               ref: (tables[ref][kind]["rate_per_100_bars"] if kind in tables[ref] else 0.0)
                               for ref in references}})
    return listed


# --- corpus readers ------------------------------------------------------------------------------------------

def require_single_metre(segments: int, key: nc.MovementKey) -> None:
    """check_piece takes ONE metre for the whole piece: a movement with a metre change is a corpus question, not a
    piece to re-notate here."""
    assert segments == 1, (
        f"{key.label}: {segments} metre segments; check_piece takes one metre for the whole piece")


def require_grid_metre(grid_metre: tuple[int, int], movement_metre: tuple[int, int], key: nc.MovementKey) -> None:
    """The grid's metre and tMovement's must agree; they are the same fact read twice, and a disagreement makes
    every bar number and rate below it meaningless."""
    assert grid_metre == movement_metre, (
        f"{key.label}: grid metre {grid_metre} differs from tMovement {movement_metre[0]}/{movement_metre[1]}")


def require_bar_agreement(checker_bars: int, geometry_bars: int, key: nc.MovementKey) -> None:
    """The bar count on the checker's own onsets must equal the one geometry's: a disagreement is the grid origin
    against tNote.Offset, a corpus question to settle before any rate per 100 bars is read."""
    assert checker_bars == geometry_bars, (
        f"{key.label}: {checker_bars} bars on the checker's onsets vs {geometry_bars} in the one geometry; the grid "
        f"origin and tNote.Offset disagree, a corpus question to settle before any rate is read")


def require_calibration_voices(voices: int, movement_id: int) -> None:
    """The 2026-08-28 calibration population is two-part: a movement with another voice count is not that run."""
    assert voices == CALIBRATION_VOICES, f"movement {movement_id}: {voices} actuators, the calibration is two-part"


def single_metre(grid: MovementGrid, key: nc.MovementKey) -> tuple[int, int]:
    require_single_metre(len(grid.metre.segments), key)
    segment = grid.metre.segments[0]
    return segment.num, segment.den


def piece_notes(conn: sqlite3.Connection, piece: nc.NVoicePiece) -> tuple[list[Note], dict[int, dict[Fraction, Fraction]], int, int]:
    """(ioi notes, gates by voice, dropped notes, collapse refusals) for the selected streams, voice = rank."""
    grid = movement_grid(conn, piece.movement_id)
    metre = single_metre(grid, piece.key)
    require_grid_metre(metre, (piece.time_num, piece.time_den), piece.key)
    ids = {int(o): int(i) for o, i in conn.execute(_ACTUATOR_ID_SQL, (piece.movement_id,))}
    signed, refusals = signed_streams(conn, piece.movement_id, grid=grid, metre=metre)
    chosen = [ids[v.source] for v in piece.voices]
    notes = [Note(pitch=s.pitch, onset=s.onset, duration=s.duration, voice=rank, degree=CHECK_DEGREE,
                  ornament=s.ornament) for rank, aid in enumerate(chosen) for s in signed[aid]]
    gates = {rank: onset_gates(conn.execute(_GATE_SQL, (aid,)).fetchall(),
                               lambda tick: grid.offset(onset_tick=tick), grid.ppq)
             for rank, aid in enumerate(chosen)}
    dropped = sum(len(stream) for aid, stream in signed.items() if aid not in chosen)
    own = sum(1 for why in refusals if any(why.startswith(f"actuator {aid}:") for aid in chosen))
    return sorted(notes, key=lambda n: (n.onset, -n.pitch)), gates, dropped, own


def check_streams_member(conn: sqlite3.Connection, piece: nc.NVoicePiece) -> CheckedMovement | Refusal:
    metre = (piece.time_num, piece.time_den)
    why = metre_refusal(metre)
    if why:
        return Refusal(piece.key, piece.movement_id, why)
    notes, gates, dropped, refused = piece_notes(conn, piece)
    bars = bars_of(notes, metre)
    require_bar_agreement(bars, piece.n_bars, piece.key)
    gated = gate_reading(notes, gates)
    ioi, gate = run_checker(notes, metre), run_checker(gated, metre)
    faults = {READING_IOI: ioi, READING_GATE: gate, READING_BOTH: both_readings(ioi, gate)}
    return CheckedMovement(key=piece.key, movement_id=piece.movement_id, voices=len(piece.voices), metre=metre,
                           bars=bars, notes=len(notes), dropped_notes=dropped, chord_groups=chord_groups(notes),
                           collapse_refusals=refused, faults=faults, gate_ioi_median=gate_ioi_median(notes, gated))


def calibration_members(conn: sqlite3.Connection) -> tuple[list[CheckedMovement], list[Refusal]]:
    """The 2026-08-28 calibration population and note path, re-run (ioi reading only: it is that run)."""
    ids = tuple(select_movements(conn, CALIBRATION_SLICE))
    barring = partition_barrable(conn, ids)
    refusals = [Refusal(nc.key_of(conn, m), m, "unbarred") for m in barring.unbarred]
    checked: list[CheckedMovement] = []
    for mid in barring.barrable:
        why = simultaneity_refusal(conn, mid)
        if why:
            refusals.append(Refusal(nc.key_of(conn, mid), mid, why))
            continue
        notes, metre = movement_notes(conn, mid)
        voices = len({n.voice for n in notes})
        require_calibration_voices(voices, mid)
        checked.append(CheckedMovement(key=nc.key_of(conn, mid), movement_id=mid, voices=voices, metre=metre,
                                       bars=bars_of(notes, metre), notes=len(notes), dropped_notes=0,
                                       chord_groups=chord_groups(notes), collapse_refusals=0,
                                       faults={READING_IOI: run_checker(notes, metre)}))
    return checked, refusals


def _note_shape(notes: Sequence[Note]) -> list[tuple[Fraction, int, Fraction, int, str | None]]:
    return sorted((n.onset, n.pitch, n.duration, n.voice, n.ornament) for n in notes)


def note_path_agreement(conn: sqlite3.Connection, pieces: Sequence[nc.NVoicePiece]) -> dict[str, object]:
    """On every 2-voice member the calibration reader can take whole (no double-stop, no stray actuator), this tool's
    ioi notes must equal `movement_notes`' -- the proof that both calibrations read one surface."""
    agree, differ, skipped = [], [], []
    for piece in pieces:
        total = int(conn.execute(_ACTUATOR_COUNT_SQL, (piece.movement_id,)).fetchone()[0])
        if simultaneity_refusal(conn, piece.movement_id) or total != len(piece.voices):
            skipped.append(piece.key.as_triple())
            continue
        mine = piece_notes(conn, piece)[0]
        theirs = movement_notes(conn, piece.movement_id)[0]
        (agree if _note_shape(mine) == _note_shape(theirs) else differ).append(piece.key.as_triple())
    return {"agree": agree, "differ": differ, "not_comparable": skipped}


# --- report ----------------------------------------------------------------------------------------------------

def movement_record(m: CheckedMovement) -> dict[str, object]:
    return {"movement": m.key.as_triple(), "metre": f"{m.metre[0]}/{m.metre[1]}", "bars": m.bars, "notes": m.notes,
            "dropped_notes": m.dropped_notes, "chord_groups": m.chord_groups, "collapse_refusals": m.collapse_refusals,
            "gate_ioi_median": m.gate_ioi_median,
            "faults": {reading: dict(sorted(collections.Counter(f"{f.kind}:{f.severity}" for f in fs).items()))
                       for reading, fs in m.faults.items()}}


def fault_line(f: PieceFault, reading: str, metre: tuple[int, int]) -> str:
    """One fault as '<reading> bar <1-based bar>+<in-bar offset> voices <v..> <kind> [<severity>]: <detail>'."""
    bar = Fraction(metre[0], metre[1])
    index = math.floor(f.onset / bar)
    return (f"{reading} bar {index + 1}+{f.onset - index * bar} voices {list(f.voices)} {f.kind} [{f.severity}]: "
            f"{f.detail}")


def fault_lines(movements: Sequence[CheckedMovement], tiers: Sequence[str]) -> dict[str, list[str]]:
    """{movement label: every fault of the given tiers, both readings}, onset order within a reading."""
    out: dict[str, list[str]] = {}
    for m in movements:
        lines = [fault_line(f, reading, m.metre) for reading, faults in m.faults.items() for f in faults
                 if reading in READINGS and tier_of(f.kind) in tiers]
        if lines:
            out[m.key.label] = lines
    return out


@dataclass(frozen=True)
class PopulationRun:
    name: str
    voices: int
    cite: str
    movements: tuple[CheckedMovement, ...]
    refusals: tuple[Refusal, ...]
    readings: tuple[str, ...]

    def table(self, reading: str) -> dict[str, dict[str, object]]:
        assert reading in self.readings, f"{self.name}: reading {reading!r} was not run (ran {list(self.readings)})"
        return kind_table(self.movements, self.voices, reading)


def population_record(run: PopulationRun) -> dict[str, object]:
    kinds = sorted({f.kind for m in run.movements for fs in m.faults.values() for f in fs})
    return {
        "voices": run.voices, "cite": run.cite, "checked_movements": len(run.movements),
        "checked_bars": sum(m.bars for m in run.movements), "bar_unit": BAR_UNIT_NOTE,
        "census_full_bars": CENSUS_FULL_BARS.get(run.name),
        "refused": [{"movement": r.key.as_triple(), "reason": r.reason} for r in run.refusals],
        "dropped_notes": sum(m.dropped_notes for m in run.movements),
        "chord_groups": sum(m.chord_groups for m in run.movements),
        "collapse_refusals": sum(m.collapse_refusals for m in run.movements),
        "kinds": {reading: run.table(reading) for reading in run.readings},
        "length_reading_delta": ({kind: reading_delta(run.movements, kind) for kind in kinds}
                                 if READING_GATE in run.readings else None),
        "movements": [movement_record(m) for m in run.movements]}


def cannot_run_record(tables: Mapping[str, Mapping[str, Mapping[str, object]]]) -> dict[str, object]:
    """The kinds this call cannot exercise, each with its production tier and why, and the proof none fired: if one
    ever does, the call has changed (or this list is wrong) and the run stops. `tier_of` throws on a kind
    constants_piece.py does not know, so a renamed kind cannot sit here unnoticed."""
    kinds = {kind: {"production_tier": tier_of(kind), "why": why} for kind, why in sorted(CANNOT_RUN.items())}
    fired = sorted({kind for table in tables.values() for kind in table} & set(CANNOT_RUN))
    assert not fired, (f"{fired} fired although this call gives no spans and no harmonic grid: the call changed or "
                       f"CANNOT_RUN is wrong. Fix the list or the call, never the number")
    return {"note": CANNOT_RUN_NOTE, "kinds": kinds, "fired_in_this_run": fired}


def range_record(runs: Sequence[PopulationRun]) -> dict[str, object]:
    """The pre-stated `range` expectation, whether it held, and every firing with its bar -- the triage evidence."""
    per: dict[str, object] = {}
    for run in runs:
        faults = [(m, f) for m in run.movements for f in m.faults[READING_IOI] if f.kind == RANGE_KIND]
        per[run.name] = {"count_ioi": len(faults), "movements": sorted({m.key.label for m, _ in faults}),
                         "lines": [fault_line(f, READING_IOI, m.metre) for m, f in faults]}
    held = not any(row["count_ioi"] for row in per.values())
    return {"expectation": RANGE_EXPECTATION, "held": held, "triage": RANGE_TRIAGE, "per_population": per}


def streams_run(conn: sqlite3.Connection, pop: nc.Population, pieces: Sequence[nc.NVoicePiece]) -> PopulationRun:
    results = [check_streams_member(conn, piece) for piece in pieces]
    return PopulationRun(name=pop.name, voices=pop.voices, cite=pop.cite,
                         movements=tuple(r for r in results if isinstance(r, CheckedMovement)),
                         refusals=tuple(r for r in results if isinstance(r, Refusal)), readings=STREAM_READINGS)


def main(argv: Sequence[str]) -> int:
    ap = argparse.ArgumentParser(description="Run the production piece checker over Bach at 2, 3 and 4 voices.")
    ap.add_argument("--db", required=True, help="canonical.db (main checkout: corpus/canonical.db)")
    ns = ap.parse_args(argv)
    conn = nc.open_ro(ns.db)
    loaded = {p.name: nc.load_population(conn, p) for p in TARGETS + STREAM_REFERENCES}
    runs = [streams_run(conn, p, loaded[p.name]) for p in TARGETS + STREAM_REFERENCES]
    calibration, calibration_refused = calibration_members(conn)
    runs.append(PopulationRun(name=CALIBRATION, voices=CALIBRATION_VOICES, cite=CALIBRATION_CITE,
                              movements=tuple(calibration), refusals=tuple(calibration_refused),
                              readings=(READING_IOI,)))
    ioi_tables = {r.name: r.table(READING_IOI) for r in runs}
    gate_tables = {r.name: r.table(READING_GATE) for r in runs if READING_GATE in r.readings}
    both_tables = {r.name: r.table(READING_BOTH) for r in runs if READING_BOTH in r.readings}
    agreement = note_path_agreement(conn, loaded[nc.population("prel2fig").name] + loaded[nc.population("inv2fig").name])
    records = {r.name: population_record(r) for r in runs}
    records[CALIBRATION]["recorded_2026_08_28_under_that_checker"] = dict(CALIBRATION_RECORDED)
    report = {
        "checker_call": "check_piece(notes, metre) -- spans=None, harmonic_grid=None, voice_ranges=None, voice_bodies=None",
        "listing_rule": LISTING_RULE, "operator_list": operator_list(ioi_tables, IOI_REFERENCES),
        "operator_list_gate_reading": operator_list(gate_tables, GATE_REFERENCES),
        "operator_list_both_readings": operator_list(both_tables, GATE_REFERENCES),
        "kinds_that_cannot_run": cannot_run_record(ioi_tables), "range_expectation": range_record(runs),
        "bar_unit": BAR_UNIT_NOTE, "owed_src_work": [OWED_SRC_WORK], "revisions": list(REVISIONS),
        "note_path_agreement": agreement, "populations": records,
        "caveats": [nc.CAVEAT_0471, CAVEAT_SPANS, CAVEAT_CHORDS, CAVEAT_LENGTH, CAVEAT_BODIES, CAVEAT_KEYS]}
    out = nc.staged_dir(TOPIC)
    out.mkdir(parents=True, exist_ok=True)
    (out / CALIBRATION_FILE).write_text(yaml.safe_dump(report, sort_keys=False, width=_YAML_WIDTH), encoding="utf-8")
    lines: dict[str, object] = {"scope": FAULT_LINES_SCOPE}
    lines.update({r.name: fault_lines(r.movements, LISTED_TIERS if r.name in TARGET_NAMES else (TIER_ERROR,))
                  for r in runs})
    (out / FAULT_LINES_FILE).write_text(yaml.safe_dump(lines, sort_keys=False, width=_YAML_WIDTH_FAULT_LINES),
                                        encoding="utf-8")
    populations = {p.name: p.members for p in TARGETS + STREAM_REFERENCES}
    populations[CALIBRATION] = tuple(m.key for m in calibration)
    nc.write_provenance(out, conn=conn, db_path=ns.db, tool=TOOL, populations=populations,
                        extra={"readings": list(STREAM_READINGS), "revisions": list(REVISIONS),
                               "calibration_refused": [
                                   {"movement": r.key.as_triple(), "reason": r.reason} for r in calibration_refused]})
    for r in runs:
        print(f"{r.name:24} checked {len(r.movements):>3} bars {sum(m.bars for m in r.movements):>5} "
              f"refused {len(r.refusals)}")
    print(f"operator list (ioi): {len(report['operator_list'])} rows; note path agreement: "
          f"{len(agreement['agree'])} agree, {len(agreement['differ'])} differ")
    return 1 if agreement["differ"] else 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
