# lawcheck: M008 analysis tool -- the S0 rank register frame: a flat list of single-purpose per-rank statistics (M1/M4/M5 reused) and the report that stages them
"""mine_register_frame_ranks -- the register frame measured by corpus RANK, at N=2 and N=3 (S0).

The promoted artefact is WRITTEN in the engine's row schema (`schema: rows`, the parts core's K7): each rank and
seam-bound table under its row name (`common.constants_rank.ROW_OF_RANK`: top -> upper, mid -> middle, bass ->
lower), the first row carrying the apex span (`HEADER_3V`). The S2 RANK FIELDS the row schema dropped at the parts
core's K8 (nvoice_parts.md S9.1 S43-S44) -- each movement's metre, runner-state bars and homes and phi, each row's
bar-median home and reach, the outer gap and the rank floors -- are written by the same run, keyed the same way, into
the STAGED `register_frame_ranks.yaml` beside the report (`HEADER_RANKS_3V`; read by the kept census tools through
`tools/research/register_frame_ranks_load.py`, never by production). Two of them ALSO go into the promoted artefact since
KB3.8a.1 (nvoice_parts.md S10.6 item 224), the ones the N>=3 register DP's secondary rows read: each row's reach,
re-expressed about its M1 home, as `member_band`, and the ruled `all_sounding_bars` floors as `companion_floors`
(`_companion_floor_lines`). The staged report keeps the rank names.

Design: docs/Tier3_Design/prelude_voices.md revision 4 -- sec 3.2 / 3.5 (the facts this ratifies),
sec 4.3 (the 3-rank frame: phi per runner state, reach, adjacent gap quantiles), sec 4.5
(homes by runner state, A2, R7), sec 9 (Q4: the 13 figural 3-voice preludes under a floor
exception) and sec 10 S0 (predictions and hard stops).

  --voices 3  figural-13 (nvoice_corpus.FIG13) -> data/mined/preludes_3v/register_frame.yaml, the
              PROMOTED 3-row artefact (S2.2, R7 ruled (b)), read only through production's
              planner.register_frame_load, into which its S0 reader retired; its rank fields
              (register_frame_ranks.yaml, K8), report (frame_ranks_report.yaml), preregistration and
              provenance stay staged in data/mined/nvoice/frame_ranks_3v/, the provenance naming the
              promoted path. Both files read back through their readers before the run ends.
              Sensitivity: fig3 (846 kept) and fig13_no_0405 (#0405).
  --voices 2  prel2fig -> data/mined/nvoice/frame_ranks_2v/frame_ranks_report.yaml, REPORT ONLY (C11:
              the engine's N=2 rows stay the re-keyed M1 values of data/mined/preludes/
              register_frame.yaml, read by row name): the rank-schema home against that artefact, gaps, dock, and clearance
              G1-G3 in the engine's own clearance geometry. Sensitivity: motion2, inv2fig, lute, plus850.

REUSED, NOT RESTATED. The per-rank frame row is `mine_register_m1._voice` (home, home_sd, shape,
apex_h, apex_frac, opening, half_delta) over the rank's onset-mean bar centres and bar ceilings, with
the body cut by `mine_register_harmony`'s close window and final cadence bar, and `gather` is
`mine_register_m5._voice`'s final_rel_home -- the M1/M5 conventions of register_frame.yaml. Seam reach
is `mine_register_m4`'s register-free event classes folded into one `M4.SeamTally` PER RANK and read
by `mine_register_frame._seam_bound_rows`; dispersion and the apex trend are that tool's own. The rank,
the runner (R1) and the bar geometry are `nvoice_corpus`'s. Clearance G2 is the engine's own predicate,
`realizer.spun_vertical.clears_the_figure` (FIGURATION_SUPPORT_CLEARANCE).

DEFINITIONS PORTED FROM THE PROBES (wf3 m4_register.py, wf1 texture.py sec D), unchanged:
  * rank-schema home = median of the rank's duration-weighted bar medians over its non-tacet bars;
  * a runner STATE is the set of R1 runner ranks in the bar (lone rank, 'none', or 'multi');
  * state home = median of the rank's bar medians over ALL-SOUNDING bars in that state, when the
    state holds >= PAIRED_MIN_BARS such bars (the probe's paired floor), else null;
  * dock = within piece, state home as companion under another runner minus as runner (paired);
  * middle dock (N=3, corpus3's) = middle state home under a lone top runner minus under a lone bass runner;
  * G1 = runner bar extreme to companion bar extreme; G2 = companion notes clearing the runner extreme
    by the ruled gap; G3 = bar-median gap; runner-ADJACENT companions of lone-runner bars only.
NEW, stated before the numbers were read:
  * phi(inner, state) = (inner state home - lower state home) / (upper state home - lower state home);
  * reach = the rank's bar-median p05/p95 about its rank-schema home;
  * A2 floor = p10 of the bar-median gap between the two companions of a lone outer runner;
  * R7(b) floor = p10 of runner bar extreme to runner-adjacent companion bar median (lane geometry).

THE BAR SET IS PART OF A FLOOR (verifier finding, fixed here). Neither floor definition above names the
bars it is read on, and the two were read on DIFFERENT sets: A2 on lone-runner bars where every rank
sounds, R7(b) on every lone-runner bar where that ONE adjacent companion sounds -- which counts bars whose
third rank is tacet, i.e. two-voice texture. Both floors are therefore staged TWICE, keyed by their bar set
(`register_frame_ranks_load.FLOOR_BAR_SETS`): `each_floor_own_bars` is the first staged reading, unchanged,
and `all_sounding_bars` reads both on the one set. `floor_bar_sets` in the report states which reading a
design row is entitled to and what moved between them. R7 was ruled (b), on `all_sounding_bars` (sec 9 ruling
1, 2026-09-17), after both readings were staged; both stay staged, and the ruling is stated, not re-made, here.

Every band comparison is written into the report; a number outside its band is REPORTED, never tuned. The
middle-dock band's sensitivity to PAIRED_MIN_BARS is measured beside it (`fragility`), never tuned into it.

THE BANDS THEMSELVES ARE DATA (#0524, the operator's 2026-09-18 ruling): each run reads its own
`data/mined/nvoice/frame_ranks_<N>v/preregistration.yaml` through `nvoice_preregistration`, BEFORE the corpus
is opened, and refuses a registration it does not implement. Editing sec 10 S0's bands is no longer a code
change. The clearance class boundary is NOT in that file and says why there: it defines the keys the staged
tables carry, not a prediction, and both keys are now built from the one boundary.

PRIVATE CROSS-MODULE READS, all into COMMITTED sibling tools this S0 branch may not edit (promotion owed,
with the exact site): `mine_register_frame._dispersion` / `._ols` / `._seam_bound_rows`, `mine_register_m1
._voice`, `mine_register_m5._voice`, `mine_register_m4._bar_notes` / `._sequence_step` / `._exchanged`.
Each is the M1/M4/M5 convention `data/mined/preludes/register_frame.yaml` was built with, and restating any
of them here would fork the convention -- the defect worse than the private read. Promote them in their own
modules (one rename each, plus their existing callers) when a commit may touch them.

  .venv\\Scripts\\python.exe tools\\research\\mine_register_frame_ranks.py --db D:\\projects\\serenda\\corpus\\canonical.db --voices 3
"""
from __future__ import annotations

import argparse
import math
import sqlite3
import statistics
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
from typing import Mapping, Sequence

import yaml

from analysis.io.corpus_provenance import require_current_interpret, stamp_of, to_json
from analysis.io.corpus_reader import Row
from analysis.io.paths import mined_dir
from common.constants import FIGURATION_SUPPORT_CLEARANCE, HULL_MIN_POPULATION
from corpus.tools.canonical.quantise_rebar import bar_and_beat
from realizer.spun_vertical import clears_the_figure

import mine_register_m1 as M1
import mine_register_m4 as M4
import mine_register_m5 as M5
import nvoice_corpus as nc
import nvoice_preregistration as pre
from common.constants_rank import RANK_NAMES, ROW_OF_RANK
from nvoice_code_state import REPO
from mine_register_common import quantiles
from mine_register_frame import _dispersion, _ols, _seam_bound_rows
from mine_register_harmony import (cadence_bars, close_bars, final_cadence, grid_of, movement_class,
                                   prevailing_root_by_bar)
# A007: the artefact schema's names and its reader are production's (S1.0 C9; by ROW name since the parts core's
# K7); the S0 reader retired into it (S2.2). This tool measures by corpus RANK and writes each rank under its row.
# The rank fields' names and their reader are the staged file's (the parts core's K8).
from planner.register_frame_load import REGISTER_FRAME_FILE, load_register_frame
from planner.register_rank_rows import SCHEMA_ROWS, gap_names
from register_frame_ranks_load import (FLOOR_BAR_SETS, OUTER_GAP, RANKS_TOPIC, SCHEMA_FRAME_RANKS, STATE_MULTI,
                                       STATE_NONE, load_frame_ranks, ranks_artefact, state_names)

TOPIC_BY_VOICES: Mapping[int, str] = {2: "frame_ranks_2v", 3: RANKS_TOPIC}
DESIGN_POPULATION: Mapping[int, nc.Population] = {2: nc.population("prel2fig"), 3: nc.population("fig13")}
SENSITIVITY: Mapping[int, tuple[nc.Population, ...]] = {
    2: (nc.population("motion2"), nc.population("inv2fig"), nc.population("lute"), nc.population("plus850")), 3: (nc.population("fig3"), nc.population("fig13_no_0405"))}
# The 3-rank artefact is PROMOTED (S2.2): written into its production slice under the name the production loader
# reads in every slice folder (`planner.register_frame_load.REGISTER_FRAME_FILE`) -- the preludes' 2-rank frame is
# the same file in its own slice. The report, the preregistration and the provenance stay in the staged topic.
REPORT_FILE = "frame_ranks_report.yaml"
SLICE_3V = "preludes_3v"
FLOOR_EXCEPTION_3V = nc.FLOOR_EXCEPTION_3V
PRELUDES_SLICE = "preludes"
PAIRED_MIN_BARS = 3                  # wf3 m4_register.py: a within-piece state median needs >= 3 bars
PAIRED_MIN_BARS_SENSITIVITY = (1, 3, 5)   # the floors the dock band is re-read at (PAIRED_MIN_BARS among them)
BAND_QUANTILES = (0.10, 0.50, 0.90)
REACH_QUANTILES = (0.05, 0.95)
FLOOR_QUANTILE = 0.10                # sec 4.5 A2 "mined p10"; R7(b) "a mined floor" read at the same p10
# sec 10 S0's BANDS are DATA (#0524): `data/mined/nvoice/frame_ranks_<N>v/preregistration.yaml`, read below.
REGISTRATION_SCHEMA = "nvoice_frame_ranks_preregistration"
REGISTRATION_VERSION = 1
_REGISTRATION_KEYS = (pre.SCHEMA_KEY, pre.VERSION_KEY, "voices", "home_band", "g3_clear_share_min", "dock_sign")
_HOME_BAND_KEYS = ("rank", "low", "high")
_DOCK_KEYS = ("negative_of", "pieces")
DOCK_MEASURE = "middle dock sign (mid under top runner minus under bass runner)"
DOCK_KEY = "mid under top runner minus under bass runner (corpus3 dock)"   # the docks() row the band reads
# The clearance boundary stays CODE, deliberately, where the bands did not: it is not a prediction but the
# DEFINITION of the two classes every staged table is KEYED by, and `nvoice_rank` states the rule for that
# shape -- every reader switches on these names, so a YAML re-spelling could only drift. The two keys are
# now BUILT from the boundary rather than typed beside it, which is the defect this carried (#0524): a
# `C<=4` typed by hand could disagree with a 4 typed by hand, and nothing would have caught it.
SPARSE_COMPANION_ATTACKS_MAX = 4     # sec 3.2 / 3.5 clearance classes C<=4 / C>4 (wf2 clear_by_role.py)
GRID_DENOMINATOR = 4096              # Offset floats back to exact whole-note fractions (1/12 survives)
DECIMALS = 3
CLASS_ALL = "ALL"
CLASS_SPARSE = f"C<={SPARSE_COMPANION_ATTACKS_MAX}"
CLASS_DENSE = f"C>{SPARSE_COMPANION_ATTACKS_MAX}"
RESTAGE_NOTE = ("2026-09-17 verifier-defect re-stage: both floors are now read on BOTH bar sets and keyed by the set, "
                "the first reading's values unchanged and the all_sounding_bars reading new (frame_ranks_report.yaml "
                "floor_bar_sets states what moved and which reading a design row is entitled to); the band literals "
                "are named constants. No measured value of the first reading moved."
                "\n\n"
                "2026-09-18 verifier-defect re-stage, no measured value touched: floor_bar_sets's "
                "`companion_companion_identical_in_both_readings: true` is REPLACED by "
                "`companion_companion_has_one_reading`, prose. The boolean compared the A2 floor with itself -- "
                "`floor_readings` measures it once, because sounding_bars keeps only all-sounding bars and A2 "
                "therefore has no second bar set -- so it could not come out false and proved nothing. The "
                "construction it asserted is now pinned by a test on a piece with tacet bars instead."
                "\n\n"
                "2026-09-25 S2.2 re-stage on the live corpus, no measured value moved (movements compared by catalogue "
                "triple; the corpus stamp and the provenance ids move with the 2026-09-23 build). The tool reads the "
                "rank schema through production's planner.register_frame_load / register_rank_rows, into which its S0 "
                "reader (tools/research/register_frame_ranks_load.py) retired. The 3-rank artefact is PROMOTED: moved (git mv, "
                "L017) to data/mined/preludes_3v/register_frame.yaml and written there, its generated header naming "
                "that reader and R7 ruled (b); the report's `floor_bar_sets.pending_ruling` became `r7_ruling`, "
                "stating the ruling, and its R7(b) design-row key no longer says 'if R7 rules (b)'.")
RESTAGE_NOTE_BY_VOICES: Mapping[int, str] = {
    2: "At N=2 the two bar sets coincide -- with two ranks, a bar where the one companion sounds IS a bar where every "
       "rank sounds -- so both readings hold the same floors over the same bars (frame_ranks_report.yaml proves it); "
       "report only either way (C11).",
    3: "The promoted artefact (`artefact` here) carries both readings under floors.<bar set>, and the middle-dock "
       "band carries its PAIRED_MIN_BARS fragility (bands[].fragility): the band passes at that floor only."}


def promoted_artefact() -> Path:
    """The promoted 3-rank artefact: slice SLICE_3V's register_frame.yaml, where `planner.register_frame_load` reads
    it (`load_register_frame(slice_name=SLICE_3V)`)."""
    return Path(mined_dir(SLICE_3V)) / REGISTER_FRAME_FILE


# --- the pre-registration ----------------------------------------------------------------------------

@dataclass(frozen=True)
class Registration:
    """sec 10 S0's bands for ONE voice count, read from that run's staged topic (#0524).

    The halves are per-N and each is asserted present exactly where its run reads it: the home band and the
    G3 share are the N=2 rows, the middle dock is the N=3 one. A registration carrying the other N's half
    would be a registration for the other run."""
    voices: int
    home_band: tuple[tuple[str, float, float], ...]
    g3_clear_share_min: float | None
    dock_negative_of: int | None
    dock_pieces: int | None

    @property
    def dock_band(self) -> str:
        assert self.dock_negative_of is not None and self.dock_pieces is not None, (
            f"the {self.voices}-voice registration states no middle dock band; it is sec 10 S0's N=3 row")
        return f"negative on >= {self.dock_negative_of} of {self.dock_pieces} pieces"


def registration(voices: int) -> Registration:
    """This run's bands, read BEFORE the corpus is opened. External data: every key and type is checked."""
    where = f"{nc.staged_dir(TOPIC_BY_VOICES[voices]) / pre.REGISTRATION_FILE}"
    body = pre.read(nc.staged_dir(TOPIC_BY_VOICES[voices]), schema=REGISTRATION_SCHEMA,
                    version=REGISTRATION_VERSION, keys=_REGISTRATION_KEYS)
    assert body["voices"] == voices, (
        f"{where}: registered for {body['voices']!r} voices, run at {voices}; each topic carries its own")
    homes = tuple((pre.text(r, "rank", where=where), pre.number(r, "low", where=where),
                   pre.number(r, "high", where=where))
                  for r in pre.rows(body, "home_band", keys=_HOME_BAND_KEYS, where=where))
    names = RANK_NAMES[voices]
    stray = [rank for rank, _lo, _hi in homes if rank not in names]
    assert not stray, f"{where}: home_band names ranks {stray} that are not this texture's {list(names)}"
    dock = body["dock_sign"]
    assert dock is None or isinstance(dock, dict), f"{where}: `dock_sign` must be a mapping or null, got {dock!r}"
    checked = None if dock is None else pre.exact(dock, _DOCK_KEYS, where=f"{where}: dock_sign")
    share = body["g3_clear_share_min"]
    assert share is None or isinstance(share, float), f"{where}: `g3_clear_share_min` must be a share or null, got {share!r}"
    return Registration(voices=voices, home_band=homes, g3_clear_share_min=share,
                        dock_negative_of=None if checked is None else int(pre.number(checked, "negative_of", where=where)),
                        dock_pieces=None if checked is None else int(pre.number(checked, "pieces", where=where)))


# --- per-piece reading ------------------------------------------------------------------------------

@dataclass(frozen=True)
class PieceContext:
    """The piece's close/cadence/harmony facts, read through mine_register_harmony (live ids)."""
    close: frozenset[int]
    final_bar: int | None
    cadence: frozenset[int]
    root_by_bar: Mapping[int, int]
    imitative: bool

    @property
    def exclude(self) -> set[int]:
        return set(self.close) | ({self.final_bar} if self.final_bar is not None else set())


def bar_number(off: float, bar_len: float) -> int:
    """1-based bar of a whole-note offset (nvoice_corpus's bar index + 1)."""
    return int(math.floor(off / bar_len + nc.EPS)) + 1


def piece_context(conn: sqlite3.Connection, piece: nc.NVoicePiece) -> PieceContext:
    grid = grid_of(conn, piece.movement_id)
    stray = [n.off for s in piece.voices for n in s.notes
             if bar_and_beat(offset=Fraction(n.off).limit_denominator(GRID_DENOMINATOR), metre=grid.metre)[0]
             != bar_number(n.off, piece.bar_len)]
    assert not stray, (
        f"{piece.key.label}: the canonical grid bars {len(stray)} onsets (first {stray[:3]}) differently from "
        f"floor(Offset / bar) + 1, so M1's close exclusion would cut the wrong bars. A metre change or a rotated "
        f"origin; select the movement out, never re-bar it")
    fc = final_cadence(conn, piece.movement_id)
    cls = movement_class(conn, piece.movement_id)
    return PieceContext(close=frozenset(close_bars(conn, piece.movement_id, grid)),
                        final_bar=None if fc is None else fc[0],
                        cadence=frozenset(cadence_bars(conn, piece.movement_id)),
                        root_by_bar=prevailing_root_by_bar(conn, piece.movement_id, grid),
                        imitative=cls.texture == "imitative" or cls.form_type == "fugue")


def rank_centres(stream: nc.Stream, bar_len: float) -> tuple[dict[int, float], dict[int, int]]:
    """M1's space: bar -> mean pitch of the notes with an onset in the bar, and bar -> the highest."""
    buckets: dict[int, list[int]] = defaultdict(list)
    for n in stream.notes:
        buckets[bar_number(n.off, bar_len)].append(n.pitch)
    return {b: statistics.mean(v) for b, v in buckets.items()}, {b: max(v) for b, v in buckets.items()}


@dataclass(frozen=True)
class RankRow:
    voice: M1.VoiceM1
    gather: float | None
    bar_median_home: float
    reach: tuple[float, float]
    apex_first: float          # revision-2 rank schema: first onset of the highest pitch / movement length
    apex_last: float           # wf1 texture.py's: the last such onset (sec 3.2's .65/.54/.47)


def rank_row(piece: nc.NVoicePiece, rank: int, ctx: PieceContext) -> RankRow:
    stream = piece.voices[rank]
    centres, ceilings = rank_centres(stream, piece.bar_len)
    voice = M1._voice(centres, ceilings, piece.n_bars, ctx.exclude)
    assert voice is not None, f"{piece.key.label} rank {rank}: M1 finds fewer than 4 body bars to shape"
    gather = None if ctx.final_bar is None else M5._voice(centres, set(ctx.close), ctx.final_bar).final_rel_home
    medians = [row[rank].median for row in piece.bars if row[rank].role != nc.ROLE_TACET and row[rank].median is not None]
    home = float(statistics.median(medians))
    lo, hi = quantiles([m - home for m in medians], REACH_QUANTILES)
    peak = max(n.pitch for n in stream.notes)
    onsets = [n.off for n in stream.notes if n.pitch == peak]
    length = piece.n_bars * piece.bar_len
    return RankRow(voice=voice, gather=gather, bar_median_home=home, reach=(lo, hi),
                   apex_first=min(onsets) / length, apex_last=max(onsets) / length)


@dataclass(frozen=True)
class SoundingBar:
    index: int
    state: str
    lone: int | None
    medians: tuple[float, ...]
    downbeat: tuple[int | None, ...]


def runner_state(runner_ranks: Sequence[int], names: Sequence[str]) -> str:
    if not runner_ranks:
        return STATE_NONE
    return names[runner_ranks[0]] if len(runner_ranks) == 1 else STATE_MULTI


def bar_all_sounding(row: Sequence[nc.VoiceBar]) -> bool:
    """Every rank sounds in the bar: no tacet cell, and each has a bar median. One predicate, read twice
    (the state-home bar set and the clearance rows' bar-set tag), so the two can never drift apart."""
    return all(c.role != nc.ROLE_TACET and c.median is not None for c in row)


def sounding_bars(piece: nc.NVoicePiece, names: Sequence[str]) -> list[SoundingBar]:
    """Bars in which every rank sounds (no tacet, a median), with their runner state and downbeat pitches."""
    out = []
    for b, row in enumerate(piece.bars):
        if not bar_all_sounding(row):
            continue
        start = piece.bar_span(b)[0]
        notes = [piece.sounding_at(r, start) for r in range(len(names))]
        out.append(SoundingBar(index=b, state=runner_state(piece.runners(b), names), lone=piece.lone_runner(b),
                               medians=tuple(float(c.median) for c in row if c.median is not None),
                               downbeat=tuple(None if n is None else n.pitch for n in notes)))
    return out


def state_homes(bars: Sequence[SoundingBar], names: Sequence[str],
                min_bars: int = PAIRED_MIN_BARS) -> tuple[dict[str, int], dict[str, dict[str, float | None]]]:
    """Per-rank state homes over all-sounding bars. `min_bars` is the probe's paired floor; it is a
    PARAMETER only so the dock band's sensitivity to it can be measured (dock_sign_fragility)."""
    counts = Counter(b.state for b in bars)
    homes: dict[str, dict[str, float | None]] = {}
    for r, name in enumerate(names):
        homes[name] = {}
        for state in state_names(tuple(names)):
            values = [b.medians[r] for b in bars if b.state == state]
            homes[name][state] = float(statistics.median(values)) if len(values) >= min_bars else None
    return {s: counts.get(s, 0) for s in state_names(tuple(names))}, homes


def phi_of(upper: float | None, inner: float | None, lower: float | None, *, where: str) -> float | None:
    """(inner - lower) / (upper - lower) of three state homes; None when any home is unmeasured."""
    if upper is None or inner is None or lower is None:
        return None
    assert upper > lower, f"{where}: upper home {upper} is not above lower home {lower}; the ranks crossed"
    return (inner - lower) / (upper - lower)


def phi_table(homes: Mapping[str, Mapping[str, float | None]], names: Sequence[str], *, where: str) -> dict[str, dict[str, float | None]]:
    return {inner: {s: phi_of(homes[names[0]][s], homes[inner][s], homes[names[-1]][s], where=f"{where} {inner} {s}")
                    for s in state_names(tuple(names))}
            for inner in names[1:-1]}


def gap_pairs(names: Sequence[str]) -> list[tuple[str, tuple[int, int]]]:
    """(label, (upper index, lower index)) per adjacent pair -- the row schema's gap names (`register_rank_rows
    .gap_names`) -- then the OUTER pair when there is an inner rank (a staged rank field since the parts core's
    K8)."""
    pairs = list(zip(range(len(names)), range(1, len(names))))
    labels = gap_names(tuple(names))
    if len(names) > len(RANK_NAMES[2]):
        return list(zip(labels + (OUTER_GAP,), pairs + [(0, len(names) - 1)]))
    return list(zip(labels, pairs))


def gap_quantiles(centres: Sequence[Mapping[int, float]], names: Sequence[str]) -> dict[str, tuple[float, float, float]]:
    """M1's gap_q per adjacent pair (and outer): p10/p50/p90 of the per-bar centre difference over common bars."""
    out = {}
    for label, (a, b) in gap_pairs(names):
        gaps = [centres[a][bar] - centres[b][bar] for bar in centres[a].keys() & centres[b].keys()]
        q = quantiles(gaps, BAND_QUANTILES)
        out[label] = (q[0], q[1], q[2])
    return out


def _rows(stream: nc.Stream, bar_len: float) -> list[Row]:
    """M4's Row shape over one rank (offset, midi, bar are what its classifiers read)."""
    return [Row(offset=n.off, midi=n.pitch, duration=n.end - n.off, track=str(stream.source),
                bar=bar_number(n.off, bar_len), beat=0.0, pitch="") for n in stream.notes]


def seam_kind(bar: int, ctx: PieceContext, notes: Sequence[Mapping[int, list[Row]]]) -> str:
    """M4's event precedence over N ranks: gather (cadence bar), exchange (any adjacent pair swapped
    material), sequence_walk (any rank restates its cell with the harmony), else continuation. `entry`
    needs M2's 2-voice subject reading and is never assigned here (an imitative member is reported)."""
    if bar in ctx.cadence:
        return "gather"
    cur = [n.get(bar, []) for n in notes]
    prev = [n.get(bar - 1, []) for n in notes]
    if any(M4._exchanged(cur[a], cur[a + 1], prev[a], prev[a + 1]) for a in range(len(notes) - 1)):
        return "exchange"
    pr, cr = ctx.root_by_bar.get(bar - 1), ctx.root_by_bar.get(bar)
    if any(M4._sequence_step(prev[r], cur[r], pr, cr) for r in range(len(notes))):
        return "sequence_walk"
    return "continuation"


def fold_seams(piece: nc.NVoicePiece, ctx: PieceContext, names: Sequence[str], tallies: Mapping[str, M4.SeamTally]) -> None:
    notes = [M4._bar_notes(_rows(s, piece.bar_len)) for s in piece.voices]
    centres = [rank_centres(s, piece.bar_len)[0] for s in piece.voices]
    for bar in range(2, piece.n_bars + 1):
        kind = seam_kind(bar, ctx, notes)
        for r, name in enumerate(names):
            tallies[name].counts[kind] += 1
            if bar in centres[r] and bar - 1 in centres[r]:
                tallies[name].moves[kind].append(centres[r][bar] - centres[r][bar - 1])


@dataclass(frozen=True)
class PieceFrame:
    piece: nc.NVoicePiece
    context: PieceContext
    ranks: tuple[RankRow, ...]
    bars: tuple[SoundingBar, ...]
    state_bars: Mapping[str, int]
    state_homes: Mapping[str, Mapping[str, float | None]]
    phi: Mapping[str, Mapping[str, float | None]]
    gap_q: Mapping[str, tuple[float, float, float]]


def measure_piece(conn: sqlite3.Connection, piece: nc.NVoicePiece, names: Sequence[str]) -> PieceFrame:
    assert len(piece.voices) == len(names), f"{piece.key.label}: {len(piece.voices)} voices, expected {len(names)}"
    ctx = piece_context(conn, piece)
    bars = sounding_bars(piece, names)
    counts, homes = state_homes(bars, names)
    centres = [rank_centres(s, piece.bar_len)[0] for s in piece.voices]
    return PieceFrame(piece=piece, context=ctx, ranks=tuple(rank_row(piece, r, ctx) for r in range(len(names))),
                      bars=tuple(bars), state_bars=counts, state_homes=homes,
                      phi=phi_table(homes, names, where=piece.key.label), gap_q=gap_quantiles(centres, names))


# --- clearance (lone-runner bars, runner-adjacent companions) ------------------------------------------

@dataclass(frozen=True)
class ClearanceObs:
    runner: str
    companion: str
    klass: str
    piece: str
    bar: int              # 1-based bar of the movement
    all_sounding: bool    # every rank sounds in the bar (the A2 floor's bar set)
    g1: int
    notes_clear: int
    notes_own_side: int
    notes: int
    g3: float
    lane: float


def companion_class(cell: nc.VoiceBar) -> str:
    if cell.role in (nc.ROLE_HELD, nc.ROLE_ONSET_RUNNER):
        return cell.role
    return CLASS_SPARSE if len(cell.onsets) <= SPARSE_COMPANION_ATTACKS_MAX else CLASS_DENSE


def clearance_obs(piece: nc.NVoicePiece, names: Sequence[str]) -> list[ClearanceObs]:
    out = []
    for b in range(piece.n_bars):
        r = piece.lone_runner(b)
        if r is None:
            continue
        start, end = piece.bar_span(b)
        run = [n.pitch for n in piece.voices[r].notes if start - nc.EPS <= n.off < end - nc.EPS]
        runner_cell = piece.bars[b][r]
        for c in (r - 1, r + 1):
            if not 0 <= c < len(names) or not run or runner_cell.median is None:
                continue
            cell = piece.bars[b][c]
            sounding = [n.pitch for n in piece.voices[c].notes if n.end > start + nc.EPS and n.off < end - nc.EPS]
            if cell.role == nc.ROLE_TACET or not sounding or cell.median is None:
                continue
            upper = r < c        # the runner sits above this companion
            extreme = min(run) if upper else max(run)
            sign = 1 if upper else -1
            out.append(ClearanceObs(
                runner=names[r], companion=names[c], klass=companion_class(cell), piece=piece.key.label,
                bar=b + 1, all_sounding=bar_all_sounding(piece.bars[b]),
                g1=sign * (extreme - (max(sounding) if upper else min(sounding))),
                notes_clear=sum(clears_the_figure(midi=p, clear_midi=extreme, fig_is_upper=upper) for p in sounding),
                notes_own_side=sum(sign * (extreme - p) > 0 for p in sounding), notes=len(sounding),
                g3=sign * (runner_cell.median - cell.median), lane=sign * (extreme - cell.median)))
    return out


def _share(hits: int, total: int) -> float | None:
    return None if total == 0 else round(hits / total, DECIMALS)


def _q(values: Sequence[float]) -> list[float] | None:
    return [round(v, DECIMALS) for v in quantiles(values, BAND_QUANTILES)] if values else None


def clearance_table(obs: Sequence[ClearanceObs]) -> dict[str, dict[str, object]]:
    groups: dict[str, list[ClearanceObs]] = defaultdict(list)
    for o in obs:
        groups[f"{o.runner} runner / {o.companion} companion / {o.klass}"].append(o)
        groups[f"{o.runner} runner / {o.companion} companion / {CLASS_ALL}"].append(o)
    out = {}
    for label in sorted(groups):
        rows = groups[label]
        notes = sum(o.notes for o in rows)
        per_piece = defaultdict(list)
        for o in rows:
            per_piece[o.piece].append(o.g1)
        out[label] = {
            "bars": len(rows), "G1_bar_extreme_gap_q": _q([o.g1 for o in rows]),
            "G1_share_clear": _share(sum(o.g1 >= FIGURATION_SUPPORT_CLEARANCE for o in rows), len(rows)),
            "G1_share_reaching_runner": _share(sum(o.g1 <= 0 for o in rows), len(rows)),
            "G2_notes_clear_share": _share(sum(o.notes_clear for o in rows), notes),
            "G2_notes_own_side_share": _share(sum(o.notes_own_side for o in rows), notes), "G2_notes": notes,
            "G3_bar_median_gap_q": _q([o.g3 for o in rows]),
            "G3_share_clear": _share(sum(o.g3 >= FIGURATION_SUPPORT_CLEARANCE for o in rows), len(rows)),
            "lane_gap_q": _q([o.lane for o in rows]),
            "per_piece_median_G1": {p: float(statistics.median(v)) for p, v in sorted(per_piece.items())
                                    if len(v) >= PAIRED_MIN_BARS}}
    return out


FLOOR_BAR_SET_OWN, FLOOR_BAR_SET_ALL_SOUNDING = FLOOR_BAR_SETS
A2_ROW = "companion_companion"
R7B_ROW = "companion_runner"


@dataclass(frozen=True)
class FloorReading:
    """Both floors read on ONE named bar set, with the bar count each was read on."""
    bar_set: str
    companion_companion: Mapping[str, float]
    companion_runner: Mapping[str, Mapping[str, float]]
    bars: Mapping[str, int]


def companion_runner_floors(obs: Sequence[ClearanceObs], names: Sequence[str],
                            *, all_sounding_only: bool) -> tuple[dict[str, dict[str, float]], dict[str, int]]:
    """R7(b): p10 of runner bar extreme to runner-adjacent companion bar median, per (runner, companion).

    `all_sounding_only` cuts the bar set to bars in which EVERY rank sounds -- A2's set. Left False the set
    is every lone-runner bar in which that one adjacent companion sounds, which is the first staged reading
    and counts bars whose third rank is tacet."""
    out: dict[str, dict[str, float]] = {}
    bars: dict[str, int] = {}
    for i, runner in enumerate(names):
        out[runner] = {}
        for j in (i - 1, i + 1):
            if not 0 <= j < len(names):
                continue
            lanes = [o.lane for o in obs if o.runner == runner and o.companion == names[j]
                     and (o.all_sounding or not all_sounding_only)]
            assert lanes, (f"R7(b) floor on {FLOOR_BAR_SET_ALL_SOUNDING if all_sounding_only else FLOOR_BAR_SET_OWN}: "
                           f"no lone {runner}-runner bar with a sounding {names[j]} companion")
            out[runner][names[j]] = round(quantiles(lanes, (FLOOR_QUANTILE,))[0], DECIMALS)
            bars[f"{R7B_ROW} {runner} runner / {names[j]} companion"] = len(lanes)
    return out, bars


def companion_companion_floors(frames: Sequence[PieceFrame],
                               names: Sequence[str]) -> tuple[dict[str, float], dict[str, int]]:
    """A2: under a lone OUTER runner, p10 of the bar-median gap between its two (adjacent) companions.

    Its bar set is all-sounding by definition: `PieceFrame.bars` holds only bars in which every rank sounds,
    so this floor is the SAME number in both readings -- stated, not duplicated."""
    if len(names) <= len(RANK_NAMES[2]):
        return {}, {}
    out, bars = {}, {}
    for runner, (a, b) in ((names[0], (1, 2)), (names[-1], (0, 1))):
        gaps = [bar.medians[a] - bar.medians[b] for f in frames for bar in f.bars if bar.state == runner]
        assert gaps, f"A2 floor: no all-sounding bar with a lone {runner} runner"
        out[runner] = round(quantiles(gaps, (FLOOR_QUANTILE,))[0], DECIMALS)
        bars[f"{A2_ROW} {runner} runner"] = len(gaps)
    return out, bars


def floor_readings(frames: Sequence[PieceFrame], obs: Sequence[ClearanceObs],
                   names: Sequence[str]) -> tuple[FloorReading, ...]:
    """Both floors on every named bar set, in `FLOOR_BAR_SETS` order."""
    a2, a2_bars = companion_companion_floors(frames, names)
    out = []
    for bar_set in FLOOR_BAR_SETS:
        runner, runner_bars = companion_runner_floors(obs, names,
                                                      all_sounding_only=bar_set == FLOOR_BAR_SET_ALL_SOUNDING)
        out.append(FloorReading(bar_set=bar_set, companion_companion=a2, companion_runner=runner,
                                bars={**a2_bars, **runner_bars}))
    return tuple(out)


def floor_rows(reading: FloorReading) -> dict[str, object]:
    return {A2_ROW: dict(reading.companion_companion),
            R7B_ROW: {r: dict(row) for r, row in reading.companion_runner.items()}}


def floor_bar_sets(readings: Sequence[FloorReading]) -> dict[str, object]:
    """The two readings side by side, what moved, and which bar set each design row is entitled to."""
    own, shared = readings[0], readings[-1]
    moved = {f"{R7B_ROW} {runner} runner / {companion} companion":
             {FLOOR_BAR_SET_OWN: value, FLOOR_BAR_SET_ALL_SOUNDING: shared.companion_runner[runner][companion]}
             for runner, row in own.companion_runner.items() for companion, value in row.items()
             if value != shared.companion_runner[runner][companion]}
    return {
        "defect": "the A2 floor and the R7(b) floor were read on different bar sets, and neither definition "
                  "named its set: A2 on lone-runner bars where every rank sounds, R7(b) on every lone-runner "
                  "bar where that one adjacent companion sounds. Both floors are now read on each set.",
        "readings": {r.bar_set: {**floor_rows(r), "bars": dict(r.bars)} for r in readings},
        "moved_between_readings": moved or "nothing moved",
        f"{A2_ROW}_has_one_reading": (
            f"BY CONSTRUCTION, and this field is not a check. `companion_companion_floors` reads `PieceFrame."
            f"bars`, which `sounding_bars` fills with all-sounding bars only, so the A2 floor has no second bar "
            f"set to be read on: `floor_readings` measures it once and both readings above carry that one "
            f"number. The field here said `{A2_ROW}_identical_in_both_readings: true`, which compared that "
            f"number with itself and could not come out false -- it stated no evidence. What is measured is "
            f"beside it: each reading's bar counts (`readings.<set>.bars`), and the R7(b) rows, which DO move "
            f"between the sets (`moved_between_readings`). The construction is pinned by a test that builds a "
            f"piece with tacet bars and shows them absent from the frame."),
        "which_bar_set_each_design_row_should_use": {
            f"A2 (sec 4.5 row A2, {A2_ROW} target gap)":
                f"{FLOOR_BAR_SET_ALL_SOUNDING}: the row constrains two companions that both sound, and only a "
                f"bar where both sound can measure their gap. A2's own definition already reads that set, so "
                f"its floor is the same number in both readings (by construction: see "
                f"{A2_ROW}_has_one_reading).",
            "R7(b) (sec 4.5 A1, the runner-adjacent companion bound, R7 ruled (b))":
                f"{FLOOR_BAR_SET_ALL_SOUNDING}: the row is evaluated at N>=3 windows in which the runner, the "
                f"middle and the principal all sound, so its floor belongs on the bar set where all three "
                f"sound. {FLOOR_BAR_SET_OWN} also counts lone-runner bars whose third rank is tacet, which is "
                f"two-voice texture, not the row's geometry."},
        "r7_ruling": "this states the BAR SET, not the option. The option was ruled after both readings were staged: "
                     "R7 (b), read on all_sounding_bars (sec 9 ruling 1, 2026-09-17); the census still stages both "
                     "R7(b) floors side by side, and the ruling is stated here, not made."}


# --- population summaries ------------------------------------------------------------------------------

def _median(values: Sequence[float]) -> float | None:
    return None if not values else round(float(statistics.median(values)), DECIMALS)


def _signs(values: Sequence[float]) -> dict[str, int]:
    return {"n": len(values), "positive": sum(v > 0 for v in values), "negative": sum(v < 0 for v in values),
            "zero": sum(v == 0 for v in values)}


def docks(frames: Sequence[PieceFrame], names: Sequence[str]) -> dict[str, object]:
    paired: dict[str, list[float]] = defaultdict(list)
    for f in frames:
        for rank in names:
            own = f.state_homes[rank][rank]
            for other in names:
                oth = f.state_homes[rank][other]
                if other != rank and own is not None and oth is not None:
                    paired[f"{rank} as companion under {other} runner minus as runner"].append(oth - own)
        if len(names) == len(RANK_NAMES[3]):
            under_top, under_bass = f.state_homes[names[1]][names[0]], f.state_homes[names[1]][names[-1]]
            if under_top is not None and under_bass is not None:
                paired[DOCK_KEY].append(under_top - under_bass)
    return {k: {"median": _median(v), "q": _q(v), **_signs(v)} for k, v in paired.items()}


def gap_summary(frames: Sequence[PieceFrame], names: Sequence[str]) -> dict[str, object]:
    out: dict[str, object] = {}
    for label, (a, b) in gap_pairs(names):
        bars = [bar for f in frames for bar in f.bars]
        down = [bar.downbeat[a] - bar.downbeat[b] for bar in bars if bar.downbeat[a] is not None and bar.downbeat[b] is not None]
        by_state = {s: _q([bar.medians[a] - bar.medians[b] for bar in bars if bar.state == s])
                    for s in state_names(tuple(names))}
        out[label] = {"bar_median_gap_q": _q([bar.medians[a] - bar.medians[b] for bar in bars]), "bars": len(bars),
                      "downbeat_gap_q": _q(down), "downbeat_crossed_share": _share(sum(d < 0 for d in down), len(down)),
                      "downbeat_unison_share": _share(sum(d == 0 for d in down), len(down)),
                      "bar_median_gap_q_by_runner_state": by_state}
    return out


def rank_summary(frames: Sequence[PieceFrame], names: Sequence[str]) -> dict[str, object]:
    out = {}
    for r, name in enumerate(names):
        rows = [f.ranks[r] for f in frames]
        state = {s: _median([v for f in frames if (v := f.state_homes[name][s]) is not None]) for s in state_names(tuple(names))}
        out[name] = {
            "bar_median_home_q": _q([x.bar_median_home for x in rows]),
            "m1_home_q": _q([x.voice.home for x in rows]), "apex_h_q": _q([x.voice.apex_h for x in rows]),
            "m1_apex_frac_q": _q([x.voice.apex_frac for x in rows]),
            "apex_first_occurrence_frac_median": _median([x.apex_first for x in rows]),
            "apex_last_occurrence_frac_median": _median([x.apex_last for x in rows]),
            "shapes": dict(Counter(x.voice.shape for x in rows)),
            "gather_q": _q([x.gather for x in rows if x.gather is not None]),
            "reach_low_q": _q([x.reach[0] for x in rows]), "reach_high_q": _q([x.reach[1] for x in rows]),
            "state_home_median_of_pieces": state}
    return out


def phi_summary(frames: Sequence[PieceFrame], names: Sequence[str]) -> dict[str, object]:
    return {inner: {s: {"q": _q(v := [x for f in frames if (x := f.phi[inner][s]) is not None]), "pieces": len(v)}
                    for s in state_names(tuple(names))}
            for inner in names[1:-1]}


def lone_owner_shares(frames: Sequence[PieceFrame], names: Sequence[str]) -> dict[str, object]:
    lone = Counter(names[r] for f in frames for b in range(f.piece.n_bars) if (r := f.piece.lone_runner(b)) is not None)
    total = sum(lone.values())
    return {"lone_runner_bars": total, **{n: _share(lone.get(n, 0), total) for n in names}}


def population_summary(frames: Sequence[PieceFrame], names: Sequence[str]) -> dict[str, object]:
    obs = [o for f in frames for o in clearance_obs(f.piece, names)]
    return {"pieces": len(frames), "movement_bars": sum(f.piece.n_bars for f in frames),
            "lone_owner": lone_owner_shares(frames, names), "ranks": rank_summary(frames, names),
            "gaps": gap_summary(frames, names), "docks": docks(frames, names), "phi": phi_summary(frames, names),
            "clearance": clearance_table(obs)}


# --- the rank artefact (3v): hand-written YAML, never yaml.dump -------------------------------------------

def _num(x: float | None) -> str:
    if x is None:
        return "null"
    assert math.isfinite(x), f"artefact value {x!r} is not finite"
    return f"{x:.{DECIMALS}f}"


def _flow(mapping: Mapping[str, object]) -> str:
    parts = []
    for k, v in mapping.items():
        text = v if isinstance(v, str) else (_num(v) if not isinstance(v, (list, tuple)) else "[" + ", ".join(_num(x) for x in v) + "]")
        parts.append(f"{k}: {text}")
    return "{" + ", ".join(parts) + "}"


def _rank_line(row: RankRow) -> str:
    """A rank's parameter set in the promoted artefact: the row schema's fields, and its MEMBER BAND (KB3.8a.1): the
    staged bar-median p05/p95 re-expressed about the row's M1 `home`, where the frame re-centres it on the drawn home
    (the bar medians a secondary's member seats live in; prelude_voices.md S4.5 "within the rank's mined reach")."""
    v = row.voice
    band = tuple(row.bar_median_home + r - v.home for r in row.reach)
    return _flow({"home": v.home, "home_sd": v.home_sd, "shape": v.shape, "apex_h": v.apex_h, "apex_frac": v.apex_frac,
                  "opening": v.opening, "gather": row.gather, "half_delta": v.half_delta, "member_band": band})


def _companion_floor_lines(reading: FloorReading, row_of: Mapping[str, str]) -> list[str]:
    """The promoted COMPANION FLOORS (KB3.8a.1; nvoice_parts.md S6.3: re-derived per within-body adjacent part pair,
    keyboard part pairs being rank pairs): the RULED reading only (`all_sounding_bars`, prelude_voices.md S9 ruling
    1) -- R7(b) runner row -> adjacent companion row, A2 per lone outer runner row. The staged file keeps both."""
    assert reading.bar_set == FLOOR_BAR_SET_ALL_SOUNDING, (
        f"the promoted floors are the ruled reading {FLOOR_BAR_SET_ALL_SOUNDING!r}, not {reading.bar_set!r}")
    lines = ["companion_floors:", f"  {R7B_ROW}:"]
    lines += [f"    {row_of[r]}: " + _flow({row_of[c]: f for c, f in row.items()})
              for r, row in reading.companion_runner.items()]
    return lines + [f"  {A2_ROW}: " + _flow({row_of[r]: f for r, f in reading.companion_companion.items()})]


def _rank_fields_line(row: RankRow) -> str:
    """A rank's staged rank fields (the parts core's K8): its bar-median home and reach."""
    return _flow({"bar_median_home": row.bar_median_home, "reach": row.reach})


def _seam_lines(tallies: Mapping[str, M4.SeamTally], names: Sequence[str], row_of: Mapping[str, str]) -> list[str]:
    lines = ["seam_bounds:"]
    for name in names:
        lines.append(f"  {row_of[name]}:")
        for event, r in _seam_bound_rows(tallies[name]).items():
            empty = r["n"] == 0
            lines.append(f"    {event}: {{p50: {'null' if empty else _num(r['p50'])}, p95: {'null' if empty else _num(r['p95'])}, "
                         f"p99: {'null' if empty else _num(r['p99'])}, n: {r['n']}, trusted: {str(r['trusted']).lower()}}}")
    return lines


# The promoted artefact's generated header (its second line; the first names the regenerate command). The artefact
# is keyed by ROW name since the parts core's K7: this tool measures by corpus rank and writes each rank and seam-bound
# table under its row (`common.constants_rank.ROW_OF_RANK`). Since the parts core's K8 it carries the row schema only.
HEADER_3V = (
    "# The preludes_3v register frame (prelude_voices.md sec 4.3, sec 4.5, Q4), promoted at S2.2 "
    "from the S0 staging (R7 ruled (b)); never yaml.dump, never hand-edited: regenerate it. Read it only through "
    "planner/register_frame_load (with planner/register_rank_rows), the production loader its S0 reader retired into; "
    "its report, preregistration and provenance stay in data/mined/nvoice/frame_ranks_3v/. "
    "Keyed by ROW name (`schema: rows`, the parts core's K7, nvoice_parts.md S10.6 item 70): the corpus ranks top, mid "
    "and bass are written as the rows upper, middle and lower (common/constants_rank.py ROW_OF_RANK), and the seam "
    "bounds are keyed the same way. The FIRST row of `rows:` carries the frame's apex span and "
    "its quantile-drawn fields (apex_h, opening): the dispersion states apex_h and opening for that row alone, and "
    "planner/register_frame_load enforces it. "
    "Rows reuse M1 (home..half_delta, body cut by the close window "
    "and final cadence bar) and M5 (gather = final_rel_home); gap_q is M1's per adjacent row pair. seam_bounds are M4 "
    "event classes per row (entry is not classified at N rows). "
    "apex_h_log_slope is fitted over this population's first row. Movements are catalogue triples, never ids (#0484). "
    "SPLIT at the parts core's K8 (nvoice_parts.md S9.1 S43-S44), every value unchanged: the S2 rank fields this file "
    "carried until then -- each movement's metre, runner-state bars and homes and phi, each row's bar_median_home and "
    "reach, the outer gap and the rank floors -- are written by the same run into "
    "data/mined/nvoice/frame_ranks_3v/register_frame_ranks.yaml, one to one with this file by catalogue triple under "
    "the same corpus stamp. RE-PROMOTED at KB3.8a.1 (nvoice_parts.md S10.6 item 224; S6.3: re-derived per within-body "
    "adjacent part pair), the two the register DP's secondary rows read: each row's member_band (its bar-median "
    "p05/p95 re-expressed about the row's home) and companion_floors (the RULED all_sounding_bars reading: R7(b) "
    "runner row -> adjacent companion row, A2 per lone outer runner row); production reads no other rank field.")

# The staged rank fields' generated header (the parts core's K8): what they are, where they came from, and who reads
# them. Keyed as the promoted artefact is.
HEADER_RANKS_3V = (
    "# The preludes_3v register frame's S2 RANK FIELDS (prelude_voices.md sec 4.3, sec 4.5, Q4), SPLIT at the parts "
    "core's K8 (nvoice_parts.md S9.1 S43-S44) out of data/mined/preludes_3v/register_frame.yaml, every value "
    "unchanged; never yaml.dump, never hand-edited: regenerate both files together. Production never reads this file "
    "(the ruled floors and each row's reach are written, the reach re-expressed, into the promoted file since KB3.8a.1): "
    "the kept S0 census tools read it through tools/research/register_frame_ranks_load.py, which refuses it unless its corpus "
    "stamp, slice, rows and movements (catalogue triples, in order) are the promoted file's. Keyed as that file is: the "
    "corpus ranks top, mid and bass under the rows upper, middle and lower (common/constants_rank.py ROW_OF_RANK), the "
    "runner states and floors the same way. bar_median_home/reach: median of duration-weighted bar medians; bar-median "
    "p05/p95 about it. gap_q.outer: M1's first-to-last row gap. state_homes: median bar median over all-sounding bars "
    "in a runner state (R1), null under PAIRED_MIN_BARS=3 such bars -- state_homes, phi and the report's middle-dock "
    "band all move with that floor, and the band's sensitivity to it is measured in frame_ranks_report.yaml "
    "(bands[].fragility). phi = (middle - lower)/(upper - lower) of those homes. floors are Bach p10 and are keyed by "
    "the BAR SET they were read on: "
    "companion_companion (A2) under a lone outer runner, companion_runner (R7(b)) runner bar extreme to adjacent "
    "companion bar median. 'each_floor_own_bars' is the first staged reading (A2 on all-sounding bars, R7(b) on every "
    "lone-runner bar where that companion sounds); 'all_sounding_bars' reads both on the one set. Which reading a design "
    "row is entitled to, and what moved, is stated in frame_ranks_report.yaml (floor_bar_sets); R7 ruled (b), read on "
    "all_sounding_bars (sec 9 ruling 1). Movements are catalogue triples, never ids (#0484).")


def _keyed(mapping: Mapping[str, object], names: Mapping[str, str]) -> dict[str, object]:
    """*mapping* with each rank-spelled key written as its row-spelled one (*names*), in the same order."""
    return {names[k]: v for k, v in mapping.items()}


def _head(*, header: str, stamp: Mapping[str, object], db_label: str, voices: int) -> list[str]:
    """Both files' first lines: the regenerate command, the file's own header, and the one corpus stamp."""
    return [
        f"# regenerate: .venv\\Scripts\\python.exe tools\\research\\mine_register_frame_ranks.py --db <main checkout>\\corpus\\{db_label} --voices {voices}",
        header,
        "corpus_stamp:", f"  schema: {stamp['schema']}", f"  db_label: {stamp['db_label']}",
        f"  derivations: {list(stamp['derivations'])}"]


def _movement_line(f: PieceFrame) -> str:
    key = f.piece.key
    return f"  - movement: [{key.catalog}, '{key.number}', {key.ordinal}]"


def artefact_text(*, frames: Sequence[PieceFrame], names: Sequence[str], stamp: Mapping[str, object], db_label: str,
                  tallies: Mapping[str, M4.SeamTally], floors: FloorReading) -> str:
    """The PROMOTED artefact: the row schema production's loader reads, with the member bands and the ruled companion
    floors KB3.8a.1 re-promoted (the other rank fields are `ranks_text`'s)."""
    slope, _ = _ols([math.log(f.piece.n_bars) for f in frames], [f.ranks[0].voice.apex_h for f in frames])
    rows = tuple(ROW_OF_RANK[name] for name in names)
    row_of = dict(zip(names, rows))
    gap_of = dict(zip(gap_names(tuple(names)), gap_names(rows)))
    lines = _head(header=HEADER_3V, stamp=stamp, db_label=db_label, voices=len(names)) + [
        f"schema: {SCHEMA_ROWS}", f"slice: {SLICE_3V}", f"population: {len(frames)}",
        f"rows: [{', '.join(rows)}]", f"apex_h_log_slope: {_num(slope)}"]
    lines += [f"floor_exception: {FLOOR_EXCEPTION_3V}"] if len(frames) < HULL_MIN_POPULATION else []
    lines.append("movements:")
    for f in frames:
        key = f.piece.key
        lines += [_movement_line(f), f"    work: '{key.catalog} {key.number}'", f"    bars: {f.piece.n_bars}", "    rows:"]
        lines += [f"      {row}: {_rank_line(f.ranks[r])}" for r, row in enumerate(rows)]
        lines += ["    gap_q: " + _flow({row_gap: f.gap_q[rank_gap] for rank_gap, row_gap in gap_of.items()})]
    lines += _seam_lines(tallies, names, row_of)
    lines += _companion_floor_lines(floors, row_of)
    lines += ["dispersion:"]
    for row, r in zip(rows, range(len(rows))):
        lines.append(f"  home_{row}: {_num(_nan_none(_dispersion([f.ranks[r].voice.home for f in frames])))}")
    lines.append(f"  apex_h_{rows[0]}: {_num(_nan_none(_dispersion([f.ranks[0].voice.apex_h for f in frames])))}")
    lines.append(f"  opening_{rows[0]}: {_num(_nan_none(_dispersion([o for f in frames if (o := f.ranks[0].voice.opening) is not None])))}")
    return "\n".join(lines) + "\n"


def _nan_none(x: float) -> float | None:
    return None if math.isnan(x) else x


def ranks_text(*, frames: Sequence[PieceFrame], names: Sequence[str], stamp: Mapping[str, object], db_label: str,
               readings: Sequence[FloorReading]) -> str:
    """The STAGED rank fields (the parts core's K8), one to one with `artefact_text`'s movements by catalogue triple
    under the same stamp, slice and rows: each movement's metre, rank fields per row, outer gap, runner-state bars
    and homes and phi, then the floors by bar set (`register_frame_ranks_load` reads them)."""
    rows = tuple(ROW_OF_RANK[name] for name in names)
    row_of = dict(zip(names, rows))
    state_of = dict(zip(state_names(tuple(names)), state_names(rows)))
    lines = _head(header=HEADER_RANKS_3V, stamp=stamp, db_label=db_label, voices=len(names)) + [
        f"schema: {SCHEMA_FRAME_RANKS}", f"slice: {SLICE_3V}", f"rows: [{', '.join(rows)}]", "movements:"]
    for f in frames:
        lines += [_movement_line(f), f"    metre: '{f.piece.time_num}/{f.piece.time_den}'", "    rows:"]
        lines += [f"      {row}: {_rank_fields_line(f.ranks[r])}" for r, row in enumerate(rows)]
        lines += ["    gap_q: " + _flow({OUTER_GAP: f.gap_q[OUTER_GAP]}),
                  "    state_bars: {" + ", ".join(f"{state_of[s]}: {n}" for s, n in f.state_bars.items()) + "}",
                  "    state_homes:"]
        lines += [f"      {row_of[name]}: {_flow(_keyed(f.state_homes[name], state_of))}" for name in names]
        lines += ["    phi:" + ("" if len(names) > len(RANK_NAMES[2]) else " {}")]
        lines += [f"      {row_of[inner]}: {_flow(_keyed(f.phi[inner], state_of))}" for inner in names[1:-1]]
    lines += ["floors:"]
    for reading in readings:
        lines += [f"  {reading.bar_set}:", f"    {A2_ROW}: " + _flow(_keyed(reading.companion_companion, row_of)),
                  f"    {R7B_ROW}:"]
        lines += [f"      {row_of[runner]}: {_flow(_keyed(row, row_of))}" for runner, row in reading.companion_runner.items()]
    return "\n".join(lines) + "\n"


# --- N=2: the rank schema against data/mined/preludes/register_frame.yaml --------------------------------

def preludes_frame_by_work() -> dict[str, Mapping[str, object]]:
    """register_frame.yaml's rows keyed by their `work` ('BWV 847'), NEVER by id (#0484).

    The ids are the 2026-08-03 generation's, and they cannot be read through that slice's own args.json either:
    its feats name 92 movements against provenance's 96, and the frame's id 1889 is not among them (the frame is
    mined over strict-2-voice barrable preludes, not over the slice's feats). `work` is generation-independent and
    the frame's slice is `prelude`, so a work names at most one row -- asserted, never assumed."""
    folder = Path(mined_dir(PRELUDES_SLICE))
    frame = yaml.safe_load((folder / REGISTER_FRAME_FILE).read_text(encoding="utf-8"))
    works = Counter(str(row["work"]) for row in frame["movements"])
    repeated = sorted(w for w, n in works.items() if n > 1)
    assert not repeated, f"{folder}/{REGISTER_FRAME_FILE}: works {repeated} hold several rows, so a work cannot name one"
    return {str(row["work"]): row for row in frame["movements"]}


def schema_comparison(frames: Sequence[PieceFrame], names: Sequence[str]) -> dict[str, object]:
    frame = preludes_frame_by_work()
    rows, diffs = [], defaultdict(list)
    for f in frames:
        yml = frame.get(f"{f.piece.key.catalog} {f.piece.key.number}")
        entry: dict[str, object] = {"movement": f.piece.key.label, "in_register_frame_yaml": yml is not None}
        for r, name in enumerate(names):   # the report keeps the rank; the artefact entry is keyed by its row (K7)
            home = yml["rows"][ROW_OF_RANK[name]]["home"] if yml is not None else None  # type: ignore[index]
            entry[name] = {"rank_schema_home": f.ranks[r].bar_median_home, "m1_home": round(f.ranks[r].voice.home, DECIMALS),
                           "yaml_home": home}
            if home is not None:
                diffs[f"{name} rank_schema minus yaml"].append(f.ranks[r].bar_median_home - home)
                diffs[f"{name} m1 minus yaml"].append(f.ranks[r].voice.home - home)
        rows.append(entry)
    return {"per_piece": rows, "differences": {k: {"median": _median(v), "q": _q(v), "n": len(v)} for k, v in diffs.items()},
            "reading": "report only (C11): the engine's N=2 rows stay register_frame.yaml's M1 values; the rank schema is "
                       "the N>=3 artefact's home, measured here beside it"}


# --- bands (sec 10 S0 predictions) ------------------------------------------------------------------------

def _band(measure: str, value: object, band: str, ok: bool | None) -> dict[str, object]:
    return {"measure": measure, "value": value, "predicted_band": band,
            "in_band": "no prediction" if ok is None else (pre.IN_BAND if ok else pre.OUT_OF_BAND)}


def _share_text(share: float) -> str:
    """sec 10 S0 writes a share band without its leading zero ('>= .90'); one source for the number."""
    return f"{share:.2f}".lstrip("0")


def bands_2v(summary: Mapping[str, object], reg: Registration) -> list[dict[str, object]]:
    ranks = summary["ranks"]
    clear = summary["clearance"]
    out = []
    for rank, lo, hi in reg.home_band:
        home = ranks[rank]["bar_median_home_q"][1]  # type: ignore[index]
        out.append(_band(f"prel2fig per-piece home median, {rank} (rank schema)", home,
                         f"{lo:.0f}-{hi:.0f}", lo <= home <= hi))
    top, bass = RANK_NAMES[2][0], RANK_NAMES[2][-1]
    for runner, companion in ((top, bass), (bass, top)):
        share = clear[f"{runner} runner / {companion} companion / {CLASS_ALL}"]["G3_share_clear"]  # type: ignore[index]
        floor = reg.g3_clear_share_min
        assert floor is not None, "the N=2 registration must state g3_clear_share_min; it is sec 10 S0's row"
        out.append(_band(f"prel2fig G3 bar-median gap >= {FIGURATION_SUPPORT_CLEARANCE} share, {runner} runner", share,
                         f">= {_share_text(floor)}", share >= floor))
    return out


def _dock_ok(dock: Mapping[str, object], reg: Registration) -> bool:
    # The band names 6 pieces; the count of pieces with both lone states under R1 is measured, so the band is
    # read as its own share (5/6) at the measured count, and the count difference is reported, never tuned.
    n, negative = int(dock["n"]), int(dock["negative"])  # type: ignore[arg-type]
    of, pieces = reg.dock_negative_of, reg.dock_pieces
    assert of is not None and pieces is not None, (
        f"the {reg.voices}-voice registration states no middle dock band; it is sec 10 S0's N=3 row")
    return n > 0 and negative >= math.ceil(of * n / pieces)


def dock_sign_fragility(frames: Sequence[PieceFrame], names: Sequence[str], reg: Registration) -> list[dict[str, object]]:
    """The middle dock's sign counts at each PAIRED_MIN_BARS_SENSITIVITY floor.

    The dock is a within-piece pairing of two state homes, and a state home exists only above the paired
    floor, so the floor picks BOTH the pieces that can be paired and the bars each median is taken over.
    Measured, never tuned: the band is read at PAIRED_MIN_BARS and the other floors are reported beside it."""
    out = []
    for floor in PAIRED_MIN_BARS_SENSITIVITY:
        values = []
        for f in frames:
            _counts, homes = state_homes(f.bars, names, floor)
            under_top, under_bass = homes[names[1]][names[0]], homes[names[1]][names[-1]]
            if under_top is not None and under_bass is not None:
                values.append(under_top - under_bass)
        signs = _signs(values)
        out.append({"paired_min_bars": floor, "is_the_mined_floor": floor == PAIRED_MIN_BARS,
                    "median": _median(values), **signs, "in_band": "yes" if _dock_ok(signs, reg) else "no"})
    return out


def bands_3v(summary: Mapping[str, object], frames: Sequence[PieceFrame], names: Sequence[str],
             reg: Registration) -> list[dict[str, object]]:
    fragility = dock_sign_fragility(frames, names, reg)
    passing = [row["paired_min_bars"] for row in fragility if row["in_band"] == "yes"]
    note = (f"the band's verdict depends on PAIRED_MIN_BARS: at the floors {list(PAIRED_MIN_BARS_SENSITIVITY)} it is "
            f"{[row['in_band'] for row in fragility]}, so it passes only at {passing}. The floor is the probe's "
            f"(wf3 m4_register.py), set before these numbers were read, and is NOT moved by this; the dock sign is "
            f"reported as fragile to it.")
    dock = summary["docks"].get(DOCK_KEY)  # type: ignore[union-attr]
    if dock is None:
        row = _band(f"fig13 {DOCK_MEASURE}", "no piece has both states", reg.dock_band, False)
        return [{**row, "fragility": fragility, "fragility_note": note}]
    value = f"negative {dock['negative']} of {dock['n']} pieces (positive {dock['positive']}, zero {dock['zero']}); median {dock['median']}"
    row = _band(f"fig13 {DOCK_MEASURE}", value, reg.dock_band, _dock_ok(dock, reg))
    return [{**row, "fragility": fragility, "fragility_note": note}]


# --- CLI ------------------------------------------------------------------------------------------------------

def measure_population(conn: sqlite3.Connection, pop: nc.Population) -> list[PieceFrame]:
    names = RANK_NAMES[pop.voices]
    return [measure_piece(conn, p, names) for p in nc.load_population(conn, pop)]


def main(argv: Sequence[str]) -> int:
    ap = argparse.ArgumentParser(description="Mine the rank register frame (N=2 report, N=3 artefact).")
    ap.add_argument("--db", required=True, help="canonical.db (main checkout: corpus\\canonical.db)")
    ap.add_argument("--voices", type=int, required=True, choices=sorted(RANK_NAMES))
    ns = ap.parse_args(argv)
    reg = registration(ns.voices)   # the registration first, before anything is measured
    conn = nc.open_ro(ns.db)
    require_current_interpret(conn, ns.db)
    names = RANK_NAMES[ns.voices]
    design = DESIGN_POPULATION[ns.voices]
    frames = measure_population(conn, design)
    tallies = {name: M4.SeamTally() for name in names}
    for f in frames:
        fold_seams(f.piece, f.context, names, tallies)
    summary = population_summary(frames, names)
    obs = [o for f in frames for o in clearance_obs(f.piece, names)]
    readings = floor_readings(frames, obs, names)
    out = nc.staged_dir(TOPIC_BY_VOICES[ns.voices])
    out.mkdir(parents=True, exist_ok=True)
    sensitivity = {p.name: population_summary(measure_population(conn, p), names) for p in SENSITIVITY[ns.voices]}
    report: dict[str, object] = {
        "population": design.name, "cite": design.cite, "summary": summary,
        "floors": {r.bar_set: floor_rows(r) for r in readings}, "floor_bar_sets": floor_bar_sets(readings),
        "seam_bounds": {name: _seam_bound_rows(tallies[name]) for name in names},
        "imitative_members_entry_unclassified": [f.piece.key.label for f in frames if f.context.imitative],
        "sensitivity": sensitivity,
        "bands": (bands_3v(summary, frames, names, reg) if ns.voices == len(RANK_NAMES[3])
                  else bands_2v(summary, reg)),
        "caveats": [nc.CAVEAT_0471]}
    promoted: dict[str, object] = {}
    if ns.voices == len(RANK_NAMES[2]):
        report["schema_vs_register_frame_yaml"] = schema_comparison(frames, names)
    else:
        stamp, db_label = to_json(stamp_of(conn, ns.db)), Path(ns.db).name
        artefact = promoted_artefact()
        artefact.parent.mkdir(parents=True, exist_ok=True)
        artefact.write_text(artefact_text(frames=frames, names=names, stamp=stamp, db_label=db_label, tallies=tallies,
                                          floors=readings[FLOOR_BAR_SETS.index(FLOOR_BAR_SET_ALL_SOUNDING)]),
                            encoding="utf-8")
        ranks_artefact().write_text(ranks_text(frames=frames, names=names, stamp=stamp, db_label=db_label,
                                               readings=readings), encoding="utf-8")
        # Both emitted files read back: the artefact through production's own loader, the staged rank fields through
        # their tools-side reader, joined to it (the parts core's K8).
        load_frame_ranks(frame=load_register_frame(slice_name=SLICE_3V))
        promoted["artefact"] = artefact.relative_to(REPO).as_posix()
    (out / REPORT_FILE).write_text(yaml.safe_dump(_plain(report), sort_keys=False, width=140), encoding="utf-8")
    nc.write_provenance(out, conn=conn, db_path=ns.db, tool="tools/research/mine_register_frame_ranks.py",
                        populations={p.name: p.members for p in (design, *SENSITIVITY[ns.voices])},
                        extra={"voices": ns.voices, "design_population": design.name,
                               "floor_exception": FLOOR_EXCEPTION_3V if ns.voices == len(RANK_NAMES[3]) else None,
                               **promoted,
                               "restaged": f"{RESTAGE_NOTE} {RESTAGE_NOTE_BY_VOICES[ns.voices]}"})
    for band in report["bands"]:  # type: ignore[union-attr]
        print(f"{band['in_band']:>13}  {band['measure']}: {band['value']} (band {band['predicted_band']})")
    return 0


def _plain(x: object) -> object:
    """Tuples and floats to YAML-safe plain data (finite floats rounded)."""
    if isinstance(x, Mapping):
        return {str(k): _plain(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [_plain(v) for v in x]
    if isinstance(x, float):
        return None if math.isnan(x) else round(x, DECIMALS)
    return x


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
