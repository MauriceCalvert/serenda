# Fortspinnung for the woven genres -- revision B (S2, after critique round 1, 2026-10-04)

> Historical record, superseded on 2026-10-04 by `design_fortspinnung.md` (its S5/S6 fold this revision;
> its Status line states what landed). The status, tool paths and outstanding list below are this
> revision's own, as of 2026-10-04. The measurement tools now live in `tools/fortspinnung/`.

Session nvoice-remaining, 2026-10-04. The cure for NOODLING: "if i play the 2nd voice solo, there's no melody, no
rhythm, it's just notes that aren't dissonant with the lead voice." His rulings: free material is ALLOWED ("counterpoint
without fortspinnung is like ice cream without chocolate"; the weave's old ban was erroneous), gated by the same
counterpoint laws; 1-bar subjects kept; short sweeps while refining. Resume prompt:
`serenda-wt\_prompts\continue_noodling_fortspinnung.md`.

Status: step 0 (salvage audit) in progress; step 2 (Bach's episodes measured) next; no design decided yet.

## 0. Salvage inputs (step 0)

### 0.1 D:\projects\Barok\barok\source\andante -- port ALGORITHMS, never code (all 2-voice, single-key, own consonance
repair; in Serenda the weave's gate certifies instead -- a repair function is illegal here)

His rulings 2026-10-04: "the 3 pieces in andante look worth study/salvaging"; "fold fragen into the design too".

1. `builder/episode_dialogue.py` (latest, 2026-03-09). Per-voice LANDING SCHEDULE `_compute_step_schedule(start, end,
   bars)`: each voice walks from its prior pitch to the next entry's pitch, front-loaded (the first `r` bars take q+1
   steps, the rest q; start == end -> an ascending approach), so the two voices can move contrary (Barok's register
   planner: soprano descends, bass ascends by default). Dialogue: leader plays a 1-bar fragment (head + tail fill), the
   follower answers with the head after a 1-beat delay (a held gap-fill note first); the last min(2, bars // 3) bars both
   play the half fragment (shrink); voice exchange at the midpoint of an episode of >= 6 bars. Accelerating: the last 2
   bars carry two half-fragments per bar at intermediate levels (doubled harmonic rhythm). Techniques: fixed-step
   sequence (-1), circle of fifths (-4 diatonic per bar), parallel sixths/tenths. Ear: Bob only (alternating chasing /
   parallel-sixths "texturally distinct"; circle of fifths "each bar lands somewhere genuinely new").
2. `motifs/extract_kernels.py` + `motifs/episode_kernel.py` (EPI-6, 2026-03-08). PAIRED KERNELS: two-voice slices of
   what SOUNDED TOGETHER in the exposition (CS over answer, answer over CS, CS over subject), cut between any two onset
   boundaries, 2-4 notes per voice, + first-2 / last-2 sub-pairs + inversions, deduplicated; pool: <= 1 bar, both voices
   >= 2 distinct notes, quaver grid, lower below upper. Chain: DFS over (kernel, reps) atoms <= 1 bar each summing to the
   episode, <= 8 segments, no adjacent same kernel, register-pruned per bar; sorted longest-first (the episode shrinks);
   a used-set memory of family combinations across episodes. Ear: none (the logged test never reached the kernel path).
   SERENDA EXTENSION: our complex is octave-invertible and certified, so a concurrent slice of S+CS1(+CS2) is certified
   in every part order -- at 3-4 parts a THREE-LINE kernel cut from the certified triple.
3. `builder/figuration/strategies.py` + `sequencer.py`. One-voice shape schedules: accelerating (two full laps, then
   halve each lap down to 2 notes), relaxing (trim the last note in the second half), static, dyadic (second half
   inverted), repeating (rule of three: fragment after two repeats); fragment = the first half. Degrees only (no rhythm),
   galant schemas. Line-local, so N-agnostic.
4. `motifs/fragen.py` (FRAGEN, 2026-02). Cell vocabulary = every 2+-note contiguous slice of the subject's head and
   tail, the answer and the CS, + inversions + diminutions (halved values, floor 1/16); bar-filling CHAINS of <= 3 cells
   (penalty: a join leap > 3 steps; a long note (> 3/16) mid-chain, the stall). Two-voice FRAGMENTS: a cell in CANON
   with itself (parallel) or with its own INVERSION (contrary-motion canon) at a 1- or 2-beat stagger, either voice
   leading, the spacing searched; CROSS-SOURCE pairs of chains from different families ranked by RHYTHMIC CONTRAST
   (mean note length ratio: a fast leader over a slow follower); beat-displaced variants (1/4, 1/2); each scored on the
   crotchet grid (>= 0.8 consonant strong beats, a weak-beat dissonance only as a stepwise passing note, no parallel
   perfects on strong beats, no cross-relation, no crossing, >= 5 semitones apart). Hold-exchange (a running cell over
   one held note) -- that is our dwell, the noodling: NOT taken. `FragenProvider`: a diversity memory by SIGNATURE
   (interval sequence, stagger, spacing, displacement, contrary) -- never a signature again until all are spent. Ear:
   none found (POC + integration plan; EPI-6 superseded it).
5. `motifs/thematic_transform.sequence_cell_knots`: ONE free line chained from motivic cells with a three-zone arc
   (identity -> invert/retrograde -> diminish), pitch continuity and family alternation -- Barok's companion / tail
   voice (knots, then a solver fill). Candidate for the fugue4 free part and a complementary line.

**Audit corrections to 0.1 (the Barok reader, wf_2900ba95-090):**
- Since EPI-7 (2026-03-09) every production Barok episode takes a NAMED technique (sequential_episode, then
  parallel_sixths, alternating): the paired-kernel chain path, its used-set and its exact landing were UNREACHABLE in
  production. FRAGEN was the live episode engine only in `andante260217`; strategies/sequencer are dead in the final tree.
- Every Barok verdict is Barok's Bob (an AI persona reading `.note`); no operator verdict is recorded. Useful ones:
  technique_1 fixed-step sequence "clearly audible as a sequence by the second repetition ... 4+ bars approaches
  monotony"; technique_5 acceleration "audible and immediate"; parallel sixths "the weakest moment" (a static loop);
  fragen cells "too short to fill the bar"; a cell-tiled running voice "predictable scale exercises"; chaining
  DIFFERENT kernels within one episode, judged at design level: "Different figures each bar. The ear has nothing to
  track" (`technique_roadmap.md:66-69`). "Third repetition is deadly boring" is not found in Barok or Serenda.
- Paired kernels as CODED cut at the UNION of both voices' attacks (the design said SHARED attacks): shifted rhythms,
  verticals NOT pre-certified; the pool filter silently drops every mirror inversion. Port the design rule (cut where
  all chosen parts attack), not the code.
- The landing schedule's front-loaded unequal steps break the one-step-per-lap invariant, and when the distance is
  under the bar count the last bars sit still. Port with a FIXED step; the start level or the lap count absorbs the
  remainder ("the bar count adapts, not the fragment", Barok `thoughts.md`).
- Reject also: the EPI-5b follower (a crotchet hold, a 2-3-note flick, a ~5/8 hold -- exactly the noodling support).
- Lineage: Serenda ported paired kernels once already (`src/episode` PairedSkeleton, ruling 2026-06-10) and FRAGEN's
  cell architecture (`pair_design.md` S9); the weave's `half_bar_cells` repeats the cut-anywhere fault.

### 0.2 Serenda (audit wf_2900ba95-090; the per-subsystem maps are in the session scratchpad `audit/r*.md`)

**Premise corrections.** The SPUN realizer is NOT the inventions' engine: since 2026-08-16 it runs only prelude,
praeludium and prelude_arch, at N=2; nothing in it runs above two parts; "two voices in dialogue with their own figures"
does not exist there (the runner tiles one cell; the peer's rhythm is a per-16th draw -- Bob: "changes rhythm almost
every bar with no motif behind it"); the operator's verdicts on its FABRIC are negative ("all cut from the same
cloth", "a pitched metronome", "one rhythm repeated ad nauseam", "ghastly parallel rhythms"). #0314 is `src/episode`'s
(Bob 1 developing / 7 harmonic bass / 2 inert). The "night and day" derivation-with-memory engine is DELETED. The
invention episode renderer (`src/episode`) runs only on non-woven 2-lead pieces; its dominant texture, the arpeggio
carrier (~90% of invention reps vs Bach 17-20%), is the "harmony filled in, not a melody" texture -- reject as a default.

**By design function** (verdicts: TAKE as-is / ADAPT / PORT the algorithm / REJECT):

| function | salvage | verdict |
|---|---|---|
| host, gates, keys | `weaver_search._assemble` gap branch (`weaver_search.py:140-152`): a WHOLE-GAP candidate stream [cursor, next entry or stamp.start) chained AHEAD of `march_candidates` (kept as the ranked backstop); a new coordinate kind makes the search's novelty set the cross-episode memory. Gates `gate_faults` + `weave_veto` + overlap; `station_key` per HALF BAR with `Placed.local_key` per note (a block is keyed once, raise-only); `as_heard`; the stamp as landing target | TAKE |
| harmony walker | `progression_planner` + `episode_sequence_draw` (a root per half bar; a same-key episode a Bach-drawn sequence) and `weave_march_plan.planned_levels` -- but a KEY-CHANGING episode walks only in `from_key` (`progression_planner.py:225-228`); the landing into the next key is missing; the plan's EpisodeSpec (lead, follower, device, keys) is not carried into the weave (needs a WeaveComplex field filled in `weaver._register_planned`) | TAKE + extend |
| arrival grade | `seam_grade_draw` (a drawn approach grade per interior arrival, from Bach) -- woven pieces stamp every seam "light" today | ADAPT |
| landing | `entry_seam_law.seam_lawful` (Bach 89/90; Bob RELEASED 2026-09-30); the invention free tail aimed at each voice's next opening pitch (#0435, Bob praised); `accompany_line`'s soft closing knot toward the next key area's first note | TAKE / PORT |
| laps definition | `theory/cell_sequence.statements_in_sequence` (constant-transposition blocks, any unit length) | TAKE |
| motif development verbs | `spin_restate` pure transforms (restate, retro, seq_mod, fragments) onto WeaveLine, head/tail only, fed the plan's step; `planner/cell_transforms.py` verbs (invert, retrograde, augment, diminish, step_run, subdivide) realised interval-faithful, never re-seated on chord tones; `spin_seam`'s melodic contract (no octave/falling-7th restart, leading-note duty) judged at the station key. REJECT the spin CHAIN (no memory, no laps, no shrink) and `subject_spin.yaml` as an episode grammar | PORT / ADAPT |
| a line's rhythm | `rhythm_answer` + `cs_build_rhythm` + `cs_build_table` (Bach's mined countersubject figures, beat by beat, answering the leader); `cs_build_figure` verbs | ADAPT / TAKE |
| complementary line (pitch engine) | (a) `cs_build` walk-with-envelope generalised to N partners (constructed CS: his ear preferred it 11-4 over solved, 2026-09-16; invention 004 "lovely"); (b) `canon_free_line.solve_free_line` (one free line vs any number of fixed `Placed`, follows grid local keys; canon bass "liked BOTH", but "figure_targets alone can't force the shape"; trio_continuo's walk/support refused by Bob); (c) `planner/line_kernel` exact Viterbi that leaves a reference line only to cure illegality (keep the motif's literal restatement as the reference) -- Bob preferred its lines 2026-10-02; (d) CP-SAT as a LEGALITY ORACLE / offline per row (one worker, ~1.5 s per 1-bar 2-voice solve; SolveFrame 2-3 voices; no rests; pairwise harmony only). `solve_episode_voice` with frozen neighbours (`src/episode`) is the same engine family | ADAPT -- choose in the design |
| supports / suspensions | `spun_suspension.py:76` predicate; `spun_support.py:137` ranking; the deleted ritornello `suspension.py` (`76c3e7117^`, 102 lines: prepare on a weak 16th, hold across the accent, resolve down a step to a chord tone; "3331 is brilliant" 2026-07-09); `spun_line_rock.rock_step` (prices the x-y-x-y see-saw = the organ pedal's D-B-D-B) on every support and bass | PORT / TAKE |
| who leads | his 2026-07-02 ruling (memory bach-prelude-grammar): the follower is HELD (clearest) or SPARSE, never broken -- "both busy = you lose who leads"; the deleted Fortspinnung tower's `answer.py` cost terms (`eef62753b^`) | CARRY the ruling |
| bass | the drawn Bach bass model + seesaw tier (spun); `leapbass_*` rhythm only; `canon_bass_plan.mixed_grid` (statement units then free runs -- replace its parity switch with laps-then-shrink) | ADAPT / PORT |
| breath | `phrase_breath_*` placement rule (30 s of motion, then the first suitable phrase end; comma; clausula) -- tied to spun runner windows; the wind breaths at woven joints were STOPPED (Bob refused attempt 2) | PORT the rule |
| memory | the weave's novelty set (new coordinate kind); FragenProvider signatures; the deleted derivation ledger's pool idea (`a230511ce^`; "the ledger is not what the music plays") | TAKE / PORT |
| measuring Bach (step 2) | `analysis/device/spin_parse` (validated on 15 inventions + 6 WTC fugues; needs a frag section), `detect_seq_runs`, `tools/research/mine_episode_material.py`, `mine_sequence_trio.py`; mined facts `sequence_trio_3v`, `texture_3v/secondary_roles`, `weave_support_4v`, `inventions/episode_material` | PORT as miners |

**Constraints the design must honour (audit):**
- At 3 parts (sinfonia, trio_sonata, organ_trio) unprepared dissonance, masked resolution and an exposed 2nd over a
  sustain are HARD everywhere (stricter than the checker): an accented passing tone or appoggiatura in a free line is
  refused; suspensions must be prepared and resolve. fugue4 relaxes them only away from interior cadences.
- Budget: 20000 search nodes, ~86 ms per node before `6dcff0ea9` (check_piece is ~70% of search CPU): the generator
  yields a SHORT ranked list of pre-certified candidates per gap, uses a cheap local check inside, and leaves the full
  gate to `_try` once per block.
- Still-binding bans (weave_problem_for_fable.md S6, weaver_algorithm.md S9 item 10): density-thinning as the way to
  make a voice recede; per-voice function labels; tuning weights or resting notes to silence a named fault.
- The cursor is the latest note-off of ANY part: silence a part left earlier cannot be filled.

## Outstanding list (session; empty at the commit gate)

1. **`weave_march_plan.march_windows` keeps every episode** (`e.sequence_step is not None`, but
   `EpisodeSpec.sequence_step: int = 0`, domain_plan.py:241, never None): every MODULATING free-walk episode also
   "follows the plan", and `planned_levels` then subtracts degrees read in different local keys (a C -> G walk can read
   as no step while the root moves a fifth). No test covers it. Found by the audit, verified. Fix where the new
   generator reads planned levels (build stage 1), with its own E011 screen: it moves woven pieces with a modulating
   episode.
2. **Docs stating the free-material ban / 3-voice-only episodes are out of date** (his 2026-10-04 ruling):
   `weave_problem_for_fable.md:227`, `weaver_algorithm.md:172` and S10, the `weave_dwell.py:7` docstring. Update with
   the generator's commit.

## 1. Bach's episodes, measured (step 2, 2026-10-04)

Tools (then in this folder, `tools/`; now `tools/fortspinnung/`): `bach_episodes.py` (canonical.db), `our_episodes.py` (our `.note`, the same reads),
`bach_episodes_report.py` (aggregates); data `bach_episodes.json`, `our_episodes_ours_organ_trio.json`; reports
`bach_episodes_middle.md`, `our_episodes_ours_organ_trio_middle.md`.

**Segmentation.** `tTheme` is NOT usable: it labels every head restatement `subject`, so Bach's head sequences INSIDE
episodes (BWV 847 bars 5-6, 9-10) read as entries, and its exact flag misses entries in other keys (847 bars 11, 15).
Instead: the subject from the corpus's opening read, an ENTRY a full statement (the subject's first half, 6-12 notes:
equal attack gaps after the first, the same contour, every note's diatonic offset from the first within a step -- a
tonal mutation moves one NOTE, bending both intervals around it), an episode a gap of >= half a bar between merged
statements, the exposition ending when every entering part has entered or at the first second entry. Fixed on the
way: the corpus opening reader takes BWV 847's bar-7 entry for the answer (its test allows the mutation at the first
interval only; 847 mutates its third note), so the answer is re-sought with the note-wise test. Validated by hand on
847 (entries 1, 3, 7, 11, 15, 20, 26, 29; episodes 5-6, 9-10, 13-14, 17-19, 22-26, 28 -- the textbook layout), 868,
869, 850.

**Populations** (preferred BWV movements, imitated openings): 14 four-voice WTC fugues (73 middle episodes), 22
three-voice WTC fugues (108), 14 sinfonias (40), 15 organ trio movements (39; ritornello-like, so their "episodes" are
long non-statement spans), 4 trio-sonata movements (15; BWV 1039 carries a keyboard part), 15 inventions (49).

**Caveats.** Material is a 5-note window match (exact rhythm, every interval within a semitone, direct or inverted,
at value / halved / doubled), so `free` is an UPPER bound (a diatonically re-shaped fragment reads free); `generic` =
a plain equal-value scale run. Diatonic steps use the corpus's sharp spelling (a flat-side key bends a step).
tHarmony roots are generous. Ours has no tHarmony (no harmony row).

| measure (middle episodes, p10/p50/p90 or share) | WTC 4v | WTC 3v | sinfonias | organ trios | OURS organ trio C 1/2/5/6 |
|---|---|---|---|---|---|
| episode length, bars | 0.5/2.5/6 | 1/3/12 | 0.9/2.5/5.8 | 2.1/12/36 | 2/4/8 |
| leader material: head / tail / CS / free | .08/.20/.29/.44 | .06/.17/.22/.54 | .16/.17/.11/.56 | .06/.10/.11/.73 | .06/.42/.14/.38 |
| follower free / other-part free | .58 / .65 | .61 / .69 | .60 / .78 | .73 / .86 | .80 / .81 |
| of matched notes INVERTED | .46 | .42 | .36 | .34 | **.06** |
| episodes with a lap run | .75 | .83 | .75 | 1.00 | 1.00 |
| LEADER time inside lap runs | 0/.17/.62 | 0/.46/.83 | 0/.38/.86 | 0/.31/.67 | **.67/.83/1.00** |
| lap unit beat / half bar / bar | .53/.27/.10 | .40/.32/.17 | (3-time) | (mixed) | .07/**.82**/.11 |
| laps 2 / 3 / 4+ | .73/.20/.06 | .75/.18/.07 | .67/.22/.11 | .73/.16/.10 | .56/.07/**.37** |
| constant step per run | .88 | .89 | .85 | .90 | **.58** |
| lap step (diatonic): -1 / -2 / +1 / +2 / 0 / 4th-5th (+-3, +-4) | .27/.14/.14/.15/.06/.22 | .33/.20/.12/.15/.05/.12 | .26/.23/.11/.09/.06/.22 | .20/.16/.14/.12/.19/.17 | .17/.23/.19/.09/.06/.20 |
| after a run: SHRINK (a half-unit restating its first half) | .15 | .15 | .27 | .16 | **.04** |
| episodes with imitation between parts; delay (beats) | .64; 1/2/4 | .62; .7/2/3.8 | .70; .5/2.7/4 | .95; .1/.75/3 | **.38**; 2/2.5/4 |
| leader : follower attack ratio | 1.0/1.2/2.0 | 1.0/1.4/2.3 | 1.0/1.4/2.8 | 1.0/1.1/1.4 | 1.2/**2.0**/2.8 |
| follower attacks per beat | 1.6/2.0/2.6 | 1.1/1.9/3.0 | 1.0/1.8/2.9 | 1.8/2.7/5.5 | 1.0/**1.25**/1.75 |
| leader vs follower: contrary / similar / oblique | .21/.17/.62 | .19/.18/.63 | .15/.22/.63 | .17/.17/.66 | .17/.16/.66 |
| OTHER parts: attacks per beat | 0/1.1/2.0 | .6/1.4/2.0 | .5/1.3/2.0 | .9/1.6/3.6 | .6/**.8**/1.3 |
| OTHER parts: time in notes >= 2 beats | 0/0/.44 | 0/0/.46 | 0/.18/.69 | 0/.02/.26 | .17/**.33**/.62 |
| OTHER notes >= 2 beats (share of notes) | .04 | .05 | .09 | .02 | **.17** |
| OTHER stepwise | .71 | .61 | .75 | .46 | .42 |
| suspensions per episode bar (mostly follower / other) | .60 | .42 | .27 | .21 | **0.00** |
| root motion per half bar: step / third / 4th-5th; held | .39/.22/.39; .17 | .37/.26/.37; .21 | .34/.29/.37; .16 | .25/.27/.48; .32 | (no tHarmony) |
| episodes ending in another key | .47 | .52 | .45 | .90 | (n/a) |
| a part resting >= 2 beats in the episode | .78 (the 4th voice) | .48 | .25 | .67 | .24 |
| parts sounding, first half -> last quarter | 3.13 -> 3.15 | 2.65 -> 2.64 | 2.75 -> 2.80 | 2.64 -> 2.72 | 2.62 -> 2.59 |

**What Bach's episodes are (the design's facts):**
1. SHORT: a median 2.5-3 bars in the fugues and sinfonias. About half of them END IN ANOTHER KEY.
2. SEQUENCE IS PART, NOT ALL: three in four episodes hold a lap run somewhere, but the leader spends a median
   17-46% of the episode in laps; the rest is free spinning with fragments. A run is mostly TWO laps (73-75%), at a
   CONSTANT step (85-90%), most often DOWN A STEP, then down/up a third; 4th/5th steps are a minority. After a run a
   new figure follows (~75%); a SHRINK (half the unit) follows 15-27% of runs. Units are short: a beat or a half bar
   (two thirds of runs in the WTC), a bar less often.
3. ALL PARTS SEQUENCE: lap runs are spread over leader, follower and the other parts almost evenly.
4. MATERIAL: the leader draws on the subject's TAIL and the COUNTERSUBJECT more than on the head; the head goes to
   followers and other parts as much as to the leader; a large share is INVERTED (a third to a half of matched notes).
   By a strict match half or more of every part is free.
5. IMITATION inside the episode in ~two thirds of them (organ trios 95%): a part restates another's figure a median
   two beats later (half a bar in 4/4; p10 half a beat to a beat), most often at the fourth/fifth.
6. THE FOLLOWER IS A BUSY LINE, NOT A SUPPORT: the leader attacks only 1.2-1.4 times as often as the follower
   (organ trios 1.1), the follower 1.8-2.7 attacks a beat; it sounds ~100% of the time, almost never holds, steps 67-74%. Their rhythms
   COMPLEMENT (oblique motion 62-66%: one moves while the other sustains); contrary and similar motion are equal
   (~.2 each). Lockstep, not similar motion, is the fault.
7. THE OTHER PARTS ARE LINES TOO: 1.1-1.6 attacks a beat (mostly eighths), notes of two beats or longer are 2-9% of
   their notes and four beats never; stepwise 60-75%; they CARRY THE SUSPENSIONS (0.2-0.6 per episode bar overall,
   most of them in follower and other parts). In four voices one part usually RESTS (78% of episodes): thinning by
   rest, not by holding. No measurable thinning toward the arrival.
8. HARMONY moves every half bar about four times in five (held 16-21%), by step ~.37, third ~.25, fourth/fifth ~.38
   (the fugues; organ trios .48 fifths).

9. BY REGISTER (`tools/fortspinnung/episode_registers.py`, parts ordered by mean pitch in the episode): in the fugues the BASS
   LEADS about half the episodes (WTC 3v 56 of 108, WTC 4v 30 of 73, sinfonias 16 of 40) -- a busy line (about 2
   attacks a beat), the part most in laps (WTC 3v median .46 of its time), leaping more than the upper parts (.17-.21
   of its intervals a fourth or wider); the SUSPENSIONS sit in the top and inner parts (.17-.31 per episode bar in the
   WTC) and almost never in the bass (.03-.06). The organ trios' PEDAL never leads but is no hold: 1.8 attacks a beat,
   leaps .36 of its intervals, in laps .53 of its time, never a held note (median 0). Ours: the pedal 1.2 attacks a
   beat, held .12, stepwise .33; the bass leads 1 episode in 21; upper parts held .17-.25 (Bach ~0).

**What ours does (organ trio C 1/2/5/6, the renders he heard), against the same instrument:**
the leader is in laps 83% of the time (Bach 17-46%), in half-bar units (82%), 4+ laps in 37% of runs (Bach 6-11%), at
an IRREGULAR step (constant 58% vs 85-90%: the parity march's flips and -- the outstanding defect -- planned levels
read across keys), almost never shrinking (4% vs 15-27%); little imitation (38% vs 62-95%), almost no inversion (6%
vs 34-46%); the follower attacks half as often as the leader (1.25 a beat vs Bach's 1.8-2.7); the other parts attack
0.8 a beat with a third of their time in notes of two beats or more (Bach 0-18%); and ZERO suspensions (Bach
0.2-0.6 per episode bar). That is "notes that aren't dissonant with the lead voice", in numbers.

**Corrections to the prompt's sketch (S5 item 3) the measurement makes:**
- "fixed unit, 2 laps, then shrink": two laps at a constant step is right; but a shrink follows only 15-27% of runs,
  more often a NEW figure (another lap run or free spinning), and laps fill well under half of an episode.
- "follower at ~2x or 1/2x the leader's density" (Barok) and "the follower held or sparse" (his 2026-07-02 ruling, made
  for the prelude's broken-chord carrier swap): Bach's FUGUE-episode follower runs at 0.7-0.9 of the leader's attack
  rate, a busy line made readable by COMPLEMENTARY rhythm, not by sparseness. **RULED 2026-10-04 (operator): the
  07-02 ruling binds the PRELUDE only; in the woven genres' episodes the follower is a busy line at Bach's rate,
  readable by a complementary rhythm (it moves while the leader sustains), never lockstep.**
- "contrary motion": Bach's episode pairs move contrary no more than similar; the fault in ours is not parallel cells
  but lockstep and wall-to-wall laps.
- "supports as short holds and suspensions inside lines": confirmed and sharpened -- the other parts are eighth-note
  LINES carrying the suspensions; held notes of two beats are rare, and one of four voices rests instead.

## 2. Design -- revision B (after critique round 1; round 2 owed: round 1 returned two FATALs)

**The spec is Bob's sentence and his:** play each part solo -- a melody with its own rhythm and direction, never
"notes that aren't dissonant with the lead voice". The S1 table is the DIAGNOSTIC; no number in it is a target.

**Two roots.** (1) Every supporting note is a HOLD (`weave_dwell` one tone a half bar, `weave_free` the same) -- Bach's
other parts hold 2-9% of their notes. (2) Every episode is a MARCH -- one cell pair copied up to four times by half
bars (the leader 83% in laps, 37% of runs 4+ laps), the third part holding under it.

**The cure (revised).** An episode is a KERNEL SEQUENCE: EVERY part carries a concurrent slice of the certified
three-line complex (S, CS1, CS2 -- the countersubjects now sing, `4c69e2964`), the lines EXCHANGED between parts at
the half bar and lapped by the plan's own unit (a bar) at the planned step, then spun on as a chain of other slices,
then landed. No part holds and NO part plays a solved filler line: the episode CounterpointSolver's chord-tone-pulled
line is what Bob heard on master's trio_continuo two reads running as "chord-tone filler, restrikes common tones" and
a walk that "circles inside a fifth" (trio_continuo.md S9.5, master `f0c905365`) -- round 1's FATAL F1; revision A
built its supports on it. Suspensions come as an explicit FIGURE at the kernel seams (S2). Every note under the same
gates; derived material (his "free material allowed" is not needed in S1/S2 -- the free solver is not trusted yet).

**Additive.** The march stays the ranked backstop of every gap the kernel episode cannot fill; nothing working is
removed.

### 2.1 Stage S0 -- the planned levels follow only planned sequences (outstanding item 1)

`weave_march_plan.march_windows` keeps an episode iff `e.sequence_step != 0` (verified by round 1: `episode_sequence_draw`
draws from (3, -3, 1, -1); `draw_step` asserts 1 <= |step| <= 3). A modulating free-walk episode then marches by the
parity table, as designed. Fixture: a modulating EpisodeSpec yields no window (the old predicate admits it). Readers of
`march_spans` / `planned_levels`: `weaver.py:72`, `weaver_search.py:150`, `tests/episode_sequence_draw_test.py:73-91`.

### 2.2 Stage S1 -- THE KERNEL EPISODE (a whole-gap generator ahead of the march)

**Hook (M008: `weaver_search.py` is at 79 of 80 statements, `_assemble` 29 of 30).** The gap branch moves into a new
module, `weave_gap_stream`, which returns the chained stream: KERNEL-EPISODE candidates for the whole gap [cursor, next
entry or stamp) when the cursor is the START of a planned episode window (never a re-entry after a march chunk), then
the march chunk stream exactly as today. `WeaveComplex.episodes` (every planned episode: window, from/to key,
sequence_step, device) is filled unconditionally in `weaver._register_planned`; `march_spans` is DERIVED from it (one
field, not two).

**The kernel.** A half-bar CONCURRENT slice of the three complex lines, cut at a half-bar line of the complex -- for a
1-bar complex its HEAD half or its TAIL half -- each line keeping its own notes (a note crossing the cut is cut there,
as `weave_line.sliced` does). Its ROOT is `theory.harmony_infer.implied_root` over the slice in the complex's key (the
harmony it was certified in). TAIL before HEAD: Bach's leader draws the tail and the countersubject before the head, and
a head kernel of a 1-bar subject is half the subject -- a stretto-like entry, not a fragment.

**The arrangement** (which part carries which line, a permutation of S/CS1/CS2 over the three carrying parts): the part
carrying S's slice -- the LEADER -- is never the part that carried the last entry's subject (the hand-off); the bass MAY
lead (Bach: about half the fugue episodes) except a PACED part (the organ pedal, `pace` in the formation: Bach's pedal
leads 0 of 39 episodes; it carries CS2, the bass-drawn countersubject); every slice seatable in its part's band at its
level (`weave_place.seatable`).

**The bar model** (the plan's sequence unit is a BAR: `sequence_progression`'s two-root model shifted per bar, round
1's major 1). Half 1: kernel K in arrangement A at the slot root r1. Half 2: the SAME K with the S-carrier EXCHANGED with
another part (A') at the slot root r2. The motif passes between parts at the half bar -- Bach's in-episode imitation,
a median half bar apart -- and in every half bar each part plays a DIFFERENT complex line than its neighbours, so the
rhythms answer each other beat by beat (the countersubject's answering rhythm) and never strike in lockstep: round 1's
FATAL F2 (a canon of one motif at a half-bar delay is lockstep by construction) is gone with T2.

**Laps.** The bar model restated in the next bar, every slice placed on ITS slot's planned root. On a SEQUENCED episode
the plan's roots are the model shifted by the drawn step each bar, so the realised lap step IS the drawn step. At most
TWO laps (Bach .73-.75 of runs; ours 37% at 4+).

**Spinning** (Bach's leader is OUTSIDE laps 54-83% of the time, stepwise, not scales -- round 1's major M3): after the
laps the episode goes on as a KERNEL CHAIN -- each half bar a DIFFERENT (kernel, arrangement) at its slot root, no lap
-- fragments of the complex following the walk, not a template.

**Levels and keys.** Each half bar is minted in ITS OWN slot key (`station_key` per half bar; `Placed.local_key` per
note; the alteration stays `as_heard`'s raise-only): the slice's level is the slot root's degree in the slot key less
the kernel root's degree in the complex key. On a modulating FREE WALK (no drawn step; and the sinfonia, which names no
`episode_sequences`) the same placement follows the walk's roots: a harmonised kernel chain, not a sequence (the
prediction claims no constant step there).

**The episode plan** (B = the gap in half bars; deterministic): from the left, a RUN of the bar model (two laps where
four half bars fit before the landing, one lap where only two do), then SPIN (a kernel chain) for the rest, then the
LANDING. A long gap (B > 10) takes a SECOND run with the other kernel half and another leader after the first spin.

**The landing** (round 1's major M4 and build major 2): the last half bar is a kernel at the planned closing root (a
delivering link closes on the next key's dominant, `_DOMINANT_CLOSE`), so the leader keeps spinning into the entry at
its own rate (Bach's leader does: .91-1.24 of its episode rate in the last half bar). The entry and stamp candidate
streams already seat near the gap's last pitch (W-6 `home_seat`, the stamps' nearest-pitch order). The entry-seam law
is NOT applied by the weave today; applying it moves every piece and is its own stage (2.4).

**Four parts (fugue4).** The three lines are carried by three parts; the fourth RESTS for the episode (his ruling,
2.4 item 1).

**The pedal's pace.** A paced part realises its slice at its pace exactly as the march does (`realize_line(pace=...)`).

**Certification and CPU (round 1's major 8).** A kernel's verticals are the certified complex's at one level per half
bar; the gate sees the transposed qualities, the half-bar and bar seams, the window and the veto. The generator gates
each SEGMENT incrementally against the prefix window as it builds (so a yielded candidate is pre-certified, a failing
segment prunes its continuations) with `gate_faults` plus an explicit beat-octave check (`find_pair_beat_octaves`)
on every formation -- fugue4 and the sinfonia have no home groups, so the veto's octave chains never run there (build
major 6). Candidates per gap: kernel half (2) x arrangement (<= 6) x exchange partner (2), ranked and capped at 12, each
a whole-gap block. Before code: time one candidate's build + gate and one gap's stream on organ_trio C 1, and register
the per-gap budget in S3.

**Memory.** A new coordinate kind `("kernel", half, arrangement, exchange)` keyed on the CONTENT (which line in which
tessitura role), novel first: no two CONSECUTIVE episodes share (kernel half, leader role). `recorded()` reads
`coord[0]`.

### 2.3 Stage S2 -- SUSPENSION FIGURES at the kernel seams

The solver route cannot reach a suspension (round 1: its licence needs a re-attack on a strong non-knot position, and
the fixed lines are sampled only at the line's own onsets). Ported instead as a FIGURE: the deleted ritornello
`suspension.py` (`76c3e7117^:src/grammar/figures/ritornello/suspension.py`, 102 lines; "3331 is brilliant",
2026-07-09) -- prepare on a weak subdivision, HOLD across the accent, resolve down a step. Applied at a half-bar seam
where a TOP or INNER part's last note before the seam lies a step above its first note after it (a descending-step lap
makes this common: Bach's 7-6 / 4-3 chains): the last note is tied across the seam and the new note arrives a
subdivision later as the resolution. Never the bass (Bach: .03-.06 per episode bar in the bass, .17-.31 in top and
inner parts). The suspended candidate is offered first, the plain one after it; the gate decides (a prepared
dissonance is lawful at three parts; masked resolution and the exposed second can refuse).

### 2.4 Deferred, and what the goal requires that this design does not address

1. **fugue4's fourth part in a kernel episode -- RULED 2026-10-04 (operator: "rest like Bach").** Bach rests one of
   four voices in 78% of four-voice episodes; in a kernel episode the part that carries no complex line RESTS, a whole
   voice dropping out (a three-voice episode), returning for the next entry. Not the fable's banned "sparser support".
   Which part rests: the one whose tessitura role the arrangement leaves empty, never the same part two episodes
   running.
2. **The entry-seam law in the weave's entry and stamp branches** (round 1 build major 2): moves every piece, its own
   stage and E011 screen.
3. **Supports during STATEMENTS** (stretto dwells; fugue4's free part during an entry): still holds. F1 rules out the
   solver line as their engine; a later design.
4. **The planner:** modulating episodes as sequences; the sinfonia's `episode_sequences` slice.
5. **Inversion** (Bach inverts a third to a half of borrowed notes): kernels are not inverted (an inverted three-line
   complex is not certified). Not addressed.
6. **Beat-unit runs** (Bach's commonest unit in the WTC, though 15-46% of them are plain scales) and motif quality of
   the 1-bar subjects.

## 3. Prediction -- revision B (registered before code; `our_episodes.py` on organ_trio C 1/2/5/6; fugue4 C 1 -- the
march backstop until 2.4.1 -- trio_sonata C 2 and sinfonia C 1 for errors and yield)

**S0:** marches inside MODULATING episodes move; everything before the first moved block byte-identical; after it, a
block whose prefix is identical is identical, and every other move is attributed to last pitch, window or novelty
(round 1 build major 10: the search is path-dependent).

**S1** (each line measured per PART, never only by role -- round 1's M1/M5):
- every part's time in notes of two beats or more: ours .17-.33 -> under .10 (Bach 0 to .18);
- the non-leading parts' attacks per beat: ours .8-1.25 -> 1.2-2.5 (Bach 1.1-2.7): every part carries a complex line;
- INTERLOCK (the share of the follower's attacks struck with the leader's; 1 = lockstep): ours .83 -> .45-.70 (Bach
  p50 .53 organ trios, .67 WTC / sinfonias);
- the WRIGGLE read (8-note windows whose span stays inside a fifth), per register: the organ trio's BASS ours .34 ->
  under .20 (Bach .11), top / inner .38 / .30 -> under .30 (Bach .27 / .24);
- the leader's time inside lap runs: .83 -> .35-.65; runs of 3+ laps: 0 (the cap); on sequenced episodes the realised
  lap transposition equals the plan's `sequence_step` in at least 90% of laps (a measure the build can fail, unlike
  "constant step", which every 2-lap run meets -- round 1 build minor 12);
- imitation with plain-scale echoes excluded: .38 -> above .55 (Bach .57-.63 fugues, .80-.90 trios; the exchange at
  the half bar);
- no two consecutive episodes share (kernel half, leader role);
- every seed that composed still composes; compose time under 2x; 0 errors.
**Must NOT appear:** a kernel episode heard as the subject again and again (a head kernel is half the subject; tail
first); a new checker fault class; beat octaves between a kernel seam's parts.
**S2:** suspensions per episode bar in top and inner parts 0 -> .1-.3, none in the bass; 0 added faults.

**Hard stops:** a surprising measurement against these lines; a seed that composed now refusing beyond one in eight; a
follow-on fault class; reaching for a weight or band to silence a named fault; Bob's solo-part answer still "notes
that avoid the lead" for any part; one failed attempt against a structural wall (the 20000-node budget, the raise-only
alteration, the 1-bar complex's two kernels being too few for variety).

**The Bob question** (per part, blind, organ trio C 1 and C 6 + one other): "play each part solo through the episodes:
a melody with its own rhythm and direction, or notes that avoid the lead? does an episode sound like the subject coming
back, or like spinning on from it?"

## 4. Tests (written with the code, run at the gate; each checker ships the input it must refuse)

- S0: `march_windows` refuses a modulating episode (the old predicate admits it) and keeps a sequenced one.
- S1: a kernel is a concurrent slice cut on a half-bar line (must reject a slice that is not concurrent or cut off the
  line); the arrangement never gives S to the part that carried the last entry nor to a paced part (must reject both);
  the exchange puts a different line in every part each half bar (must reject a lockstep pair: two parts on the same
  line); a lap's level equals the slot root's degree less the kernel root's (must reject the degree difference of two
  keys across a key change); never more than two laps of one bar model; the coordinate kind never collides with the
  march's; the generator yields only segment-gated candidates.
- S2: the suspension figure ties only where the note before the seam is a step above the note after it, in a top or
  inner part (must reject the bass and a leap); the plain candidate follows the suspended one.
- Targeted (flat `tests/`): `weave_march_four_part_test`, `weave_march_runner_test`, `weaver_search_test`,
  `weave_station_key_test`, `weave_support_test`, `episode_sequence_draw_test`, plus the new modules' tests.
  Byte-identity (line frames, other genres) is checked by the before/after compose diff, never a stored output (E008).

## 5. Critique round 1 (2026-10-04) and the fold

Two critics (build; music/gate), read-only, in the session scratchpad `critique_0.md` (music) and `critique_1.md`
(build).

| finding | fold |
|---|---|
| F1 FATAL: the support line's engine is the chord-tone-pulled solver master abandoned for this fault (trio_continuo S9.5) | supports dropped as a solver line: every part carries a complex slice (2.2) |
| F2 FATAL: T2 (one motif in canon a unit later) is lockstep by construction | T2 dropped; the exchange at the half bar keeps a different line in every part (2.2) |
| M1: per-half-bar support rotation leaves no part a line | roles held for a whole run; S1-as-supports folded into the kernel episode |
| M2: the support never sequences; Bach's bass leads half the fugue episodes and sequences most | every part laps with the bar model; the bass may lead (not a paced pedal) |
| M3: the grammar fills at most 5 half bars, no free spinning | the KERNEL CHAIN spins after the laps; the episode plan fills any B |
| M4: the landing silenced the leader | the landing is a kernel: the leader keeps spinning into the entry |
| M5: the predictions reward the noodle | per-part, interlock, wriggle, generic-excluded imitation, lap step = drawn step |
| M6 + build 3: no suspension mechanism | S2: the ritornello suspension FIGURE at kernel seams |
| build 1: the plan's sequence unit is a bar | the bar model laps per bar |
| build 2: the landing target is unknown at gap time | aim at the closing root; seam law deferred to its own stage |
| build 4, 5, 7: dwell-backstop gating, `solve_free_line`'s limits, the pedal's pace | moot (no solver line); pace kept via `realize_line` |
| build 6: rebase; no beat-octave guard in fugue4 / sinfonia | worktree fast-forwarded to `f0c905365`; explicit beat-octave check in the generator |
| build 8: CPU unbounded | incremental segment gating, cap 12, timed before code |
| build 9: M008 | the gap branch moves to `weave_gap_stream` |
| build 10: S0's hard stop unsound | path-dependent identity (S3) |
| build 11, 12; music m1-m3 | T1 subsumed by kernels; vacuous predictions replaced; novelty keyed on content; one harmony source (the kernel's own, placed on the slot root) |
