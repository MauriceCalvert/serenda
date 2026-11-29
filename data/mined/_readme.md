# `data/mined/` — the analysis pipeline's one data home

One folder per **slice**: `data/mined/<slice>/`. A slice is a genre-coherent set of
canonical-corpus movements (`inventions` = the 15 two-part inventions, `preludes` = 95
preludes). Everything the analysis pipeline reads or writes for that slice lives in its
folder and is **committed** — a mined grammar is corpus work, not scratch, and the digests
that produced it are the same claim about the same corpus generation (operator ruling
2026-08-02; `src/analysis/io/paths.py`).

**The slices on disk** (corrected 2026-09-23, Stage 0 of the solo-violin plan: six pipeline
slices are committed and ALL SIX were re-mined on the Stage-0 corpus, whose build renumbered every
movement -- see *The 2026-09-23 re-mine* below). `inventions` (15 movements), `preludes` (95,
`--max-actuators 4`), `duetti` (4, `--genre duet`), `sinfonias` (15, BWV 787-801),
`motion_preludes` (20 preludes named by BWV number; the `prelude` genre's `schedule_type`) and
`canon2v` (11 movements, `--genre canon --max-actuators 2`) are full device-schedule mines on
the **2026-09-23** corpus, RE-STAMPED on the **2026-09-29** one (the WTC-II-keys rebuild, a
same-roster build: every value and every id is the 2026-09-23 mine's, only the stamp moved -- see
*The 2026-09-29 re-mine* below). At the 2026-09-21 re-mine before it, the last two came off the
2026-08-03 stamp, which is #0523's own subject: their stored ids addressed other music after the
#0461 rebuild renumbered every movement from about 375 upward. Re-mining moved their ids and
NOTHING else — every feature row, every detected figure and device, every member's mode / bars /
device path is identical, and `piece/` and `payload/opening/` move only by ACTUATOR id.
The two exceptions are recorded where they belong: `motion_preludes/tier2/` moves in 8 of its
20 movements (the 2026-09-17 Tier-2 re-interpretation, mostly an added PAC — see the
interior-cadence note under *The two rules that make it safe* below),
and two additive schema fields arrived in the mining code between the runs (`features.json`'s
`inner_*` columns, `figure_recipes.yaml`'s `distinctiveness`). `canon2v` carries no `grammars/`,
`figure_recipes.yaml`, `cell_vocabulary.yaml` or `run.json`, and that is the ENGINE's ruling, not
an omission: phase 10's type-grammar step refuses the slice — *"2 ground devices (D.modulate,
D.trade) ... this slice is not one texture with episodes"* — so the run fails fast at phase 10b
every time, leaving phases 1-10a staged. It is **evidence only**: three Tier-3 design docs cite
its measurements and no code reads it, a legitimate state for a mined slice.
`sinfonias/` also holds `weave_grammar.yaml`, written by
`tools/research/mine_sinfonia_weave.py` rather than this pipeline. It is READ LIVE at compose time:
`src/weave/weave_support.GRAMMAR_PATH` loads its `support_role_identity` for the weave's
support-role rotation (#0411, `598292435`; `weaver_episode` is the caller, `tests/weave_support_test.py`
its test), so rewriting it moves every woven piece and is a #0523 hard stop, not a refresh. The
operator ruled on 2026-09-22 that it IS regenerated on the rebuilt corpus, Bob gating the pieces
before commit (`docs/Tier3_Design/algorithmic_fingerprints.md` §5.1 item 9); not yet done.
`nvoice/weave_support_4v/` (`tools/research/mine_weave_support_4v.py`) is the FOUR-part counterpart of that read, also
READ LIVE: `weave_support.GRAMMAR_4V_PATH` loads its `support_pair_identity` (which pair of soprano, alto, tenor,
bass holds while two weave, over `trusted4`) for a four-part weave's episodes; regenerating it moves every 4-part
woven piece. Its tool refuses to write unless its read reproduces the sinfonias' `support_role_identity`.
`nvoice/episode_sequences/` (`tools/research/mine_episode_sequences.py`, 2026-10-03) counts J. S. Bach's SEQUENCE RUNS (>= 3 units of
one constant folded root step, bar and half bar, tHarmony) in the organ trio sonatas, the trio sonatas and the four-voice
WTC fugues, with how often consecutive runs share a step; READ LIVE by `planner.episode_sequence_draw` (the woven genres'
`episode_sequences`), so regenerating it moves every fugue4, organ trio and trio sonata.
`woven/journey_transitions.yaml` (`tools/research/mine_journey_transitions.py`, 2026-10-06) counts J. S. Bach's key-area
TRANSITIONS (`tKeyArea`, run-collapsed, as Roman numerals of the home key) per home mode over the woven genres' kin
(preferred sinfonias, fugues and trios of 3-4 actuators); READ LIVE by `imitative.imitative_journey_order` to order a
woven piece's development route (plan_fidelity_spec.md S30), so regenerating it moves every fugue4, organ trio and
trio sonata.
`nvoice/` is the N-voice prelude design's S0 measurement home (`docs/Tier3_Design/prelude_voices.md`
§10), one folder per topic, each with a `provenance.json` holding the corpus stamp and its populations
as (catalog, number, ordinal) triples; `nvoice/populations/` is written by `tools/research/nvoice_corpus.py` and records each pinned population's
re-derivation, its rejects, the bar-clock census and the criteria the run read. `nvoice/parts_census/` is the parts
census (`tools/research/nvoice_parts_census.py`), and `nvoice/part_kinds_calibration/calibration.yaml` the Bach calibration of
the checker's two part kinds, `part_fusion` and `part_collision`, on that census's clock and part map
(`tools/research/nvoice_part_kinds_calibration.py`; `docs/Tier3_Design/checker_bach_calibration.md`, the K9d head note): its
provenance is `nvoice_code_state.code_state` (HEAD plus every uncommitted file the run read), the corpus folder and
its DB stamps, the part map's sha256, and the definitions and bounds it applied, each with its source file. It is the staged
PROOF, not the pin: the authored populations and criteria are `data/selection/` (a different file,
confusingly with the same name -- see that folder's `_readme.md`), and this one is what the corpus
said about them.
A topic folder also holds its own AUTHORED inputs beside its measured outputs, and they are told apart by
being read rather than written: `preregistration.yaml` is the design's PREDICTION for that run -- the §10
S0 bands, the values §3.2/§3.5 quotes with no band, R15's E1-E5 -- read before the corpus is opened and
refused if the tool does not implement it (`tools/research/nvoice_preregistration.py`), so editing what the design
predicts is not a code change (#0524). `finals_census/prior_sec_3_4.yaml` is the one exception to the file
NAME and says why in its header: it is a PRIOR, a previous measurement's answer kept so the census can
state what it overturned, not a prediction and not a population. Neither belongs in `data/selection/`,
which holds which movements a measurement READS and by what criteria.
`texture_2v/`, `texture_3v/` and `companion_profile/` also stage the PLAN READINGS S2 draws from (re-staged
2026-09-25, prelude_voices.md §10 S0), each beside the measured table it re-reads and never in its place: a
`plan_vocabulary` block (the table over the outcomes a plan's options hold, every other outcome excluded and
counted -- `tools/research/texture_grammar_stats.py`) in `secondary_roles` and `arcs`, and the C-only density bands as a
table of their own, `density_plan_vocabulary.yaml`, beside `density.yaml`; a `plan_options` block in every
`articulation_*` file (legal positions and C or H voices only, over attack/tie, an R' voice's rows excluded and
counted, with the legal-only hold exchange rooted at its tie_legal level); `trading_rates` / `trading_rates_outer`
in `clock.yaml`; the new `downbeat_attack_all_voice_strict.yaml`; and in `companion_profile.yaml`, R10's pool's
secondary-C profile and per-piece densities in its `floor_units` candidate block, with `verdicts['4/4'].ruled`
pointing to it (the one metre R10(a) ruled).
`s1_1a_arch/` is S1.1a's DARK REPORTER (`tools/research/nvoice_s1_1a_reporter.py`, prelude_voices.md §10 S1.1a): per prelude_arch
seed of the census population, its legacy plan and its plan with `register_slice: preludes` overlaid, both composed in
process and joined per bar (the legacy seat, the DP seat, the lane, the new seat and its move class, the walk / figure /
pedal notes changed), with the gate, the ladder rungs and the staff homes per seed. Measured over HEAD's plans and
renders, stamped like `plan_census_2v/` (HEAD, the dirty draw path); the prediction S1.1a's build is confirmed against.
A pre-S1.1a measurement: once S1.1a landed (the genre declares the slice) the reporter refuses at its own preconditions,
so the topic is reproduced at the commit its provenance names.
`s1_3_seat/` is S1.3's DARK REPORTER (`tools/research/nvoice_s1_3_reporter.py`, prelude_voices.md §10 S1.3): per plan of the census
population, HEAD's own register chain solved four ways -- HEAD; S13, HEAD's own walk candidates with the A1 clearance
hook (`src/planner/register_principal_clearance.py`, wired at S1.3's B1, since when the reporter refuses at its
precondition and is reproduced at `0b3bb9343`); and two DIAGNOSTICS of the rejected
widening, the walk on the render's compass set with the apex hook alone (SET) and with A1 too (SET13) -- each followed
by the later windows, the ledger and the report-only validator. `seat_solve.yaml` holds one row per spun chord window
(the runner root, HEAD's lane and render seat, the S13 lane and its move class, the parity checks, whether HEAD's set
has no A1-clearing seat where the render set has one, the SET and SET13 seats), the per-plan summaries (refusals,
violations, ladder entries, the close's body floor, per solve) and the totals, with the cross-check against
census (i) (`plan_census_2v/seat_clearance.yaml`, whose sha256 the provenance stamps beside the population's and the
registration's). Stamped like `plan_census_2v/` (HEAD, an empty dirty draw path). A pre-S1.3 measurement: once B1
wires A1 into the walk spans the reporter refuses at its own precondition, so the topic is reproduced at the commit its
provenance names.
`s1_4_solo/` is S1.4's DARK REPORTER (`tools/research/nvoice_s1_4_reporter.py`, prelude_voices.md §10 S1.4): per plan of the census
population, HEAD's own register chain solved three ways -- HEAD; S14, each T walk bar (a D.solo span's non-runner, its
texture seat role T) replaced by production's voiceless tacet node (`register_script_costs.tacet_nodes`); and the
GAPLESS diagnostic, those bars deleted -- each followed by the later windows, the ledger, the report-only validator and
the presence rule (`src/planner/register_presence.py`). A BLOCK is a maximal run of T bars resting one voice; its
WALK RUN is HEAD's spans before it, taken back along the DP chain from the block's first T walk while each shares a
voice with the span after it, and never into an earlier block -- the only spans before a block the DP's seam edge lets
S14 move. It follows the chain, not the bar numbers, so the walk either side of a mid-piece cadence (which has no
span) is one run. A bar AFTER a block moves only where the chain's next span shares the block's T voice (the T voice
walking on after the solo); such a move is outside every walk run -- a hard stop, since S1.4's prediction rests on each
block being the chain's tail or followed by another voice's walk -- unless it lies in a later block's walk run.
`solo_solve.yaml` holds one row per (voice, bar, window) HEAD or S14 scripts on a plan with a T seat (both lanes,
whether it moved, whether it is `reseated` -- moved and still scripted in S14, a lane re-seated rather than voided,
its sound left to the render -- in a block, in the walk run or outside every one), the per-plan summaries (the blocks
and walk runs, moves per class, per solve the violations, `reentry` rows, the script regime's ladder entry and the
presence faults, `gapless_equal`, the gather's bar, the tacet-to-sounding boundaries, the close's body floor and its
final's `floor_walk` flag) and the totals, with the cross-checks against census (iii) (`plan_census_2v/solo.yaml`: the
blocks, HEAD's seats inside and before each, and a re-entry exactly where the block's `after_reason` names a span
after it) and census (i) (the T spun windows per plan, as census (i)'s own DP pool counts its rows flagged `solo` --
the census as staged before S1.4 B3, which dropped the flag and the pools' `solo` blocks), both sha256s stamped
beside the population's and the registration's. Stamped like `plan_census_2v/` (HEAD, an empty dirty draw path). A
pre-S1.4 measurement: since S1.4's B3 asserts presence in the register step the reporter refuses at its own
precondition, before it reads a census artefact, so the topic is reproduced at the commit its provenance names.
`s1_5a_companion/` (S1.5a's dark reporter) and `s1_5b_seam/` (S1.5b's dark seam reporter) were DELETED at the parts core's M1 with their tools (`docs/Tier3_Design/figure_memory.md` §6, C9: "either we address or delete"): the companion thread they measured is replaced by the line plan, and their numbers stand in `prelude_voices.md` §10 with their commit pins (`aaffec60b`, `4892475d6`); git keeps the files. The pedal-seam census lives on as a column of the figure-memory reporter (`tools/research/figure_memory_report.py`).
`s2_clock/` is S2.1's N=3 CLOCK MEASUREMENT (`tools/research/nvoice_s2_clock.py`; the S2 build plan's S2.1, prelude_voices.md §4.4), taken before any clock code: its `preregistration.yaml`, authored first and pinned by sha256 in the provenance, names the population (S0 (v)'s prelude seeds, read off `plan_census_2v/`'s population as a proxy for prelude3's blocks), the N=3 law (ratio 1.60, key 7, halving None, each asserted against `texture_3v/clock.yaml` and the law's key), the two readings (`trading_rates_outer` decides, `trading_rates` beside) and the decision. `clock_n3.yaml` holds, per seed, HEAD's trade blocks proved against the plan and re-rolled under that law at every P (both R6 scopes), the one draw per piece on salt 739 and each draw's P by realised-rate matching (map b) and by nominal inversion (map a), a tie taken on the drawn rate's exact decimal; its summary counts, per reading, the seeds realisable in band, each map's draws in band, the zero draws that land on a P realising no owner change, and the realised medians by P with the seeds each is over; `predictions.yaml` holds the registered decision. A seed whose contract never trades is refused (census (v)'s `sweep`). A 0.0 Bach rate is admitted (rates on [0, 1]) and named `no_outer_owner_change` -- the drawn Bach rate's case, not the realised schedule's. Stamped like `plan_census_2v/` (HEAD, an empty dirty draw path), with the census topic left out of the data scan: the plan chain never reads it, and the population file it reads is pinned by sha256.
`metric_regions/` is the N-voice parts lane's M3.0 (`tools/research/mine_metric_regions.py`, `output/nvoice_parts/m3/design.md` §2, the imitative seats' Bach context): Bach only, no compose. Its `preregistration.yaml` (schema `metric_regions`, version 1, read whole before canonical.db is opened) names the three populations (`m3_inventions`, `m3_duetti`, `m3_sinfonias`, the `actuators` family in `data/selection/populations.yaml`), F2's registered expectation, F3's STOP reproduction -- the metric CLASS (`metric_members`) and KIND (`check_movement`) per work on all 32 measured movements, and the two refusals (BWV 779 a double stop, BWV 801 9/16), a miss stopping the run with nothing written -- and F4's decision table (a share ≥ 2/3 reads, ≤ 1/3 the converse). Artefacts, each `{summary, rows}`: `regions.yaml` (F1, the class and the kind by region -- statement > seam > joint > run > rest -- under both statement series, `exact` and `all`, per slice and pooled), `statements.yaml` (F2), `reproduction.yaml` (F3), `joints.yaml` (F4, per run joint: restatement per voice, the head vertical per pair, members on the joint, the running figure's voice; T1-T3); then `provenance.json` LAST. Runs are computed live (`sequence_runs` over `parse(decorate(...))`); the read is `tools/research/metric_regions_read.py`. Context, never a target or a cost.

`figure_memory/` is figure memory's M1.0 (`tools/research/mine_figure_memory.py`, `docs/Tier3_Design/figure_memory.md` §2.1): one miner run over the corpus, Bach only, committed before any M1.1 code -- no `src/` change, no compose. Its `preregistration.yaml` (schema `figure_memory`, version 1, read whole by `tools/research/figure_memory_registration.py` before canonical.db is opened) registers, per item F1-F8, the populations it reads by role, each population reading's refusals (`metre_change`, `double_stop`, counted by the shared reader `tools/research/figure_memory_corpus.py`, never silent), F1's carry-regime rule (pattern iff shape carried in ≥ .20 of bar pairs, ±.05 unclassified), the priors the run must REPRODUCE (F1 on `m1_pilot`: the pilot probe's 11 rows; F4 on prel2fig: the beat-parallels archive's 2,599 weak attacks, 24.6% dissonant, 16.1% perfect, 384 held, 130 held unresolved) -- a mismatch stops the run and writes nothing -- F3's decision rule (the carry across gaps stands iff Bach's own-hand median is below his outgoing-hand median) and the context priors quoted with no band (F2, F5, F7). One `{summary, rows}` artefact per item -- `carry.yaml`, `opening.yaml`, `hand_carry.yaml`, `weak_attacks.yaml`, `perfect_family.yaml`, `voicing.yaml`, `echo.yaml`, `rub.yaml`, each from its own module `tools/figure_memory_f<N>_<item>.py` -- then `provenance.json` LAST: the corpus stamp, each population read as catalogue triples with its refusal counts, the registration's sha256 (as git stores it), `nvoice_code_state.code_state`, and each item's definitions with their source files and its checks. None of these numbers is a target (a corpus gap is a diagnostic, never the work item); an item's "ours" side is the figure-memory reporter's (`tools/research/figure_memory_report.py`), through the same module. Its two populations, `m1_pilot` and `m1_carry`, are `data/selection/populations.yaml`'s, judged by the `actuators` family.
`plan_census_2v/plan_population.yaml` is the third authored kind (schema `nvoice_plan_population`): the S0 N=2 census reads PLANS, not corpus movements, so its population is a list of (genre, seed range, home key) the tool builds plans for, read by `tools/research/nvoice_plan_population_load.py` -- a plan list, not a movement list, so it does not belong in `data/selection/` either. That topic's other files are measured over HEAD's plan data, not the corpus, so its `provenance.json` stamps HEAD, the registration and population sha256 and an empty dirty draw path instead of a corpus stamp (`tools/research/census_nvoice_plans.py`). Every nvoice plan provenance pin (the census's, the S1 reporters' and S2.1's) is the digest of the file AS GIT STORES IT, CRLF read as LF (`nvoice_reporter_shell.file_sha256`, the corpus build's `text_digest_of` rule), so a pin reproduces on every checkout; a pin staged before 2026-09-25 may be the raw digest of a CRLF working copy, and moves once on its next re-stage.
`preludes_3v/` is not a pipeline slice either: it is the PRODUCTION home of the N-voice prelude design's promoted 3-voice artefacts (`docs/Tier3_Design/prelude_voices.md` §4.3, the S2 build). Today only the S0 census tools read it (`tools/research/census_nvoice_seats.py`, `tools/research/nvoice_finals_census.py`), so no composed piece moves with it; once keyboard N=3 is built (the parts core's KB3, which draws its middle row as the middle part's own `artefact_row` home; the frame draw refuses a 3-row artefact until then) it is read at plan time, and from then a re-mine that moves a value moves a plan. It holds one file so far, `register_frame.yaml`: the fig13 register frame, measured by corpus rank and keyed by ROW name (`schema: rows`, `rows: [upper, middle, lower]`, the ranks top, mid and bass written under their rows since the parts core's K7, values unchanged; `docs/Tier3_Design/nvoice_parts.md` §10.6 item 70; population 13 under the Q4 `floor_exception`), promoted at S2.2 from `nvoice/frame_ranks_3v/` -- moved, not copied (L017) -- and read only through `src/planner/register_frame_load` (`load_register_frame(slice_name="preludes_3v")`), the loader its S0 reader retired into. Since the parts core's K8 it carries the row schema ONLY: the S2 rank fields it carried until then (each movement's metre, runner-state bars and homes and phi, each row's bar-median home and reach, the outer gap, the rank floors) were split mechanically, every value unchanged, into the staged `nvoice/frame_ranks_3v/register_frame_ranks.yaml` (table below; `nvoice_parts.md` §10.6 items 77-78), which production never reads. It is regenerated, never hand-edited: `tools/research/mine_register_frame_ranks.py --voices 3` writes it here, its header naming that loader and R7 ruled (b), and the staged rank-field file from the same run, while the run's report, preregistration and provenance stay in `nvoice/frame_ranks_3v/` (the provenance's `artefact` names this file). Stamped on the live corpus (2026-09-23 build); movements are catalogue triples, never ids (#0484).
`_corpus/` is not a slice: its corpus-wide tables have their own `_readme.md`. Two of them joined
the live mined files on 2026-09-29 (`docs/Tier3_Design/subject_quality_first.md` P2-P4), both written
by `tools/research/mine_subject_openings.py`: `_corpus/subject_heads.yaml` is read live by
`counterpoint/subject_heads_library.py`, whose `library_prior` orders every subject-library sweep
frame (a re-mine that moves a class share re-orders the library), and each head row records where
Bach STARTED it in its bar (`start`), so the library draws rhythms only from heads started on a beat;
`_corpus/subject_spin.yaml` is loaded and checked by `counterpoint/spin_table.py`, and its `endings`
and `close` sections (Bach's subject endings by opening degree, operator ruling E1, and how he reaches
his last note, addendum A5) by `counterpoint/subject_endings.py`. Since 2026-09-30 the library subject
composer (`counterpoint/subject_library_compose.py`, P5/P6 and the addendum) reads both tables: its heads
and class quota, its operation chain and its close, so a re-mine that moves either moves every subject the
next sweep composes. Beside the
pipeline's own files, other tools write into a slice folder (the full list is
§ *Tools that write into a slice folder* below), among them `tools/research/mine_prelude_journey.py`
(`prelude_journey.yaml`) and
`tools/research/mine_prelude_break.py` (`break_grammar.yaml` — per piece the two-voice contract, the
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

BWV 1006's Preludio stayed, deliberately, while the catalogue filed that work under section
`lute` with no scoring: on the corpus's own statement it was the lute suite, not a solo violin.
It was wrong in `bach_catalogue.yaml` and was fixed there — operator ruling 2026-09-23 (Q7,
*"fix it; accept the moves"*): BWV 1006 is Partita No. 3 for violin, scored `Vl`. The 2026-09-23
re-mine therefore dropped 1006/1 (movement 770 in the 2026-09-21 files) and the slice is **95**;
its owners judge the moved numbers. What moved with it is listed under *The 2026-09-23 re-mine*.

`break_grammar.yaml` and `prelude_journey.yaml` were re-mined with the rest: the exclusion is
what unblocked them, since the reason they were frozen was that regenerating them would put the
cello preludes inside their own comparator (`tools/research/mine_cello_prelude_arc.py` reads both as its
**keyboard reference**). **`register_frame.yaml` was NOT**, and that is a hard stop, not an
oversight: its `seam_bounds` and `apex_h_log_slope` are measured over the CORPUS-WIDE
strict-2-voice population (312 movements, 283 after the solo-string exclusion, 282 since BWV 1006
is scored `Vl`), which the #0461 roster change and the exclusion both move — numbers that trace
to neither BWV 873 nor the prelude population, and `src/planner/register_frame_load` reads them LIVE at compose time.
Regenerating it is an ear-gated change and needs the operator. [2026-09-22: ruled — both
`{preludes,inventions}/register_frame.yaml` are regenerated on the rebuilt corpus, Bob gating the
pieces before commit (`docs/Tier3_Design/algorithmic_fingerprints.md` §5.1 item 9); not yet done.]
`prelude_interior_cadence.yaml` has no regenerator and stays a RECORD.

**`motion_preludes/break_grammar.yaml` and `motion_preludes/prelude_journey.yaml` stay on the
2026-08-03 stamp for the same reason, and the mismatch with their own folder's 2026-09-23
`provenance.json` is DELIBERATE.** `data/genres/prelude.yaml` and `toccata_prelude.yaml` declare
`schedule_type: motion_preludes`, and the engine reads both artefacts LIVE from
`data/mined/<schedule_type>/` at compose time — `composition_model.device_schedule_break` the
break grammar, `composition_model.device_schedule_spine` the journey. Rewriting either moves
every composed prelude, so it is an ear-gated act and not a refresh (operator ruling 2026-09-21:
hard-stop at each table the engine reads as a live contract). Nothing breaks meanwhile: each
carries its OWN stamp and every reader of their raw `movement:` ids checks it
(`tools/research/mine_half_bar_clock._members`), so a stale read fails loudly rather than addressing other
music. The same ruling is why `data/mined/_corpus/countersubject_span.yaml`, `close_shape.yaml`
and `genre_length.yaml` were not regenerated either — that folder's `_readme.md` says which and
why.

**`motion_preludes/swell_corun.yaml`** (A3b.0, `tools/research/mine_swell_corun.py`) is a RECORD beside the break grammar,
not a pipeline artefact: per member that draws a swell, what the swell is made of -- its `mechanism` (`ornament`,
`figure_fill`, `co_run` or `none`, tested in that order), the `figure_stream` and the `second_stream` (actuator
ordinals), the running unit, and for a co-run its per-bar `bar_classes` (B both run, F the figure runs, C the second
runs), `shared_union` per bar, `relation` (with / against the figure's travel), `sign` and both travels. Read by
catalogue number and movement ordinal 1 on the current corpus (the grammar's own `movement:` ids are stale, above),
so it carries no stale id. The rules are the tool's docstring.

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
| `<kind>_result.json` | workflows | The `opening`/`form` workflow's structured return — `{coverage, taxonomy, vocab, [reuse,] verds}`, validated against `src/analysis/contract/`. The DELIVERABLE. `coverage` states how many movements the analysis actually read against how many the slice holds. The return omits per-movement profiles to bound payload size (#0277). |
| `profiles/<kind>/<id>.json` | local workflows | One validated agent profile per sampled movement, saved with its catalogue address and input fingerprint. `--resume` reuses matching profiles. |
| `<kind>_dossier.md` | workflows | The readable face of that result, rendered and contract-validated by `tools/analysis/dossier.py` — regenerable from the JSON at any time, and no longer written by an agent (#0277). A dossier is analysis DATA and lives here (operator ruling 2026-08-04), never under `docs/`. |

## Tools that write into a slice folder

(Outside the pipeline and its `mine_*.py` family: `chaconne/source_fingerprint.yaml` is written by
`tools/corpus/mine_source_fingerprint.py`, hashed runs of the study source's top line for the `source_copy` gate,
no notes. Its slice is the grammar slice that names it, `data/grammars/chaconne/similarity.yaml`;
`docs/Tier3_Design/chaconne/_readme.md` §8.10.)

Beside the pipeline's own twelve phases, these `tools/mine_*.py` write one file each into
`data/mined/<slice>/`. Every one but the last row takes `--slice` as an ARGUMENT and names no genre (M010),
and every one stamps its corpus through `analysis.io.corpus_provenance` (`stamp_of`). Most write their head
through `analysis.io.mined_report` — repo-relative path, purpose, regenerate line, corpus stamp, population,
caveats. Six write their own head beside that stamp: `mine_entry_spacing.py`, `mine_interior_cadence.py`,
`mine_prelude_journey.py`, `mine_prelude_break.py`, `mine_register_frame.py` and `mine_sinfonia_weave.py`. The exception to the
`--slice` rule is `mine_register_frame_ranks.py`: its slice is not an argument but the production home of a
PROMOTED artefact, `SLICE_3V` = `preludes_3v`, and its header is its own (it names the production loader and the
R7 ruling). Since the parts core's K8 the same run also writes the staged rank fields beside its report
(`nvoice/frame_ranks_3v/register_frame_ranks.yaml`, its own header naming the tools-side reader).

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
| `entry_seam.yaml` | `mine_entry_seam.py` | Every ENTRY SEAM (a `tTheme` episode row ending where an entry row begins): each voice's move into the entry, classed by the entry-seam law's own classifier (`counterpoint.entry_seam_law.join_move`, spelled in the arrival's `tKeyArea` key), and the pairs attacking together at the join judged for parallel perfects; pooled by population (`exact`, `all`) and, for `exact`, by kind (the episode's last bar in a detected sequence or not). The MEASUREMENT behind the law (fingerprints W1 S4.7c); no `src/` code reads it -- the law is categorical, and this file is its evidence. Mined for `inventions`, `duetti` and `sinfonias` (the control). |
| `walk_panels.yaml` | `mine_walk_panels.py` | What the PROMOTED device walk yields per length target: panels per walk, their spans, the ground residual. Reads no corpus — a property of the grammar and the walk. |
| `invention_journey.yaml` | `mine_invention_journey.py` | The key-area journey alphabet per home mode. |
| `prelude_journey.yaml` | `mine_prelude_journey.py` | The harmonic-journey vocabulary for the planned-journey spine. |
| `break_grammar.yaml` | `mine_prelude_break.py` | Per piece the two-voice contract, the harmonic clock, the form events with their crest window, and the pooled rates. |
| `register_frame.yaml` | `mine_register_frame.py` | The register-authority hull artefact (its `--slice` is a SELECTION genre, not a staged slice, and its population differs). |
| `weave_grammar.yaml` | `mine_sinfonia_weave.py` | The chop-and-weave grammar of the sinfonias. |
| `scarlatti_binary/binary_plan.yaml` | `mine_binary_plan.py` | The BINARY PLAN (scarlatti_genre.md S2.6): over the 68 sonatas of `scarlatti.db` with a double bar, every first-half fraction, and per mode each medial's count (`V`, `v`, `bIII`, `half`, `home`), how often the second half reopens in it, and the settle and regain samples -- read from the experts' LOCAL keys and the repeat map (given facts, so no Tier-2 currency gate). Reads `--db` (default `corpus/scarlatti.db`), takes no `--slice`, writes its own head beside the corpus stamp. **Read at compose time** by `planner.binary_plan` for a genre naming `plan_models: scarlatti_binary` (the `scarlatti` genre): a re-mine changes composed pieces. |
| `scarlatti_binary/figure_plan.yaml` | `mine_keyboard_texture.py` | The FIGURE PLAN (scarlatti_genre.md S2.7): per metre, over the sonatas of `scarlatti.db` in one metre throughout, the right hand's bar-pair tiers against the bar before (exact, transposed, diatonic, contour, rhythm, new), the restatement chain (restated after a restatement / after anything else), the shifts in diatonic steps, how a non-restating bar's figure recurs and keeps its rhythm, and every downbeat-opening dyadic bar cell with its count -- read from the upper staff's top line; and `lower_part`: the lower staff's bar cells and how often a bar keeps the bar before's rhythm. Reads `--db` (default `corpus/scarlatti.db`); `--contrast` prints Bach's inventions and WTC preludes instead (S2.7's contrast). **Read at compose time** by `planner.figure_plan` for the `scarlatti` genre (its surface sings a head): a re-mine changes composed pieces. |
| `scarlatti_binary/grip_plan.yaml` | `mine_keyboard_texture.py --grips-out` | The GRIP PLAN (scarlatti_genre.md S2.8; `docs/Tier3_Design/scarlatti_grips/design.md` S6.3): per metre whose grip eligibility is measured (3/8: the 8th grid, 8th-or-longer values; `eligible`), each hand's LOCKSTEP chords (two or more pitches, one release, within 12 semitones; the right hand's only where the lower staff sounds) -- one anonymous row per chord-using sonata (operator ruling R3: rate >= 0.05 per eligible onset in that hand; the rest counted in `rows_excluded`) carrying its chain length and stay / enter trials (and, upper, its passages' classes); the per-signature `subsets` of gripped onsets (every figure-plan cell of the metre has an entry, asserted at the mine); upper `restate`, `class_kept`, `interval_by_role`; lower `class_kept`, `shape_by_band`, then (G3d.2, `scarlatti_grips/design_g3d2.md` S7, appended so no earlier line moved) `shape_by_role_band` (the same grips by the bass's role in the expert label), `class_keep` (per class, consecutive built-shape grip pairs from it / kept / into it), and, aligned with `rows`, `rows_longest` (each row's longest passage) and `rows_restrike` (each row's bars striking >= 2 grips and those on one bass; `[0, 0]` = none measured). Written in the SAME run as `figure_plan.yaml`, which it leaves byte-identical. **Read at compose time** by `planner.grip_plan_load` for the `scarlatti` genre (`grip: lockstep`, G3d): a re-mine changes composed pieces. The four G3d.2 keys are named in that loader's exact key set (`LOWER_TEXTURE_KEYS`) and not yet read by the engine (G3d.2 step C0). |
| `manualiter_toccata/t1.yaml` | `mine_toccata_openings.py` | The toccata opening's WITNESS rows (`docs/Tier3_Design/toccata.md` S6c.2 layer 1): each free-line passage (family, currency, compass, apex/nadir, scale runs, harmony spans), each FREE -> ADAGIO hand-over (into the bass or a chord's top, the step, the first harmony) and each such Adagio's first four bars (harmony spans, struck chords and sizes, support attacks, runner onsets, the runner's gap above the support). Corpus-stamped. Read by the capriccio's sweep and Adagio opening (`planner.opening_draw`, the sectional Form's layout). |
| `manualiter_toccata/t2.yaml` | `mine_toccata_adagios.py` | The Adagio BODY's witness rows (`docs/Tier3_Design/toccata.md` S6h): per chordal Adagio of BWV 910-916 its key areas, suspensions, top onsets, approach and inner value, and the body's cell vocabularies (`cells`, `recit_cells`, `fast_cells`). Read by the capriccio's body (`planner.body_witnesses`, `planner.body_draw`). |
| `manualiter_toccata/fugue_ideas.yaml` | `mine_toccata_ideas.py` | The nine toccata fugues' IDEAS (`docs/Tier3_Design/toccata/toccata_fragments.md` S6): subject heads, sequenced cells, sizes, the variation odds, countersubjects locked, entry pairs, key changes from episodes; `slice: toccata_fugues`, the name a brief's `restatement_variation` gives (`paired_ideas.paired_slices`). |
| `manualiter_toccata/sequence_links.yaml` | `toccata_links.py --out` | How Bach's sequences restate, vary and break their units (`toccata_implement.md` S4c), the same slice: read by the fugue's walked episodes (`planner.link_rules`, `planner.episode_variation`). |
| `preludes_3v/register_frame.yaml` | `mine_register_frame_ranks.py --voices 3` | The fig13 register frame (measured by rank, written by row name, `schema: rows`), PROMOTED at S2.2 (see `preludes_3v/` above): written into the fixed slice `preludes_3v`, not a `--slice` argument, under the file name production's loader reads (`planner.register_frame_load.REGISTER_FRAME_FILE`); its report, preregistration and provenance stay in `nvoice/frame_ranks_3v/`, and since the parts core's K8 its S2 rank fields too (next row) -- save two that RETURNED at KB3.8a.1 (`nvoice_parts.md` S10.6 item 224): each row's `member_band` (its reach re-expressed about its M1 home) and the ruled `companion_floors` (R7(b) per adjacent row pair, A2 per outer runner row). |
| `nvoice/frame_ranks_3v/register_frame_ranks.yaml` | `mine_register_frame_ranks.py --voices 3` | The fig13 frame's S2 RANK FIELDS (`schema: frame_ranks`): each movement's metre, runner-state bars and homes and phi, each row's bar-median home and reach, the outer gap, and the rank floors by bar set. SPLIT mechanically out of `preludes_3v/register_frame.yaml` at the parts core's K8 (`docs/Tier3_Design/nvoice_parts.md` §9.1 S43-S44), every value unchanged, and written by the same run since: one to one with it by catalogue triple under the same corpus stamp, slice and rows. STAGED, not a pipeline artefact: production never reads it; the kept S0 census tools read it through `tools/research/register_frame_ranks_load.py`, which refuses it unless it is the promoted file's own. |

A file whose tool no longer exists is a RECORD, not a regenerable artefact:
`preludes/prelude_interior_cadence.yaml` is one — its tool was replaced by
`mine_interior_cadence.py`, and it is kept on the 2026-08-03 stamp because
`tools/research/mine_cello_prelude_arc.py` pins it as a keyboard reference. It is the pre-cello-split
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
stamped against the **2026-09-29** corpus, so a cross-slice comparison no longer has to check
which generation each came from. What must never be pooled with them is any artefact left on an
older stamp -- since 2026-09-23 that is every side file in the six folders (*The 2026-09-23
re-mine*, below), and before it already the artefacts deliberately left behind —
`preludes/register_frame.yaml`, `preludes/prelude_interior_cadence.yaml`, `motion_preludes/break_grammar.yaml` and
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
| ROSTER + SOURCE-ORDER change (2026-09-21 → 2026-09-23, Stage 0: the committed root loads FIRST, 73 committed files replace 74 played ones) | **every id moved** | 1,902 of 1,976 movements matched by `(tFile.path, ordinal)`, in six monotone shifts from +73 to -1; the 74 unmatched are the superseded BWV 1001-1012 files. Detail under *The 2026-09-23 re-mine* |

So against the 2026-09-21 DB, `cello_preludes/` and every `nvoice/` topic read STALE while their
ids were in fact correct, and the rule was **do not re-mine them on stamp evidence alone**. **The
Stage-0 rebuild REVERSES that for itself:** it is a roster change, so every id stamped before
2026-09-23 now addresses other music (old 963, the whole-sonata BWV 1001 file, is a BWV 979/2 row
in the Stage-0 DB). The rule stands for the NEXT same-roster rebuild: check which change happened
first.

**`cello_preludes/` since the cello rewrite (2026-09-25, `docs/Tier3_Design/cello_prelude_passage.md` §5.5).**
The slice keeps the CENSUS CHAIN alone -- `figures`, `implied_harmony`, `arc`, `strands`, `register`, `chains`,
`plan`, `census` and `provenance.json`, with their eight miners -- because it is the cited source of the one
harmony both bowed preludes walk (`data/grammars/bowed_prelude/walk_free.yaml`, promoted verbatim from
`census.yaml` under R7). Its other twelve files and their miners fed only the weave, its model files and its
grammars, and were deleted with them; the checker calibration among them, whose RECORD is now the committed test
`tests/analysis/checker_bowed_preludes_test.py`, run on today's corpus (§7.8). The calibration had been owed a
re-mine against the CHECKER, not the corpus: it predated #0491, W4, `final_sonority` and P1, so it still recorded
1007/1 bar 31 and 1009/1 bar 45 as `literal_repeat` errors the checker no longer reports (violin V1 decision (i),
2026-09-23; `violin_prelude.md` §11.8).

The chain was MIXED -- `strands.yaml` re-mined on the 2026-09-21 DB at `df2703ed4` (#0491's band re-derivation)
while the rest stayed on 2026-09-17 -- and the promotion test was red on it, because the weave's `walk.yaml`
cited `strands.yaml`. `walk.yaml` left with the weave; the test (now `tests/analysis/bowed_prelude_grammar_test.py`)
takes its reference stamp from `walk_free.yaml`'s own, and the one mine it cites, `census.yaml`, carries it, so
it is green. The chain is still stale against the canonical DB (Stage 0 moved the cello movements' content, one
actuator where the played file had two): re-mining it re-promotes the shared harmony and moves notes of BOTH
preludes, so it belongs to the harmony re-promotion (the violin's V4, with BWV 1006/1), never to a cello stage.

Earlier wording here said "all five are stamped against the 2026-08-03 corpus", then "four
slices ... 2026-09-17", then "... 2026-09-21"; the 2026-09-18, 2026-09-21 and 2026-09-23 re-mines
are what made each false in turn.

## The 2026-09-23 re-mine (Stage 0: BWV 1001-1012 committed)

Stage 0 of the solo-violin plan (`docs/Tier3_Design/violin_prelude.md` §5.4-§5.6) made
`corpus/sources/bach/` a second source root that loads first, so **this rebuild moved every
id**. The map, measured read-only between the 2026-09-21 and the Stage-0 builds by joining
`(tFile.path, tMovement.ordinal)`: 1,902 old movements have a successor (0 `preferred` flips, 0
work changes); old 1-367 **+73**, 410-750 **+31**, 759-762 **+23**, 768-769 **+18**, 776-958
**+12**, 972-1976 **-1**; old 368-409, 751-758, 763-767, 770-775 and 959-971 (the played BWV
1001-1012 files) have none. Actuators shift the same way (8,031 mapped, monotone). Use it to READ
an artefact still on the 2026-09-21 stamp, never to repoint one.

**Re-mined on it:** the six pipeline slices, phases 1-12 of `tools\analyse.cmd` with each
`provenance.json`'s own query, from `serenda-wt\violin-sources` against that worktree's Stage-0
build (`canon2v` stops at phase 10b as always). Predicted before the run and verified file by
file through the map:

- `canon2v`, `duetti`, `inventions`, `motion_preludes`, `sinfonias`: every per-movement file is its
  old counterpart with only the printed ids changed (the movement id in each header; actuator ids
  in `piece/`'s STREAMS and LANDMARKS, whose column padding shrinks where an id gains a digit, and
  in the opening's `track` column; `"n"` in `payload/feats/`). JSON rows are identical under the
  map; `gesture_grammar.yaml`, `grammar.json` and `figure_recipes*` are byte-identical;
  `grammars/<slice>.yaml` and `cell_vocabulary.yaml` move by the stamp and member ids only.
- `preludes`: 1006/1 leaves (96 -> 95 movements, 92 -> 91 feature rows, whose `num` renumbers after
  it); every other movement's files move as above. The aggregates move by exactly 1006/1's share:
  `grammars/preludes.yaml` (95 members, `start` D.solo 20 -> 19, seven transition counts -1,
  fewer episode runs, **`span_bars` unchanged**), `grammar.json`, `figure_recipes*` (covered cells
  16,104 -> 15,817) and `cell_vocabulary.yaml` (21 -> 20 cells). The agent `sample` in `args.json`
  re-seats: 1006/1 and BWV 810/1 out, BWV 833/1 and 924a/1 in. `gesture_grammar.yaml` does not
  move: its region is two-actuator movements and 1006/1 had four.

Of the re-mined files composition reads exactly one live, `inventions/figure_recipes.yaml`
(`counterpoint/gesture_figure`), and it is byte-identical: this re-mine moves no composed note.

**Left on their own stamps, deliberately** -- each is read live or owned elsewhere, so
regenerating it is its owner's act, not a refresh:

- **Every side file in the six folders** (the table under *Tools that write into a slice
  folder*). Each was mined over its slice's population as it stood, so the `preludes/` ones
  (`break_grammar`, `prelude_journey`, `figure_inventory`, `interior_cadence`, `sequence_spans`,
  `subject_length`, `beat_verticals`) still count 1006/1, and every raw id in any of them predates
  Stage 0. One is read at compose time: `interior_cadence.yaml` (`planner/seam_grade_draw.py`). The
  live prelude journey is `motion_preludes/prelude_journey.yaml` (`planner/journey_vocabulary.py`, through
  the genres' `schedule_type`); the `preludes/` copy is read by no genre (corrected 2026-10-09).
- **Live-read tables, ear-gated and owned by their genres:** `motion_preludes/break_grammar.yaml`
  and `prelude_journey.yaml` (above), `_corpus/chord_quality.yaml`, `_corpus/half_bar_clock.yaml`
  and `data/cadences/bach_finals.json`.
- **Both `register_frame.yaml`** (`preludes/`, `inventions/`): ruling RQ14
  (`docs/Tier3_Design/prelude_voices.md`) -- the 2-row artefacts keep their pre-rebuild ids as
  provenance and are re-keyed by hand; S1.0 C9 did so, to the rank schema (`schema: ranks`,
  `ranks: [top, bass]`), and the parts core's K7 again, by ROW name (`schema: rows`, `rows: [upper, lower]`,
  the first row carrying the apex span and the quantile-drawn fields; `docs/Tier3_Design/nvoice_parts.md`
  §10.6 items 70-71), every value unchanged both times. Never re-mined here: their re-mine is the ear-gated one
  ruled 2026-09-22 (above), and `tools/research/mine_register_frame.py` now writes the row schema.
- **`cello_preludes/`** and the shared harmony promoted from it (`data/grammars/bowed_prelude/`): re-mined with
  the harmony re-promotion (the violin's V4), and Stage 0 moves their CONTENT, not only their ids -- each
  committed cello movement loads as one actuator where the played file had two. Its six ids (368-403) and its
  comparator (770) have no successor.
- **`nvoice/`**: each topic's `provenance.json` `movements` list is pre-Stage-0 ids, but the bodies
  are keyed by (catalog, number, ordinal) triple and do not move with the renumbering. *(Since
  re-staged on the Stage-0 corpus, with Stage-0 ids: `texture_2v/` and `texture_3v/` on 2026-09-23,
  `companion_profile/` on 2026-09-25 -- every body value identical, its ids renumbered by the map above.)*
  `populations/` still records the staged preludes base as 92 members (91 now); its owner
  re-derives it.
- **`*_result.json` / `*_dossier.md`** (the agent workflows' output; the preludes one read a sample
  that held 1006/1), `sinfonias/weave_grammar.yaml`, and everything under `data/grammars/` --
  `device_schedule/preludes_cells.yaml` still carries 1006/1's cell as promoted.

The Stage-0 DB was swapped into the main checkout on 2026-09-23 (the build before it kept as
`corpus\canonical.db.prev-20260923`), and the 2026-09-29 build below replaced it in turn.

## The 2026-09-29 re-mine (WTC II movement keys)

Operator ruling 2026-09-29, *"Fix source now, rebuild after K10"*: `bach_catalogue.yaml` now keys
every movement of BWV 872, 879, 881, 883 and 893, whose MIDI key-signature byte read the relative
major (`_corpus/_readme.md`, *tonal_answer.yaml*). A catalogue edit plans REBUILD, so the corpus was
built from scratch on it (`serenda-wt\wtc-keys-rebuild`) and certified GREEN. It is a SAME-ROSTER
build. Measured read-only against the 2026-09-23 DB, table by table: 20 `tMovement` rows change
`key` / `key_authority` (every per-movement file of the five works; the three whole-work files,
whose ordinal no source attests, keep theirs), `tBuildInput` changes the catalogue's digest, and
`tDerivation`, `tFile.imported` and every Tier-2 `run_date` carry the new date. Every other column
of every table is identical, ids included: decoration and Tier 2 read the WORK key
(`decorate_key.home_key`), which did not change.

**Which mined tables read the corrected key**, found by reading every reader of
`tMovement.key` / `vMovement.key` rather than by stamp:

| reader | artefact | what the fix moves | done |
|---|---|---|---|
| `extract_countersubject_io.read_movements` | `_corpus/tonal_answer.yaml` | BWV 883's and 893's fugue degrees, a third up (the mode picks the tonic letter) | re-mined |
| the same | `_corpus/countersubject_figures.yaml` | nothing: the key only transposes, and a key and its relative major transpose by the same semitones | re-stamped |
| the same | `_corpus/countersubject_span.yaml` | nothing (measured) | left on its 2026-08-03 stamp, a #0523 hard stop for other reasons |
| `extract_bach_finals.FINAL_SOURCES_SQL` | `data/cadences/bach_finals.json` | 5 finals ADDED (879/2, 881/2, 883/2, 893/1, 893/2 gain a key, or now arrive on it); no entry changes | regenerated 2026-10-09 with the DCML re-mine (§ *The 2026-10-09 re-mine*) |
| `sample_read_canonical.load_meta` | `corpus/samples/bach/*.note` (gitignored) | 9 headers' `inferpitch` / `infermode` | regenerated with the swap |

The analysis pipeline reads a home key through `corpus_key.stated_key`, i.e. the work key, so the
six slices move by their STAMP alone. Re-mined, phases 1-12, each with its `provenance.json`'s own
query: every per-movement file, `features.json`, `gesture_grammar.yaml`, `grammar.json` and
`figure_recipes*` are byte-identical; `grammars/<slice>.yaml`, `cell_vocabulary.yaml`,
`detected_raw.json` and `provenance.json` differ in their corpus stamp only, and `run.json` in its
timings, stamps and output path (`canon2v` stops at phase 10b as always). They were re-stamped
because `mined_slice.slice_movements`, through which 26 side-file miners and probes read a slice,
refuses one staged against another generation. No composed note moves.

**Also re-stamped, every other artefact that carried the 2026-09-23 stamp** (operator ruling
2026-09-30, *"Swap now, re-stamp N-voice data"*), each by its own tool and in dependency order:
the three `entry_seam.yaml` (`tools/research/mine_entry_seam.py`); `nvoice/frame_ranks_2v/`,
`nvoice/frame_ranks_3v/` with `preludes_3v/register_frame.yaml` (`tools/research/mine_register_frame_ranks.py`);
`nvoice/texture_2v/`, `nvoice/texture_3v/` (`tools/research/mine_texture_grammar.py`); then, reading that
frame, `nvoice/seat_census_3v/` (`tools/research/census_nvoice_seats.py`), `nvoice/finals_census/`
(`tools/research/nvoice_finals_census.py`) and `nvoice/companion_profile/` (`tools/research/mine_companion_profile.py`);
and, over the installed corpus folder's legacy DBs too, `nvoice/parts_census/` and
`nvoice/part_kinds_calibration/`. No measured value moved in any of them. Beside the stamps, only
provenance moved: the code state the N-voice tools record, the finals census's digests of the
re-stamped frame files, and the prose two tools generate, which now names
`playability_body_reach.body_reach` (renamed by the parts core's K8 after those files were staged).

**Left on their own stamps:** every side file in the six folders that was already on an older stamp
(no side miner reads a movement key, and Tier 2 is identical), and the tables the 2026-09-23 re-mine
already left behind.

## The 2026-10-09 re-mine (DCML S1-S5; `docs/Tier3_Design/dcml/dcml_programme.md` S6)

The corpus that S1-S5 built (the DCML scores preferred for BWV 806-817 and 1013, Tier 2 transcribed for them and
re-inferred under S4 for the rest, the metre at the origin, the DCML-decided cello text) is a ROSTER change: 89
movements appended, every older id kept (roots load by rank, load 2.4.0). Every artefact's stamp is stale; the
interpret pass moved every Tier-2 label outside the DCML movements. Worked by hand in dependency order (the map in
the programme's section 5), each live table a hard stop: four pieces per family composed before (old data) and
after, the `.note` diffed, Bob on the moved pieces, a table that refuses a piece held.

**Re-mined and landed:** the pipeline slices `inventions`, `duetti`, `sinfonias`, `motion_preludes`, `canon2v`
(phases 1-12; `canon2v` stops at 10b as always); `inventions/` interior_cadence, panel_layout, invention_journey,
register_frame (the 2026-08-27 floor exception kept), spun_cost_rates; `sinfonias/interior_cadence.yaml`;
`motion_preludes/` break_grammar and prelude_journey (`swell_corun.yaml` re-mined byte-identical);
`woven/journey_transitions.yaml`; `nvoice/episode_sequences/` (values unchanged, stamp only); the
`cello_preludes/` chain, and `data/grammars/bowed_prelude/walk_free.yaml` re-stamped (every promoted value
unchanged, measured). Pieces: the bowed preludes and the toccata 0% moved; invention and sinfonia 0% (their
moves came from the held `entry_spacing`); fugue4 C/1 41%, trio sonata Gm/1002 71%, praeludium G/1002 79%,
prelude Am/1004 64%, every one checker-error-free and passed by Bob.

**Landed after, the same day: `data/cadences/bach_finals*.json`** (458 finals, from 405). The extractor refuses
a movement titled a recitative (BWV 207/5, newly metred by S3, was toccata G/1003's hole), and the solo BWV
1001-1012 movements left the pool -- their committed text is one actuator and the extractor reads two or more. The
sparse closes the regenerated pool first gave the C-major four-voice running pieces (BWV 207/6's ritornello: three
treble notes over one held bass) are refused at the draw by `cadence_retrieval._sounds_through`: every reduced line
must sound before the window's last downbeat, as `_lines_fit` asks of a close. Pieces: toccata C/1002 restored,
toccata Dm/1000's one checker error gone; the moved endings (fugue4 C/1, trio sonata Gm/1002, praeludium G/1002,
prelude Am/1004, only their last bars) passed by Bob, no BLOCKER; the bowed preludes unmoved. Four tests pinned to
the old pool's contents re-pinned on the new one (`final_coverage`, `final_floor_walk`, `finals_clausula`).
*Heard by the capriccio lane* (`toccata_implement.md` S4h.2): the two capriccio works it moves, `capriccio_fugue` C/1002
(bars 63-66) and Dm/1000 (26-27, 63-64), composed on it, errors 0, no BLOCKER introduced (Bob, on the work's corrected
formation line), and delivered for his ear.

**Landed after, the same day: the `preludes` slice** and its live tables (`_corpus/chord_quality.yaml`,
`preludes/register_frame.yaml`, `data/grammars/device_schedule/preludes.yaml`, the side files), re-mined on S1b's
decision. Its first landing fell at `register_frame_test`: not the staves, but one new movement -- BWV 924a, upper home
66.0, in the lute/harpsichord valley -- left BWV 847's lone 76.7 the widest gap, and the frame's mode split cut 847
off and kept the lute homes. `planner/register_frame_quantile.band_nearest_mode` now splits only at a gap that
leaves two or more movements on each side (no-op on every frame live before it; `register_frame_quantile_test`).
Pieces: praeludium G/1002 6% and toccata Dm/1000 8% moved, both checker-clean and passed by Bob; the other 14
unmoved. The preludes journey's median dwell is 6 bars an area (13 two-bar areas before S4).

**Landed last, the same day: `_corpus/half_bar_clock.yaml`**, re-mined over the landed preludes slice. It had sent
toccata Gm/1005 into its support search's "no inner parts" assertion; the toccata lane fixed that search at its cause
(`docs/Tier3_Design/toccata/toccata_implement.md` S4h: the walking part may skip a third between tones of its chord),
and under the re-mined clock Gm/1005 plans. Pieces: toccata Gm/1005 10% moved, its arioso idiom from bar 9, prelude
C/1000 5%, toccata C/1002 1%; every one checker-clean, the three over 2% passed by Bob. The whole
`toccata_arioso_fugue` Gm/1005 went to his ear (it replaces his "excellent" arioso2 baseline, toccata_implement.md
S4f.2).

**Held on their stamps, each with its cause (owed):**
- `inventions/entry_spacing.yaml` -- its re-mine moves the station shares (exposition 0.137 -> 0.198, return
  0.209 -> 0.25, S4's key areas) and with them the woven development: fugue4 seed 2 can no longer seat a
  development walk (`woven_plan_contract`), and trio sonata Gm/1002 drew a BLOCKER at bars 33-34 (Bob). Its
  re-mine is a design question for the woven development under the S4 key areas.
  *Second attempt, 2026-10-09, measured:* re-mined on the landed tables, every imitative piece of the set composes
  checker-clean and every one moves (48-82%: the shares place the whole
  journey); Bob passed all four blind (no BLOCKER; the trio's bars 33-34 the nearest, a swerve off the dominant), but the planner REFUSES 9 of 64 woven plans (seeds 1-16 of fugue4, organ trio, sinfonia, trio sonata;
  `woven_plan`, plan only) against 2 of 64 on its stamp: fugue4 2, 6, 12; organ trio 6, 12; sinfonia 11, 12; trio
  sonata 6, 12. The longer exposition and return stations leave the development's key areas 4-7 bars, and the far
  point's pile (7 bars) and an exchange panel (6) no longer fit one (`a key area cannot hold its slice`, 50-59 of 64
  walk draws). The remedy is the woven development's key-area apportioning -- the question
  `data/genres/fugue4.yaml` already holds (its OPEN note, 2026-10-03), now every woven genre's -- never a relaxed
  bound. Held until that design lands.
  *The route remedy LANDED (2026-10-09, `driver_route`):* the route length is a condition of the development's draw --
  a drawn three-key route no subject plans is drawn again one key shorter (`development_keys: 2`, in the `.brief`).
  On this stamped table it rescues fugue4 A 12 and sinfonia A 12 and moves nothing else. Re-mined with it, all 64
  woven plans plan; but the re-mined table's organ trio F/6 (rescued onto a two-key route) carries a Bob BLOCKER --
  bar 32, the two manuals striking unprepared minor seconds together (A4/B4, B4/C5) and both leaving by leap, a
  `dominant_prep` episode's upper line a step above the peroration statement's tail. The checker reports it, as
  WARNINGS (`unprepared_dissonance` on the beat, two `masked_resolution`s after it), and a warning is a cost the
  weave may pay, never a veto (operator ruling 2026-10-07) -- so the weave paid it. The table stays held behind that:
  a struck unresolved second Bob hears as a BLOCKER priced as a warning, the weave's collision cause he names as
  recurring (three of four trio pieces). *Not a cost-weight question* (measured 2026-10-09): the shared cost unit
  (workflow/todo.md, "Gather the generators' COST terms") prices a warning at Bach's rate against his parallel
  perfect's, and on the checker's own Bach calibration (`checker_bach_calibration.md` S1, the 15 inventions) Bach
  commits `unprepared_dissonance` 37 times and `masked_resolution` 26 against 16 `parallel_perfect` -- so that
  design would price this clash at ~1 unit instead of 3, CHEAPER. The cause is the checker's: R015 classes Bach's
  treated accented dissonances and a second struck together that NEITHER voice resolves (both leave by leap) as one
  warning kind. Separating the second (a kind of its own, its severity his ruling, D012) is the checker lane's design.
  *Separated 2026-10-09:* `unresolved_struck_second`, a WARNING (`checker_bach_calibration.md`'s head note: Bach 0
  in 1,018 bars). As a cost it moves NOTHING -- every piece byte-identical, organ trio F/6's bar 32 included: the
  clash is built by construction (the peroration statement and a `dominant_prep` episode), not chosen under cost.
  So what releases the table is either his promotion of the kind to an ERROR (generators are hard on errors) or a
  construction that cannot strike it. *The ERROR route tried (2026-10-09, branch, not landed):* promoted, the kind is
  NOT avoided -- the generators still write it, and six of eight woven pieces (both tables) then carry a checker error,
  unfit to audition. The clash is laid where the woven `dominant_prep` episode (bars 32-33) meets the tail of the
  peroration stretto (bar 31: the subject in v2, then v0 half a bar later) -- the WEAVE's own episode construction (the
  walk is still dark: `episode_idiom:` commented out), which does not read that vertical. Only a construction change
  in the weave releases the table.
  *Released and LANDED 2026-10-09 (his ear approved `woven_struck_gate`):* the kind an ERROR and hard at the WEAVE's
  own gate (`weave_gate.WEAVE_HARD_KINDS`; the subject certify gate untouched). The weave then refuses the clash instead
  of writing it: with this table re-mined, 64 of 64 woven plans plan, every composed piece checker-clean, and no
  unresolved struck second left in eight (organ trio F/6 included). Against the same table without the gate the gate
  alone moves 5 of 8 (sinfonia Dm/1001, trio Gm/1002, fugue4 C/2, organ trio F/6, trio A/12) and leaves fugue4 C/1,
  invention C/1000 and sinfonia A/11 byte-identical. The inventions' `entry_spacing.yaml` landed with it.
  *The cause, located (2026-10-09, `woven_plan` with each seed's drawn route):* every refused plan drew a THREE-key
  development route (9 of the 24 such plans refuse; 0 of the 40 two-key routes do). Bach's development areas are
  short (BWV 772: V 7, ii 2, vi 5, IV 2 bars; `invention_journey.yaml`), but the woven walk needs 6-7 bars in ONE key
  for an exchange panel or the far point's pile, and that minimum is not to be shrunk (L021) -- so under S4's longer
  exposition and return a short body cannot seat three development keys. The remedy: the ROUTE LENGTH drawn
  conditioned on the body's development bars. Today the route is drawn at brief time
  (`imitative_journey.draw_route`, a fixed 0.30/0.70 length prior) and the body after it (`formal_planner`'s
  length draw), so the condition needs the body drawn first; a driver retry with a shorter route would be a
  substitute construction (illegal, 2026-10-05).
- **Found, not this programme's:** `data/grammars/device_schedule/motion_preludes_cells.yaml`, the LIVE prelude cell
  pool, has drifted from the vocabulary it was promoted from: 30 of its 37 cells are not rows of today's staged
  `preludes/cell_vocabulary.yaml` (2026-08-03 pool, 2026-09-29 slice), and `prelude_cell_pool_test` fails on master
  for it. Re-promoting it moves every prelude (the praeludium was deleted 2026-11-25): the prelude lane's, ear-gated.
  *Measured 2026-10-09:* the vocabulary shrank, not the pool. It held 46 cells when the pool was promoted from it
  (`b2414accd`, 2026-09-16) and 22 after the 2026-09-17 corpus rebuild (`b5c6baace`, fingerprints Step 0; 20 today):
  25 preludes lost their invariant cell (539, 818a, 823, 829, 852, 855, 863, 865, 875-877, 881, 882, 889, 891, 921-923,
  934-936, 938, 939, 943, 999; "no invariant cell (through-composed)" 50 -> 73), one gained (1010). Re-promoting
  today (`tools/corpus/build_prelude_cells.py --slice preludes`) yields 8 cells -- under the test's own floor of 30,
  the thin pool he ruled against (2026-08-19) -- and moves every prelude 82-100%, so the operator-heard pool is kept.
  The question is the cell extractor's invariance on the rebuilt corpus, the prelude lane's. *Measured further
  (2026-10-09), against the 2026-08-16 cells in git* (no pre-rebuild canonical corpus survives;
  `canonical.db.prev-20260923` was built 2026-09-21, after): (1) a SPARSE top actuator -- BWV 923's highest voice
  sounds in 3 bars, so the soprano-only rule reads a fragment; the highest actuator sounding in `MIN_CELL_BARS` bars
  recovers it (25 bars, the old cell) and changes no other movement: 21 admitted. (2) HAND separation -- the rebuild
  split some preludes into hands, so a LEFT-hand figure (855's running semiquavers, the old cell) is no longer the
  soprano's; the BUSIEST actuator instead (still 922's right hand, the ruling's own case) admits 23 (855, 923, 943 back).
  (3) The rest: in every voice the lost preludes' best figure now recurs 2-7 times where the old reading counted 10-25
  (829 13 -> 7, 877 10 -> 7, 889 10 -> 6) -- the rebuild changed the note-level reading itself, the largest cause and
  the one not yet found. Readings (1) and (2) bend his soprano-only ruling (2026-08-16) and recover 3 of 25; neither is
  applied. (4) A SHIFTED BAR GRID, tested by re-segmenting the soprano at every eighth-note offset: BWV 999's figure
  recurs in 18 bars one eighth later against 1 on its own grid (its old cell held 40) -- but 999's grid is RIGHT (bar 1:
  the bass C3 on the downbeat, the treble's semiquavers from beat 1.25): the gain is hand separation again, the
  downbeat's bass now another actuator, so the treble's bar figure opens on a rest. 881 (6 -> 10) and 891 (7 -> 9) gain
  at a shift too; 829, 877 and 889 gain nothing at any shift. The grid is not the cause; hand separation (2) and the
  unfound note-level change (3) are. *Cause (3) found (2026-10-09): it is the same hand separation, in a form no reading can undo.* BWV 829 reads the
  SAME file as the 2026-08 mine (`bwv0829_01.mid`), yet its old 13-bar cell -- six quavers leaping an octave
  (+7 levels) -- is the LEFT hand's broken-octave accompaniment, while today's soprano is the right hand's semiquaver
  line (898 notes; its best figure 7 bars). The 2026-08 corpus's actuator split put an accompaniment figure on top, so
  the old soprano-only read harvested exactly what his 2026-08-16 ruling meant to exclude (its own example: 922's
  left-hand broken octave); the rebuild separates the hands cleanly and the rule now reads the real soprano. So the
  live pool's 37 cells partly rest on accompaniment figures the ruling excludes, and a faithful re-promotion (8 cells)
  is the thin pool he refused on 2026-08-19 -- two of his rulings meet, and which yields is his: the thin
  soprano-only pool, a wider figure voice (the busiest-actuator reading admits 23), or the drifted pool kept with its
  test marked. Ornament-collapsed streams (`canonical_stream`, #0235) recover one more cell (881), no more.
  *Decided unattended (2026-10-09, his "make sensible decisions yourself"):* the heard pool is KEPT, and
  `prelude_cell_pool_test`'s vocabulary check is a STRICT expected failure naming this record -- no music moves, neither
  ruling is overridden, and the marker fails the moment the pool is re-promoted, so it cannot outlive his choice.
- `toccata/` t1, t2, seq -- t2's BWV 911 tour moves under S4 (v 7 -> 11 bars), facts the toccata lane pins; its
  owner re-mines. **Re-mined by the toccata lane** (`toccata_implement.md` S4h.1, 2026-10-09): t1 and seq stamps only;
  t2's 911, 913/3 and 910/1 tours moved, the moved pieces gated as that section records.

