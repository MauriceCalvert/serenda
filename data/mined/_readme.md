# `data/mined/` — the analysis pipeline's one data home

One folder per **slice**: `data/mined/<slice>/`. A slice is a genre-coherent set of
canonical-corpus movements (`inventions` = the 15 two-part inventions, `preludes` = 96
preludes). Everything the analysis pipeline reads or writes for that slice lives in its
folder and is **committed** — a mined grammar is corpus work, not scratch, and the digests
that produced it are the same claim about the same corpus generation (operator ruling
2026-08-02; `src/analysis/io/paths.py`).

**The slices on disk** (corrected 2026-09-21, second pass: six pipeline slices are committed
and ALL SIX are now on the current corpus). `inventions` (15 movements), `preludes` (96,
`--max-actuators 4`), `duetti` (4, `--genre duet`), `sinfonias` (15, BWV 787-801),
`motion_preludes` (20 preludes named by BWV number; the `prelude` genre's `schedule_type`) and
`canon2v` (11 movements, `--genre canon --max-actuators 2`) are full device-schedule mines on
the **2026-09-21** corpus. The last two had stayed on the 2026-08-03 stamp, which is #0523's
own subject: their stored ids addressed other music after the #0461 rebuild renumbered every
movement from about 375 upward. Re-mining moved their ids and NOTHING else — every feature row,
every detected figure and device, every member's mode / bars / device path is identical, and
`piece/` and `payload/opening/` move only by ACTUATOR id. The two exceptions are recorded where
they belong: `motion_preludes/tier2/` moves in 8 of its 20 movements (the 2026-09-17 Tier-2
re-interpretation, mostly an added PAC — see the interior-cadence note under *The two rules that make
it safe* below),
and two additive schema fields arrived in the mining code between the runs (`features.json`'s
`inner_*` columns, `figure_recipes.yaml`'s `distinctiveness`). `canon2v` carries no `grammars/`,
`figure_recipes.yaml`, `cell_vocabulary.yaml` or `run.json`, and that is the ENGINE's ruling, not
an omission: phase 10's type-grammar step refuses the slice — *"2 ground devices (D.modulate,
D.trade) ... this slice is not one texture with episodes"* — so the run fails fast at phase 10b
every time, leaving phases 1-10a staged. It is **evidence only**: three Tier-3 design docs cite
its measurements and no code reads it, a legitimate state for a mined slice.
`sinfonias/` also holds `weave_grammar.yaml`, written by
`tools/mine_sinfonia_weave.py` rather than this pipeline. It is READ LIVE at compose time:
`src/weave/weave_support.GRAMMAR_PATH` loads its `support_role_identity` for the weave's
support-role rotation (#0411, `598292435`; `weaver_episode` is the caller, `tests/weave_support_test.py`
its test), so rewriting it moves every woven piece and is a #0523 hard stop, not a refresh. The
operator ruled on 2026-09-22 that it IS regenerated on the rebuilt corpus, Bob gating the pieces
before commit (`docs/Tier3_Design/algorithmic_fingerprints.md` §5.1 item 9); not yet done.
`nvoice/` is the N-voice prelude design's S0 measurement home (`docs/Tier3_Design/prelude_voices.md`
§10), one folder per topic, each with a `provenance.json` holding the corpus stamp and its populations
as (catalog, number, ordinal) triples; `nvoice/populations/` is written by `tools/nvoice_corpus.py` and records each pinned population's
re-derivation, its rejects, the bar-clock census and the criteria the run read. It is the staged
PROOF, not the pin: the authored populations and criteria are `data/selection/` (a different file,
confusingly with the same name -- see that folder's `_readme.md`), and this one is what the corpus
said about them.
A topic folder also holds its own AUTHORED inputs beside its measured outputs, and they are told apart by
being read rather than written: `preregistration.yaml` is the design's PREDICTION for that run -- the §10
S0 bands, the values §3.2/§3.5 quotes with no band, R15's E1-E5 -- read before the corpus is opened and
refused if the tool does not implement it (`tools/nvoice_preregistration.py`), so editing what the design
predicts is not a code change (#0524). `finals_census/prior_sec_3_4.yaml` is the one exception to the file
NAME and says why in its header: it is a PRIOR, a previous measurement's answer kept so the census can
state what it overturned, not a prediction and not a population. Neither belongs in `data/selection/`,
which holds which movements a measurement READS and by what criteria.
`plan_census_2v/plan_population.yaml` is the third authored kind (schema `nvoice_plan_population`): the S0 N=2 census reads PLANS, not corpus movements, so its population is a list of (genre, seed range, home key) the tool builds plans for, read by `tools/nvoice_plan_population_load.py` -- a plan list, not a movement list, so it does not belong in `data/selection/` either. That topic's other files are measured over HEAD's plan data, not the corpus, so its `provenance.json` stamps HEAD, the registration and population sha256 and an empty dirty draw path instead of a corpus stamp (`tools/census_nvoice_plans.py`).
`_corpus/` is not a slice: its corpus-wide tables have their own `_readme.md`. Beside the
pipeline's own files, other tools write into a slice folder (the full list is
§ *Tools that write into a slice folder* below), among them `tools/mine_prelude_journey.py`
(`prelude_journey.yaml`) and
`tools/mine_prelude_break.py` (`break_grammar.yaml` — per piece the two-voice contract, the
harmonic clock, the form events with their crest window, and the pooled rates; the prelude break
plan's alphabet, `docs/Tier3_Design/prelude_break_plan.md` §5.2). `tools/mine_prelude_cadence.py`
no longer exists (replaced by `mine_interior_cadence.py` at `b5c6baace`); its
`prelude_interior_cadence.yaml` is a RECORD (below).

**The prelude slice grew by six with the corpus, and the operator ruled it back.** The
2026-09-17 rebuild split the cello suites, so `--genre prelude --max-actuators 4` also
selected BWV 1007-1012 — six CELLO preludes, one instrument each, beside the 96
keyboard/lute ones. **Operator ruling 2026-09-21 (#0523): they do not enter a keyboard
prelude population**, and the exclusion is in the SLICE DESCRIPTOR
(`analysis.io.selection_source`), refusing every work the catalogue scores for a solo bowed
string (`tWork.scoring` `Vl`/`Vc`). The slice is 96 again — the same 96 works, and the 2026-09-21
re-mine confirmed it: outside BWV 873 (below) and the six removals, **every per-movement file is
byte-identical**.

BWV 1006's Preludio stays, deliberately: the catalogue files that work under section `lute`
with no scoring at all, so on the corpus's own statement it is the lute suite, not a solo
violin. If that is wrong it is wrong in `bach_catalogue.yaml`, not in a reader.

`break_grammar.yaml` and `prelude_journey.yaml` were re-mined with the rest: the exclusion is
what unblocked them, since the reason they were frozen was that regenerating them would put the
cello preludes inside their own comparator (`tools/mine_cello_prelude_arc.py` reads both as its
**keyboard reference**). **`register_frame.yaml` was NOT**, and that is a hard stop, not an
oversight: its `seam_bounds` and `apex_h_log_slope` are measured over the CORPUS-WIDE
strict-2-voice population (312 movements, 283 after the solo-string exclusion), which the
#0461 roster change and the exclusion both move — numbers that trace to neither BWV 873 nor
the prelude population, and `src/planner/register_frame_load` reads them LIVE at compose time.
Regenerating it is an ear-gated change and needs the operator. [2026-09-22: ruled — both
`{preludes,inventions}/register_frame.yaml` are regenerated on the rebuilt corpus, Bob gating the
pieces before commit (`docs/Tier3_Design/algorithmic_fingerprints.md` §5.1 item 9); not yet done.]
`prelude_interior_cadence.yaml` has no regenerator and stays a RECORD.

**`motion_preludes/break_grammar.yaml` and `motion_preludes/prelude_journey.yaml` stay on the
2026-08-03 stamp for the same reason, and the mismatch with their own folder's 2026-09-21
`provenance.json` is DELIBERATE.** `data/genres/prelude.yaml` and `toccata_prelude.yaml` declare
`schedule_type: motion_preludes`, and the engine reads both artefacts LIVE from
`data/mined/<schedule_type>/` at compose time — `composition_model.device_schedule_break` the
break grammar, `composition_model.device_schedule_spine` the journey. Rewriting either moves
every composed prelude, so it is an ear-gated act and not a refresh (operator ruling 2026-09-21:
hard-stop at each table the engine reads as a live contract). Nothing breaks meanwhile: each
carries its OWN stamp and every reader of their raw `movement:` ids checks it
(`tools/mine_half_bar_clock._members`), so a stale read fails loudly rather than addressing other
music. The same ruling is why `data/mined/_corpus/countersubject_span.yaml`, `close_shape.yaml`
and `genre_length.yaml` were not regenerated either — that folder's `_readme.md` says which and
why.

Produced whole, or not at all, by one fail-fast run:

```
tools\analyse.cmd --genre invention --name inventions
```

Twelve phases in order, from the **main checkout** (the corpus DBs are gitignored and live
only there) — or from a worktree with `--corpus <main checkout>\corpus`.

**Re-running a slice does NOT clean its folder.** The engine makes the output directory and
writes `<dir>/<id><suffix>` per CURRENT movement id; ids are assigned afresh by every corpus
build, so after a rebuild the old per-id files SURVIVE beside the new ones and phase 11 then
reads both. Delete `piece/`, `form/`, `tier2/`, `payload/` and `decorated/` before re-mining
a slice across a rebuild. (Earlier wording here — "re-running a slice overwrites its folder"
— was false at file level.)

## What each phase leaves behind

| Path | Phase | Holds |
|---|---|---|
| `provenance.json` | 6–11 | The slice as the **query** the operator named (never as the ids it resolved to), the corpus **stamp** (schema + `derivations`), and the movement ids selected. The gate that catches a stale artefact. |
| `run.json` | all | Per-phase seconds and reports — corpus layer row-counts, how many movements were selected, and every **drop** (unbarred movements, single-stream openings) with its reason. |
| `piece/<id>.txt` | 3 | Per-movement digest: surface occupancy, streams, currency mix, texture, landmarks, bar-pair recurrence. Form-agnostic. |
| `features.json` | 4 | One numeric row per movement over its opening 128 notes — key, metre, duration profile, homorhythm, imitation lag, bass step/leap, register. The table every later threshold is taken against. |
| `form/<id>.txt` | 5 | Whole-piece form digest: a 4-bar window table (currency, notes/bar, treble:bass, homorhythm, register, bass root) and the derived tonal path. Heuristic. |
| `tier2/<id>.txt` | 5b | What the **corpus states**: key areas, cadences, sections, themes, classification — each with its `method` and `confidence`. On disagreement with `form/`, this wins. |
| `detected_raw.json` | 6 | DETECT output in the discovery schema: per movement, its `figures` and `devices` with the bars each occupies (`S:1,3-5;A:8-17`), and the whole-piece `rules` that fired. Corpus-stamped. The input to phases 10 and 11. |
| `gesture_grammar.yaml` | 7 | Composer-character gesture vocabulary mined from the slice: `marginals` (melody and bass tonal/rhythmic counts), `succession` (what follows what), `conversation` (how the two voices trade), `imitation`. |
| `payload/` + `args.json` | 8 | The hand-off to the agent step. `payload/opening/<id>.note` is the first 128 notes as `.note` text; `payload/form/` and `payload/tier2/` are the two digests; `payload/feats/<id>.json` is the projected feature row. One file per movement per kind, because the AGENT that needs it opens it — a workflow is launched with `{repo_root, slice}` and derives every path from that, so nothing is transcribed into the launch (#0276). `args.json` holds the roster, the agent-phase `sample` and the feature table, and no absolute paths: those pinned this committed folder to whichever checkout wrote it. The **sample** is the subset the per-movement agent phase reads (#0277) — 15 movements by default (`--sample N`), chosen deterministically to span the slice's texture space, because that phase is one agent per movement while every phase above it is free. **This is where the deterministic engine stops.** |
| `decorated/<id>.txt` | 9 | The slice decorated bar by bar, one line per voice, each note a `PITCH:DEG:RHY:FLAGS` token (degree against the tonic, note value, chord-tone/NCT and dissonance-vs-bass flags), with the bar's harmony in the header. The file states its own legend. Phase 11 mines it. |
| `grammar.json` | 10 | The device **relation** graph: chronology (where in the piece each device sits, 0–1) and containment. |
| `grammars/<slice>.yaml` | 10 | The mined **device-schedule grammar**: a length knob `R`, START/END bigram counts over the device alphabet, per-device `span_bars` (how many bars each device runs), and `members[]` — each movement's own device path, for the fidelity dial. Composition reads `data/grammars/device_schedule/`; promoting one there is a separate, deliberate act. |
| `figure_recipes.yaml` | 11 | How each figure is **realised**: currency mix, contour, notes per run, axis interval. Only parameters free of the figure's own shape-predicate are mined. Not the live `base_recipes.yaml`. Promoted the same deliberate way as the grammar, and to the same place: it becomes the `figures:` span of `data/grammars/device_schedule/<slice>.yaml`, so one file per slice carries everything mined from that slice. |
| `figure_recipes.evidence.json` | 11 | The acceptance evidence behind those recipes — n, self-keep recall, the confusion matrix against every other figure, and global coverage. |
| `cell_vocabulary.yaml` | 12 | Each source movement's **invariant cell** — the bar figure it demonstrably TILES, as its rhythm, its modal real contour, and the scale degrees the source anchored it on — plus the exclusion ledger (a through-composed movement contributes nothing, and says so). The vocabulary a `cell_source: mined` genre draws its figure from; promoting one to `data/grammars/device_schedule/<type>_cells.yaml` is a separate, deliberate act. |
| `<kind>_result.json` | workflows | The `opening`/`form` workflow's structured return — `{coverage, taxonomy, vocab, [reuse,] verds}`, validated against `src/analysis/contract/`. The DELIVERABLE. `coverage` states how many movements the analysis actually read against how many the slice holds; there are no per-movement profiles, which never left the workflow runtime (#0277). |
| `<kind>_dossier.md` | workflows | The readable face of that result, rendered and contract-validated by `tools/analysis/dossier.py` — regenerable from the JSON at any time, and no longer written by an agent (#0277). A dossier is analysis DATA and lives here (operator ruling 2026-08-04), never under `docs/`. |

## Tools that write into a slice folder

Beside the pipeline's own twelve phases, these `tools/mine_*.py` write one file each into
`data/mined/<slice>/`. Every one takes `--slice` as an ARGUMENT and names no genre (M010),
and every one writes its head through `analysis.io.mined_report` — repo-relative path,
purpose, regenerate line, corpus stamp, population, caveats.

| File | Tool | Holds |
|---|---|---|
| `subject_length.yaml` | `mine_subject_length.py` | The subject's length by two instruments: the ONSET method (voice B's entry after voice A) with its skip reasons, and the corpus's own head-to-answer distance. `bars:` is the 4/4 frame map `brief_resolver_subject_length` draws from. |
| `entry_spacing.yaml` | `mine_entry_spacing.py` | Entry gaps in bars of the movement's own metre, both confidence populations, their histograms, the pile / link / stretch classes against that movement's subject, the piles with their journey station, and the per-work envelope. Read by `planner.development_links` (the trade-link population, as `gap - subject` in subject lengths, and the interior pile sizes) and `planner.development_ruler` (Bach's longest equal-gap run, the ruler's bound). Since the W1 layout settle nothing reads the per-work bin envelope. |
| `entry_register.yaml` | `mine_entry_register.py` | The ENTRY FLOOR: at each exact entry the LOWER voice leads, the lowest note it strikes in the first bar of its statement (or the whole subject when shorter), with the evidence rows; `lower_led_entry_floor` is their minimum -- how far Bach's bass drops for its entry below the left hand's planning floor (#0414, OD-C ruling 2026-09-23). A MEASUREMENT: #0414's pair decision read it and was reverted the same day on its follow-on faults, so no `src/` code reads it today. |
| `figure_inventory.yaml` | `mine_figure_inventory.py` | Each movement's ranked bar-figures -- rank 1 is the cell `cell_vocabulary.yaml` already carries, re-emitted and checked byte for byte each run -- and how the SECOND differs from the FIRST on RHYTHM, NOTE COUNT and CONTOUR (#0508's ruled corpus question, 2026-09-22). A MEASUREMENT, not a contract: no `src/` code reads it and none should until a build item asks for one. |
| `beat_verticals.yaml` | `mine_beat_verticals.py` | Per two-voice movement, how often the voices sound a perfect octave ON THE BEAT and by what motion they reach a second one a beat later. W4's ceiling, as a per-piece distribution. |
| `interior_cadence.yaml` | `mine_interior_cadence.py` | The interior-cadence vocabulary, RAW and after four counted hygiene passes, with the journey station of each survivor. Replaces `prelude_interior_cadence.yaml`, which was prelude-named and prelude-only. **Read at compose time** since fingerprints W3 (2026-09-23): `planner/seam_grade_draw.py` loads `cleaned.by_station` and `cleaned.per_work` of the slice a genre names in `cadence_vocabulary:`, grades each interior key seam from it, and REFUSES a table where one work holds more than half of the cleaned rows (the duetti's, BWV 803 17 of 25). A re-mine that changes it changes composed pieces. |
| `sequence_spans.yaml` | `mine_sequence_spans.py` | Sequence runs at two floors — `runs_3` reproduces the DETECT pass, `runs_2` counts the two-bar runs its floor hides — each row `[first_bar, length, step]`. |
| `panel_layout.yaml` | `mine_panel_layout.py` | The imitative development's LAYOUT facts (fingerprints W1, the layout settle): `span_runs`, each episode device's run-length histogram whose `median_low` is the grammar's `span_bars` (the population a panel's span is DRAWN from); `held_areas`, sequences per interior held key area and the classes of the runs in the opening home area (transition / under the exposition / home-only); `spread`, run starts by third of the development and the first interior area's share; and `per_work`, so every pooled number traces to its works. Read by `planner.development_panels`: the spans, plus `max(sequences_per_area)` as a key area's panel cap and `transitions_per_work_max` as the home area's. It refuses the file unless `home_only` is 0 and every `median_low` is the promoted grammar's `span_bars`; a mismatch means re-mine both from one corpus build. |
| `episode_material.yaml` | `mine_episode_material.py` | Per stated episode: which of head / tail / countersubject / free each voice quotes, whether it sits inside a sequence, the mirrored-bar count and the held-beat count with the bass's step out of each. |
| `walk_panels.yaml` | `mine_walk_panels.py` | What the PROMOTED device walk yields per length target: panels per walk, their spans, the ground residual. Reads no corpus — a property of the grammar and the walk. |
| `invention_journey.yaml` | `mine_invention_journey.py` | The key-area journey alphabet per home mode. |
| `prelude_journey.yaml` | `mine_prelude_journey.py` | The harmonic-journey vocabulary for the planned-journey spine. |
| `break_grammar.yaml` | `mine_prelude_break.py` | Per piece the two-voice contract, the harmonic clock, the form events with their crest window, and the pooled rates. |
| `register_frame.yaml` | `mine_register_frame.py` | The register-authority hull artefact (its `--slice` is a SELECTION genre, not a staged slice, and its population differs). |
| `weave_grammar.yaml` | `mine_sinfonia_weave.py` | The chop-and-weave grammar of the sinfonias. |

A file whose tool no longer exists is a RECORD, not a regenerable artefact:
`preludes/prelude_interior_cadence.yaml` is one — its tool was replaced by
`mine_interior_cadence.py`, and it is kept on the 2026-08-03 stamp because
`tools/mine_cello_prelude_arc.py` pins it as a keyboard reference. It is the pre-cello-split
census of the same 96 works the slice holds again, so the #0523 exclusion did not disturb it.

## Reading it

- **"What is this music?"** → `piece/` for the surface, `form/` for the shape over time,
  `tier2/` for what the corpus asserts about key and section.
- **"What grammar does the slice speak?"** → `grammars/<slice>.yaml` (device order),
  `figure_recipes.yaml` (device realisation), `gesture_grammar.yaml` (line character).
- **"Is this number trustworthy?"** → `figure_recipes.evidence.json` for the figure mine,
  the `confidence` on every Tier-2 value, and `run.json` for what was dropped.

## The two rules that make it safe

**Ids are corpus-generation-scoped.** `13` and `1362` are `tMovement` ids assigned by the
build, not BWV numbers. Read against a later corpus they resolve silently to different
music — which is why `provenance.json` and `detected_raw.json` carry the corpus stamp, and
why artefacts are **regenerated, never repointed**.

**The slice is the category.** One grammar per slice, named after it and corpus-stamped.
There is no classifier assigning types within a slice; sub-families are discovered, with
evidence, by the analysis workflows.

A folder also reflects the pipeline **as it stood when that slice was mined** — read
`meta.corpus.derivations` and `provenance.json` before comparing two slices. All six pipeline
slices (`inventions`, `preludes`, `duetti`, `sinfonias`, `motion_preludes`, `canon2v`) are now
stamped against the **2026-09-21** corpus, so a cross-slice comparison no longer has to check
which generation each came from. What still must never be pooled is a slice's folder with the
FOUR artefacts deliberately left behind on an older stamp — `preludes/register_frame.yaml`,
`preludes/prelude_interior_cadence.yaml`, `motion_preludes/break_grammar.yaml` and
`motion_preludes/prelude_journey.yaml` (`inventions/register_frame.yaml` and the two
`walk_panels.yaml` likewise, the latter dated by the PROMOTED grammar rather than by a corpus
read), and `sinfonias/weave_grammar.yaml`, which spells its stamp `corpus_stamp:` rather than
`corpus:` and is therefore missed by a sweep that greps only the latter. A ROSTER change
reassigns movement ids, and a re-interpretation changes what the Tier-2 detectors state: the
clearest instance is the prelude interior cadences, where the same 96 works carry 338 stated rows
on the 2026-08-03 corpus and 462 on the 2026-09-17 one, the additions almost all PAC
(`docs/Tier3_Design/algorithmic_fingerprints.md` §3). That is the same re-interpretation that
moved `motion_preludes/tier2/` in 8 of 20 movements when it was re-mined.

**A STALE STAMP IS NOT A STALE ID — check which change happened before re-mining anything**
(measured 2026-09-21, #0523). The stamp is deliberately conservative: it puts `ran_at` in the
identity and so refuses *any* rebuild, because it cannot tell a roster change from a re-run.
The two are not the same event, and only one moves ids.

| change | effect on ids | measured |
|---|---|---|
| ROSTER change (2026-08-03 → 2026-09-17, the cello split loaded 42 movements) | every id above ~375 moved by +37 | `motion_preludes/break_grammar.yaml`'s 20 staged ids: **16 now address a different WORK** (BWV 245 chorales, BWV 1016/1019 violin sonatas, BWV 815/830/831 dances) and the other 4 a NON-PREFERRED row of the right work — so all 20 are wrong |
| SAME-ROSTER rebuild (2026-09-17 → 2026-09-21; 1823 files, byte-identical) | none | **598 of 598** staged ids re-selected to the same id: all 592 across the twelve `nvoice/` slices, plus `cello_preludes/`'s six (BWV 1007-1012) and its BWV 1006 comparator (id 770, which the 2026-09-21 `preludes/` slice independently also gives) |

So `cello_preludes/` and every `nvoice/` topic read STALE against today's DB while their ids
are in fact correct. **Do not re-mine them on stamp evidence alone** — that would spend the
N-voice workstream's corpus half to change nothing.

**`cello_preludes/checker_calibration.yaml` IS owed a re-mine, and the cello campaign owns it** —
not on stamp evidence: it is stale against the CHECKER (violin V1 decision (i), 2026-09-23, under the
operator's delegation; `docs/Tier3_Design/violin_prelude.md` §11.8 and §11.13, `cello_prelude.md`
S8.6). It predates #0491 (`dead_repeat`, `unseated_repeat`), W4 (`beat_octaves`, the vocabulary
partition), `final_sonority` and P1 (`checker/repetition_pedal.py`), so it still records 1007/1 bar 31
and 1009/1 bar 45 as `literal_repeat` errors that the checker no longer reports. Its tool
(`tools/mine_cello_prelude_checkcal.py`) refuses today, because `chains.yaml` and `arc.yaml` carry the
2026-09-17 stamp, and re-mining those two moves the cello's notes: their leaves are promoted verbatim
into `data/grammars/cello_prelude/` (R7), which composition reads, so it is an ear-gated change. The
Stage-0 source swap (`violin_prelude.md` §5.7) changes the cello sources from 2 actuators to 1, so
**re-mine the whole `cello_preludes/` chain once, after the swap, and then the calibration**. The tool
already passes the cello's open strings to the checker, so that re-mine carries P1. The chain is
already MIXED: `strands.yaml` was re-mined on the 2026-09-21 DB at `df2703ed4` (#0491's band
re-derivation) while the promoted grammar stays on the 2026-09-17 stamp, so
`tests/analysis/cello_prelude_grammar_test.py::check_every_cited_mine_carries_the_promoted_corpus_stamp`
is red on the violin worktree's base `0b44d4f20` and on master (measured 2026-09-23, both trees'
`cello_preludes/` and grammar identical); the same whole-chain re-mine and re-promotion closes it.

Earlier wording here said "all five are stamped against the 2026-08-03 corpus", then "four
slices ... 2026-09-17"; the 2026-09-18 and 2026-09-21 re-mines are what made each false in turn.
