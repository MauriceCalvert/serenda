# Survey 2026-10-07: the week's constraints, too strict, and the code they left

**Asked by the operator, 2026-10-07:** *"this last week's work has certainly introduced a load of constraints which
are too strict and probably a lot of unnecessary code which could usefully be relaxed. Survey that first."*

**Scope.** Every generation-time constraint added or tightened in `de4eef35e..master`: 308 commits and +44,517 lines
in `src/`, of which 846 added lines name a veto, refusal, rejection or prohibition. The survey was read-only, by four
surveyors (weave and fugue4; spun lines and breaths; counterpoint, subjects and the walk; plan, cadence, genres and
the toccata). Line numbers are at `master` and will drift.

**Measured against the rulings he approved the same day:**
- (a) Bob grades each fault BLOCKER, FLAW or TASTE, and only BLOCKERs refuse.
- (b) In generators, only checker ERROR kinds and physical playability are hard; every checker WARNING kind is a cost.
- (c) Fix causes that recur across a few seeds, not single instances.

## 1. Verdict: one pattern, everywhere

**The week turned checker WARNINGS into hard vetoes, one Bob fault at a time.** The pattern is the same in every
area: Bob names a fault in one bar, a generator gains a filter or assert against it, and the next compose fails
somewhere else. The search starves and refuses (Unplaceable, EMPTY, budget, "no runner"), or it escapes through the
one unguarded dimension, and that escape is the next fault. Every case below is a WARNING-class kind (the checker's
own severity, `src/common/constants_piece.py`) enforced as law, or a rule that is no checker kind at all. Bach writes
most of them (D013 16× in the two-part inventions; metric parallels 11× in 7 of 14; fusion, accents and strikes at
measured rates).

| where | hard vetoes that are WARNING kinds (or no kind) | what it costs |
|---|---|---|
| **weave** (fugue4, organ trio, trio sonata) | `parallel_perfect` at the block and final gate (`weave_gate.py:59-61`); held, free and stamp tones judged ABSOLUTELY strict, not by faults ADDED (`weave_dwell._lawful:157-168`, `weave_free:59`, `weave_stamp_chord:45`); the 5-family woven veto: fusion, collision, strike, octave shadow, accent octaves (`weave_veto.py:97-176`), each added for one Bob fault | fugue4 weaves only 2-3 of 36-37 subjects a seed (S8.13.15); 5 trio/organ-trio seeds grind the 20,000-node budget; organ_trio C 2 crashed on the final veto assert; reading accents only moved the octaves to beats 2 and 4 |
| **walk** (FRAGEN episodes, dark) | every checker kind is a law (`weave_walk_faults.py:50`); about 12 walk-only laws (N1-N3, GS1-GS4, circles, R6) | half the episodes EMPTY or out of budget; fugue4 C 1-3 uncomposable, so the walk landed DARK; N3 (a leap every bar) suppresses the scale-wise walking Bob praised |
| **spun solves** (prelude, invention, duetto) | D013 hard in the peer solve and its seams; co-run D013 and fusion refuse the piece; the metric class hard on breath notes; lexicographic tiers (65536^k) act as vetoes | A3b.1: one admissible derivation in 4 of 5 panels ("the price chose nothing"); the M1w.1 → .3 → .3a → b28 chain, one tweak per Bob bar |
| **episodes** (duetto, trio_continuo, partite) | emit assert on distinct-player fusion and collision (`render_finalise.py:127`); `clears_part_faults`, seam parallels, the entry-seam law and false relations in the certified-exchange chain | 14/16 seeds refused, then 7/16, with 13/16 hitting the emit gate |
| **toccata** (T1, S6e) | parallels against the bass; the false relation; an uncommitted S6e that vetoes every warning kind and makes the third, the order and naturals-only hard | S6e.5: B4 refused for a parallel fifth, the alto leapt a seventh, the runner window shrank to 79-84, budget out |

**Duplicated predicates are part of the same disease.** Same-body crossing is enforced four times (the pair-solve DP,
`_crossed_seed_death`, `clears_crossing`, the emit assert at `render_finalise.py:103`). The walk re-reads parallels
(`_parallel`, `metric_ok`) that its own FaultReader already reads. The toccata's `support_runner.parallel_perfect`
re-implements D013 with a different meaning (it counts contrary motion). The woven veto's accent and shadow families
restate `metric_parallels`, `beat_octaves` and `part_collision`. Each copy is a place the strictness can differ.

## 2. What stays hard (KEEP)

- **ERROR kinds:** `range` (`clears_compass`, the subject rows that cannot seat), `literal_repeat` (the repeat
  guards), `span_boundary`, `final_sonority` (`seats_in_order`).
- **Playability:** hand reach (`body_can_hold`), one part per key, a monophonic part's overlaps, the wind breath (R9).
- **His explicit rulings:**
  - R2/R3/R19: the stretto as planned;
  - R16: the home median;
  - R23: the minor leading tone;
  - his close rulings: the CS closes on I or IV, the leading tone in the final;
  - the library's restrike, A1-A7, the false relation within a beat, MT-1;
  - O7: the pedal's turn;
  - Q2's restate draw.
- **BLOCKER-type musical faults:** the walk's beat dissonance against the upper chord tones (a wrong note), and MT-1
  (a minor row that never sounds its tonic: the wrong key heard).
- **Already costs:** the CS library's shadow and metric class, the entry-seam preference.

## 3. SOFTEN: veto → cost (ruling b), ranked by what it unblocks

1. **Weave held, free and stamp tones judged by faults ADDED** (`weave_dwell._lawful`, `weave_free._held`,
   `weave_stamp_chord._first_clean`), at the block gate's own standard (`relaxed_kinds()`, the cadence spans). This is
   the likeliest single cause of fugue4's 2-3 in 37: an admitted off-cadence clash becomes "no held tone", then an
   Unplaceable station, then an R1 refusal.
2. **`parallel_perfect` a cost at the woven block and final gates**, ranking each station's candidates
   fewest-added-warnings first (as W-9's `fewest_unisons_first` does). The 1,000-node cap is re-measured, since
   sorting changes node counts.
3. **The woven veto as an added-hit cost** (organ_trio, trio_sonata), and delete its final assert. Hand reach stays
   hard.
4. **The spun solves:**
   - D013 becomes the top COST tier (peer solve, seams, the seeded veto);
   - co-run D013 and fusion become costs;
   - the breath notes' metric class becomes a cost;
   - the lexicographic 65536^k tiers become weighted sums (one design pass);
   - `approach_chord_tones` is deleted outside the comma tier.
5. **Episodes:** the distinct-player part-fault emit assert becomes a report, and `clears_part_faults`, seam
   parallels, the entry-seam law, unison, `chord_not_stated` and the false-relation degree filter become rank costs.
   `clears_compass` and the ERROR checks stay hard.
6. **Toccata:**
   - every S6e filter becomes a cost: parallels, the raised third, strict order, naturals-only, the false relation;
   - the runner ceiling becomes hard at 89 with a cost above 84;
   - the S6e search budgets rank instead of refusing.
7. **The walk** (if it is kept, see 5.2):
   - the fault list becomes costs, hard on ERROR kinds and playability only;
   - GS1-GS4, N1, N2, circles and R6 become rank terms;
   - N3 is deleted;
   - the landing thins (one part rests: Bach .25-.48);
   - the registered rule is re-run.

**One mechanism, not seven patches.** Every soften above is the same move. A shared fault-cost reader would read the
checker's own predicates and take veto-or-cost from the checker's SEVERITY table, never from a per-module list, so
"what is hard" has one authority (L017). The toccata's `realizer/support_clean.py` (uncommitted) is the seed of it.

## 4. DELETE: code no shipped piece needs

| what | where | LOC (src) | basis |
|---|---|---|---|
| **L line kernel** | `planner/line_kernel_{solve,cures,edge,members,probe,segment,windows,view,assert,part_units}.py`, `spun_line_solve.py`, `spun_line_spelling.py`, Departure/Residual in `domain_line_plan.py` | ~1,300 | **1 departure in the whole Q1** (prelude_F_14 b9), far under E011's 2%; M1w's solve already prices the class |
| **Breath audit asserts** | `phrase_breath_assert*.py`, `phrase_breath_parts.py` | ~450 | about 20 post-hoc asserts duplicating the source filters and `checker/breath_report` |
| **trio_continuo stage** (parked; **DELETED 2026-10-07**, S7 item 4) | `accompany/accompany_stage.py`, `accompany_producers.py`, `accompany_grids.support_grid`, the driver hookup, `formation_rules._accompany`; the genre, formation, consort and certificate data | ~190 + ~120 data | only reader is `driver.py:395`. **Keep** `accompany_frame`, `accompany_line` and `walk_grid`: partite reads them |
| **Toccata two-part members path** | `support_runner` (all but `runner_onsets`), the member planning, `certify`, the window widening | ~200 | dead once the toccata is four parts (it is the only `sectional` genre) |
| **Weave veto families that copy checker kinds** | `accent_octaves`, `_octave_chains`, `octave_shadows`, `strong_strikes` | ~80 | they restate checker kinds; read the kinds instead once they are costs |
| **Walk duplicate predicates** | `weave_walk_against._parallel`, `weave_walk_laws.metric_ok` | ~25 | the FaultReader reads them |
| **Key-stays ruler** (key plan abandoned) | `tools/key_stays_ruler.py` (+ test) | 178 (tools) | no reader |
| **FRAGEN prototypes, superseded** | `tools/fortspinnung/proto/*`, `tools/fortspinnung/blocks_*` | 1,629 (tools) | S1a NO-GO and the S8.12 dry run, both superseded by S8.13 |
| **Needs his word** | the dark FRAGEN walk (`weave_walk_*`, `weave_run_*`: 1,667 src + 584 tests + 191 tools); the dark KB3 code (`spun_rotation_owner`, `texture_yield`, `texture_secondary*`, `register_secondary_nodes`, `register_companion_*`, `register_rank_bounds`, `register_frame_floors`, the co-run rungs of `rotation_law`: ~950) | ~2,600 | KB3 is WONTFIX (2026-10-06) and only `harpsichord3_free` reaches it; the walk's keep-or-delete is owed |
| **Not assessed** | the plan-fidelity report-mode mirrors (`checker/woven_*_fidelity` ×12, `weave_fidelity_*`, `woven_plan_contract*`, `driver_woven_attest`, `weave_record*`) | ~2,250 | report mode, "nothing asserts"; whether they earn their keep is a separate question |

**In all:** about 2,250 LOC of `src` can go now. About 2,600 more go with his word on the walk and KB3, and about
1,800 of tools besides; the 2,250 of plan-fidelity mirrors are to be looked at.

## 5. Questions only he can answer

1. **L004, same-body crossing:** the checker demoted it to a WARNING on 2026-08-28, but L004 calls it "a fault" and
   four generator sites hold it hard. Cost, or hard?
2. **The FRAGEN walk:** soften it as in 3.7 and try to light it, or delete it (~2,440 LOC with tests and tools)?
3. **A search that runs out:** may it return its best-RANKED result instead of refusing? "Fallbacks are illegal"
   (2026-10-05) was said of the march backstop, not of a ranked search.
4. **R1 with the grail ledger:** every fugue4 seed owes a stretto and a mirror stretto, and each device either sounds
   as planned or refuses its subject. Does that stand?
5. **R7, the interior I's third:** Bach leaves 25 of 74 organ-trio interior I chords thirdless. Keep R7 stricter than
   Bach?
6. **Breaths:**
   - may the ARCH breathe? All 44 plans over the 65 s ceiling are arches (item 220 made it breathe nowhere);
   - does `one_seat` stay, given it blocks 9 commas against his "prefer the comma"?
   - may hand-over phrase ends (R-7) breathe plain, instead of being "unsuitable" (20 sites)?
7. **B_006 b28's octave carry,** in spun_line_tiers, came from one Bob bar and is now one of three overlapping leap
   patches. May it collapse into one leap cost?
8. **KB3's dark code:** delete it, carrying out his WONTFIX?

### His answers (2026-10-07)

1. **Crossing:** *"cost and only for keyboards"*. A cost between one player's hands; between separate players it is
   texture (L004 and R014 amended).
2. **The walk:** walked through law by law (`design_fortspinnung.md` S8.13.17). All warning kinds become costs; N4,
   beat consonance and passing-tone treatment stay hard; the rest become preferences; N3 is deleted; the landing
   thins.
3. **Out of budget:** return the best-ranked result.
4. **R1 and the ledger:** keep R1; relax the ledger. A seed owes a stretto and a mirror stretto only where its
   subject admits them.
5. **R7:** a cost: prefer the third, allow a thirdless interior I.
6. **Breaths:** all three changes approved. The arch breathes, `one_seat` is dropped, hand-over phrase ends breathe
   plain.
7. **Leap costs:** collapse into one.
8. **Deletions approved:** the dark KB3 code, the L line kernel, the breath asserts, the trio_continuo stage and the
   old tools (key-stays ruler, FRAGEN prototypes). The plan-fidelity mirrors were not asked.

Rulings (a)-(c) were approved with (c) as "compose a few seeds", and are written into CLAUDE.md, `way_of_working.md`
and `bob.md`.

## 6. Proposed order (after his answers)

1. Write the rulings (a)-(c) into `way_of_working.md`, `bob.md` and CLAUDE.md. Ruling (c) reads "compose a few seeds"
   (his wording).
2. Build the shared fault-cost reader (section 3, one mechanism).
3. Soften in the order of section 3: weave first (it unblocks fugue4, organ trio, trio sonata), then the spun solves,
   then episodes, then the toccata's S6e under costs.
4. Each step: a few seeds, Bob graded under (a), and the ear when it is clean of errors and blockers.
5. The deletions of section 4, each its own commit, run with targeted tests.

## 7. Episodes, as built (section 3 item 5; branch `s/episode-rut`)

**The one mechanism.** Every episode search ranks the WARNING faults it pays for and returns its best-ranked result
when out of budget; it refuses only on an ERROR kind or playability.
- **The pair DP** (`solver_pair`) PRICES what it used to prune and counts it on the path (`SolverResult.priced`). The
  end-state pick reads only the fewest-priced states, the soft-knot windows and the transform back-off keep searching
  while a result is priced, and each returns the fewest at exhaustion (`render_solve.fewest_priced`). Wherever an
  unpriced path exists the result is the one the veto found.
- **The certified carriers** (`render_certified_rank`) refuse only on compass (`range`), a new cross-rep
  `literal_repeat` / `masked_resolution`, and the repeat dedup. Every other gate yields one fault per hit
  (`priced_faults`, each kind read through `fault_cost.is_hard_kind`). A candidate with none seats, the same one the
  gates' first survivor was. Otherwise the joint solve runs as before, and only where it would have refused the piece
  does the fewest-fault candidate seat, ranked against the joint solve's own priced win by the same count.
- **The emit gate** reports (`render_finalise.episode_texture_faults`, traced by the cascade); `check_piece` judges.

**Item 1** (distinct players): the part-fault emit assert is a report; `clears_part_faults` is `added_part_faults`, a
rank cost; the DP prices `collides` (`part_collision_cost`). Prediction: 0 notes move in duetto, invention, partite,
organ_trio (no distinct-player episode pair in any; partite and organ_trio render no episode) and in trio_continuo,
whose six screened seeds all composed before (the change acts only where a piece used to be refused). Measured: all
byte-identical (duetto D/37, Dm/1030, C/1018; invention E/1126, Am/1000; partite Scarborough/1000; organ_trio C/2;
trio_continuo 1000-1005; organ_trio C/12 is refused by the weave planner before and after).

**Item 2** (the certified-exchange chain): the seam parallels and the entry-seam law (`render_certified_seams`, moved
out of `render_certified_exchange`), `chord_not_stated` (`unstated_slots`) and unison rank. The entry-seam law weighs
below every other fault (`Priced.rank`), and a candidate whose one fault is the law seats ahead of the joint solve:
that is the old two-pass ("the entry seam chooses; it never degrades"), now one ranking. The solver's
`forbidden_degrees` (false relations, partite's prepared ties, `cantus_joint.avoiding`) is priced
(`forbidden_degree_cost`), and its soft-knot anchor assert is gone with the filter: the window never empties.
`accompany_frame.clear_seat`, the knot-side of the same false relation, ranks its chord members and no longer refuses.
Hard: compass, the cross-rep literal_repeat / masked_resolution, the repeat dedup, the exordium tie boundaries
(untouched). Prediction: 0 notes move. Measured: the same 13 pieces, all byte-identical.

**Item 3** (same-body crossing, L004 as amended): the four enforcements are one price. The pair DP prices a crossed or
unison vertical between one player's hands (`shared_crossing_cost`; a crossed SEED on every path, replacing
`_crossed_seed_death`; a seed unison stays unpriced, as it was admitted), and orients every vertical by its own
pitches. `clears_crossing` is `crossing_faults`, a rank cost. The emit assert is the cascade's report
(`episode_texture_faults`). The dominant-pedal rep's crossing (and a distinct leader parked on the pedal) prices the
pedal win; the joint solve goes first and the pedal seats only where it finds nothing. Unison was already a cost
(item 2). The checker still reports `voice_crossing` / `voice_unison` as warnings. Prediction: 0 notes move, compose
time unchanged (crossed DP states only fill beam slots the clean ones leave empty). Measured: the 13 pieces
byte-identical; trio_continuo/1000 composes in 25 s on HEAD and on the branch.

**The refusal sweep** (duetto, invention, trio_continuo, seeds 1000-1015 each, HEAD against items 1-3): one refusal on
HEAD, trio_continuo C/1007 (the part-fault emit gate). It now composes with its bar-44 collision priced and traced, and
shows 2 `range` errors in bars 15 and 19 that the refusal had hidden; not fit to audition, and the genre is item 4's.
The other 47 are byte-identical. No live-genre note moved, so there is nothing new for Bob to grade.

**Item 4** (delete the parked trio_continuo stage, approved S5 item 8): the stage, its producers, `support_grid`, the
driver hook, the `accompany:` part key and `eligible_ruling`, the genre, formation, consort and certificate, the
guide's rows, and the stage-only tests; `formation_rules` now refuses a part outside `eligible` (nothing would
compose it). Kept for the partite: `accompany_frame`, `accompany_line`, `walk_grid`, the solver keywords and the
`thematic_voices` plumbing; `free_repeats` is kept with no caller. The record is `trio_continuo.md` S11. Prediction:
0 notes move. Measured: duetto D/37, Dm/1030, C/1018; invention E/1126, Am/1000; partite Scarborough/1000; organ_trio
C/2, all byte-identical against the pre-item-1 baseline (trio_continuo no longer composes; it was the only reader).
