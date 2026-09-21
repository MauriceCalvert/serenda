# lawcheck: M008 analysis/reporting tool -- the S0 finals census: a flat list of single-purpose measurements (draw census, vocabulary match, content resolution, gathered seat, holdability, residual quantiles) that build one report; cut at a statement count it scatters them away from the report they build
"""nvoice_finals_census -- prelude_voices.md sec 3.4 re-run on current master, and the S0 close census.

THE PRIOR IS DATA (#0524, the operator's 2026-09-18 ruling): sec 3.4's own ten-cell table is read from
`data/mined/nvoice/finals_census/prior_sec_3_4.yaml`, not typed here. It is a PRIOR, not a population -- a
previous measurement's answer, kept so this census can state what it overturned -- so it has its own
descriptor and does NOT belong in `data/selection/populations.yaml`, which holds what a measurement reads.

Design: `docs/Tier3_Design/prelude_voices.md` revision 4 -- sec 3.4 (the retrieved-finals table, re-run after
P2), sec 4.9 (the gathered N-line shift), sec 9 R8 (12-semitone hand span) / R10 (prelude3 metres) / R13
(prelude4 in {4/4}), sec 10 S0 ("holdability of every candidate 3-line final at span 12; close residual
distribution. Re-run sec 3.4").

WHAT IT CALLS (production, never restated):
  * `brief.brief_resolver_metre.metre_palette` -- the genre's renderable palette (final_surface None) and the
    resolver's closable palette per mode and voice count (final_surface = the running 16th);
  * `cadence.final_coverage.final_drawable` -- the predicate the resolver filters metres through;
  * `cadence.cadence_retrieval.draw_retrieved_final` -- THE draw, over variants 0..40 (the sec 3.4 method) and
    over variants 0..P-1, where P is the cell's appropriate pool (`_outer_frame_pool` / `_voice_pool`): the
    walk reads the variant only modulo P (`(variant + step) % count`), and CADENCE_VARIANT_MAX is 1e6, so
    0..P-1 is every draw a seed can make and the start counts are each final's exact draw share;
  * `playability.playability_vertical_veto.body_can_hold` -- holdability, on the harpsichord's own reach model
    (`data/instruments/harpsichord.yaml`: RH [53,89] / LH [29,65], <= 3 notes a hand), its span replaced by
    R8's 12 (the file's own 10 is reported beside it, and a range-free span-12 model separates a stretch
    failure from a compass one);
  * `tools/extract_bach_finals.movement_gesture` -- content resolution of a vocabulary entry to a live movement.

WHAT IT PORTS (not in production; named): the gathered N-line whole-gesture shift of sec 4.9 --
`ideal = mean over lines of (target[v] - resolving note of line v)`, `shift = round(ideal / 12) * 12`, raise
while any line's lowest note is under its rank's floor, lower while the top line's peak is over its ceiling
and no line would fall under its floor. At two lines it is `cadence_gesture_render._octave_shift` whenever the
top line's AMBIT is no wider than the RH compass less an octave (36 - 12 = 24 semitones): production's lower
loop guards only the BASS floor, the port guards every line's, so a top line wider than that can be lowered by
production and held by the port. Both sides of that boundary are tested (nvoice_finals_census_test.py).

TARGETS -- TWO SOURCES, both staged side by side, the fig13 rank frame PRIMARY at three ranks (Q4 names fig13,
not the 14 of fig3):
  * `fig13_ranks` (PRIMARY at three ranks): the S0 rank frame `frame_ranks_3v/register_frame_ranks.yaml`, read
    through `register_frame_ranks_load` -- homes are its per-rank `bar_median_home` movement p50, and
    `gather_pNN` adds THAT RANK's own mined `gather` at movement quantile NN. Three ranks only: no 4-rank frame
    is mined, so this source is absent at 4 voices.
  * `stated_2rank_gather` (the reading staged before, and the only one at four ranks): sec 3.2's per-piece homes
    72.75 / 65.75 / 54 (fig14) and sec 3.3's trusted-94 bar-median p50 73 / 66.5 / 59 / 49.5, plus the
    PRE-REBUILD 2-rank genre gather (`data/mined/<register_slice>/register_frame.yaml`, whose corpus stamp and
    sha256 the artefact records): the upper voice's offset for every non-bass rank (INFERENCE -- a 2-rank
    artefact states no inner gather) and the lower voice's for the bass.
`home` seats the resolving sonority at the homes; production draws gather = round(home + hull-blended offset),
so the movement p10/p90 sets bracket it. Every residual, holdability and escape row is reported per
(compass model, `source:set`), so a ruling reads the source it means and nothing is averaged across sources.

SEATS (the floors/ceiling the shift reads, and the compass-escape count): two models, both reported.
`r14_texture_preset` (primary; sec 4.10 R14, the design's prelude3/prelude4 seats): top rank on the right hand
[53,89], bass on the left [29,65], every inner rank on the keyboard-union seat [29,89]. `keyboard_scoring_head`
(sensitivity; sec 3.6 FACT): every non-bass rank on the right hand. An escape is a note outside its rank's seat
Instrument: `assert_in_range` would refuse it at render. Holdability itself is "any two-hand assignment" (sec 3.2
Hands), exactly `body_can_hold`, whatever the seats.

RULED-METRE ROWS (sec 10 S3e reads these, never the pooled row): one aggregate residual / holdability /
escape row per RULING -- R10(a) {4/4} and R10(b) {4/4, 3/4} at three voices, S5 {4/4} at four -- built from the
same weighting as the pooled row (cells equal, finals by draw share, transpositions equal).

CODE STATE: the dirty check covers the REAL import closure (every repo file `sys.modules` was loaded from
after the build), not a hand-listed prefix set, plus the data directories the draw path reads.

IDS (#0484): `bach_finals.json` stores its own corpus generation's `movement_id` (it orders the walk). It is
never joined against the live corpus. A drawn final is matched to its vocabulary entry by content, and an entry
to a live (catalog, number, ordinal) by re-extracting every keyed live movement of the same catalogue number
(the stored `bwv` is a bare catalog_number: "126" is BWV Anh. 126) with the miner's own `movement_gesture` and
comparing the stored voices exactly. An entry that does not reproduce is recorded as UNRESOLVED, never guessed.

BAR ARITHMETIC (`bar_arithmetic_audit` in the report). This used to be the ONE S0 tool that took
`time_num`/`time_den` straight off `tMovement` and barred a movement with it, because `_final_gesture` read the
closing window at one bar length -- every other S0 table bars through `nvoice_corpus.NVoicePiece`, which exists
only for a movement whose metre does not change. THAT IS FIXED (#0425/#0525, 2026-09-21): the miner now takes
its bar clock from the movement's own grid (`analysis.io.canonical_grid`, the metre RELATION), cuts the window
on the BARLINE, stores the WINDOW's metre, and refuses by name any movement whose window no single bar length
governs. The 2026-09-17 measurement this section reported -- 13 of 162 candidate movements changing metre, 6 of
them resolving an entry, BWV 212.4 and BWV 245.24 carrying a staged candidate row -- described the defect, not
the reading, and the defect is gone; the audit keys stay so the next run measures rather than assumes. The
census stages no bar number of its own in any case: it stages an IDENTITY. `resolve_entry` re-runs the SAME
`movement_gesture` the entry was built with, so the source movement reproduces its own entry. The residual is a
FALSE identity: the true source failing to reproduce while exactly one impostor succeeds. `unique_key` refuses
every tie, and this run leaves `unresolved_vocabulary_entries` empty, so no entry was ambiguous -- that is the
evidence, stated, not assumed.

Run (from the checkout; the corpus DB is read for provenance and content resolution only):
  .venv\\Scripts\\python.exe tools\\nvoice_finals_census.py --db D:\\projects\\serenda\\corpus\\canonical.db
      --genre prelude --expect-palette "2/2 2/4 3/4 3/8 4/4 6/8 9/8"
"""
from __future__ import annotations

import argparse
import dataclasses
import hashlib
import sqlite3
import subprocess
import sys
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
from typing import Any, Mapping, Sequence

import yaml

import nvoice_corpus as nc
import nvoice_preregistration as pre
import register_frame_ranks_load as rank_frame_load
from analysis.io.paths import mined_dir
from brief.brief_resolver_metre import metre_palette
from cadence.cadence_retrieval import _library, _outer_frame_pool, _voices_frac, draw_retrieved_final
from cadence.cadence_retrieval_voices import _voice_pool
from cadence.final_coverage import final_drawable
from common.constants import CADENCE_BACH_FINALS_PATH, FULL_MIDI_RANGE, INSTRUMENTS_DIR
from common.domain import RetrievedFinal
from extract_bach_finals import movement_gesture
from mine_register_frame_ranks import ARTEFACT_FILE as RANK_FRAME_FILE
from mine_register_frame_ranks import TOPIC_BY_VOICES as RANK_FRAME_TOPICS
from planner.register_frame_load import RegisterArtefact, load_register_frame
from playability.playability_reach_model import InstrumentReach
from playability.playability_schema_loader import load_instrument_reach
from playability.playability_vertical_veto import body_can_hold

SCHEMA = "nvoice_finals_census/2"
TOPIC = "finals_census"
CENSUS_FILE = "finals_census.yaml"
REPO = Path(__file__).resolve().parents[1]
GENRES_DIR = REPO / "data" / "genres"
GENRE_KEYS = ("metre", "schedule_type", "register_slice")
# The data trees the draw path READS, whose files carry no module, so every dirty file under them is reported.
# (The two register-frame artefacts under data/mined/ are not listed: the report records each one's sha256 and
# its own corpus stamp, which dates it exactly where a dirty flag would only say "changed".)
DRAW_PATH_DATA = ("data/cadences", "data/genres", "data/instruments")
CODE_SCAN_ROOTS = ("src", "tools")   # scanned, then intersected with the real import closure (`code_state`)
DIRTY_SCAN_ROOTS = CODE_SCAN_ROOTS + DRAW_PATH_DATA
PORCELAIN_RENAME = " -> "        # `git status --porcelain` spells a rename "XY old -> new"
PORCELAIN_PATH_AT = 3            # ... and the path starts after the two status letters and one space
REGISTER_FRAME_FILE = "register_frame.yaml"

SUBDIVISION = Fraction(1, 16)
VOICE_COUNTS = (2, 3, 4)
PRELUDE3_VOICES, PRELUDE4_VOICES = 3, 4   # sec 4.10's two N-voice preludes; also the ranks each rank frame states
SEATED_VOICE_COUNTS = (PRELUDE3_VOICES, PRELUDE4_VOICES)
MODES = ("major", "minor")
VARIANTS_SAMPLED = 41            # variants 0..40: the sec 3.4 method
TRANSPOSITIONS = tuple(range(nc.PITCH_CLASSES))   # delta = (tonic - source tonic) mod 12: every home key
ROUND_PLACES = 4                 # every share and draw fraction in the report is stated to this many places
_QUANTILE_WEIGHT_SLACK = 1e-12   # float slack on "the cumulative weight has reached q": a sum landing exactly
#                                  on q must not be pushed past it by binary-float error

HARPSICHORD_FILE = "harpsichord.yaml"
STATED_HANDS: Mapping[str, tuple[int, int]] = {"right_hand": (53, 89), "left_hand": (29, 65)}
BASS_HAND = "left_hand"
UPPER_HAND = "right_hand"
MAX_PER_HAND = 3
SPAN_METHOD = "span"
MIDI_LO, MIDI_HI = FULL_MIDI_RANGE   # L002/#0373: one home for the full MIDI range, never restated
# The ruled hand span is nvoice_corpus.R8_HAND_SPAN -- the operator's R8(b), stated once for every S0
# tool. These two labels are ARTEFACT KEYS that spell it, so they are built from it rather than typed.
HOLD_R8 = f"r8_span{nc.R8_HAND_SPAN}"
HOLD_UNRANGED = f"span{nc.R8_HAND_SPAN}_unranged"
HOLD_FILE = "instrument_file_span"
HOLD_MODELS = (HOLD_R8, HOLD_UNRANGED, HOLD_FILE)
COMPASS_R14 = "r14_texture_preset"
COMPASS_HEAD = "keyboard_scoring_head"
COMPASS_MODELS = (COMPASS_R14, COMPASS_HEAD)

STATED_RANK_HOMES: Mapping[int, tuple[float, ...]] = {
    PRELUDE3_VOICES: (72.75, 65.75, 54.0),      # sec 3.2 Register: per-piece homes top / mid / bass (fig14)
    PRELUDE4_VOICES: (73.0, 66.5, 59.0, 49.5)}  # sec 3.3: trusted-94 bar medians p50 S / A / T / B
STATED_RANK_HOMES_CITE = {
    PRELUDE3_VOICES: "prelude_voices.md sec 3.2 Register (per-piece homes, fig14 -- NOT Q4's fig13)",
    PRELUDE4_VOICES: "prelude_voices.md sec 3.3 Register and harmony (bar medians p50, trusted 94)"}
TARGET_HOME = "home"
GATHER_QUANTILES = (("gather_p10", 0.10), ("gather_p50", 0.50), ("gather_p90", 0.90))
RESIDUAL_QUANTILES = (0.10, 0.50, 0.90)
HOME_QUANTILE = 0.50             # a rank frame states a population home as its movement p50
THIRD_PCS = frozenset({3, 4})    # minor and major third above the tonic

# The fields a residual `by_rank` row states, named once: `distribution` writes them and `validate_rank_row`
# requires every one of them to be a number (S3e compares a line's residual against ABS_QUANTILE_FIELD).
ABS_QUANTILE_FIELD = f"abs_p{round(RESIDUAL_QUANTILES[-1] * 100)}"
RANK_ROW_FIELDS: tuple[str, ...] = (tuple(f"p{round(q * 100)}" for q in RESIDUAL_QUANTILES)
                                    + (ABS_QUANTILE_FIELD, "abs_max", "compass_escape_share"))
REQUIRED_TOP: Mapping[str, type] = {"cells": list, "candidates": list, "residuals": dict, "flags": dict,
                                    "consequences": dict, "ruled_metre_residuals": dict}

# The two target SOURCES (see the module docstring). A target set is named `<source>:<set>`, so no row can
# silently average the fig13 rank frame's own targets with the stated homes and the pre-rebuild 2-rank gather.
TARGET_SOURCE_FIG13 = "fig13_ranks"
TARGET_SOURCE_STATED = "stated_2rank_gather"
TARGET_SOURCE_SEPARATOR = ":"
CORPUS_STAMP_FIELDS = ("schema", "db_label", "derivations")

# What changed since the first staged run (sec 10 S0 defects). The `stated_2rank_gather` stratum reproduces the
# first run's numbers exactly -- it IS the first run's reading, now labelled -- so no measured value moved; every
# other row is new. Recorded in provenance.json beside the corpus stamp.
RESTAGE_NOTES: tuple[str, ...] = (
    "2026-09-17 re-stage, sec 10 S0 defects. Schema 1 -> 2.",
    "ADDED ruled_metre_residuals: aggregate residual / holdability / escape rows for R10(a) {4/4}, R10(b) "
    "{4/4, 3/4} at three voices and S5 {4/4} at four, so S3e never reads the pooled row (sec 3.4).",
    "ADDED a SECOND target source and labelled both: every target set is now `<source>:<set>`. "
    "`stated_2rank_gather:*` is the first run's own reading (sec 3.2/3.3 stated homes + the pre-rebuild 2-rank "
    "gather) and is numerically IDENTICAL to it; `fig13_ranks:*` is new and PRIMARY at three ranks, because Q4 "
    "names fig13 and the first run used fig3's 14 (sec 10 S0 defect). `targets.sources` records each artefact's "
    "repo path, sha256 and own corpus stamp; `target_source_agreement` states where the two sources differ.",
    "ADDED target_source_agreement: the pooled |residual| p90 is identical across sources at three voices "
    "(8/8/10), but the RULED rows are not -- R10(a) top 9 -> 8 and R10(b) bass 9 -> 8 -- so sec 3.4's caveat "
    "('fig13 rank targets give the same |residual| p90') holds for the pooled row only.",
    "REPLACED cells[].refused_variants_0_40 (synthesised from `drawable`: 0 or 41, never measured) with "
    "cells[].draws_attempted_0_40, which counts the draws actually made; `variants.refusal` states why a refused "
    "cell is never drawn.",
    "RENAMED the per-cell span12_holdable_draw_share_at_any_seat, which read ONE stratum while claiming every "
    "seat. It is now span12_holdable_draw_share_at_some_seating, measured over every seating, beside the "
    "single-stratum value under by_target_source. Both are unchanged in value for every cell this run.",
    "FIXED code.dirty_draw_path_files: it read a hand-listed package prefix set and recorded [] while three "
    "uncommitted files in the real import closure (src/theory/grid_harmony.py, src/register/skeleton.py, "
    "src/realizer/realize_degree.py) were loaded. It now intersects the live import closure with the dirty tree.",
    "ADDED bar_arithmetic_audit (the S0 bar-arithmetic audit, schema unchanged): this is the one S0 tool that "
    "bars a movement off tMovement.time_num/time_den, so it states how many candidate movements change metre, "
    "which resolved ones do, and why an identity resolved that way cannot be a wrong bar reading (module "
    "docstring, BAR ARITHMETIC). A record only -- no measured value moved.",
    "2026-09-18 verifier-defect re-stage, no measured value moved: the ruled hand span was held TWICE, as "
    "R8_SPAN here and R8_HAND_SPAN in census_nvoice_seats -- one number under two names, each replacing "
    "InstrumentReach's own span -- and is now stated once as nvoice_corpus.R8_HAND_SPAN. The hold-model labels "
    "(r8_span12, span12_unranged) are built from it rather than typed, so they are the same strings, and "
    "`hands.span_source` records that 12 is the operator's R8(b) RULING, not a measurement and not "
    "harpsichord.yaml's own span of 10.")

# sec 3.4 as the design states it (major, sub 1/16, variants 0..40, BEFORE P2): the prior this census re-runs.
# It is DATA -- `data/mined/nvoice/finals_census/prior_sec_3_4.yaml` -- and NOT a population (#0524): that file
# carries a previous measurement's ANSWER, kept so the census can state what it overturned, and nothing selects
# a movement from it. `data/selection/populations.yaml` holds what a measurement READS, which this is not.
PRIOR_FILE = "prior_sec_3_4.yaml"
PRIOR_SCHEMA = "nvoice_finals_prior"
PRIOR_VERSION = 1
_PRIOR_KEYS = (pre.SCHEMA_KEY, pre.VERSION_KEY, "cells")
_PRIOR_CELL_KEYS = ("voices", "mode", "metre", "finals")
PriorTable = Mapping[tuple[int, str, tuple[int, int]], tuple[str, ...] | None]


def prior_sec_3_4() -> PriorTable:
    """The sec 3.4 prior, keyed by cell. External data: every key, type and token is checked, and a repeated
    cell is refused -- a prior that states one cell twice states neither."""
    where = f"{nc.staged_dir(TOPIC) / PRIOR_FILE}"
    body = pre.read(nc.staged_dir(TOPIC), schema=PRIOR_SCHEMA, version=PRIOR_VERSION, keys=_PRIOR_KEYS,
                    file_name=PRIOR_FILE)
    out: dict[tuple[int, str, tuple[int, int]], tuple[str, ...] | None] = {}
    for row in pre.rows(body, "cells", keys=_PRIOR_CELL_KEYS, where=where):
        voices = int(pre.number(row, "voices", where=where))
        assert voices in VOICE_COUNTS, f"{where}: `voices` {voices} is not one this census draws {list(VOICE_COUNTS)}"
        mode = pre.one_of(row, "mode", allowed=MODES, where=where)
        metre, finals = row["metre"], row["finals"]
        assert (isinstance(metre, list) and len(metre) == 2 and all(isinstance(x, int) for x in metre)), (
            f"{where}: `metre` must be a [numerator, denominator] pair of integers, got {metre!r}")
        assert finals is None or (isinstance(finals, list) and finals and all(isinstance(x, str) for x in finals)), (
            f"{where}: `finals` must be a non-empty list of BWV numbers as TEXT, or null for a refused cell, "
            f"got {finals!r}")
        key = (voices, mode, (metre[0], metre[1]))
        assert key not in out, f"{where}: cell {key} is stated twice; a prior states each cell once"
        out[key] = None if finals is None else tuple(finals)
    assert out, f"{where}: `cells` is empty; the prior states sec 3.4's table or it is not the prior"
    return out
R10_OPTIONS: Mapping[str, tuple[tuple[int, int], ...]] = {"a": ((4, 4),), "b": ((4, 4), (3, 4))}
R10_CITE = "prelude3 metres: (a) {4/4}; (b) {4/4} + 3/4 if the pooled profile clears 100 bars (revision 2 R10 row)"
S5_METRES: tuple[tuple[int, int], ...] = ((4, 4),)
S5_CITE = "ruling 3: prelude4 metres {4/4}"
# The RULED metre sets S3e reads, each with its own aggregate row. Built from the ruling constants above, so a
# ruling's metres are stated exactly once in this module.
RULED_ROWS: tuple[tuple[str, int, tuple[tuple[int, int], ...], str], ...] = tuple(
    (f"R10({opt})", PRELUDE3_VOICES, metres, R10_CITE) for opt, metres in R10_OPTIONS.items()
) + (("S5", PRELUDE4_VOICES, S5_METRES, S5_CITE),)


@dataclass(frozen=True, order=True)
class Cell:
    voices: int
    mode: str
    metre: tuple[int, int]

    @property
    def label(self) -> str:
        return f"{self.voices}v {self.mode} {metre_text(self.metre)}"


def metre_text(metre: tuple[int, int]) -> str:
    return f"{metre[0]}/{metre[1]}"


def parse_metres(spec: str) -> tuple[tuple[int, int], ...]:
    """"2/2 4/4" -> ((2, 2), (4, 4)). Refuses an empty list, a malformed token and a duplicate."""
    out: list[tuple[int, int]] = []
    for token in spec.split():
        num, sep, den = token.partition("/")
        assert sep and num.isdigit() and den.isdigit() and int(num) > 0 and int(den) > 0, (
            f"metre {token!r} is not N/D with positive integers")
        out.append((int(num), int(den)))
    assert out, f"no metres in {spec!r}"
    assert len(set(out)) == len(out), f"duplicate metre in {spec!r}"
    return tuple(out)


def genre_inputs(genre: str, *, genres_dir: Path = GENRES_DIR) -> dict[str, Any]:
    """The genre file's keys `metre_palette` and the register frame read. A genre is a NAME: separators and dot
    names are refused explicitly; a missing key or a non-mapping file throws naming the file."""
    assert isinstance(genre, str) and genre, "genre_inputs: a genre needs a name"
    assert not any(sep in genre for sep in ("/", "\\")), f"genre_inputs: {genre!r} is a path, not a name"
    assert genre not in (".", ".."), f"genre_inputs: {genre!r} is not a genre name"
    path = genres_dir / f"{genre}.yaml"
    assert path.is_file(), f"genre_inputs: no genre file {path}"
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert isinstance(raw, dict), f"{path}: a genre file must be a mapping, got {type(raw).__name__}"
    missing = [k for k in GENRE_KEYS if k not in raw]
    assert not missing, f"{path}: missing {missing}; the census reads {list(GENRE_KEYS)}"
    return raw


def renderable_palette(merged: Mapping[str, Any], expected: Sequence[tuple[int, int]]) -> tuple[tuple[int, int], ...]:
    """The genre's renderable metres (no close filter), asserted equal to the stated palette: a difference means
    the census would describe another palette than the one it was asked about -- a hard stop, never adopted."""
    palette = metre_palette(merged=dict(merged), mode=MODES[0], final_surface=None, voice_count=VOICE_COUNTS[0])
    assert set(palette) == set(expected), (
        f"HARD STOP: the genre's renderable palette is {[metre_text(m) for m in palette]}, not the stated "
        f"{[metre_text(m) for m in expected]}; re-read the brief resolver before re-running")
    return palette


# --- the draw census -------------------------------------------------------------------------------------------

@dataclass(frozen=True)
class CellDraws:
    cell: Cell
    drawable: bool
    pool: int                                  # appropriate entries the walk starts over
    sampled: tuple[int, ...]                   # vocabulary index drawn at variants 0..40
    starts: Mapping[int, int]                  # vocabulary index -> pool starts that draw it (all variants)
    finals: Mapping[int, RetrievedFinal]       # vocabulary index -> the drawn lines

    @property
    def seed_invariant(self) -> bool:
        return self.drawable and len(self.starts) == 1

    def share(self, index: int) -> float:
        return self.starts[index] / self.pool


def pool_size(cell: Cell) -> int:
    if cell.voices == 2:
        return len(_outer_frame_pool(mode=cell.mode, metre=cell.metre, subdivision=SUBDIVISION))
    return len(_voice_pool(mode=cell.mode, metre=cell.metre, subdivision=SUBDIVISION, voice_count=cell.voices))


def match_entry(final: RetrievedFinal, library: Sequence[Mapping[str, Any]], cell: Cell) -> int:
    """The vocabulary index a drawn final came from: same BWV, tonic, bars, mode and metre, and every (onset, midi)
    of every drawn line present in the entry's voices. Exactly one entry must match."""
    drawn = {(o, m) for line in final.lines for o, _d, m in line}
    hits = [i for i, e in enumerate(library)
            if e["bwv"] == final.bwv and e["tonic_pc"] == final.source_tonic_pc and e["bars"] == final.bars
            and e["mode"] == cell.mode and tuple(e["metre"]) == cell.metre
            and drawn <= {(o, m) for line in _voices_frac(e) for o, _d, m in line}]
    assert len(hits) == 1, (
        f"{cell.label}: drawn BWV {final.bwv} matches {len(hits)} vocabulary entries {hits}; a drawn final must "
        f"name exactly one entry")
    return hits[0]


def census_cell(cell: Cell, library: Sequence[Mapping[str, Any]]) -> CellDraws:
    drawable = final_drawable(mode=cell.mode, metre=cell.metre, subdivision=SUBDIVISION, voice_count=cell.voices)
    pool = pool_size(cell)
    if not drawable:
        return CellDraws(cell=cell, drawable=False, pool=pool, sampled=(), starts={}, finals={})
    index_of: dict[RetrievedFinal, int] = {}

    def draw(variant: int) -> int:
        final = draw_retrieved_final(mode=cell.mode, metre=cell.metre, subdivision=SUBDIVISION, variant=variant,
                                     voice_count=cell.voices)
        if final not in index_of:
            index_of[final] = match_entry(final, library, cell)
        return index_of[final]

    sampled = tuple(draw(v) for v in range(VARIANTS_SAMPLED))
    starts = Counter(draw(v) for v in range(pool))
    assert set(sampled) <= set(starts), f"{cell.label}: a sampled variant drew a final no pool start draws"
    finals = {i: f for f, i in index_of.items()}
    assert len(finals) == len(index_of), f"{cell.label}: two drawn reductions map to one vocabulary entry"
    return CellDraws(cell=cell, drawable=True, pool=pool, sampled=sampled, starts=dict(starts), finals=finals)


# --- content resolution (#0484: never by stored id) -------------------------------------------------------------

# Every catalogue: the vocabulary's `bwv` is a bare catalog_number, so "126" is BWV Anh. 126 (the Musette), not BWV 126.
# Candidates are every keyed movement of the catalogue number; the METRE is compared on the
# re-extracted GESTURE, not on tMovement. Since #0525 an entry carries its WINDOW's metre, which for
# the 11 metre-changing sources in the vocabulary is not the head signature -- filtering candidates
# by time_num/time_den would make every one of them unresolvable by construction.
_CANDIDATE_SQL = ("SELECT ID, key FROM vMovement WHERE catalog_number = ? AND key IS NOT NULL "
                  "ORDER BY ID")


def unique_key(matches: Sequence[nc.MovementKey]) -> nc.MovementKey | None:
    """The one live movement an entry reproduces on; None when none or several do (never a guess)."""
    distinct = sorted(set(matches))
    return distinct[0] if len(distinct) == 1 else None


def resolve_entry(conn: sqlite3.Connection, entry: Mapping[str, Any]) -> tuple[nc.MovementKey | None, int, int]:
    """(live key or None, same-number same-metre candidates in any catalogue, candidates reproducing the stored
    voices exactly)."""
    metre = (int(entry["metre"][0]), int(entry["metre"][1]))
    rows = conn.execute(_CANDIDATE_SQL, (str(entry["bwv"]),)).fetchall()
    matches: list[nc.MovementKey] = []
    for movement_id, key in rows:
        gesture = movement_gesture(conn, movement_id=int(movement_id), key=str(key))
        if gesture is None or gesture["voices"] != entry["voices"]:
            continue
        if (gesture["tonic_pc"] == entry["tonic_pc"] and gesture["mode"] == entry["mode"]
                and tuple(gesture["metre"]) == metre):
            matches.append(nc.key_of(conn, int(movement_id)))
    return unique_key(matches), len(rows), len(matches)


_METRE_CHANGE_COUNT_SQL = "SELECT COUNT(*) FROM tMovementMetre WHERE movement = ?"
BAR_ARITHMETIC_READING = (
    "The census stages no bar number of its own: it stages an IDENTITY. `resolve_entry` re-runs the SAME "
    "`extract_bach_finals.movement_gesture` the entry was built with, so the source movement reproduces its own "
    "entry. SINCE #0425/#0525 that reading takes its bar clock from the movement's own grid "
    "(`analysis.io.canonical_grid`, the metre RELATION) and refuses a window no single bar length governs, so a "
    "metre-changing source no longer makes the vocabulary entry's window doubtful -- the 2026-09-17 reading, "
    "that it did, is superseded. The residual is a FALSE identity (the true source failing while exactly one "
    "impostor succeeds); `unique_key` refuses every tie, so `unresolved_entries` 0 is the evidence that no entry "
    "was ambiguous. Every OTHER S0 table bars through nvoice_corpus.NVoicePiece, which exists only for a "
    "movement whose metre does not change (nvoice_corpus: metre_change_reason, assert_bar_clock).")


def bar_arithmetic_audit(conn: sqlite3.Connection, library: Sequence[Mapping[str, Any]],
                         resolution: Mapping[int, tuple[nc.MovementKey | None, int, int]]) -> dict[str, object]:
    """The S0 bar-arithmetic audit for the one tool that bars a movement off tMovement (module docstring)."""
    reached: set[int] = set()
    for i in resolution:
        reached.update(int(mid) for mid, _key in conn.execute(_CANDIDATE_SQL, (str(library[i]["bwv"]),)))
    changing = {mid for mid in reached if int(conn.execute(_METRE_CHANGE_COUNT_SQL, (mid,)).fetchone()[0])}
    resolved = {k for k, _c, _r in resolution.values() if k is not None}
    ids = nc.resolve(conn, sorted(resolved))
    resolved_changing = sorted(k.label for k, mid in ids.items() if mid in changing)
    return {
        "entries_resolved": len(resolution),
        "candidate_movements_reached": len(reached),
        "candidate_movements_that_change_metre": len(changing),
        "resolved_movements_that_change_metre": resolved_changing,
        "unresolved_entries": sum(1 for k, _c, _r in resolution.values() if k is None),
        "reading": BAR_ARITHMETIC_READING,
    }


# --- seat, holdability, residual --------------------------------------------------------------------------------

def keyboard_reach(instruments_dir: Path = INSTRUMENTS_DIR) -> InstrumentReach:
    """The harpsichord reach model, asserted to be the hands the census states (sec 3.2 Hands)."""
    reach = load_instrument_reach(instruments_dir / HARPSICHORD_FILE)
    hands = {a.name: a for a in reach.actuators}
    assert set(hands) == set(STATED_HANDS), f"{HARPSICHORD_FILE}: hands {sorted(hands)} != {sorted(STATED_HANDS)}"
    for name, (lo, hi) in STATED_HANDS.items():
        a = hands[name]
        assert (a.lo, a.hi, a.max_simultaneous, a.method) == (lo, hi, MAX_PER_HAND, SPAN_METHOD), (
            f"{HARPSICHORD_FILE} {name}: range [{a.lo},{a.hi}], {a.max_simultaneous} notes, {a.method!r}; the census "
            f"states [{lo},{hi}], {MAX_PER_HAND} notes, span method")
    return reach


def hold_models(reach: InstrumentReach) -> dict[str, InstrumentReach]:
    def variant(span: int | None, ranged: bool) -> InstrumentReach:
        acts = tuple(dataclasses.replace(a, span=a.span if span is None else span, lo=a.lo if ranged else MIDI_LO,
                                         hi=a.hi if ranged else MIDI_HI) for a in reach.actuators)
        return dataclasses.replace(reach, actuators=acts)
    return {HOLD_R8: variant(nc.R8_HAND_SPAN, True), HOLD_UNRANGED: variant(nc.R8_HAND_SPAN, False),
            HOLD_FILE: variant(None, True)}


def rank_compasses(voices: int, reach: InstrumentReach, model: str) -> tuple[tuple[int, int], ...]:
    """Each rank's seat Instrument range, top -> bottom. COMPASS_R14: the texture preset's seats (sec 4.10 R14) --
    top on the right hand, bass on the left, every inner rank on the keyboard-union seat (the hands' union).
    COMPASS_HEAD: `keyboard_scoring` at HEAD -- every non-bass rank on the right hand (sec 3.6)."""
    assert model in COMPASS_MODELS, f"rank_compasses: model {model!r} not in {COMPASS_MODELS}"
    assert voices >= 2, f"rank_compasses: a keyboard seats at least two ranks, got {voices}"
    hands = {a.name: (a.lo, a.hi) for a in reach.actuators}
    union = (min(lo for lo, _hi in hands.values()), max(hi for _lo, hi in hands.values()))
    inner = union if model == COMPASS_R14 else hands[UPPER_HAND]
    return (hands[UPPER_HAND],) + tuple(inner for _ in range(voices - 2)) + (hands[BASS_HAND],)


def gathered_shift(lines: Sequence[Sequence[tuple[Fraction, Fraction, int]]], *, delta: int,
                   targets: Sequence[int], compasses: Sequence[tuple[int, int]]) -> int:
    """sec 4.9's gathered whole-gesture shift over N lines (ported; see the module docstring)."""
    assert len(lines) == len(targets) == len(compasses) >= 2, "gathered_shift: one target and compass per line"
    ideal = sum(t - (line[-1][2] + delta) for t, line in zip(targets, lines)) / len(lines)
    shift = round(ideal / nc.OCTAVE) * nc.OCTAVE
    lows = [min(m for _o, _d, m in line) + delta for line in lines]
    while any(low + shift < lo for low, (lo, _hi) in zip(lows, compasses)):
        shift += nc.OCTAVE
    top_high = max(m for _o, _d, m in lines[0]) + delta
    while (top_high + shift > compasses[0][1]
           and all(low + shift - nc.OCTAVE >= lo for low, (lo, _hi) in zip(lows, compasses))):
        shift -= nc.OCTAVE
    return shift


def attack_verticals(lines: Sequence[Sequence[tuple[Fraction, Fraction, int]]]) -> list[tuple[int, ...]]:
    """At every attack instant of the gesture, the pitch each line is sounding (held notes included)."""
    onsets = sorted({o for line in lines for o, _d, _m in line})
    return [tuple(m for line in lines for o, d, m in line if o <= t < o + d) for t in onsets]


@dataclass(frozen=True)
class Seating:
    compass_model: str
    target_set: str
    delta: int
    shift: int
    residuals: tuple[int, ...]          # seated resolving note - target, per rank
    held_share: Mapping[str, float]     # hold model -> share of attack instants holdable
    escapes: tuple[bool, ...]           # per rank: a note outside its hand's compass


def seat_final(final: RetrievedFinal, *, compass_model: str, target_set: str, targets: Sequence[int], delta: int,
               compasses: Sequence[tuple[int, int]], models: Mapping[str, InstrumentReach]) -> Seating:
    shift = gathered_shift(final.lines, delta=delta, targets=targets, compasses=compasses)
    moved = delta + shift
    seated = tuple(tuple((o, d, m + moved) for o, d, m in line) for line in final.lines)
    verticals = attack_verticals(seated)
    return Seating(
        compass_model=compass_model, target_set=target_set, delta=delta, shift=shift,
        residuals=tuple(line[-1][2] - t for line, t in zip(seated, targets)),
        held_share={name: sum(body_can_hold(v, reach) for v in verticals) / len(verticals)
                    for name, reach in models.items()},
        escapes=tuple(any(not lo <= m <= hi for _o, _d, m in line) for line, (lo, hi) in zip(seated, compasses)))


def nearest_rank_quantile(pairs: Sequence[tuple[float, float]], q: float) -> float:
    """The smallest value whose cumulative weight reaches q of the total (nearest rank, weighted)."""
    assert pairs, "nearest_rank_quantile: no values"
    assert 0 < q <= 1, f"nearest_rank_quantile: q {q} outside (0, 1]"
    assert all(w >= 0 for _v, w in pairs), "nearest_rank_quantile: negative weight"
    total = sum(w for _v, w in pairs)
    assert total > 0, "nearest_rank_quantile: zero total weight"
    cumulative = 0.0
    for value, weight in sorted(pairs):
        cumulative += weight
        if cumulative >= q * total * (1 - _QUANTILE_WEIGHT_SLACK):
            return value
    assert False, (
        f"nearest_rank_quantile: the walk ended with cumulative weight {cumulative} below q {q} of the total "
        f"{total}; the weights do not sum to the total this function computed from them (a NaN weight)")


# --- target sets: two sources, side by side (see the module docstring) --------------------------------------------

def qualified(source: str, name: str) -> str:
    """The target set's report name: `<source>:<set>`. A source or set carrying the separator is refused."""
    for part in (source, name):
        assert part and TARGET_SOURCE_SEPARATOR not in part, (
            f"qualified: {part!r} is not a bare name; {TARGET_SOURCE_SEPARATOR!r} separates source from set")
    return f"{source}{TARGET_SOURCE_SEPARATOR}{name}"


def primary_source(voices: int) -> str:
    """The source a row is read from when only one can be: the fig13 rank frame wherever it states the ranks."""
    assert voices in SEATED_VOICE_COUNTS, f"primary_source: {voices} voices are not seated"
    return TARGET_SOURCE_FIG13 if voices == PRELUDE3_VOICES else TARGET_SOURCE_STATED


def primary_set(voices: int, name: str) -> str:
    return qualified(primary_source(voices), name)


def stamp_record(stamp: object, *, source: str) -> dict[str, object]:
    """A read artefact's corpus stamp as this report records it. The two frame loaders return the three fields
    as a mapping (rank frame) and as a dataclass (2-rank frame); both spellings are read HERE and nowhere else."""
    got = dict(stamp) if isinstance(stamp, Mapping) else {f: getattr(stamp, f, None) for f in CORPUS_STAMP_FIELDS}
    blank = [f for f in CORPUS_STAMP_FIELDS if not got.get(f)]
    assert not blank, f"{source}: the corpus stamp states no {blank}; an undated artefact is not readable evidence"
    return {"schema": str(got["schema"]), "db_label": str(got["db_label"]), "derivations": list(got["derivations"])}


def artefact_stamp(path: Path, stamp: object) -> dict[str, object]:
    """Where a read artefact came from: repo path, sha256 of the exact bytes read, and its own corpus stamp."""
    assert path.is_file(), f"artefact_stamp: no artefact at {path}"
    return {"path": path.relative_to(REPO).as_posix(), "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "corpus_stamp": stamp_record(stamp, source=str(path))}


def gather_quantiles(pairs: Sequence[tuple[float, float]], *, source: str) -> dict[str, float]:
    """One rank's (or one voice's) mined gather offsets at GATHER_QUANTILES."""
    assert pairs, f"{source}: no mined gather offsets; a gather target cannot be inferred from nothing"
    return {name: nearest_rank_quantile(pairs, q) for name, q in GATHER_QUANTILES}


def stated_target_sets(frame: RegisterArtefact) -> tuple[dict[int, dict[str, tuple[int, ...]]], dict[str, object]]:
    """sec 3.2 / 3.3's STATED homes with the pre-rebuild 2-rank genre gather: the upper voice's offset for every
    non-bass rank (INFERENCE -- a 2-rank artefact states no inner gather) and the lower voice's for the bass."""
    upper = gather_quantiles([(m.upper.gather, 1.0) for m in frame.movements], source="2-rank frame upper")
    lower = gather_quantiles([(m.lower.gather, 1.0) for m in frame.movements], source="2-rank frame lower")
    sets: dict[int, dict[str, tuple[int, ...]]] = {}
    for voices in SEATED_VOICE_COUNTS:
        homes = STATED_RANK_HOMES[voices]
        out = {TARGET_HOME: tuple(round(h) for h in homes)}
        for name, _q in GATHER_QUANTILES:
            out[name] = tuple(round(h + (lower[name] if rank == voices - 1 else upper[name]))
                              for rank, h in enumerate(homes))
        sets[voices] = out
    record: dict[str, object] = {
        "homes": {v: {"homes": list(STATED_RANK_HOMES[v]), "cite": STATED_RANK_HOMES_CITE[v]}
                  for v in SEATED_VOICE_COUNTS},
        "gather": {"slice": frame.slice_name, "population": frame.population, "ranks_stated": 2,
                   "inference": "the upper voice's offset seats every non-bass rank; a 2-rank frame states no "
                                "inner gather",
                   "upper": upper, "lower": lower},
        "voices": list(SEATED_VOICE_COUNTS)}
    return sets, record


def rank_frame_target_sets(frame: rank_frame_load.RankFrameArtefact
                           ) -> tuple[dict[int, dict[str, tuple[int, ...]]], dict[str, object]]:
    """The fig13 rank frame's OWN per-rank homes (`bar_median_home` movement p50) and per-rank mined `gather`.
    PRIMARY wherever it states the ranks: Q4's population is fig13, not fig3's 14."""
    voices = len(frame.ranks)
    assert voices in SEATED_VOICE_COUNTS, f"{frame.slice_name}: a {voices}-rank frame seats no census voice count"
    homes = tuple(nearest_rank_quantile([(m.ranks[r].bar_median_home, 1.0) for m in frame.movements], HOME_QUANTILE)
                  for r in frame.ranks)
    gathers = [gather_quantiles([(m.ranks[r].gather, 1.0) for m in frame.movements if m.ranks[r].gather is not None],
                                source=f"{frame.slice_name} rank {r} gather") for r in frame.ranks]
    stated = [sum(1 for m in frame.movements if m.ranks[r].gather is not None) for r in frame.ranks]
    out = {TARGET_HOME: tuple(round(h) for h in homes)}
    for name, _q in GATHER_QUANTILES:
        out[name] = tuple(round(h + g[name]) for h, g in zip(homes, gathers))
    record: dict[str, object] = {
        "homes": {voices: {"homes": [round(h, ROUND_PLACES) for h in homes],
                           "cite": f"{frame.slice_name} rank frame: bar_median_home movement p{int(HOME_QUANTILE * 100)} "
                                   f"over {frame.population} movements (Q4 floor_exception "
                                   f"{frame.floor_exception!r})"}},
        "gather": {"slice": frame.slice_name, "population": frame.population, "ranks_stated": voices,
                   "movements_stating_gather": dict(zip(frame.ranks, stated)),
                   "by_rank": dict(zip(frame.ranks, gathers))},
        "voices": [voices]}
    return {voices: out}, record


def target_sets(*, frame: RegisterArtefact, frame_path: Path, rank_frame: rank_frame_load.RankFrameArtefact,
                rank_path: Path) -> tuple[dict[int, dict[str, tuple[int, ...]]], dict[str, object]]:
    """{voices: {`source:set`: per-rank target}} over both sources, and the record of where each came from --
    each source's artefact path, sha256 and own corpus stamp, so a reader can date the evidence it reads."""
    stated, stated_record = stated_target_sets(frame)
    fig13, fig13_record = rank_frame_target_sets(rank_frame)
    stated_record["artefact"] = artefact_stamp(frame_path, frame.corpus)
    fig13_record["artefact"] = artefact_stamp(rank_path, rank_frame.corpus)
    sets = {v: {qualified(TARGET_SOURCE_STATED, k): t for k, t in stated[v].items()} for v in SEATED_VOICE_COUNTS}
    for voices, rows in fig13.items():
        sets[voices].update({qualified(TARGET_SOURCE_FIG13, k): t for k, t in rows.items()})
    record: dict[str, object] = {
        TARGET_SOURCE_FIG13: fig13_record, TARGET_SOURCE_STATED: stated_record,
        "primary_by_voices": {v: primary_source(v) for v in SEATED_VOICE_COUNTS},
        "note": "the fig13 rank frame is PRIMARY at three ranks (Q4); no 4-rank frame is mined, so four ranks "
                "read the stated homes with the pre-rebuild 2-rank gather -- an INFERENCE"}
    return sets, record


# --- report ------------------------------------------------------------------------------------------------------

def resolving_order(final: RetrievedFinal) -> str:
    ends = [line[-1][2] for line in final.lines]
    if all(a > b for a, b in zip(ends, ends[1:])):
        return "descending"
    return "crossed" if any(a < b for a, b in zip(ends, ends[1:])) else "unison"


def cell_record(draws: CellDraws, library: Sequence[Mapping[str, Any]], prior_table: PriorTable) -> dict[str, object]:
    cell = draws.cell
    sampled_bwv = list(dict.fromkeys(library[i]["bwv"] for i in draws.sampled))
    prior = prior_table.get((cell.voices, cell.mode, cell.metre), "absent")
    record: dict[str, object] = {
        "voices": cell.voices, "mode": cell.mode, "metre": metre_text(cell.metre), "drawable": draws.drawable,
        "pool": draws.pool, "draws_attempted_0_40": len(draws.sampled),
        "distinct_bwv_0_40": sampled_bwv,
        "draws_0_40": [{"bwv": library[i]["bwv"], "vocabulary_index": i, "count": n}
                       for i, n in Counter(draws.sampled).most_common()],
        "distinct_finals_all_variants": [{"bwv": library[i]["bwv"], "vocabulary_index": i,
                                          "draw_share": round(draws.share(i), ROUND_PLACES)}
                                         for i in sorted(draws.starts, key=lambda i: -draws.starts[i])],
        "seed_invariant_close": draws.seed_invariant}
    if prior != "absent":
        record["prior_sec_3_4"] = "refused" if prior is None else list(prior)
        record["prior_agrees"] = (not draws.drawable) if prior is None else set(prior) == set(sampled_bwv)
    return record


def seatings_for(draws: CellDraws, *, targets: Mapping[str, tuple[int, ...]], reach: InstrumentReach,
                 models: Mapping[str, InstrumentReach]) -> dict[int, list[Seating]]:
    return {i: [seat_final(f, compass_model=model, target_set=name, targets=t, delta=d,
                           compasses=rank_compasses(draws.cell.voices, reach, model), models=models)
                for model in COMPASS_MODELS for name, t in targets.items() for d in TRANSPOSITIONS]
            for i, f in draws.finals.items()}


def candidate_record(draws: CellDraws, index: int, seatings: Sequence[Seating],
                     library: Sequence[Mapping[str, Any]], resolved: Mapping[int, nc.MovementKey | None]) -> dict[str, object]:
    final, entry = draws.finals[index], library[index]
    key = resolved[index]
    by_set: dict[str, dict[str, dict[str, object]]] = {}
    for model, name in dict.fromkeys((s.compass_model, s.target_set) for s in seatings):
        rows = [s for s in seatings if (s.compass_model, s.target_set) == (model, name)]
        by_set.setdefault(model, {})[name] = {
            "shift_counts": dict(Counter(s.shift for s in rows)),
            "residual_counts_by_rank": [dict(sorted(Counter(s.residuals[r] for s in rows).items()))
                                        for r in range(len(final.lines))],
            "fully_holdable_share": {m: round(sum(s.held_share[m] == 1 for s in rows) / len(rows), ROUND_PLACES)
                                     for m in HOLD_MODELS},
            "min_instant_share": {m: round(min(s.held_share[m] for s in rows), ROUND_PLACES) for m in HOLD_MODELS},
            "compass_escape_share_by_rank": [round(sum(s.escapes[r] for s in rows) / len(rows), ROUND_PLACES)
                                             for r in range(len(final.lines))]}
    return {
        "voices": draws.cell.voices, "mode": draws.cell.mode, "metre": metre_text(draws.cell.metre),
        "bwv": final.bwv, "vocabulary_index": index, "vocabulary_movement_id_not_live": entry["movement_id"],
        "live_key": None if key is None else key.as_triple(),
        "draw_share_in_cell": round(draws.share(index), ROUND_PLACES),
        "bars": final.bars, "attack_instants": len(attack_verticals(final.lines)),
        "resolving_pcs_rel_tonic": [(line[-1][2] - final.source_tonic_pc) % nc.PITCH_CLASSES for line in final.lines],
        "resolving_order": resolving_order(final),
        "line_ambits": [max(m for _o, _d, m in line) - min(m for _o, _d, m in line) for line in final.lines],
        "span_top_to_bass_at_resolution": final.lines[0][-1][2] - final.lines[-1][-1][2],
        "by_compass_model_and_target_set": by_set}


def weighted_rows(all_draws: Sequence[CellDraws], seatings: Mapping[Cell, Mapping[int, Sequence[Seating]]],
                  voices: int, cells: Sequence[Cell] | None = None) -> list[tuple[Seating, float]]:
    """Every seating of every drawable cell of `voices` (or of `cells`), weighted: cells equal, finals by draw share,
    transpositions equal; each (compass model, target set) is its own stratum, read separately."""
    chosen = [d for d in all_draws if d.cell.voices == voices and d.drawable and (cells is None or d.cell in cells)]
    out: list[tuple[Seating, float]] = []
    for d in chosen:
        for i, rows in seatings[d.cell].items():
            per_set = Counter((s.compass_model, s.target_set) for s in rows)
            out.extend((s, d.share(i) / len(chosen) / per_set[(s.compass_model, s.target_set)]) for s in rows)
    return out


def distribution(rows: Sequence[tuple[Seating, float]], compass_model: str, target_set: str,
                 ranks: int) -> dict[str, object]:
    chosen = [(s, w) for s, w in rows if (s.compass_model, s.target_set) == (compass_model, target_set)]
    if not chosen:
        return {"n_seatings": 0}
    per_rank = []
    for r in range(ranks):
        signed = [(float(s.residuals[r]), w) for s, w in chosen]
        absolute = [(abs(v), w) for v, w in signed]
        per_rank.append({**{f"p{round(q * 100)}": nearest_rank_quantile(signed, q) for q in RESIDUAL_QUANTILES},
                         ABS_QUANTILE_FIELD: nearest_rank_quantile(absolute, RESIDUAL_QUANTILES[-1]),
                         "abs_max": max(v for v, _w in absolute),
                         "compass_escape_share": round(sum(w for s, w in chosen if s.escapes[r])
                                                       / sum(w for _s, w in chosen), ROUND_PLACES)})
    total = sum(w for _s, w in chosen)
    return {"n_seatings": len(chosen), "by_rank": per_rank,
            "fully_holdable_share": {m: round(sum(w for s, w in chosen if s.held_share[m] == 1) / total, ROUND_PLACES)
                                     for m in HOLD_MODELS},
            "instant_holdable_share": {m: round(sum(w * s.held_share[m] for s, w in chosen) / total, ROUND_PLACES)
                                       for m in HOLD_MODELS}}


def any_seating_holdable_share(draws: CellDraws, rows: Mapping[int, Sequence[Seating]]) -> float:
    """The cell's draw share whose gesture is fully holdable at span 12 in AT LEAST ONE seating, over every
    (compass model, target set, transposition). The range-free span model is seat-invariant only for a FIXED
    seating: the gathered shift reads the compasses, so a different seat moves the pitches -- hence `any`."""
    return round(sum(draws.share(i) for i, seats in rows.items()
                     if any(s.held_share[HOLD_UNRANGED] == 1 for s in seats)), ROUND_PLACES)


def metre_consequence(all_draws: Sequence[CellDraws], voices: int, metres: Sequence[tuple[int, int]],
                      seatings: Mapping[Cell, Mapping[int, Sequence[Seating]]],
                      sources: Sequence[str]) -> dict[str, object]:
    """Per cell of a ruling's metres: what the draw is, and the seated consequence per target SOURCE at that
    source's own gather_p50 (never one source's number read as the other's)."""
    gather_p50 = GATHER_QUANTILES[1][0]
    out: dict[str, object] = {}
    for d in (x for x in all_draws if x.cell.voices == voices and x.cell.metre in metres):
        rows = weighted_rows(all_draws, seatings, voices, cells=[d.cell]) if d.drawable else []
        by_source: dict[str, object] = {}
        for source in sources:
            here = distribution(rows, COMPASS_R14, qualified(source, gather_p50), voices) if rows else {}
            by_source[source] = None if not here.get("n_seatings") else {
                "r8_fully_holdable_share_r14_gather_p50": here["fully_holdable_share"][HOLD_R8],
                "span12_unranged_holdable_share_r14_gather_p50": here["fully_holdable_share"][HOLD_UNRANGED],
                "compass_escape_share_by_rank_r14_gather_p50": [r["compass_escape_share"] for r in here["by_rank"]]}
        out[d.cell.label] = {
            "refused": not d.drawable, "finals": len(d.starts), "bwv": sorted({d.finals[i].bwv for i in d.starts}),
            "seed_invariant_close": d.seed_invariant,
            "span12_holdable_draw_share_at_some_seating": (any_seating_holdable_share(d, seatings[d.cell])
                                                           if d.drawable else None),
            "by_target_source": by_source}
    return out


def ruled_row(all_draws: Sequence[CellDraws], voices: int, metres: Sequence[tuple[int, int]],
              seatings: Mapping[Cell, Mapping[int, Sequence[Seating]]],
              sets: Sequence[str]) -> dict[str, object]:
    """The AGGREGATE row over a ruling's metres -- what S3e reads (never the pooled row over every drawable
    metre). Weighted exactly as the pooled row: cells equal, finals by draw share, transpositions equal."""
    wanted = [Cell(voices, mode, m) for mode in MODES for m in metres]
    drawable = [d.cell for d in all_draws if d.cell in wanted and d.drawable]
    refused = [d.cell.label for d in all_draws if d.cell in wanted and not d.drawable]
    assert drawable, f"ruled_row: no drawable cell at {voices} voices in {[metre_text(m) for m in metres]}"
    rows = weighted_rows(all_draws, seatings, voices, cells=drawable)
    return {"voices": voices, "metres": [metre_text(m) for m in metres],
            "cells": [c.label for c in drawable], "refused_cells": refused,
            "by_compass_model_and_target_set": {
                model: {name: distribution(rows, model, name, voices) for name in sets}
                for model in COMPASS_MODELS},
            "primary_target_set": primary_set(voices, GATHER_QUANTILES[1][0])}


def _candidate_label(c: Mapping[str, Any]) -> str:
    return f"{c['voices']}v {c['mode']} {c['metre']} BWV {c['bwv']} (vocabulary {c['vocabulary_index']})"


def _holdable_somewhere(c: Mapping[str, Any]) -> bool:
    """Holdable at SOME seat: the range-free span model still moves with the seat, because the gathered shift
    reads the compasses, so every (compass model, target set) stratum is asked, not one of them."""
    return any(ts["fully_holdable_share"][HOLD_UNRANGED] > 0
               for model in c["by_compass_model_and_target_set"].values() for ts in model.values())


def import_closure() -> list[str]:
    """Every repo file the loaded modules were imported from, repo-relative POSIX. This is the REAL draw path:
    a hand-listed package prefix set misses whatever the draw imports transitively (src/theory, src/register,
    src/realizer are all in it), and an uncommitted file there changes the numbers this report states."""
    out: set[str] = set()
    for module in list(sys.modules.values()):
        raw = getattr(module, "__file__", None)
        resolved = None if raw is None else Path(raw).resolve()
        if resolved is not None and resolved.is_relative_to(REPO):
            out.add(resolved.relative_to(REPO).as_posix())
    return sorted(out)


def porcelain_paths(lines: Sequence[str]) -> list[str]:
    """The repo-relative paths `git status --porcelain` named. A rename states `old -> new`: the NEW path is
    the working-tree file, and a quoted path (a space or a non-ASCII byte in it) is unquoted."""
    out: list[str] = []
    for line in lines:
        assert len(line) > PORCELAIN_PATH_AT, f"porcelain_paths: {line!r} is not a `git status --porcelain` line"
        path = line[PORCELAIN_PATH_AT:]
        path = path.split(PORCELAIN_RENAME)[-1] if PORCELAIN_RENAME in path else path
        out.append(path[1:-1] if path.startswith('"') and path.endswith('"') else path)
    return out


def code_state() -> dict[str, object]:
    """HEAD, and every uncommitted file the census's own draw path reads: the intersection of the live import
    closure with the dirty working tree, plus the dirty files of the data trees the draw path reads."""
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=REPO, capture_output=True, text=True,
                          check=True).stdout.strip()
    dirty = porcelain_paths(subprocess.run(["git", "status", "--porcelain", "--", *DIRTY_SCAN_ROOTS], cwd=REPO,
                                           capture_output=True, text=True, check=True).stdout.splitlines())
    closure = import_closure()
    code = sorted(set(dirty) & set(closure))
    data = sorted(p for p in dirty if p.startswith(DRAW_PATH_DATA))
    return {"head": head, "import_closure_files": len(closure),
            "import_closure_scan_roots": list(DIRTY_SCAN_ROOTS),
            "dirty_draw_path_files": sorted(set(code) | set(data)),
            "dirty_import_closure_files": code, "dirty_draw_path_data_files": data}


def source_agreement(residuals: Mapping[int, Mapping[str, Mapping[str, Any]]],
                     ruled: Mapping[str, Mapping[str, Any]], sources: Mapping[int, Sequence[str]]) -> dict[str, object]:
    """Whether the two target sources state the SAME row, read off the rows themselves (sec 3.4's caveat claims
    the fig13 targets give the same |residual| p90). Reported for the pooled row and every ruled row, at the R14
    seats and each source's own gather_p50; a row with one source only says so."""
    gather_p50 = GATHER_QUANTILES[1][0]

    def compare(rows: Mapping[str, Any], voices: int) -> dict[str, object]:
        present = [s for s in sources[voices] if qualified(s, gather_p50) in rows]
        got = {s: rows[qualified(s, gather_p50)] for s in present}
        p90 = {s: [r[ABS_QUANTILE_FIELD] for r in d["by_rank"]] for s, d in got.items()}
        r8 = {s: d["fully_holdable_share"][HOLD_R8] for s, d in got.items()}
        return {"sources": present, f"{ABS_QUANTILE_FIELD}_by_rank": p90, "r8_fully_holdable_share": r8,
                f"{ABS_QUANTILE_FIELD}_identical": len(set(map(tuple, p90.values()))) == 1,
                "r8_share_identical": len(set(r8.values())) == 1}

    return {"at": f"{COMPASS_R14} seats, each source's own {gather_p50}",
            "pooled": {v: compare(residuals[v][COMPASS_R14], v) for v in SEATED_VOICE_COUNTS},
            "ruled": {name: compare(row["by_compass_model_and_target_set"][COMPASS_R14], row["voices"])
                      for name, row in ruled.items()}}


def build(conn: sqlite3.Connection, *, genre: str, expected: Sequence[tuple[int, int]]) -> tuple[dict, dict]:
    prior_table = prior_sec_3_4()   # the design's prior first, before anything is drawn
    merged = genre_inputs(genre)
    palette = renderable_palette(merged, expected)
    library = _library()
    all_draws = [census_cell(Cell(v, mode, m), library) for v in VOICE_COUNTS for mode in MODES for m in palette]
    for v in VOICE_COUNTS:
        for mode in MODES:
            drawable = tuple(d.cell.metre for d in all_draws if d.cell.voices == v and d.cell.mode == mode and d.drawable)
            if drawable:
                closable = metre_palette(merged=dict(merged), mode=mode, final_surface=SUBDIVISION, voice_count=v)
                assert set(closable) == set(drawable), f"{v}v {mode}: resolver palette {closable} != drawable {drawable}"
    slice_name = str(merged["register_slice"])
    reach, frame = keyboard_reach(), load_register_frame(slice_name=slice_name)
    frame_path = Path(mined_dir(slice_name)) / REGISTER_FRAME_FILE
    rank_path = nc.staged_dir(RANK_FRAME_TOPICS[PRELUDE3_VOICES]) / RANK_FRAME_FILE
    rank_frame = rank_frame_load.load_rank_frame(rank_path)
    models = hold_models(reach)
    targets, target_record = target_sets(frame=frame, frame_path=frame_path, rank_frame=rank_frame,
                                         rank_path=rank_path)
    sources = {v: sorted({name.split(TARGET_SOURCE_SEPARATOR)[0] for name in targets[v]}) for v in SEATED_VOICE_COUNTS}
    seatings = {d.cell: seatings_for(d, targets=targets[d.cell.voices], reach=reach, models=models)
                for d in all_draws if d.drawable and d.cell.voices in SEATED_VOICE_COUNTS}
    indices = sorted({i for d in all_draws for i in d.starts})
    resolution = {i: resolve_entry(conn, library[i]) for i in indices}
    resolved = {i: r[0] for i, r in resolution.items()}
    candidates = [candidate_record(d, i, seatings[d.cell][i], library, resolved)
                  for d in all_draws if d.cell in seatings for i in sorted(d.finals)]
    report = {
        "schema": SCHEMA, "genre": genre, "subdivision": str(SUBDIVISION), "palette": [metre_text(m) for m in palette],
        "variants": {"sampled": f"0..{VARIANTS_SAMPLED - 1}", "all": "0..pool-1 (the walk reads variant mod pool)",
                     "refusal": "a refused cell is never drawn -- draw_retrieved_final asserts (no fallback, L030) "
                                "-- so its draws_attempted_0_40 is 0 and `drawable` is read from "
                                "cadence.final_coverage.final_drawable"},
        "hands": {"file": HARPSICHORD_FILE, "stated": {k: list(v) for k, v in STATED_HANDS.items()},
                  "max_per_hand": MAX_PER_HAND,
                  "span_source": ("the operator's R8(b) ruling (sec 9), not a measurement and not this file's own "
                                  "span; stated once as nvoice_corpus.R8_HAND_SPAN, which the N=3 seat census reads too"),
                  "models": {HOLD_R8: f"ranged, span {nc.R8_HAND_SPAN} (R8)",
                             HOLD_UNRANGED: f"span {nc.R8_HAND_SPAN}, no range",
                             HOLD_FILE: "ranged, the instrument file's own span"}},
        "targets": {"sources": target_record,
                    "sets": {v: {k: list(t) for k, t in sorted(targets[v].items())} for v in SEATED_VOICE_COUNTS},
                    "rank_compasses": {v: {model: [list(c) for c in rank_compasses(v, reach, model)]
                                           for model in COMPASS_MODELS} for v in SEATED_VOICE_COUNTS}},
        "cells": [cell_record(d, library, prior_table) for d in all_draws],
        "candidates": candidates,
        "residuals": {v: {model: {name: distribution(weighted_rows(all_draws, seatings, v), model, name, v)
                                  for name in targets[v]} for model in COMPASS_MODELS}
                      for v in SEATED_VOICE_COUNTS},
        "flags": {"seed_invariant_cells": [d.cell.label for d in all_draws if d.seed_invariant],
                  "refused_cells": [d.cell.label for d in all_draws if not d.drawable],
                  "unholdable_at_span12_any_seat": [_candidate_label(c) for c in candidates if not _holdable_somewhere(c)],
                  "resolving_sonority_without_third": [_candidate_label(c) for c in candidates
                                                       if not set(c["resolving_pcs_rel_tonic"]) & THIRD_PCS],
                  "resolving_unison_or_crossed": [f"{_candidate_label(c)} ({c['resolving_order']})" for c in candidates
                                                  if c["resolving_order"] != "descending"]},
        "ruled_metre_residuals": {
            "note": "S3e reads THESE rows, never the pooled `residuals` row over every drawable metre (sec 3.4)",
            "rows": {name: {"cite": cite,
                            **ruled_row(all_draws, voices, metres, seatings, sorted(targets[voices]))}
                     for name, voices, metres, cite in RULED_ROWS}},
        "consequences": {
            "R10": {"cite": R10_CITE,
                    **{opt: metre_consequence(all_draws, PRELUDE3_VOICES, metres, seatings, sources[PRELUDE3_VOICES])
                       for opt, metres in R10_OPTIONS.items()}},
            "S5": {"cite": S5_CITE,
                   "cells": metre_consequence(all_draws, PRELUDE4_VOICES, S5_METRES, seatings,
                                              sources[PRELUDE4_VOICES])}},
        "unresolved_vocabulary_entries": [{"vocabulary_index": i, "bwv": library[i]["bwv"], "candidates": r[1],
                                           "reproducing": r[2]} for i, r in resolution.items() if r[0] is None],
        "bar_arithmetic_audit": bar_arithmetic_audit(conn, library, resolution)}
    report["target_source_agreement"] = source_agreement(report["residuals"],
                                                         report["ruled_metre_residuals"]["rows"], sources)
    populations = {f"finals_{v}v": sorted({resolved[i] for d in all_draws if d.cell.voices == v for i in d.starts
                                           if resolved[i] is not None}) for v in VOICE_COUNTS}
    return report, populations


def read_census(path: Path) -> dict[str, Any]:
    """Read a staged census back (S3 reads the residual p90s). External data: shape asserted, fix named."""
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    return validate_census(raw, source=str(path))


def _number(raw: object, *, source: str) -> float:
    """A staged numeric field. `bool` is refused explicitly: it is an int in Python, and a True read as a
    residual would pass a plain isinstance check and seat a line one semitone off its target."""
    assert isinstance(raw, (int, float)) and not isinstance(raw, bool), (
        f"{source}: expected a number, got {raw!r} ({type(raw).__name__})")
    return float(raw)


def validate_rank_row(raw: object, *, source: str) -> Mapping[str, Any]:
    """One `by_rank` residual row: a MAPPING whose every stated field is a number. Presence alone is not
    enough -- S3e compares a line's residual against `abs_p90`, and a string or a null there is not comparable."""
    assert isinstance(raw, Mapping), f"{source}: a by_rank row is a mapping, got {type(raw).__name__}"
    for field in RANK_ROW_FIELDS:
        assert field in raw, f"{source}: by_rank row states no {field!r}; re-run tools/nvoice_finals_census.py"
        _number(raw[field], source=f"{source}.{field}")
    return raw


def validate_distribution(raw: object, *, voices: int, source: str) -> Mapping[str, Any]:
    """A residual distribution: one by_rank row per rank, and a numeric share per hold model. An empty stratum
    (`n_seatings` 0) states no rows -- that is a measured absence and is accepted as one."""
    assert isinstance(raw, Mapping), f"{source}: a distribution is a mapping, got {type(raw).__name__}"
    seatings = raw.get("n_seatings")
    assert isinstance(seatings, int) and not isinstance(seatings, bool) and seatings >= 0, (
        f"{source}: n_seatings must be a non-negative int, got {seatings!r}")
    ranks = raw.get("by_rank", [])
    assert isinstance(ranks, list), f"{source}: by_rank must be a list, got {type(ranks).__name__}"
    assert len(ranks) == (0 if seatings == 0 else voices), (
        f"{source}: {len(ranks)} by_rank rows for {voices} ranks at n_seatings {seatings}")
    for rank, row in enumerate(ranks):
        validate_rank_row(row, source=f"{source}.by_rank[{rank}]")
    for share in ("fully_holdable_share", "instant_holdable_share"):
        held = raw.get(share, {}) if seatings else {}
        assert isinstance(held, Mapping) and (not seatings or set(held) == set(HOLD_MODELS)), (
            f"{source}: {share} must be keyed by {list(HOLD_MODELS)}, got "
            f"{sorted(held) if isinstance(held, Mapping) else type(held).__name__}")
        for model, value in held.items():
            assert 0.0 <= _number(value, source=f"{source}.{share}[{model}]") <= 1.0, (
                f"{source}.{share}[{model}]: {value!r} is not a share in [0, 1]")
    return raw


def validate_census(raw: object, *, source: str) -> dict[str, Any]:
    assert isinstance(raw, dict), f"{source}: a census is a mapping, got {type(raw).__name__}"
    assert raw.get("schema") == SCHEMA, f"{source}: schema {raw.get('schema')!r} != {SCHEMA!r}; re-run the census"
    for key, kind in REQUIRED_TOP.items():
        assert key in raw, f"{source}: missing {key!r}; re-run tools/nvoice_finals_census.py"
        assert isinstance(raw[key], kind), (
            f"{source}: {key!r} must be a {kind.__name__}, got {type(raw[key]).__name__}")
    assert raw["cells"], f"{source}: cells must be a non-empty list"
    for cell in raw["cells"]:
        assert isinstance(cell, dict) and cell.get("voices") in VOICE_COUNTS and cell.get("mode") in MODES, (
            f"{source}: malformed cell {cell!r}")
        parse_metres(str(cell.get("metre", "")))
        assert isinstance(cell.get("drawable"), bool), f"{source}: cell {cell.get('metre')} has no boolean drawable"
    residuals = raw["residuals"]
    assert set(residuals) == set(SEATED_VOICE_COUNTS), (
        f"{source}: residuals must be keyed by {list(SEATED_VOICE_COUNTS)}, got {sorted(residuals)}")
    for voices, models in residuals.items():
        assert isinstance(models, dict) and set(models) == set(COMPASS_MODELS), (
            f"{source}: residuals[{voices}] must be keyed by {list(COMPASS_MODELS)}")
        for model, sets in models.items():
            assert isinstance(sets, dict) and sets, f"{source}: residuals[{voices}][{model}] names no target set"
            for name, dist in sets.items():
                validate_distribution(dist, voices=voices, source=f"{source}: residuals[{voices}][{model}][{name}]")
    rows = raw["ruled_metre_residuals"].get("rows")
    assert isinstance(rows, dict) and set(rows) == {name for name, _v, _m, _c in RULED_ROWS}, (
        f"{source}: ruled_metre_residuals.rows must be keyed by {[n for n, _v, _m, _c in RULED_ROWS]}, got "
        f"{sorted(rows) if isinstance(rows, dict) else type(rows).__name__}")
    for name, row in rows.items():
        assert isinstance(row, dict) and row.get("voices") in SEATED_VOICE_COUNTS, (
            f"{source}: ruled row {name!r} names no seated voice count")
        by_model = row.get("by_compass_model_and_target_set")
        assert isinstance(by_model, dict) and set(by_model) == set(COMPASS_MODELS), (
            f"{source}: ruled row {name!r} must be keyed by {list(COMPASS_MODELS)}")
        primary = row.get("primary_target_set")
        assert primary in by_model[COMPASS_R14], (
            f"{source}: ruled row {name!r} names primary target set {primary!r}, which it does not state")
        for model, sets in by_model.items():
            for set_name, dist in sets.items():
                validate_distribution(dist, voices=row["voices"],
                                      source=f"{source}: ruled[{name}][{model}][{set_name}]")
    return raw


def main(argv: Sequence[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--db", required=True, help="canonical.db (read-only: provenance and content resolution)")
    parser.add_argument("--genre", required=True, help="the genre file whose metre palette the census covers")
    parser.add_argument("--expect-palette", required=True, help='the stated palette, e.g. "2/2 4/4"')
    args = parser.parse_args(argv)
    conn = nc.open_ro(args.db)
    report, populations = build(conn, genre=args.genre, expected=parse_metres(args.expect_palette))
    report["code"] = code_state()
    vocabulary = Path(CADENCE_BACH_FINALS_PATH)
    report["vocabulary"] = {"path": vocabulary.relative_to(REPO).as_posix(), "count": len(_library()),
                            "sha256": hashlib.sha256(vocabulary.read_bytes()).hexdigest()}
    out = nc.staged_dir(TOPIC)
    out.mkdir(parents=True, exist_ok=True)
    (out / CENSUS_FILE).write_text(yaml.safe_dump(report, sort_keys=False, width=120, default_flow_style=None), encoding="utf-8")
    validate_census(yaml.safe_load((out / CENSUS_FILE).read_text(encoding="utf-8")), source=str(out / CENSUS_FILE))
    nc.write_provenance(out, conn=conn, db_path=args.db, tool="tools/nvoice_finals_census.py",
                        populations={k: v for k, v in populations.items() if v},
                        extra={"vocabulary": report["vocabulary"], "code": report["code"], "genre": args.genre,
                               "target_source_artefacts": {s: report["targets"]["sources"][s]["artefact"]
                                                           for s in (TARGET_SOURCE_FIG13, TARGET_SOURCE_STATED)},
                               "restaged": list(RESTAGE_NOTES),
                               "ids_note": "bach_finals.json movement_id is its own corpus generation (#0484): never "
                                           "joined; entries resolved by content (extract_bach_finals.movement_gesture)",
                               "unresolved_vocabulary_entries": report["unresolved_vocabulary_entries"]})
    print(yaml.safe_dump({"flags": report["flags"], "consequences": report["consequences"],
                          "unresolved": report["unresolved_vocabulary_entries"]}, sort_keys=False, width=120))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
