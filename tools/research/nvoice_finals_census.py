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
    0..P-1 is every draw a seed can make and the start counts are each final's exact draw share. Since #0481
    the draw walks PAST any final with no whole-octave seat in the piece's key and its voices' compasses, so it
    is a function of (cell, key, compasses): it is made once per home tonic in HOME_TONICS, with `tonic_pc`
    the home tonic and `compasses` = production's own (`draw_compasses`): `FinalCadenceRequest.compasses` is
    `common.close_order.close_compasses(scoring)`, the per-BODY compass the CHECKER gates on in the close order
    (the parts core's K6; on the keyboard, part order), so on the harpsichord
    every voice is asked with the keyboard's whole union, never the per-hand seats `rank_compasses` gives the
    SEATING. The compass model is therefore a seating axis only: both models are drawn alike;
  * `cadence.cadence_retrieval.outer_frame_finals` / `cadence_retrieval_voices.voice_finals` (require_third
    False, variant 0) filtered by `cadence.cadence_retrieval.seatable_in` under the draw's own `shared`
    convention -- the walk composed as `final_drawable` composes it -- to find a KEY REFUSAL before drawing: a
    drawable cell with no seatable final at (model, tonic), where production's draw would assert;
  * `playability.playability_body_reach.body_can_hold` -- holdability, on the harpsichord's own reach model
    (`data/instruments/harpsichord.yaml`: RH [53,89] / LH [29,65], <= 3 notes a hand), its span replaced by
    R8's 12 (`common.constants_texture.R8_HAND_SPAN`, handed to production's
    `playability.playability_body_reach.body_reach` since the parts core's K8; the file's own 10 is reported
    beside it, and a range-free span-12 model separates a stretch failure from a compass one);
  * `tools/research/extract_bach_finals.movement_gesture` -- content resolution of a vocabulary entry to a live movement.

WHAT IT PORTS (not in production; named): the gathered N-line whole-gesture shift of sec 4.9 --
`ideal = mean over lines of (target[v] - resolving note of line v)`, `shift = round(ideal / 12) * 12`, raise
while any line's lowest note is under its rank's floor, lower while the top line's peak is over its ceiling
and no line would fall under its floor. At two lines it is `cadence_gesture_render._octave_shift` whenever the
top line's AMBIT is no wider than the RH compass less an octave (36 - 12 = 24 semitones): production's lower
loop guards only the BASS floor, the port guards every line's, so a top line wider than that can be lowered by
production and held by the port. Both sides of that boundary are tested (nvoice_finals_census_test.py).

TARGETS -- TWO SOURCES, both staged side by side, the fig13 rank frame PRIMARY at three ranks (Q4 names fig13,
not the 14 of fig3):
  * `fig13_ranks` (PRIMARY at three ranks): the promoted rank frame `data/mined/preludes_3v/register_frame.yaml`
    (S2.2), read through production's `planner.register_frame_load`, into which the S0 reader retired, each rank
    under its ROW since the parts core's K7 (`frame_ranks`, `common.constants_rank.ROW_OF_RANK`) -- homes
    are its per-rank `bar_median_home` movement p50, a staged rank field since the parts core's K8 (read joined
    to the frame through `register_frame_ranks_load`, values unchanged), and `gather_pNN` adds THAT RANK's own
    mined `gather` at movement quantile NN, over the movements that STATE one (a null the loader imputes to 0.0
    is named in `VoiceParams.imputed` and never read as a measured 0.0). Three ranks only: no 4-rank frame is
    mined, so this source is absent at 4 voices.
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

KEYS AND WEIGHTS: a final drawn at (cell, home tonic) -- with production's compasses, so the draw is the same
under both compass models (`draw_compasses`) -- is seated under each model ONLY at the delta its key implies,
`(tonic - source_tonic_pc) mod 12` (`key_delta`), for every target set -- never at a key it was not drawn in. Every pooled, ruled and consequence row weights cells equal; within a cell, its
drawable keys equal (renormalised per model over the keys that did not refuse); within a key, finals by that
key's exact draw share; each (compass model, target set) stratum is read separately, and states beside it the
share of its (cell, key) pairs that are key refusals (`refused_cell_key_share`).

RULED-METRE ROWS (sec 10 S3e reads these, never the pooled row): one aggregate residual / holdability /
escape row per RULING -- R10(a) {4/4} and R10(b) {4/4, 3/4} at three voices, S5 {4/4} at four -- built from the
same weighting as the pooled row.

CODE STATE: the dirty check covers the REAL import closure (every repo file `sys.modules` was loaded from
after the build), not a hand-listed prefix set, plus the data directories the draw path reads. The check
itself lives in `nvoice_code_state` (moved there so the plan census shares it); this census passes it its
own scan roots, `CODE_SCAN_ROOTS` and `DRAW_PATH_DATA`. Since the move, an untracked folder under them is
listed FILE BY FILE in the `dirty_*` lists (git's default named the folder alone, which no import-closure
file could match), so an untracked module the draw imports is now caught.

IDS (#0484): `bach_finals.json` stores its own corpus generation's `movement_id` (it orders the walk). It is
never joined against the live corpus. A drawn final is matched to its vocabulary entry by content, and an entry
to a live (catalog, number, ordinal) by re-extracting every live movement of the same catalogue number that the
MINER reads (`extract_bach_finals.FINAL_SOURCES_SQL`; the stored `bwv` is a bare catalog_number: "126" is BWV
Anh. 126) with the miner's own `movement_gesture` and
comparing the stored voices exactly. An entry that does not reproduce is recorded as UNRESOLVED, never guessed.

BAR ARITHMETIC (`bar_arithmetic_audit` in the report). This used to be the ONE S0 tool that took
`time_num`/`time_den` straight off `tMovement` and barred a movement with it, because `final_gesture` read the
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
  .venv\\Scripts\\python.exe tools\\research\\nvoice_finals_census.py --db D:\\projects\\serenda\\corpus\\canonical.db
      --genre prelude --expect-palette "2/2 2/4 3/4 3/8 4/4 6/8 9/8"
"""
from __future__ import annotations

import argparse
import dataclasses
import sqlite3
import sys
from collections import Counter
from collections.abc import Iterator
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
from typing import Any, Mapping, Sequence

import yaml

import nvoice_corpus as nc
import nvoice_preregistration as pre
from nvoice_code_state import REPO, code_state
from analysis.io.paths import mined_dir
from brief.brief_resolver_metre import metre_palette
from cadence.cadence_line_sources import line_source
from cadence.cadence_line_walks import walk_finals as row_walk_finals
from common.constants import CLOSE_ROW_LANDING_FRAME
from cadence.cadence_retrieval import _library, _outer_frame_pool, _voices_frac, draw_retrieved_final, seatable_in
from cadence.cadence_retrieval_voices import _voice_pool
from cadence.final_coverage import final_drawable
from composition_model import get_model
from common.constants import CADENCE_BACH_FINALS_PATH, CADENCE_BACH_FINALS_REBARRED_PATH, FULL_MIDI_RANGE, INSTRUMENTS_DIR
from corpus.tools.canonical.canonical_inputs import text_digest_of
from common.domain import RetrievedFinal
from common.close_order import close_compasses
from driver_scoring import scoring_from_formation
from mix.consort_loader import load_consort_binding
from brief.brief_formation_keys import project_formation_keys
from extract_bach_finals import FINAL_SOURCES_SQL, movement_gesture
from extract_bach_finals_rebarred import movement_rebarred_gestures
from axis_draw.axis_artefact import CorpusStampFields
from common.constants_rank import RANK_BASS, RANK_NAMES, RANK_ORDERS, RANK_TOP, ROW_OF_RANK
from mine_register_frame_ranks import SLICE_3V, promoted_artefact
from planner.register_frame_load import REGISTER_FRAME_FILE, RegisterArtefact, load_register_frame
from planner.register_rank_rows import VoiceParams
from playability.playability_reach_model import InstrumentReach
from playability.playability_schema_loader import load_instrument_reach
from playability.playability_body_reach import body_can_hold, body_reach, ruled_hand_span
from register_frame_ranks_load import FrameRanks, load_frame_ranks

SCHEMA = "nvoice_finals_census/3"
TOPIC = "finals_census"
CENSUS_FILE = "finals_census.yaml"
GENRES_DIR = REPO / "data" / "genres"
GENRE_KEYS = ("metre", "schedule_type", "register_slice")
_CENSUS_FORMATION = "keyboard_2"
# The data trees the draw path READS, whose files carry no module, so every dirty file under them is reported.
# (The two register-frame artefacts under data/mined/ are not listed: the report records each one's sha256 and
# its own corpus stamp, which dates it exactly where a dirty flag would only say "changed".)
DRAW_PATH_DATA = ("data/cadences", "data/genres", "data/instruments")
CODE_SCAN_ROOTS = ("src", "tools")   # scanned, then intersected with the real import closure (`code_state`)

SUBDIVISION = Fraction(1, 16)
# The census draws the PRELUDE's close (the device-schedule Form, `--genre prelude`), so it asks what that Form
# asks of a two-voice close (`CompositionModel.final_frame_authentic`) rather than restating it.
AUTHENTIC_FRAME: bool = get_model("device_schedule").final_frame_authentic()
VOICE_COUNTS = (2, 3, 4)
PRELUDE3_VOICES, PRELUDE4_VOICES = 3, 4   # sec 4.10's two N-voice preludes; also the ranks each rank frame states
SEATED_VOICE_COUNTS = (PRELUDE3_VOICES, PRELUDE4_VOICES)
MODES = ("major", "minor")
VARIANTS_SAMPLED = 41            # variants 0..40: the sec 3.4 method
# Every home key a piece can close in, as its tonic pitch class. Since #0481 the draw is a function of the key
# (`draw_retrieved_final(one_body=None, tonic_pc=...)`), so the census draws once per home tonic; a final's transposition delta
# is DERIVED from the key it was drawn in (`key_delta`), never swept on its own.
HOME_TONICS = tuple(range(nc.PITCH_CLASSES))
ROUND_PLACES = 4                 # every share and draw fraction in the report is stated to this many places
_QUANTILE_WEIGHT_SLACK = 1e-12   # float slack on "the cumulative weight has reached q": a sum landing exactly
#                                  on q must not be pushed past it by binary-float error

HARPSICHORD_FILE = "harpsichord.yaml"
DRAW_KEYBOARD = HARPSICHORD_FILE.removesuffix(".yaml")   # the keyboard the prelude's consort scores through
# The keyboard consort of each voice count, whose formation binding production scores (nvoice_parts.md S2.3).
DRAW_LAYOUTS = {2: "two_hands", 3: "three_fixed", 4: "four_fixed"}
STATED_HANDS: Mapping[str, tuple[int, int]] = {"right_hand": (53, 89), "left_hand": (29, 65)}
BASS_HAND = "left_hand"
UPPER_HAND = "right_hand"
MAX_PER_HAND = 3
SPAN_METHOD = "span"
MIDI_LO, MIDI_HI = FULL_MIDI_RANGE   # L002/#0373: one home for the full MIDI range, never restated
# The ruled hand span is the operator's R8(b), stated once, in production: `keyboard_3`'s keyboard hand_span
# (KB3.0). These two labels are ARTEFACT KEYS that spell it, so they are built from it rather than typed.
R8_HAND_SPAN: int = ruled_hand_span()
HOLD_R8 = f"r8_span{R8_HAND_SPAN}"
HOLD_UNRANGED = f"span{R8_HAND_SPAN}_unranged"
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
GATHER_FIELD = "gather"          # the VoiceParams field whose null the loader imputes, named in `imputed`
THIRD_PCS = frozenset({3, 4})    # minor and major third above the tonic

# The fields a residual `by_rank` row states, named once: `distribution` writes them and `validate_rank_row`
# requires every one of them to be a number (S3e compares a line's residual against ABS_QUANTILE_FIELD).
ABS_QUANTILE_FIELD = f"abs_p{round(RESIDUAL_QUANTILES[-1] * 100)}"
RANK_ROW_FIELDS: tuple[str, ...] = (tuple(f"p{round(q * 100)}" for q in RESIDUAL_QUANTILES)
                                    + (ABS_QUANTILE_FIELD, "abs_max", "compass_escape_share"))
# Stated beside every residual stratum: the share of the stratum's (cell, home key) pairs that are KEY REFUSALS.
REFUSED_SHARE_FIELD = "refused_cell_key_share"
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
    "harpsichord.yaml's own span of 10.",
    "2026-09-23 re-stage, schema 2 -> 3. The census could not run: since #0481 (082c2f60e) "
    "draw_retrieved_final REQUIRES tonic_pc and compasses and walks past any final with no whole-octave seat in "
    "the piece's key and compasses, so a draw is a function of (cell, key, compasses). The draw is now made per "
    "(cell, home tonic 0..11) with PRODUCTION's compasses -- voice_layout.body_compasses of the harpsichord "
    "keyboard scoring, the checker's union for every voice, as FinalCadenceRequest carries them -- never the "
    "per-hand rank_compasses the seating reads; a final is seated under EACH compass model at the key it was "
    "drawn in (TRANSPOSITIONS retired for HOME_TONICS; the delta "
    "is derived). A drawable cell with no seatable final at a (model, key) is a KEY REFUSAL, found before drawing "
    "by production's own walk and seatable_in: there are NONE, under either model, in any cell "
    "(refused_cell_key_share 0 in every stratum). Weights: cells equal, drawable keys equal, finals by that key's "
    "draw share. cells[] now state by_compass_model (refused_keys, draws per key, finals with keys_drawn and "
    "mean share); draws_attempted_0_40, distinct_bwv_0_40, draws_0_40, distinct_finals_all_variants and "
    "seed_invariant_close are gone; flags.seed_invariant_cells became seed_invariant_keys_by_cell, and "
    "refused_keys_by_cell is added. candidates[].draw_share_in_cell became draw_share_by_model_and_key and "
    "draw_weight_in_cell_by_model; consequences' span12_holdable_draw_share_at_some_seating (any key, any model) "
    "became by_compass_model.<model>.span12_holdable_draw_share_at_some_target_set (the key a final is DRAWN in, "
    "never another); flags.unholdable_at_span12_any_seat keeps its meaning (any seating the final has).",
    "2026-09-23: MOST OF WHAT MOVED IS #0425/#0525 (186ce6f38), not #0481. The staged census was built at "
    "7f1345eb from vocabulary sha256 3526ea1b; #0525 re-cut all 405 endings on the barline (sha256 660abb1e), so "
    "pools, vocabulary indices and drawn finals moved in every voice count before any key was read. Among the "
    "seated cells: 3v major 3/4 draws {796, 51}, not the singleton {212}; 3v major 6/8 draws the singleton {212}, "
    "not {244}; 3v minor 3/4 draws {793 .8, 1052 .2}, not {1052}; 3v major 4/4 loses 998 (13 finals); 4v major "
    "4/4 loses 576. Seed-invariant cells 12 -> 9; refused cells 15, unchanged. Pooled 3v R8 holdable (R14, "
    "gather_p50) .8525 -> .7538 at fig13_ranks; R10(a) .633 -> .6224; R10(b) .8165 -> .5946; S5 .3718 -> "
    ".3097; 3v bass escape .0512 -> .0007. #0417 (81823f5bf) is NOT on this draw path (refloor_final is a "
    "plan-time walk the census does not call) and moves nothing here.",
    "2026-09-23: content resolution searched every keyed movement of a catalogue number, and the #0525 miner "
    "asserts on a movement with no bar grid -- the re-stage stopped on BWV 1066's movement 715 (no time "
    "signature, no final cadence). Candidates are now the MINER'S OWN population (extract_bach_finals."
    "FINAL_SOURCES_SQL, stated once there): a movement the miner never read cannot be an entry's source. "
    "bar_arithmetic_audit.candidate_movements_reached reads that narrower population (303 for this draw set, "
    "against 321 under the old query); 0 entries unresolved.",
    "2026-09-25 S2.2 re-stage, no measured value moved: the fig13 rank frame is the PROMOTED artefact, "
    "data/mined/preludes_3v/register_frame.yaml (re-mined on the live corpus, every value identical by catalogue "
    "triple), read through production's planner.register_frame_load, into which the S0 reader retired. That loader "
    "imputes a null gather to 0.0 and names it in VoiceParams.imputed, so the rank's gather targets are still read "
    "over the movements that state one. The ruled span is common.constants_texture.R8_HAND_SPAN, and the "
    f"{HOLD_R8} model is production's playability_body_reach.body_reach itself (`hands.span_source` says so). "
    "What moved: targets.sources.fig13_ranks.artefact (path, sha256, corpus stamp), `hands.span_source`, the code "
    "state and the corpus stamps. Two pins moved for different reasons. The stated 2-rank frame "
    "(data/mined/preludes/register_frame.yaml) CHANGED CONTENT after the last finals stage (756d1b072): S1.0 C9 "
    "(5cce619fe) re-keyed it to the rank schema, and no finals value moved with it; its pin is also now taken as "
    "git stores the file. bach_finals.json did not change: its pin moved by S2.1b's digest rule alone (a text file "
    "hashed as git stores it, CRLF read as LF).")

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
    # A per-formation key (KB3.4) is read at its two-voice row (keyboard_2), the palette and frame this census's
    # staged result describes; the three-voice prelude's are KB3.4's own census's.
    return project_formation_keys(merged=raw, formation=_CENSUS_FORMATION, source=str(path))


def renderable_palette(merged: Mapping[str, Any], expected: Sequence[tuple[int, int]]) -> tuple[tuple[int, int], ...]:
    """The genre's renderable metres (no close filter), asserted equal to the stated palette: a difference means
    the census would describe another palette than the one it was asked about -- a hard stop, never adopted."""
    palette = metre_palette(merged=dict(merged), mode=MODES[0], final_surface=None, voice_count=VOICE_COUNTS[0],
                            authentic_frame=AUTHENTIC_FRAME)
    assert set(palette) == set(expected), (
        f"HARD STOP: the genre's renderable palette is {[metre_text(m) for m in palette]}, not the stated "
        f"{[metre_text(m) for m in expected]}; re-read the brief resolver before re-running")
    return palette


# --- the draw census -------------------------------------------------------------------------------------------

@dataclass(frozen=True)
class KeyDraws:
    """The draw at ONE (compass model, home tonic) of a cell."""
    sampled: tuple[int, ...]                   # vocabulary index drawn at variants 0..40
    starts: Mapping[int, int]                  # vocabulary index -> pool starts that draw it (all variants)


@dataclass(frozen=True)
class CellDraws:
    cell: Cell
    drawable: bool                             # final_coverage.final_drawable: False = a key-free refused cell
    pool: int                                  # appropriate entries the walk starts over
    # compass model -> home tonic -> the draw there, or None for a KEY REFUSAL (no seatable final in that key
    # and those compasses: production's draw would assert). Empty per model for a key-free refused cell.
    keys: Mapping[str, Mapping[int, KeyDraws | None]]
    finals: Mapping[int, RetrievedFinal]       # vocabulary index -> the drawn lines (key-free: never transposed)

    def refused_keys(self, model: str) -> tuple[int, ...]:
        return tuple(t for t, k in self.keys[model].items() if k is None)

    def drawn_keys(self, model: str) -> dict[int, KeyDraws]:
        return {t: k for t, k in self.keys[model].items() if k is not None}

    def seed_invariant_keys(self, model: str) -> tuple[int, ...]:
        return tuple(t for t, k in self.drawn_keys(model).items() if len(k.starts) == 1)

    def share(self, model: str, tonic: int, index: int) -> float:
        """The final's exact draw share in that key: its pool starts over the pool."""
        drawn = self.keys[model][tonic]
        assert drawn is not None, f"{self.cell.label} {model}: tonic pc {tonic} is a key refusal; nothing is drawn"
        return drawn.starts.get(index, 0) / self.pool

    def weight(self, model: str, tonic: int, index: int) -> float:
        """The final's weight WITHIN the cell under `model`: the cell's drawable keys equal (renormalised over
        the keys that did not refuse), the final by that key's draw share -- so it sums to 1 over the cell."""
        return self.share(model, tonic, index) / len(self.drawn_keys(model))


def pool_size(cell: Cell) -> int:
    """The cell's appropriate pool, by its close's line-source row (S1.0 C15), over the WIDENED vocabulary (his ruling
    (a1)): a cell keyed by mode, metre and voices names no key or compass, so it cannot say whether a given key's draw
    reads the natives alone (`cadence_line_walks.widens`); the census's DRAWS (`draw_retrieved_final`) do, per key."""
    if line_source(voice_count=cell.voices, one_body=False).row == CLOSE_ROW_LANDING_FRAME:
        return len(_outer_frame_pool(mode=cell.mode, metre=cell.metre, subdivision=SUBDIVISION, widened=True))
    return len(_voice_pool(mode=cell.mode, metre=cell.metre, subdivision=SUBDIVISION, voice_count=cell.voices,
                           widened=True))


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


Compasses = tuple[tuple[int, int], ...]


def walk_finals(cell: Cell) -> Iterator[RetrievedFinal]:
    """The draw's own walk from variant 0, composed the way `final_coverage.final_drawable` composes it. At N
    voices it is the require_third=False tier: every require_third=True final is also in it, so it holds a
    seatable final exactly when `draw_voices` finds one in either tier. The walk visits the whole pool from any
    start, so variant 0 decides it for every seed."""
    return row_walk_finals(source=line_source(voice_count=cell.voices, one_body=False), mode=cell.mode, metre=cell.metre,
                           subdivision=SUBDIVISION, variant=0, voice_count=cell.voices,
                           authentic_frame=AUTHENTIC_FRAME, widened=True)


def draw_compasses(voices: int) -> Compasses:
    """The compasses production's draw is asked with (#0481), in close order (the parts core's K6; on the keyboard
    top to bottom): `composition_model.base` builds `FinalCadenceRequest.compasses` as
    `common.close_order.close_compasses(scoring)`, the per-BODY range the CHECKER gates on, and the prelude's
    harpsichord consort scores through its formation binding
    (`driver_scoring.scoring_from_formation`, every part on the one keyboard body) -- so every
    voice is asked with the keyboard's whole union. CALLED, never restated: the per-hand `rank_compasses` are
    the renderer's musical seats, which the SEATING reads and the draw does not."""
    return close_compasses(scoring=scoring_from_formation(load_consort_binding("harpsichord", voice_count=voices, layout=DRAW_LAYOUTS[voices])))


def key_closable(cell: Cell, tonic: int, compasses: Compasses) -> bool:
    """Whether production's draw can close this cell in this key and these compasses: its own walk filtered by
    its own seat predicate (`cadence_retrieval.seatable_in`, which seats each final by its own row's convention,
    S1.0 C16). False is a KEY REFUSAL -- the draw would assert and the piece would refuse -- so the census records
    it and never draws there."""
    return any(seatable_in(final=f, tonic_pc=tonic, compasses=compasses) for f in walk_finals(cell))


def census_cell(cell: Cell, library: Sequence[Mapping[str, Any]],
                compasses_by_model: Mapping[str, Compasses]) -> CellDraws:
    """The draw census of one cell at every (compass model, home tonic). Two models naming the same compasses
    (every 2-voice cell) are drawn once: the draw is a function of (cell, key, compasses) alone."""
    assert set(compasses_by_model) == set(COMPASS_MODELS), (
        f"{cell.label}: compasses for {sorted(compasses_by_model)}, the census draws under {list(COMPASS_MODELS)}")
    drawable = final_drawable(mode=cell.mode, metre=cell.metre, subdivision=SUBDIVISION, voice_count=cell.voices,
                              authentic_frame=AUTHENTIC_FRAME)
    pool = pool_size(cell)
    if not drawable:
        return CellDraws(cell=cell, drawable=False, pool=pool, keys={m: {} for m in COMPASS_MODELS}, finals={})
    index_of: dict[RetrievedFinal, int] = {}

    def draw(variant: int, tonic: int, compasses: Compasses) -> int:
        final = draw_retrieved_final(one_body=None, mode=cell.mode, metre=cell.metre, subdivision=SUBDIVISION, variant=variant,
                                     voice_count=cell.voices, tonic_pc=tonic, compasses=compasses,
                                     authentic_frame=AUTHENTIC_FRAME)
        if final not in index_of:
            index_of[final] = match_entry(final, library, cell)
        return index_of[final]

    def key_draws(tonic: int, compasses: Compasses) -> KeyDraws | None:
        if not key_closable(cell, tonic, compasses):
            return None
        sampled = tuple(draw(v, tonic, compasses) for v in range(VARIANTS_SAMPLED))
        starts = Counter(draw(v, tonic, compasses) for v in range(pool))
        assert set(sampled) <= set(starts), (
            f"{cell.label} tonic pc {tonic}: a sampled variant drew a final no pool start draws")
        return KeyDraws(sampled=sampled, starts=dict(starts))

    by_compasses: dict[Compasses, dict[int, KeyDraws | None]] = {}
    for compasses in dict.fromkeys(compasses_by_model.values()):
        by_compasses[compasses] = {t: key_draws(t, compasses) for t in HOME_TONICS}
    finals = {i: f for f, i in index_of.items()}
    assert len(finals) == len(index_of), f"{cell.label}: two drawn reductions map to one vocabulary entry"
    return CellDraws(cell=cell, drawable=True, pool=pool, finals=finals,
                     keys={m: by_compasses[c] for m, c in compasses_by_model.items()})


# --- content resolution (#0484: never by stored id) -------------------------------------------------------------

# Every catalogue: the vocabulary's `bwv` is a bare catalog_number, so "126" is BWV Anh. 126 (the Musette), not BWV 126.
# Candidates are the movements of the catalogue number that the MINER reads (`FINAL_SOURCES_SQL`, its own
# population, stated once there): a keyed movement outside it was never mined, so it cannot be an entry's
# source -- and it may carry no bar grid at all, which `movement_gesture` refuses by assert (BWV 1066's
# movement 715 states no time signature and closes no final cadence; the 2026-09-23 re-stage stopped on it). The METRE is compared on the
# re-extracted GESTURE, not on tMovement. Since #0525 an entry carries its WINDOW's metre, which for the 11
# metre-changing sources in the vocabulary is not the head signature -- filtering candidates by
# time_num/time_den would make every one of them unresolvable by construction.
_CANDIDATE_SQL = (f"SELECT DISTINCT movement, key FROM ({FINAL_SOURCES_SQL}) WHERE catalog_number = ? "
                  "ORDER BY movement")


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
        # A re-barred entry (his ruling (a1)) reproduces on its source's re-barred cuts, a native on its window.
        gestures = (movement_rebarred_gestures(conn, movement_id=int(movement_id), key=str(key))
                    if "rebarred_from" in entry else [movement_gesture(conn, movement_id=int(movement_id), key=str(key))])
        if any(g is not None and g["voices"] == entry["voices"] and g["tonic_pc"] == entry["tonic_pc"]
               and g["mode"] == entry["mode"] and tuple(g["metre"]) == metre for g in gestures):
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
    """The three holdability models over the keyboard *reach* (`keyboard_reach`): HOLD_R8 is the keyboard's body
    reach at R8's span, read from production (`playability_body_reach.body_reach` at `R8_HAND_SPAN`, the reach the
    seat census reads too; the S2 `inner_seat_reach` until the parts core's K8), never rebuilt here; HOLD_UNRANGED
    is that reach with every hand's range lifted to all of MIDI, which separates a stretch failure from a compass
    one; HOLD_FILE is *reach* itself, the file's own span -- R8's 12 since the 2026-10-09 ruling (G3d), so it now
    holds what HOLD_R8 holds; the staged census measured it at the file's former 10 until it is re-staged."""
    r8 = body_reach(instrument=DRAW_KEYBOARD, hand_span=R8_HAND_SPAN)
    assert [(a.name, a.lo, a.hi) for a in r8.actuators] == [(a.name, a.lo, a.hi) for a in reach.actuators], (
        f"hold_models: the R8 body reach's {DRAW_KEYBOARD} hands {[(a.name, a.lo, a.hi) for a in r8.actuators]} "
        f"are not the census reach's {[(a.name, a.lo, a.hi) for a in reach.actuators]}; hold one keyboard")
    unranged = tuple(dataclasses.replace(a, lo=MIDI_LO, hi=MIDI_HI) for a in r8.actuators)
    return {HOLD_R8: r8, HOLD_UNRANGED: dataclasses.replace(r8, actuators=unranged), HOLD_FILE: reach}


def rank_compasses(voices: int, reach: InstrumentReach, model: str) -> tuple[tuple[int, int], ...]:
    """Each rank's seat Instrument range, top -> bottom. COMPASS_R14: the texture preset's seats (sec 4.10 R14) --
    top on the right hand, bass on the left, every inner rank on the keyboard-union seat (the hands' union).
    COMPASS_HEAD: the keyboard consorts' seating at HEAD -- every non-bass rank on the right hand (sec 3.6)."""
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
    tonic: int                          # the home key the final was DRAWN in
    delta: int                          # derived from it: key_delta(final, tonic)
    shift: int
    residuals: tuple[int, ...]          # seated resolving note - target, per rank
    held_share: Mapping[str, float]     # hold model -> share of attack instants holdable
    escapes: tuple[bool, ...]           # per rank: a note outside its hand's compass


def key_delta(final: RetrievedFinal, tonic: int) -> int:
    """The pitch-class delta a final drawn in the key of `tonic` is transposed by -- the draw's own
    (`cadence_retrieval.seatable_in`)."""
    return (tonic - final.source_tonic_pc) % nc.PITCH_CLASSES  # lawcheck: L028 pc minus pc, mod 12 = the transposing pc delta


def seat_final(final: RetrievedFinal, *, compass_model: str, target_set: str, targets: Sequence[int], tonic: int,
               compasses: Sequence[tuple[int, int]], models: Mapping[str, InstrumentReach]) -> Seating:
    """Seat a final drawn in the key of `tonic` at that key's delta, under the compasses it was drawn in."""
    delta = key_delta(final, tonic)
    shift = gathered_shift(final.lines, delta=delta, targets=targets, compasses=compasses)
    moved = delta + shift
    seated = tuple(tuple((o, d, m + moved) for o, d, m in line) for line in final.lines)
    verticals = attack_verticals(seated)
    return Seating(
        compass_model=compass_model, target_set=target_set, tonic=tonic, delta=delta, shift=shift,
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


def stamp_record(stamp: CorpusStampFields, *, source: str) -> dict[str, object]:
    """A read artefact's corpus stamp as this report records it (`nvoice_corpus.corpus_record`, the shape a live
    stamp is written in). Both frames are read through production's loader since S2.2, so there is one spelling."""
    record = nc.corpus_record(stamp)
    blank = [f for f in CORPUS_STAMP_FIELDS if not record[f]]
    assert not blank, f"{source}: the corpus stamp states no {blank}; an undated artefact is not readable evidence"
    return record


def artefact_stamp(path: Path, stamp: CorpusStampFields) -> dict[str, object]:
    """Where a read artefact came from: repo path, its sha256 AS GIT STORES IT (`text_digest_of`: CRLF read as LF, so
    the pin reproduces on any checkout), and its own corpus stamp."""
    assert path.is_file(), f"artefact_stamp: no artefact at {path}"
    return {"path": path.relative_to(REPO).as_posix(), "sha256": text_digest_of(path=str(path)),
            "corpus_stamp": stamp_record(stamp, source=str(path))}


def gather_quantiles(pairs: Sequence[tuple[float, float]], *, source: str) -> dict[str, float]:
    """One rank's (or one voice's) mined gather offsets at GATHER_QUANTILES."""
    assert pairs, f"{source}: no mined gather offsets; a gather target cannot be inferred from nothing"
    return {name: nearest_rank_quantile(pairs, q) for name, q in GATHER_QUANTILES}


def stated_target_sets(frame: RegisterArtefact) -> tuple[dict[int, dict[str, tuple[int, ...]]], dict[str, object]]:
    """sec 3.2 / 3.3's STATED homes with the pre-rebuild 2-rank genre gather: the upper voice's offset for every
    non-bass rank (INFERENCE -- a 2-rank artefact states no inner gather) and the lower voice's for the bass."""
    top, bass = ROW_OF_RANK[RANK_TOP], ROW_OF_RANK[RANK_BASS]      # the frame is keyed by row since K7
    upper = gather_quantiles([(m.params[top].gather, 1.0) for m in frame.movements], source="2-rank frame upper")
    lower = gather_quantiles([(m.params[bass].gather, 1.0) for m in frame.movements], source="2-rank frame lower")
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


def _states_gather(params: VoiceParams) -> bool:
    """Whether the miner STATED this rank's gather in this movement. The loader imputes a null to 0.0, the draw's
    gather-at-home null (`register_rank_rows`), and names the field in `imputed`; a census target is read over the
    stated offsets only, as the S0 reader that kept the nulls read it."""
    return GATHER_FIELD not in params.imputed


def frame_ranks(frame: RegisterArtefact) -> tuple[str, ...]:
    """The census ranks a rank frame states, top down. The frame is keyed by ROW since the parts core's K7, each rank
    written under its row (`common.constants_rank.ROW_OF_RANK`) in register order; a frame whose rows are anything
    else -- another order (order is data to the loader), or no rank set -- is refused by name, never read."""
    ranks = RANK_NAMES.get(len(frame.rows), ())
    assert frame.rows == tuple(ROW_OF_RANK[r] for r in ranks), (
        f"{frame.slice_name}: rows {list(frame.rows)} are not a census rank set under its rows, top down: one of "
        f"{[[ROW_OF_RANK[r] for r in order] for order in RANK_ORDERS]} (common.constants_rank.ROW_OF_RANK)")
    return ranks


def rank_frame_target_sets(frame: RegisterArtefact,
                           rank_fields: FrameRanks) -> tuple[dict[int, dict[str, tuple[int, ...]]], dict[str, object]]:
    """The fig13 rank frame's OWN per-rank homes (`bar_median_home` movement p50, a staged rank field since the
    parts core's K8: *rank_fields*, `register_frame_ranks_load`'s reading joined to *frame*) and per-rank mined
    `gather`, read over the movements that STATE a gather: a null the loader imputed (`VoiceParams.imputed`) is not
    a measured 0.0. PRIMARY wherever it states the ranks: Q4's population is fig13, not fig3's 14. Each rank is read
    under its row (`frame_ranks`); the record keeps the rank words."""
    voices = len(frame.rows)
    assert voices in SEATED_VOICE_COUNTS, f"{frame.slice_name}: a {voices}-row frame seats no census voice count"
    ranks = frame_ranks(frame)
    params = [[m.params[ROW_OF_RANK[r]] for m in frame.movements] for r in ranks]    # [rank][movement]
    homes = tuple(nearest_rank_quantile([(m.rows[ROW_OF_RANK[r]].bar_median_home, 1.0) for m in rank_fields.movements],
                                        HOME_QUANTILE) for r in ranks)
    gathers = [gather_quantiles([(p.gather, 1.0) for p in by_movement if _states_gather(p)],
                                source=f"{frame.slice_name} rank {r} gather") for r, by_movement in zip(ranks, params)]
    stated = [sum(1 for p in by_movement if _states_gather(p)) for by_movement in params]
    out = {TARGET_HOME: tuple(round(h) for h in homes)}
    for name, _q in GATHER_QUANTILES:
        out[name] = tuple(round(h + g[name]) for h, g in zip(homes, gathers))
    record: dict[str, object] = {
        "homes": {voices: {"homes": [round(h, ROUND_PLACES) for h in homes],
                           "cite": f"{frame.slice_name} rank frame: bar_median_home movement p{int(HOME_QUANTILE * 100)} "
                                   f"over {frame.population} movements (Q4 floor_exception "
                                   f"{frame.floor_exception!r})"}},
        "gather": {"slice": frame.slice_name, "population": frame.population, "ranks_stated": voices,
                   "movements_stating_gather": dict(zip(ranks, stated)),
                   "by_rank": dict(zip(ranks, gathers))},
        "voices": [voices]}
    return {voices: out}, record


def target_sets(*, frame: RegisterArtefact, frame_path: Path, rank_frame: RegisterArtefact, rank_fields: FrameRanks,
                rank_path: Path) -> tuple[dict[int, dict[str, tuple[int, ...]]], dict[str, object]]:
    """{voices: {`source:set`: per-rank target}} over both sources, and the record of where each came from --
    each source's artefact path, sha256 and own corpus stamp, so a reader can date the evidence it reads."""
    stated, stated_record = stated_target_sets(frame)
    fig13, fig13_record = rank_frame_target_sets(rank_frame, rank_fields)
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


def cell_weight(draws: CellDraws, model: str, index: int) -> float:
    """The final's weight in the cell under `model`: its draw share averaged over the cell's drawable keys."""
    return sum(draws.weight(model, t, index) for t in draws.drawn_keys(model))


def sampled_bwv_any_key(draws: CellDraws, model: str, library: Sequence[Mapping[str, Any]]) -> list[str]:
    """The BWVs variants 0..40 draw in ANY drawable key under `model`, in key then draw order."""
    return list(dict.fromkeys(library[i]["bwv"] for k in draws.drawn_keys(model).values() for i in k.sampled))


def model_record(draws: CellDraws, model: str, library: Sequence[Mapping[str, Any]]) -> dict[str, object]:
    """One compass model's draw census of a cell: its key refusals, the variants 0..40 draws per key, and every
    final drawn at any key with the keys it is drawn in and its draw share averaged over the drawable keys."""
    drawn = draws.drawn_keys(model)
    indices = sorted({i for k in drawn.values() for i in k.starts}, key=lambda i: (-cell_weight(draws, model, i), i))
    return {
        "refused_keys": list(draws.refused_keys(model)),
        "draws_0_40_by_key": {t: [{"bwv": library[i]["bwv"], "vocabulary_index": i, "count": n}
                                  for i, n in Counter(k.sampled).most_common()] for t, k in drawn.items()},
        "distinct_bwv_0_40_any_key": sampled_bwv_any_key(draws, model, library),
        "distinct_finals_all_keys": [
            {"bwv": library[i]["bwv"], "vocabulary_index": i,
             "keys_drawn": [t for t, k in drawn.items() if i in k.starts],
             "mean_draw_share_over_drawable_keys": round(cell_weight(draws, model, i), ROUND_PLACES)}
            for i in indices],
        "seed_invariant_keys": list(draws.seed_invariant_keys(model))}


def cell_record(draws: CellDraws, library: Sequence[Mapping[str, Any]], prior_table: PriorTable) -> dict[str, object]:
    """One cell. The sec 3.4 PRIOR was measured key-free, before #0481: it is compared against the union over
    keys of the variants 0..40 draws (read under COMPASS_R14; both models draw alike, `draw_compasses`)."""
    cell = draws.cell
    prior = prior_table.get((cell.voices, cell.mode, cell.metre), "absent")
    record: dict[str, object] = {
        "voices": cell.voices, "mode": cell.mode, "metre": metre_text(cell.metre), "drawable": draws.drawable,
        "pool": draws.pool,
        "by_compass_model": {m: model_record(draws, m, library) for m in COMPASS_MODELS} if draws.drawable else {}}
    if prior != "absent":
        record["prior_sec_3_4"] = "refused" if prior is None else list(prior)
        record["prior_agrees"] = ((not draws.drawable) if prior is None
                                  else set(prior) == set(sampled_bwv_any_key(draws, COMPASS_R14, library)))
    return record


def seatings_for(draws: CellDraws, *, targets: Mapping[str, tuple[int, ...]], reach: InstrumentReach,
                 models: Mapping[str, InstrumentReach]) -> dict[int, list[Seating]]:
    """Every seating of every drawn final: a final drawn at a home tonic is seated under each compass model at
    that key's delta only, once per target set -- never at a key it was not drawn in."""
    out: dict[int, list[Seating]] = {}
    for model in COMPASS_MODELS:
        compasses = rank_compasses(draws.cell.voices, reach, model)
        for tonic, drawn in draws.drawn_keys(model).items():
            for i in drawn.starts:
                out.setdefault(i, []).extend(
                    seat_final(draws.finals[i], compass_model=model, target_set=name, targets=t, tonic=tonic,
                               compasses=compasses, models=models) for name, t in targets.items())
    return out


def candidate_record(draws: CellDraws, index: int, seatings: Sequence[Seating],
                     library: Sequence[Mapping[str, Any]], resolved: Mapping[int, nc.MovementKey | None]) -> dict[str, object]:
    final, entry = draws.finals[index], library[index]
    key = resolved[index]
    by_set: dict[str, dict[str, dict[str, object]]] = {}
    for model, name in dict.fromkeys((s.compass_model, s.target_set) for s in seatings):
        rows = [s for s in seatings if (s.compass_model, s.target_set) == (model, name)]
        by_set.setdefault(model, {})[name] = {
            "keys_seated": sorted(s.tonic for s in rows),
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
        "draw_share_by_model_and_key": {m: {t: round(draws.share(m, t, index), ROUND_PLACES)
                                            for t, k in draws.drawn_keys(m).items() if index in k.starts}
                                        for m in COMPASS_MODELS},
        "draw_weight_in_cell_by_model": {m: round(cell_weight(draws, m, index), ROUND_PLACES) for m in COMPASS_MODELS},
        "bars": final.bars, "attack_instants": len(attack_verticals(final.lines)),
        "resolving_pcs_rel_tonic": [(line[-1][2] - final.source_tonic_pc) % nc.PITCH_CLASSES for line in final.lines],
        "resolving_order": resolving_order(final),
        "line_ambits": [max(m for _o, _d, m in line) - min(m for _o, _d, m in line) for line in final.lines],
        "span_top_to_bass_at_resolution": final.lines[0][-1][2] - final.lines[-1][-1][2],
        "by_compass_model_and_target_set": by_set}


def chosen_cells(all_draws: Sequence[CellDraws], voices: int, cells: Sequence[Cell] | None = None) -> list[CellDraws]:
    """The drawable cells of `voices` (or of `cells`) a pooled or ruled row reads; key-free refused cells are out."""
    return [d for d in all_draws if d.cell.voices == voices and d.drawable and (cells is None or d.cell in cells)]


def weighted_rows(all_draws: Sequence[CellDraws], seatings: Mapping[Cell, Mapping[int, Sequence[Seating]]],
                  voices: int, cells: Sequence[Cell] | None = None) -> list[tuple[Seating, float]]:
    """Every seating of every drawable cell of `voices` (or of `cells`), weighted: cells equal; within a cell its
    drawable keys equal (renormalised over the keys that did not refuse, per compass model); within a key, finals
    by that key's draw share. Each (compass model, target set) is its own stratum, read separately, and holds
    exactly one seating per (key, final) drawn under that model."""
    chosen = chosen_cells(all_draws, voices, cells)
    out: list[tuple[Seating, float]] = []
    for d in chosen:
        for i, rows in seatings[d.cell].items():
            out.extend((s, d.weight(s.compass_model, s.tonic, i) / len(chosen)) for s in rows)
    return out


def refused_key_share(all_draws: Sequence[CellDraws], voices: int, compass_model: str,
                      cells: Sequence[Cell] | None = None) -> float:
    """The share of a row's (cell, home key) pairs that are KEY REFUSALS under `compass_model`."""
    chosen = chosen_cells(all_draws, voices, cells)
    assert chosen, f"refused_key_share: no drawable cell at {voices} voices"
    refused = sum(len(d.refused_keys(compass_model)) for d in chosen)
    return round(refused / (len(chosen) * len(HOME_TONICS)), ROUND_PLACES)


def distribution(rows: Sequence[tuple[Seating, float]], compass_model: str, target_set: str,
                 ranks: int, refused_share: float) -> dict[str, object]:
    chosen = [(s, w) for s, w in rows if (s.compass_model, s.target_set) == (compass_model, target_set)]
    if not chosen:
        return {"n_seatings": 0, REFUSED_SHARE_FIELD: refused_share}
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
    return {"n_seatings": len(chosen), REFUSED_SHARE_FIELD: refused_share, "by_rank": per_rank,
            "fully_holdable_share": {m: round(sum(w for s, w in chosen if s.held_share[m] == 1) / total, ROUND_PLACES)
                                     for m in HOLD_MODELS},
            "instant_holdable_share": {m: round(sum(w * s.held_share[m] for s, w in chosen) / total, ROUND_PLACES)
                                       for m in HOLD_MODELS}}


def any_seating_holdable_share(draws: CellDraws, rows: Mapping[int, Sequence[Seating]], model: str) -> float:
    """The cell's draw weight under `model` whose gesture, in the key it was drawn in, is fully holdable at span
    12 in AT LEAST ONE target set's seating. The key is the piece's, not a free choice, so a (key, final) counts
    only on its own seatings; the range-free span model is seat-invariant only for a FIXED seating (the gathered
    shift reads the targets and compasses), hence `any` over the target sets."""
    holdable = {(s.tonic, i) for i, seats in rows.items() for s in seats
                if s.compass_model == model and s.held_share[HOLD_UNRANGED] == 1}
    return round(sum(draws.weight(model, t, i) for t, i in holdable), ROUND_PLACES)


def keyed_draw_record(draws: CellDraws, model: str, rows: Mapping[int, Sequence[Seating]]) -> dict[str, object]:
    """One compass model's draw consequence for a ruled cell: the key refusals, what is drawn, and how much of it
    a hand can hold in the key it is drawn in."""
    drawn = draws.drawn_keys(model)
    indices = {i for k in drawn.values() for i in k.starts}
    return {"refused_keys": list(draws.refused_keys(model)), "finals": len(indices),
            "bwv": sorted({draws.finals[i].bwv for i in indices}),
            "seed_invariant_keys": list(draws.seed_invariant_keys(model)),
            "span12_holdable_draw_share_at_some_target_set": any_seating_holdable_share(draws, rows, model)}


def metre_consequence(all_draws: Sequence[CellDraws], voices: int, metres: Sequence[tuple[int, int]],
                      seatings: Mapping[Cell, Mapping[int, Sequence[Seating]]],
                      sources: Sequence[str]) -> dict[str, object]:
    """Per cell of a ruling's metres: what the draw is per compass model (with its key refusals), and the
    seated consequence per target SOURCE at that source's own gather_p50 (never one source's number read as the
    other's)."""
    gather_p50 = GATHER_QUANTILES[1][0]
    out: dict[str, object] = {}
    for d in (x for x in all_draws if x.cell.voices == voices and x.cell.metre in metres):
        rows = weighted_rows(all_draws, seatings, voices, cells=[d.cell]) if d.drawable else []
        by_source: dict[str, object] = {}
        for source in sources:
            here = (distribution(rows, COMPASS_R14, qualified(source, gather_p50), voices,
                                 refused_key_share(all_draws, voices, COMPASS_R14, cells=[d.cell])) if rows else {})
            by_source[source] = None if not here.get("n_seatings") else {
                "r8_fully_holdable_share_r14_gather_p50": here["fully_holdable_share"][HOLD_R8],
                "span12_unranged_holdable_share_r14_gather_p50": here["fully_holdable_share"][HOLD_UNRANGED],
                "compass_escape_share_by_rank_r14_gather_p50": [r["compass_escape_share"] for r in here["by_rank"]]}
        out[d.cell.label] = {
            "refused": not d.drawable,
            "by_compass_model": ({m: keyed_draw_record(d, m, seatings[d.cell]) for m in COMPASS_MODELS}
                                 if d.drawable else None),
            "by_target_source": by_source}
    return out


def ruled_row(all_draws: Sequence[CellDraws], voices: int, metres: Sequence[tuple[int, int]],
              seatings: Mapping[Cell, Mapping[int, Sequence[Seating]]],
              sets: Sequence[str]) -> dict[str, object]:
    """The AGGREGATE row over a ruling's metres -- what S3e reads (never the pooled row over every drawable
    metre). Weighted exactly as the pooled row: cells equal, drawable keys equal within a cell, finals by that
    key's draw share."""
    wanted = [Cell(voices, mode, m) for mode in MODES for m in metres]
    drawable = [d.cell for d in all_draws if d.cell in wanted and d.drawable]
    refused = [d.cell.label for d in all_draws if d.cell in wanted and not d.drawable]
    assert drawable, f"ruled_row: no drawable cell at {voices} voices in {[metre_text(m) for m in metres]}"
    rows = weighted_rows(all_draws, seatings, voices, cells=drawable)
    return {"voices": voices, "metres": [metre_text(m) for m in metres],
            "cells": [c.label for c in drawable], "refused_cells": refused,
            "refused_keys_by_cell": {model: {d.cell.label: list(d.refused_keys(model)) for d in all_draws
                                             if d.cell in drawable and d.refused_keys(model)}
                                     for model in COMPASS_MODELS},
            "by_compass_model_and_target_set": {
                model: {name: distribution(rows, model, name, voices,
                                           refused_key_share(all_draws, voices, model, cells=drawable))
                        for name in sets}
                for model in COMPASS_MODELS},
            "primary_target_set": primary_set(voices, GATHER_QUANTILES[1][0])}


def _candidate_label(c: Mapping[str, Any]) -> str:
    return f"{c['voices']}v {c['mode']} {c['metre']} BWV {c['bwv']} (vocabulary {c['vocabulary_index']})"


def _holdable_somewhere(c: Mapping[str, Any]) -> bool:
    """Holdable at SOME seat: the range-free span model still moves with the seat, because the gathered shift
    reads the compasses, so every (compass model, target set) stratum is asked, not one of them."""
    return any(ts["fully_holdable_share"][HOLD_UNRANGED] > 0
               for model in c["by_compass_model_and_target_set"].values() for ts in model.values())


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
    reach = keyboard_reach()
    drawn_with = {v: {model: draw_compasses(v) for model in COMPASS_MODELS} for v in VOICE_COUNTS}
    all_draws = [census_cell(Cell(v, mode, m), library, drawn_with[v])
                 for v in VOICE_COUNTS for mode in MODES for m in palette]
    for v in VOICE_COUNTS:
        for mode in MODES:
            drawable = tuple(d.cell.metre for d in all_draws if d.cell.voices == v and d.cell.mode == mode and d.drawable)
            if drawable:
                closable = metre_palette(merged=dict(merged), mode=mode, final_surface=SUBDIVISION, voice_count=v,
                                         authentic_frame=AUTHENTIC_FRAME)
                assert set(closable) == set(drawable), f"{v}v {mode}: resolver palette {closable} != drawable {drawable}"
    slice_name = str(merged["register_slice"])
    frame = load_register_frame(slice_name=slice_name)
    frame_path = Path(mined_dir(slice_name)) / REGISTER_FRAME_FILE
    rank_path = promoted_artefact()
    rank_frame = load_register_frame(slice_name=SLICE_3V)
    models = hold_models(reach)
    targets, target_record = target_sets(frame=frame, frame_path=frame_path, rank_frame=rank_frame,
                                         rank_fields=load_frame_ranks(frame=rank_frame), rank_path=rank_path)
    sources = {v: sorted({name.split(TARGET_SOURCE_SEPARATOR)[0] for name in targets[v]}) for v in SEATED_VOICE_COUNTS}
    seatings = {d.cell: seatings_for(d, targets=targets[d.cell.voices], reach=reach, models=models)
                for d in all_draws if d.drawable and d.cell.voices in SEATED_VOICE_COUNTS}
    indices = sorted({i for d in all_draws for i in d.finals})
    resolution = {i: resolve_entry(conn, library[i]) for i in indices}
    resolved = {i: r[0] for i, r in resolution.items()}
    candidates = [candidate_record(d, i, seatings[d.cell][i], library, resolved)
                  for d in all_draws if d.cell in seatings for i in sorted(d.finals)]
    report = {
        "schema": SCHEMA, "genre": genre, "subdivision": str(SUBDIVISION), "palette": [metre_text(m) for m in palette],
        "variants": {"sampled": f"0..{VARIANTS_SAMPLED - 1}", "all": "0..pool-1 (the walk reads variant mod pool)",
                     "keys": (f"every home tonic pc {HOME_TONICS[0]}..{HOME_TONICS[-1]}: since #0481 the draw is a "
                              "function of (cell, key, compasses), so each cell is drawn per home tonic with "
                              "draw_retrieved_final(one_body=None, tonic_pc=tonic, compasses=draw_compasses) -- production's own "
                              "compasses, the checker's body compass; a drawn final is seated under each compass "
                              "model at delta (tonic - source_tonic_pc) mod 12"),
                     "draw_compasses": {v: {model: [list(c) for c in cs] for model, cs in drawn_with[v].items()}
                                        for v in VOICE_COUNTS},
                     "refusal": "a key-free refused cell (cadence.final_coverage.final_drawable False) is never drawn "
                                "-- draw_retrieved_final asserts (no fallback, L030) -- and states by_compass_model {}",
                     "key_refusal": "a drawable cell whose walk (final_coverage's composition: outer_frame_finals / "
                                    "voice_finals require_third=False, variant 0) holds no final seatable_in the key "
                                    "and compasses (shared = the draw's own: True for the 2-voice frame, False per "
                                    "line) is a KEY REFUSAL: production's draw would assert, so it is recorded in "
                                    "refused_keys, never drawn, and its share of the (cell, key) pairs is stated "
                                    f"beside every residual stratum as {REFUSED_SHARE_FIELD}",
                     "prior": "prior_sec_3_4 was measured key-free, before #0481; prior_agrees compares it with "
                              f"by_compass_model.{COMPASS_R14}.distinct_bwv_0_40_any_key (the union over keys)"},
        "hands": {"file": HARPSICHORD_FILE, "stated": {k: list(v) for k, v in STATED_HANDS.items()},
                  "max_per_hand": MAX_PER_HAND,
                  "span_source": ("the operator's R8(b) ruling (sec 9), not a measurement; stated once, in "
                                  "production, as common.constants_texture.R8_HAND_SPAN, the span "
                                  "playability.playability_body_reach.body_reach gives the plan's A4 row, the N=3 "
                                  f"seat census and this census's {HOLD_R8} model. Since the 2026-10-09 ruling (G3d, "
                                  "'hand span 12') this file states the same span as its own, so the "
                                  f"{HOLD_FILE} model equals {HOLD_R8} (before it, the file's 10)"),
                  "models": {HOLD_R8: f"ranged, span {R8_HAND_SPAN} (R8)",
                             HOLD_UNRANGED: f"span {R8_HAND_SPAN}, no range",
                             HOLD_FILE: "ranged, the instrument file's own span (R8's since 2026-10-09)"}},
        "targets": {"sources": target_record,
                    "sets": {v: {k: list(t) for k, t in sorted(targets[v].items())} for v in SEATED_VOICE_COUNTS},
                    "rank_compasses": {v: {model: [list(c) for c in rank_compasses(v, reach, model)]
                                           for model in COMPASS_MODELS} for v in SEATED_VOICE_COUNTS}},
        "cells": [cell_record(d, library, prior_table) for d in all_draws],
        "candidates": candidates,
        "residuals": {v: {model: {name: distribution(weighted_rows(all_draws, seatings, v), model, name, v,
                                                     refused_key_share(all_draws, v, model))
                                  for name in targets[v]} for model in COMPASS_MODELS}
                      for v in SEATED_VOICE_COUNTS},
        "flags": {"seed_invariant_keys_by_cell": {model: {d.cell.label: list(d.seed_invariant_keys(model))
                                                          for d in all_draws if d.seed_invariant_keys(model)}
                                                  for model in COMPASS_MODELS},
                  "refused_keys_by_cell": {model: {d.cell.label: list(d.refused_keys(model))
                                                   for d in all_draws if d.drawable and d.refused_keys(model)}
                                           for model in COMPASS_MODELS},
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
    populations = {f"finals_{v}v": sorted({resolved[i] for d in all_draws if d.cell.voices == v for i in d.finals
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
        assert field in raw, f"{source}: by_rank row states no {field!r}; re-run tools/research/nvoice_finals_census.py"
        _number(raw[field], source=f"{source}.{field}")
    return raw


def validate_distribution(raw: object, *, voices: int, source: str) -> Mapping[str, Any]:
    """A residual distribution: one by_rank row per rank, and a numeric share per hold model. An empty stratum
    (`n_seatings` 0) states no rows -- that is a measured absence and is accepted as one."""
    assert isinstance(raw, Mapping), f"{source}: a distribution is a mapping, got {type(raw).__name__}"
    seatings = raw.get("n_seatings")
    assert isinstance(seatings, int) and not isinstance(seatings, bool) and seatings >= 0, (
        f"{source}: n_seatings must be a non-negative int, got {seatings!r}")
    assert REFUSED_SHARE_FIELD in raw, (
        f"{source}: states no {REFUSED_SHARE_FIELD!r} (the stratum's key-refusal share); re-run the census")
    assert 0.0 <= _number(raw[REFUSED_SHARE_FIELD], source=f"{source}.{REFUSED_SHARE_FIELD}") <= 1.0, (
        f"{source}.{REFUSED_SHARE_FIELD}: {raw[REFUSED_SHARE_FIELD]!r} is not a share in [0, 1]")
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


def validate_cell_models(cell: Mapping[str, Any], *, source: str) -> None:
    """A cell's per-model draw census: a key-free refused cell states none; a drawable one states every compass
    model, each with its key refusals as home tonic pcs and a draw record for exactly the keys that did not
    refuse (a refused key is never drawn)."""
    models = cell.get("by_compass_model")
    assert isinstance(models, dict), f"{source}: by_compass_model must be a mapping, got {type(models).__name__}"
    assert set(models) == (set(COMPASS_MODELS) if cell["drawable"] else set()), (
        f"{source}: by_compass_model is keyed by {sorted(models)}; a drawable cell states {list(COMPASS_MODELS)}, a "
        f"refused cell none")
    for model, record in models.items():
        assert isinstance(record, dict), f"{source}.{model}: a model record is a mapping"
        refused, drawn = record.get("refused_keys"), record.get("draws_0_40_by_key")
        assert isinstance(refused, list) and all(not isinstance(t, bool) and t in HOME_TONICS for t in refused), (
            f"{source}.{model}: refused_keys must list home tonic pcs {HOME_TONICS[0]}..{HOME_TONICS[-1]}, got "
            f"{refused!r}")
        assert isinstance(drawn, dict) and set(drawn) == set(HOME_TONICS) - set(refused), (
            f"{source}.{model}: draws_0_40_by_key must state exactly the keys that did not refuse")


def validate_census(raw: object, *, source: str) -> dict[str, Any]:
    assert isinstance(raw, dict), f"{source}: a census is a mapping, got {type(raw).__name__}"
    assert raw.get("schema") == SCHEMA, f"{source}: schema {raw.get('schema')!r} != {SCHEMA!r}; re-run the census"
    for key, kind in REQUIRED_TOP.items():
        assert key in raw, f"{source}: missing {key!r}; re-run tools/research/nvoice_finals_census.py"
        assert isinstance(raw[key], kind), (
            f"{source}: {key!r} must be a {kind.__name__}, got {type(raw[key]).__name__}")
    assert raw["cells"], f"{source}: cells must be a non-empty list"
    for cell in raw["cells"]:
        assert isinstance(cell, dict) and cell.get("voices") in VOICE_COUNTS and cell.get("mode") in MODES, (
            f"{source}: malformed cell {cell!r}")
        parse_metres(str(cell.get("metre", "")))
        assert isinstance(cell.get("drawable"), bool), f"{source}: cell {cell.get('metre')} has no boolean drawable"
        validate_cell_models(cell, source=f"{source}: cell {cell.get('voices')}v {cell.get('mode')} {cell.get('metre')}")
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
    report["code"] = code_state(code_roots=CODE_SCAN_ROOTS, data_roots=DRAW_PATH_DATA)
    # The pool is the natives AND the re-barred compound closes (his ruling (a1)): `count` is the pool's, and each
    # file is hashed, so a change to either stales the census.
    vocabulary, rebarred = Path(CADENCE_BACH_FINALS_PATH), Path(CADENCE_BACH_FINALS_REBARRED_PATH)
    report["vocabulary"] = {"path": vocabulary.relative_to(REPO).as_posix(), "count": len(_library()),
                            "sha256": text_digest_of(path=str(vocabulary)),
                            "rebarred_path": rebarred.relative_to(REPO).as_posix(),
                            "rebarred_sha256": text_digest_of(path=str(rebarred))}
    out = nc.staged_dir(TOPIC)
    out.mkdir(parents=True, exist_ok=True)
    (out / CENSUS_FILE).write_text(yaml.safe_dump(report, sort_keys=False, width=120, default_flow_style=None), encoding="utf-8")
    validate_census(yaml.safe_load((out / CENSUS_FILE).read_text(encoding="utf-8")), source=str(out / CENSUS_FILE))
    nc.write_provenance(out, conn=conn, db_path=args.db, tool="tools/research/nvoice_finals_census.py",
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
