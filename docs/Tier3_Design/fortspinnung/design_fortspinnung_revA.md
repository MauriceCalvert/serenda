# Fortspinnung for the woven genres -- revision A (S2, drafted 2026-10-04 before critique round 1)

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

## 2. Design (draft for the one critique round)

**The spec is Bob's sentence and his:** play each part solo -- a melody with its own rhythm and direction, never
"notes that aren't dissonant with the lead voice". The S1 table is the DIAGNOSTIC that says where ours departs from
Bach; no number in it is a target.

**Two roots, two cures.** (1) Every supporting note is a HOLD (`weave_dwell`: one consonant tone a half bar;
`weave_free`: the same per half bar) -- the dwell law measured Bach's holds correctly, but Bach's other parts hold
2-9% of their notes; the weave makes the hold their ONLY texture. Cure: SUPPORTS ARE LINES. (2) Every episode is a
MARCH -- one certified cell pair copied up to four times by half bars (the leader 83% of its time in laps, 37% of runs
4+ laps, irregular steps). Cure: an episode is SPUN -- a short gesture grammar (a run of two laps, then a new figure or
a shrink, then a landing), with imitation and inversion, over the planned harmony. Free material is allowed (his
ruling 2026-10-04), derived material preferred, every note under the same gates.

**Additive.** The dwell stays as the ranked backstop of S1's line, the march as the ranked backstop of S2's spun
episode (the pattern the planned levels already use ahead of the parity march). Nothing working is removed; a gap or
a support the new path cannot fill is filled exactly as today.

### 2.1 Stage S0 -- the planned levels follow only planned sequences (outstanding item 1)

`weave_march_plan.march_windows` keeps an episode iff `e.sequence_step != 0` (a drawn step is never 0:
`episode_sequence_draw` and `draw_step` draw from runs of non-zero steps). A modulating free-walk episode
(`from_key != to_key`, `sequence_step` 0) then marches by the parity table, as its design says, instead of
`planned_levels` subtracting degrees read in two local keys. A test fixture: a modulating EpisodeSpec yields no march
window (must-reject: the old predicate admits it).

### 2.2 Stage S1 -- SUPPORTS ARE LINES (one engine for every held support)

Every site that mints a held support -- `weave_march.copy_notes` (`dwell_note` / `dwell_pair`), `weave_stretto`
(`dwell_note` / `dwell_pair`), `weave_free.free_support` (fugue4's free part, in `weaver_station` and
`weaver_exposition`) -- first offers a SUPPORT LINE over the same span, and keeps the dwell as the ranked backstop.
The stamp's `chord_support` (an interior cadence's own chord) is unchanged.

`weave_support_line.support_line(*, cx, moving: list[Placed], voice, onset, span, prev, lane, grid, prov) ->
list[Placed] | None` (new module; a sibling `weave_support_rhythm` for the rhythm):
- **Rhythm -- it ANSWERS the parts that move.** Beat by beat from J. S. Bach's mined countersubject figures
  (`cs_build_table.cs_figure_table`, the table the countersubject fix just landed on): the attack count from the
  mine's row for the moving parts' attacks in that beat, the 16th pattern never one a moving part strikes there where
  the mine offers another (the `avoid` rule), a held beat where the mine holds (a TIE across the next strong beat --
  the suspension's opportunity). Compose time takes NO RNG (realisation is deterministic): the patterns are
  ENUMERATED per beat in the mine's frequency order, rotated by a stable hash of (onset, voice) for variety, and the
  first rhythm whose pitches solve and gate wins. `cs_build_rhythm.draw_rhythm` is the line frames' RNG draw; its
  per-beat row read is factored out and shared, so the line frames stay byte-identical. Off the crotchet beat (an
  imported 6/8 / 3/8 / 2/2 woven piece) S1 offers no line: the dwell serves, as today.
- **Pitches -- the episode CounterpointSolver** through `canon_free_line`, split into `try_free_line` (returns None:
  a weave candidate is REFUSED, never asserted) and `solve_free_line` (the canons' and trio_continuo's asserting
  caller, unchanged). Fixed = the moving parts over the span plus the surface sounding into it; the frame key = the
  slot's local key at `onset` (`station_key`), every note's `local_key` set; the band = the dwell's own lane
  (`dwell_lane`: the side of the pair Bach's holds sit on, under the planned apex) widened to the part's band; open
  knot SOFT at `prev` (the line continues its own register, #0430's reason); chord tones HARD on the strong beats from
  the grid slot; `no_loops`; a melodic line (no `common_tones`). The solver's own suspension reward prices a prepared
  dissonance resolving down by step on a held beat; an unprepared or accented one is refused by the gate at three
  parts anyway, so the solver's config forbids it there (`unprepared_strong_dissonance`, `accented_passing_cost` raised
  to a refusal for this caller only).
- **Gate:** the candidate block (moving parts + line) passes `gate_faults` + `weave_veto` exactly as a dwell copy
  does; a line that fails falls to the next rhythm, then to the dwell.
- **Four parts:** two supports -- the upper solved first, the lower against the moving parts and the upper (the order
  `dwell_pair` uses).
- **Memo** (L025, pure): keyed by (moving notes, voice, onset, span, prev, lane, local key) -- the march table's
  probe re-asks the same copy many times.

### 2.3 Stage S2 -- THE SPUN EPISODE (a whole-gap generator ahead of the march)

`weaver_search._assemble`'s gap branch, when the gap [cursor, next entry or stamp) is at least one bar and lies inside
a planned EPISODE window, chains a SPIN stream (whole-gap candidates) AHEAD of the first chunk's march candidates; on
refusal or backtrack the march chunks remain. The plan's EpisodeSpec (lead, follower, device, keys, step) reaches the
weave through a new `WeaveComplex.episodes` field filled in `weaver._register_planned` (as `march_spans` is).

**The gesture grammar** (a spine with a short partner list, from S1's facts; B = the gap in half bars):
- B <= 2: a LINK -- the landing alone.
- B >= 3: RUN (one motif unit, TWO laps at the planned step) -> CONTINUATION (B - 3 >= 1: a SHRINK -- the unit's
  first half, two laps -- or, where B - 3 >= 2, a SECOND RUN with another motif, texture and leader) -> LANDING (the last
  half bar). Never more than two laps of one unit (Bach: 4+ laps 6-11% of runs; ours 37%).
- The first run's LEADER is a part that did not carry the last entry's subject (the hand-off into the episode); the
  second run's leader is another part.
- **Unit**: a half bar (the planned harmony's own step; Bach's beat-unit runs, his commonest, come after S2 -- see 2.6).
- **Levels**: each half bar is minted in ITS OWN slot key (`station_key` per half bar, `Placed.local_key` per note),
  the unit placed so its harmony follows the slot's planned root: the level is the root's degree in the slot's key
  less the unit's own root degree in the complex (whose harmony the complex certified). Steps across a key change
  are folded from the ROOT pitch classes (`mine_episode_sequences`' fold), never by subtracting degrees of two keys.

**The run's two carrying parts -- two textures** (both busy lines, his 2026-10-04 ruling; complementary rhythm):
- **T1, the PAIRED KERNEL** (Barok EPI-6's design rule, Serenda's extension): the leader carries a half-bar slice of one
  complex line, the follower the CONCURRENT slice of another line at the same time in the complex -- cut where both
  attack (the design rule Barok's code broke). The pair sounded together in the certified complex, its rhythms
  answer each other by construction (the countersubject's answering rhythm), and it is certified in every part order
  (octave-invertible). Lapped at one level per lap.
- **T2, the IMITATIVE PAIR** (FRAGEN; Bach's in-episode imitation, 62-70%, a median half bar apart): the leader states
  a half-bar motif, the follower restates it one unit later at the fourth / fifth / octave below or above, or INVERTED
  (FRAGEN's contrary-motion canon; Bach inverts a third to a half of his borrowed notes); both lap. Certified at the
  plan's levels like `sequence_models_at` (a memoised table per complex and level tuple).
- **Motifs**: half-bar slices of S, CS1, CS2 that start on a beat where the line attacks, from the line's HEAD (its
  first notes) or TAIL (its second half) -- never an arbitrary interior slice (Barok's recognisability lesson; Bach's
  leader draws tail and CS before head). Direct before inverted.
- **The other part(s)**: S1's support line over the whole run (fixed: the carriers), one line per segment.

**The shrink**: the unit's first half (a beat), lapped twice at the planned step, by the same carriers.
**The landing**: the last half bar; every part a support line (S1's engine) with a SOFT closing knot toward its first
pitch in the next entry or stamp, the entry-seam law (`entry_seam_law.seam_lawful`, Bach 89/90) refusing a candidate
whose join breaks it.

**Memory and ranking**: a new coordinate kind `("spin", texture, motif, leader, unit)`, novel first (the search's
novelty set becomes the cross-episode memory, FRAGEN's signature rule); textures alternate across a piece's episodes
(T1, T2, ... rotated by the episode index), motifs ranked tail / CS before head, direct before inverted. At most 12 spin
candidates per gap, then the march (the 20000-node budget: each candidate costs a node and a ~6-bar gate).

### 2.4 Compose time, not offline (the trade-off asked for)

OFFLINE (solve and certify episode models per library row in the sweep): certified once, stored with the row; but the
models depend on the formation's seats and bands, the planned harmony, the station keys and the surface around the
gap, none of which a row knows, so the compose would still have to gate them -- and every row would carry tables for
every texture x motif x level, re-swept whenever the grammar changes. COMPOSE TIME (chosen): the T1/T2 tables are
cheap pure functions of the complex and the level tuple, memoised exactly as `_MODEL_MEMO` / `_PLANNED_MEMO` are; the
support line is a small DP per span, memoised; the price is search CPU, bounded by the 12-candidate cap and measured
at the S1 gate (hard stop below).

### 2.5 Stage S3 -- deferred: the four-part episode REST

Bach rests one of four voices in 78% of his four-voice episodes (S1). The fable's S6 bans density-thinning "as the way
to make a voice recede"; a whole voice dropping out is texture, not a sparser support -- but it is his call. ASK before
building; not in S0-S2.

### 2.6 What the goal requires that this design does not address

1. **A modulating episode's HARMONY walks in its starting key** (`progression_planner._episode_harmony`: a free walk in
   `from_key`); the key changes at the next entry's slot. S2 lands each part's pitch on the entry, but the walk does not
   prepare the new key (a pivot / its dominant) -- a planner change that would move every imitative genre (inventions,
   duetto); not in scope, ask.
2. **Beat-unit runs** (Bach's commonest unit in the WTC, .40-.53 of runs) and second-level shrinking: after S2.
3. **Motif quality**: the motifs are slices of our 1-bar subjects, wider and leapier than Bach's (his later "subject
   coherence" work).
4. **Breath at arrivals**: the stamps already breathe; Bach shows no measurable thinning toward the arrival; nothing
   new.
5. **The free part's motif in statements** (fugue4's fourth part during an entry): S1 makes it a line, not a motif.

## 3. Prediction (registered before code; measured by `our_episodes.py` on organ_trio C 1/2/5/6, plus fugue4 C 1,
trio_sonata C 2, sinfonia C 1 for errors and Bob)

**S0** (master's library and the worktree's short library alike): marches inside MODULATING episodes move (the parity
march replaces the cross-key levels); marches inside same-key sequenced episodes and every statement byte-identical;
under 15% of notes move per piece; constant-step runs rise above .58. Hard stop: any same-key-episode note moves.

**S1:** OTHER parts (the S1 table's row): attacks per beat .8 -> 1.0-1.6; time in notes of two beats or more .33 ->
under .15, and such notes under 10% of their notes; suspensions per episode bar 0 -> .1-.4; stepwise .42 -> above .55.
The march's carrying cells mostly unchanged (the same models win where the line gates; a changed model is a re-routed
gate, named per piece). Role census: `dwell` share falls below .05 of each part's time, `line` takes it. Every
composing seed still composes with 0 errors; compose time under 1.5x. Must NOT appear: a new fault class in the
checker; the support doubling a carrier in octaves on the beat (the veto); a support crossing into a carrier's lane.
**S2** (on S1): leader time inside lap runs .83 -> .25-.55; runs of 4+ laps .37 -> under .10; constant-step runs .58 ->
above .85; a shrink after a run .04 -> .10-.30; episodes with imitation .38 -> above .55; inverted share of matched
notes .06 -> above .15; within a piece no two episodes share (texture, motif, leader). Compose time under 2x of S0.

**Hard stops (any one ends the stage; written diagnosis, way_of_working):** a surprising measurement against the lines
above; a piece that composed now refuses (yield) beyond one seed in eight; a follow-on fault class; reaching for a
weight or band to silence a named fault; Bob's solo-part answer on the support (S1) or the carriers (S2) still "notes
that avoid the lead"; one failed attempt against a structural wall (the 20000-node budget, the raise-only alteration).

## 4. Tests (written with the code, run at the gate; each checker ships the input it must refuse)

- S0: `march_windows` refuses a modulating episode (old predicate admits it) and keeps a sequenced one.
- S1: `support_line` answers (no beat strikes a moving part's 16th pattern where the mine offers another -- must
  reject a lockstep candidate); refuses (None) where no line solves, never asserts; spells every note in the slot's
  local key; the rhythm enumeration is deterministic (same inputs, same line) and rotates with the onset hash;
  `try_free_line` returns None on an infeasible grid while `solve_free_line` still asserts.
- S2: T1 kernels are concurrent slices cut where both parts attack (must reject a union-of-attacks cut); T2 follower
  restates the leader's unit at the delay (must reject a shifted rhythm); no unit laps more than twice; levels across
  a key change fold from root pitch classes (must reject the degree difference of two keys); the spin coordinate never
  collides with the march's (`recorded` reads coord[3]).
- Targeted (flat `tests/`): `weave_dwell_law_test`, `weave_dwell_pair_test`, `weave_free_test`,
  `weave_march_four_part_test`, `weave_march_runner_test`, `weave_stretto_parts_test`, `weave_support_test`,
  `weaver_search_test`, `weave_station_key_test`, `canon_bass_grid_test` and `accompany_test` (the asserting
  `solve_free_line` caller unchanged), `tests/counterpoint/cs_build_test` (byte-identical line frames), plus the new
  modules' own tests. The landing's seam check reads `entry_seam_law.seam_lawful(closing, openings, opening_vertical)`
  per pair against the next block's openings (`StampOpening`).
