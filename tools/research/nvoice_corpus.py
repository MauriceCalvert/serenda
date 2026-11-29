"""nvoice_corpus -- the S0 N-voice tools' one front door, and the CLI that re-derives the populations.

WHICH movements, and WHAT ROLE a voice plays in a bar, for every S0 N-voice tool. Every one of them
imports THIS module, so two tables about one population can never come from two spellings of "which
movements" or "what is a runner" (A007).

It is a FACADE and a CLI. The readers live in cohesive siblings, each under M008's cap, and are
re-exported here so one import serves a tool -- the `common.constants` pattern, which "defines nothing
and re-exports from cohesive siblings". Nothing is defined twice; every name below has exactly one home.

  `nvoice_settings`         the selection data loaded once, the shared arithmetic, the accessors
  `nvoice_bar_role`         the five role tokens and the thresholds that assign them
  `nvoice_voice_bar`        a note, a stream, one voice's reading of one bar
  `nvoice_piece`            an N-voice movement in RANK order, with its bar table
  `nvoice_stream_read`      reading tNote off the corpus chain
  `nvoice_bar_clock`        the two bar clocks, and the metre-change census
  `nvoice_verdict`          one movement judged, and the named selections that read a judgement
  `nvoice_select_streams`   the STREAMS family (one actuator is one voice)
  `nvoice_line_merge`       the organ-registration doubling merge
  `nvoice_line_census`      the line census and its trust gate
  `nvoice_select_lines`     the LINES family, at the population's own voice count
  `nvoice_select_actuators` the ACTUATORS family, every sounding actuator at a listed count (figure memory M1.0)
  `nvoice_rederive`         re-deriving a population from its recipe
  `nvoice_rederive_report`  what the re-derivation reports beside each population
  `nvoice_provenance`       where a staged run goes, and the corpus stamp on it
  `nvoice_device_labels`    a staged run's device labels, mapped through its own catalogue identity
  `nvoice_chord_window`     tHarmony's chord labels, and where a pitch class sits in one

THE DATA IS NOT HERE. Which movements and by what criteria are `data/selection/populations.yaml` and
`data/selection/families.yaml` (that folder's `_readme.md` states the schema and the data/code line);
they are loaded once by `nvoice_settings`, and no module here spells a threshold, a member list or a
population of its own.

SELECTION, NEVER SEPARATION (planner_authority_rejected.md sec 4): a movement enters a population only
when each of its streams is already one voice. Nothing here splits a stream; the LINES family MERGES
organ registration doublings, which collapses copies of one line.

Movements are addressed by CATALOGUE, never by id: `canonical.db` was rebuilt for the cello split
(#0461) and every id above about 375 moved (#0484).

CAVEAT #0471: the source MIDI stores a unison once, so a pitch two voices share can be missing from
one of them. Every quote-class or checker-calibration result read through this module names it.

Run it to re-derive every pinned population against the live corpus and stage the result:
  .venv\\Scripts\\python.exe tools\\research\\nvoice_corpus.py --db D:\\projects\\serenda\\corpus\\canonical.db
"""
from __future__ import annotations

import argparse
import sys
from dataclasses import asdict
from typing import Sequence

import yaml

from analysis.io.corpus_reader import open_ro

import nvoice_population_load as pl
import nvoice_selection_load as sl
from nvoice_bar_clock import (REASON_UNBARRED, BarClock, assert_bar_clock, bar_clock, bar_clock_faults,
                              bar_clock_report, members_that_change_metre, metre_change_census,
                              metre_change_reason)
from nvoice_bar_role import (CURRENCY_IOI_MAX, HELD_COVERAGE_MIN, HELD_SLOTS_PER_ONSET, MIN_GATE,
                             ONSET_RUNNER_SLOT_SHARE, ONSET_RUNNER_UNIT_SHARE, R1_COVERAGE_MIN,
                             ROLE_COMPANION, ROLE_HELD, ROLE_ONSET_RUNNER, ROLE_RUNNER, ROLE_TACET,
                             SIXTEENTH, bar_role, onset16_runner, onset_role, runner_r1)
from nvoice_chord_window import (CHORD_MEMBER_NAMES, TRIAD_SIZE, ChordWindow, chord_at, chord_degree,
                                 chord_member_pcs, chord_window, chord_windows, is_seventh, seventh_pc)
from nvoice_device_labels import (DEVICE_PRECEDENCE, UNIDENTIFIED_FIELD, StagedLabels, device_labels,
                                  device_labels_from, staged_labels)
from nvoice_line_census import census_role, census_trust
from nvoice_line_merge import doubling_groups, line_monophony
from nvoice_movement_key import (BWV, MovementKey, bwv_keys, key_from_triple, key_of, keys_from_triples,
                                 resolve)
from nvoice_piece import NVoicePiece, _assemble
from nvoice_population import (BAR_MEASURE_CENSUS_FULL, BAR_MEASURE_MOVEMENT, FROM_MEMBERS, Population,
                               Recipe)
from nvoice_provenance import corpus_record, staged_dir, write_provenance
from nvoice_rederive import BasePool, Derivation, Rederivation, judge, load_population
from nvoice_rederive_report import rederive
from nvoice_select_actuators import select_actuators
from nvoice_select_lines import base_keys, lines_base, select_lines, slice_base
from nvoice_select_streams import STREAM_OVERLAP_MAX, select_streams
from nvoice_selection_sets import BASE_GENRE_SLICE, BASE_LINES_SCOPE, Base
from nvoice_settings import (CAVEAT_0471, COMPOUND_BEAT_UNITS, CRITERIA, DUPLICATE_SOURCES, EPS,
                             FLOOR_EXCEPTION_3V, FAMILY_ACTUATORS,
                             FAMILY_LINES, FAMILY_STREAMS, NVOICE_SLICE, OCTAVE, PITCH_CLASSES,
                             POPULATION_DATA, POPULATIONS, PROVENANCE_FILE, SELECTIONS,
                             movement_set, numbers_of, overlap_max_of, population, subset, without)
from nvoice_stream_read import TickNote, read_actuators, stream_of
from nvoice_verdict import Verdict, passes
from nvoice_voice_bar import Note, Stream, VoiceBar, currency_unit, sounding, voice_bars

# --- CLI: re-derive, report, stage ---------------------------------------------------------------------------------

RESTAGED = (
    "2026-09-17, re-staged with the shared reader's defect fixes. NEW: the `bar_clock` section -- the "
    "anacrusis/bar-number check sec 3.5 recorded as unmade, now made note by note over every pinned member and "
    "asserted for every movement either family assembles. CHANGED: one value. BWV 1011.1's N=2 summary now "
    "reads reason 'metre changes (1)' with zero stats, where it read full_share .45 / r1_runner_share .7 / "
    "onset16_runner_share .83 -- those were measured at ONE bar length over a movement whose metre changes "
    "mid-piece, so 1103 of its 1414 notes sat in a different bar than that geometry put them in, and the "
    "shares were wrong rather than merely uncertain. The STREAMS family now refuses a metre change outright, "
    "as the line census already did, in the same words. Nothing else moved: every population still reproduces "
    "on its design bar count."
    "\n\n"
    "2026-09-17, the S0 bar-arithmetic audit. NEW: `bar_clock.metre_changes` -- the metre-change census, "
    "re-derived on every run instead of quoted, with the metre-changing members of every pinned population "
    "(none). CORRECTED, a denominator, not a measurement: the `bar_clock.reading` said '0 of the 1221 with ONE "
    "bar length disagree', but 1221 was only 1272 minus the 51 that disagree, and 83 of the 1272 carry a "
    "tMovementMetre row -- so 32 movements change metre and their bar clocks still agree. The reading now says "
    "0 of the 1189 carrying NO tMovementMetre row disagree, and states that a bar-clock disagreement is a "
    "consequence of a metre change, never a detector of one. 51, 1272 and the note-by-note pinned-member "
    "counts are unchanged."
    "\n\n"
    "2026-09-18, verifier-defect re-stage. No measured value changed; three corrections and two added counts. "
    "(1) CORRECTED, `bar_clock.metre_changes.reading`: it said the metre-changing movements the BASES reach are "
    "'eight in the LINES4 scope'. Five are (BWV 526.2, 599.1, 661.1, 769.1, 915.1). The other three -- BWV "
    "601.1, 602.1, 603.1 -- state no metre at all, so they are refused UNBARRED and never reach "
    "`metre_change_reason`, although each does carry a tMovementMetre row; BWV 536.2 is the fourth unbarred "
    "refusal and carries none. Unbarred and changes-metre are different refusals, and adding them made one "
    "count eight. ADDED beside it, re-derived: `unbarred_preferred_movements` and "
    "`unbarred_yet_carrying_a_tMovementMetre_row`, which is why the two cannot be pooled. "
    "(2) CORRECTED the same reading's scope: it said NO pinned member of ANY population changes metre, while "
    "the census then covered only the eleven populations this module pinned and not mine_b3_change_beat's "
    "`accepted_2v_preludes` (prel2fig + lute + BWV 893.1), the twelfth. The census names what it covers "
    "(`populations_censused_here`) and the test is one function (`members_that_change_metre`). "
    "(3) The whole-corpus `bar_clocks_disagree` pass now excludes tNoteJunk notes, as `read_actuators` does, "
    "so it reads the same NOTES as the `bar_clock_faults` arithmetic it claims to reproduce. The count is 51 "
    "either way today: 54 junk notes lie in the 1272 metred preferred movements, 3 in a different bar, both of "
    "their movements (BWV 106.1, 667.1) already disagreeing on 17 and 415 non-junk notes. The readings could "
    "part on a later build; now they cannot."
    "\n\n"
    "2026-09-18, the selection data left the code. WHICH movements and BY WHAT CRITERIA are now "
    "`data/selection/families.yaml` and `data/selection/populations.yaml`, read through their own loaders; this "
    "module binds them and spells no threshold, member list or population of its own. NO MEASURED VALUE MOVED: "
    "every population reproduces on its design bar count, and every field of every population row -- members, "
    "bars, cite, and each reject with its reasons and shares -- is identical to the run before the move. FOUR "
    "things in this artefact did change, each deliberately. (1) The family `lines4` is now `lines`: the name is "
    "not the voice count, and the census takes the population's own `voices` where `LINES4_VOICES = 4` used to "
    "ignore it -- a population declared at any other count was silently censused at four. (2) `criteria` is the "
    "two data files ECHOED (their keys, the numbers as loaded, the selections, number sets, movement sets and "
    "bases) instead of a code-side transcription under python NAMES, so a threshold can no longer be edited in "
    "one place and reported from another. (3) `notes` is derived per base and per voice count "
    "(`bases.<base>.by_voices.<n>` with the count clearing each selection asked of it) instead of nine "
    "hand-named keys about one base; the numbers under the new names are the same, and fig3's second reading "
    "under R1-figural is now a declared `also_report_under` row rather than a bespoke block. (4) A TWELFTH "
    "population joins: `accepted_2v_preludes`, which lived as a python literal in mine_b3_change_beat and so "
    "escaped this re-derivation and this metre-change census. It reproduces (19 members, 981 bars) and changes "
    "no metre -- closing the hole the last re-stage reported. `bar_clock` therefore reads 141 members and "
    "157374 notes where it read 140 and 156490; the extra member is BWV 893.1 and no other count moved."
    "\n\n"
    "2026-09-18, and the reader was cut into cohesive modules. `nvoice_corpus` is now a FACADE over sixteen "
    "siblings, each under M008's 80-statement cap, so its own opt-out marker is gone: it was claimed on 'a flat "
    "list of single-purpose functions', which a bar-clock, two selection families and a derivation engine never "
    "were. Every name kept its home and its docstring; no behaviour moved, and this artefact is unchanged by "
    "the cut."
    "\n\n"
    "2026-10-01, figure memory M1.0 (figure_memory.md sec 2.1). ADDED: two populations, `m1_pilot` (11) and "
    "`m1_carry` (41), and the family that judges them, `actuators` (every sounding actuator at a LISTED count, "
    "no texture gate; selection `every_actuator`), because the STREAMS gates refuse six of the pilot's eleven and "
    "the pilot is kept exactly. `voices` may now be a LIST, for that family only; both populations list "
    "[2, 3, 4]. Both reproduce (318 and 1662 movement bars). The criteria echo gains the family and the selection, "
    "`notes` an empty `actuators` block, and `bar_clock` reads the eleven new members too (152 movements, 162983 "
    "notes; no new anacrusis, no disagreeing note, no metre change among them). NO VALUE OF ANY EARLIER POPULATION "
    "MOVED against a run of the unchanged tree on the same corpus. Against the 2026-09-18 stage this file also "
    "carries that corpus's own drift, which the change did not cause: the 2026-09-29 build (ids moved, #0484) "
    "took the cello suites out of the preludes base (scope 102 -> 95, BWV 1006.1 and 1009-1012.1 gone from the "
    "reject lists), keyboard_lines' scope is 261 -> 260, the metre-change census reads 81 / 73 / 30 where it read "
    "83 / 75 / 32, and the criteria echo shows the populations.yaml edits committed since (#0405's reading, "
    "`m11_device_labels`).")


def _derivation_record(d: Derivation) -> dict[str, object]:
    pop = d.population
    voices = pop.voices if len(pop.voice_counts) == 1 else list(pop.voice_counts)   # as the file writes it
    return {"voices": voices, "family": pop.family, "selection": pop.selection, "cite": pop.cite,
            "bar_measure": pop.bar_measure, "design_bars": pop.design_bars, "derived_bars": d.derived_bars,
            "reproduces": d.reproduces, "members": [k.as_triple() for k in pop.members],
            "missing_from_derivation": [k.as_triple() for k in pop.members if k not in d.derived],
            "extra_in_derivation": [k.as_triple() for k in d.derived if k not in pop.members],
            "not_selected": [{"movement": v.key.as_triple(), "metre": v.metre, "live_voices": v.live_voices,
                              "reasons": list(v.reasons), **v.stats()} for v in d.not_selected]}


def _selection_record(s: sl.Selection) -> dict[str, object]:
    return {"family": s.family, "test": s.test,
            **{k: (list(v) if isinstance(v, list) else v) for k, v in sorted(s.params.items())}}


def _criteria() -> dict[str, object]:
    """The criteria this run read, ECHOED from `data/selection/`, never restated here.

    The artefact used to carry a code-side transcription of every constant under its python NAME. It now
    carries the data files' own keys and the numbers as loaded, so a threshold cannot be edited in one
    place and reported from another.
    """
    return {
        "source": [sl.FAMILIES_FILE.name, pl.POPULATIONS_FILE.name],
        "schema": [sl.SCHEMA, pl.SCHEMA],
        "roles": asdict(CRITERIA.roles),
        "families": {name: {"candidacy": f.candidacy, "reject_duplicate_sources": f.reject_duplicate_sources,
                            "reject_number_sets": list(f.reject_number_sets), "gates": dict(sorted(f.gates.items()))}
                     for name, f in CRITERIA.families.items()},
        "selections": {name: _selection_record(s) for name, s in CRITERIA.selections.items()},
        "number_sets": {name: {"reject_reason": ns.reject_reason, "staged_slice": ns.staged_slice,
                               "numbers": sorted(numbers_of(name))}
                        for name, ns in POPULATION_DATA.number_sets.items()},
        "movement_sets": {name: {"why": ms.why, "members": [k.as_triple() for k in ms.members]}
                          for name, ms in POPULATION_DATA.movement_sets.items()},
        "duplicate_sources": [[k.as_triple(), why] for k, why in DUPLICATE_SOURCES.items()],
        "bases": {name: {"kind": b.kind, "slice": b.slice_name, "staged_slice": b.staged_slice,
                         "corpus_genre": b.corpus_genre, "max_actuators": b.max_actuators,
                         "sections": list(b.sections), "scorings": list(b.scorings),
                         "min_sounding_actuators": b.min_sounding_actuators}
                  for name, b in POPULATION_DATA.bases.items()},
    }


def main(argv: Sequence[str]) -> int:
    ap = argparse.ArgumentParser(description="Re-derive the pinned N-voice populations and stage the result.")
    ap.add_argument("--db", required=True, help="canonical.db (main checkout: corpus\\canonical.db)")
    ap.add_argument("--topic", default="populations", help="data/mined/nvoice/<topic>/")
    ns = ap.parse_args(argv)
    conn = open_ro(ns.db)
    result = rederive(conn)
    derivations = result.derivations
    out = staged_dir(ns.topic)
    out.mkdir(parents=True, exist_ok=True)
    report = {"populations": {d.population.name: _derivation_record(d) for d in derivations},
              "notes": dict(result.notes), "caveats": [CAVEAT_0471], "criteria": _criteria(),
              "bar_clock": bar_clock_report(conn, POPULATIONS), "restaged": RESTAGED}
    (out / "populations.yaml").write_text(yaml.safe_dump(report, sort_keys=False, width=120), encoding="utf-8")
    write_provenance(out, conn=conn, db_path=ns.db, tool="tools/research/nvoice_corpus.py",
                     populations={p.name: p.members for p in POPULATIONS})
    for d in derivations:
        print(f"{d.population.name:16} reproduces={d.reproduces} members {len(d.population.members)} derived "
              f"{len(d.derived)} bars design {d.population.design_bars} derived {d.derived_bars}")
    return 0 if all(d.reproduces for d in derivations) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
