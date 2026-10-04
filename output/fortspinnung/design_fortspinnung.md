# Fortspinnung for the woven genres (design, in progress)

Session nvoice-remaining, 2026-10-04. The cure for NOODLING: "if i play the 2nd voice solo, there's no melody, no
rhythm, it's just notes that aren't dissonant with the lead voice." His rulings: free material is ALLOWED ("counterpoint
without fortspinnung is like ice cream without chocolate"; the weave's old ban was erroneous), gated by the same
counterpoint laws; 1-bar subjects kept; short sweeps while refining. Resume prompt:
`serenda-wt\_prompts\continue_noodling_fortspinnung.md`.

Status: REVISION C BUILT (S0 + S1, 2026-10-04/05) and REFUSED at Bob on faults the spun episode introduces (S7.4):
recorded, NOT landed -- code, tests, the mined bound and `tools/fortspinnung/diagnose_spin.py` (it wraps the unlanded
build) on `s/fortspinnung-s1-record` (do NOT ff); this doc and the other measurement tools on master. S7.5 lists what a
next revision must answer.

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
| measuring Bach (step 2) | `analysis/device/spin_parse` (validated on 15 inventions + 6 WTC fugues; needs a frag section), `detect_seq_runs`, `tools/mine_episode_material.py`, `mine_sequence_trio.py`; mined facts `sequence_trio_3v`, `texture_3v/secondary_roles`, `weave_support_4v`, `inventions/episode_material` | PORT as miners |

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

1. **(S0 of the build, S7.1: built on the record branch, 0 notes moved on the screen set; lands only with S1.)**
   **`weave_march_plan.march_windows` keeps every episode** (`e.sequence_step is not None`, but
   `EpisodeSpec.sequence_step: int = 0`, domain_plan.py:241, never None): every MODULATING free-walk episode also
   "follows the plan", and `planned_levels` then subtracts degrees read in different local keys (a C -> G walk can read
   as no step while the root moves a fifth). No test covers it. Found by the audit, verified. Fix where the new
   generator reads planned levels (build stage 1), with its own E011 screen: it moves woven pieces with a modulating
   episode.
2. **(Fixed on master with this record: the ruling's text, independent of the generator.)** Docs stating the
   free-material ban / 3-voice-only episodes were out of date (his 2026-10-04 ruling):
   `weave_problem_for_fable.md:227`, `weaver_algorithm.md:172` and S10, the `weave_dwell.py:7` docstring.

## 1. Bach's episodes, measured (step 2, 2026-10-04)

Tools (`tools/fortspinnung/`, moved from this folder 2026-10-05): `bach_episodes.py` (canonical.db), `our_episodes.py` (our `.note`, the same reads),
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

9. BY REGISTER (`tools/episode_registers.py`, parts ordered by mean pitch in the episode): in the fugues the BASS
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

## 2. Design -- revision C (after critique rounds 1 and 2; FRAGEN folded in at his request)

**The spec is Bob's sentence and his:** play each part solo -- a melody with its own rhythm and direction, never
"notes that aren't dissonant with the lead voice"; and an episode must sound like spinning ON from the subject, not
the subject coming back. The S1 table is the DIAGNOSTIC; no number in it is a target.

**Two roots.** (1) Every supporting note is a HOLD (`weave_dwell`, `weave_free`); Bach's other parts hold 2-9% of their
notes. (2) Every episode is a MARCH of one cell pair by half bars (the leader 83% in laps, 37% of runs 4+ laps), the
third part holding under it.

**The cure.** An episode is SPUN from the certified three-line complex (S, CS1, CS2 -- the countersubjects sing since
`4c69e2964`) by a small set of TEXTURES, each a bar model lapped at most twice at the planned step, chained with other
textures, and landed -- every sounding part carrying a complex line or a fragment of one, the subject in at most one
run per episode, a part RESTING where Bach rests one. No part holds; NO part plays a solved filler line (the
chord-tone-pulled episode solver is what Bob heard as "chord-tone filler" on master's trio_continuo, S9.5 -- round 1's
FATAL F1). Every note under the same gates. Additive: the march stays the ranked backstop of any gap the generator
cannot fill.

### 2.1 Stage S0 -- the planned levels follow only planned sequences (outstanding item 1)

`weave_march_plan.march_windows` keeps an episode iff `e.sequence_step != 0` (a drawn step is never 0: `(3, -3, 1, -1)`,
`draw_step` asserts 1 <= |step| <= 3). A modulating free-walk episode then marches by the parity table. The
`march_follows_plan` gate (`weaver.py:72-73`) stays on the field: the sinfonia DOES plan same-key `D.sequence` panels
(its `device_grammar` is the inventions'), so lifting the gate would move its marches. Fixture: a modulating
EpisodeSpec yields no window (the old predicate admits it).

### 2.2 Stage S1 -- THE SPUN EPISODE (a whole-gap generator ahead of the march)

**Hook.** The gap branch moves into a new module `weave_gap_stream` (M008: `weaver_search.py` is at 79 of 80,
`_assemble` 29 of 30), returning the chained stream: SPUN candidates for the whole gap [cursor, next entry or stamp)
when the gap is at least one bar and the cursor lies in a planned episode window with no block of that window placed
yet, then the march chunk stream as today. `_added_faults` / `_window_faults` move into their own module
(`weave_window_gate`, no circular import). `WeaveComplex.episodes` carries every planned episode (window, from/to key,
sequence_step) from `weaver._register_planned`; `march_spans` is derived from it under the same `march_follows_plan`
gate.

**Material: three cuts of the complex, all certified or gated.** The complex is asserted ONE bar long (the 1-bar
frames, his ruling; a 2-bar complex is out of scope and asserted).
- **HALVES.** Each line's notes whose onset lies in the first or the second half bar. A note crossing the half bar is
  clipped there; the half that starts with a hole (68% of rows have a line sustaining across beat 3) begins with the
  part HOLDING its previous note into the hole -- the SEAM TIE: never a re-strike (which would add a co-attack and erase
  the answering rhythm's syncopation), and the tie is the place a suspension can form (S2).
- **HARMONY.** A half's root is the frame's own skeleton: every 1-bar row is `harmonic_skeleton: ['I']` / `['i']`, so
  both halves stand on the tonic (round 2: `implied_root` read the halves as degree 1 only ~26%; the skeleton is what
  the complex was certified over). A half placed on a slot root r sits at level = degree(r) - 1, folded against the
  previous lap's level as `planned_levels` folds (never a mod-7 jump).
- **ARRANGEMENTS.** Which part carries which line: drawn ONLY from the row's certified `triple_clean_orders`
  (`counterpoint.certify.clean_orders`: in 8 of 26 rendered rows the organ trio's natural swap is not clean). A paced
  part (the organ pedal) never carries S. Where the formation rotates owners (organ_trio `lines_lead`, trio_sonata
  `rotation`, `cx.owners`), the bar's OWNER carries the running line, as the march gives it the running cell; elsewhere
  the part that carried the last entry's subject (role `S` or `Sinv*`) does not lead the episode's first run.

**Textures** (each a BAR MODEL: what every part plays in the bar's two halves; a run laps it once or twice):
- **K3 -- the three-line kernel.** Half 1: a half H of all three lines in arrangement A; half 2: the OTHER half H' (never
  the same half twice) in a DERANGEMENT of A (a 3-cycle: every part changes line at the half bar -- round 2's FATAL N1:
  a two-part swap left the third part restating one cell four times per run, in the organ trio always the pedal). The
  S-carrier never plays H=HEAD then H'=TAIL in one part (that is the subject whole: a false entry, round 2 build 9).
- **K2 -- the countersubject pair.** CS1 and CS2's half over two parts (the pair is octave-invertible in every row),
  exchanged at the half bar, the third part RESTING (Bach rests a part in .48 of WTC 3v, .67 of organ-trio, .78 of WTC 4v
  episodes). S-free: the episode spins on without the subject (round 2's FATAL N2: K3 alone put S in every half bar).
- **X -- the crossed pair.** Two halves of DIFFERENT lines and different positions (S-tail over CS1-head, CS2-tail over
  S-head, ... 8 per row): NEW verticals from the subject's own material -- development, not restatement -- gated (never
  certified as a pair); the third part carries the remaining line's half or rests.
- **C -- the FRAGEN canon** (his "fold fragen in", 2026-10-04). A tail or countersubject half-bar cell c (>= 4 notes, not
  a plain equal-value scale) in the leader, the same cell -- or its INVERSION, FRAGEN's contrary-motion canon -- in the
  follower ONE BEAT later (off the half-bar grid: Bach's p10 imitation delay is half a beat to a beat; round 1's F2
  was a canon at the unit's own delay), each part continuing with its line's next half after c (so each part states c
  once per bar); the third part carries the remaining CS half or rests. Ranked by FRAGEN's rhythmic contrast (the
  follower's mean note length against the leader's), gated, and REFUSED when the follower strikes with the leader on
  more than Bach's p90 of its attacks (interlock .73 organ trios, 1.0 in the fugues -- so the bound binds the trios).
  C brings back inversion (Bach inverts a third to a half of his borrowed notes).

**Ranking within a texture: lowest interlock first** (round 2 build 5: a kernel inherits the complex's own coincidence,
p50 .80, and the TAIL is often the most interlocked half -- so the half with the lower measured interlock goes first,
and a half whose countersubjects both strike with S on every attack (interlock 1.0) is refused in the trios).

**The episode plan** (B = the gap in half bars; deterministic):
- B < 2: the march backstop.
- A RUN of one texture (two laps where four half bars fit before the landing, one where two do), then SPIN: a chain of
  OTHER textures/cuts, each half bar different, no lap; a long gap (B > 10) takes a second run with another texture and
  another leader.
- S (the subject's line) in AT MOST ONE run per episode and NEVER in the landing (it arrives at the entry, never just
  before it).
- No part states one half-bar cell more than TWICE in a row (a check on the whole plan, round 2 N1).
- **On a sequenced episode** each lap lands on the plan's roots (the drawn step per bar); **on a free walk** (modulating
  episodes after S0) NO laps -- spin only (round 2 N4: "the cells are never moved by a fixed interval, so this is not a
  sequence" was blind Bob's refusal of exactly that).

**The landing.** The last half bar: an S-free texture (K2, X without S, or C) at the planned closing root (a delivering
link closes on the next key's dominant); the leader keeps moving into the entry (Bach's leader: .91-1.24 of its
episode rate in the last half bar). The entry and stamp streams already seat near the gap's last pitch. The entry-seam
law in the weave is its own stage (2.4).

**Seats and levels** (round 2 build 6): each (part, line) is seated ONCE per run at level 0 (a new `weave_spin_seat`
module; `weave_place.py` is at 80 of 80) and moved by the lap levels; at an exchange seam the part's new line is seated
to JOIN its previous pitch (the reach rule `home_seat` applies to fugue4's home-apex parts today; here to every
formation), so a seam never leaps arbitrarily.

**Four parts (fugue4) -- his ruling, "rest like Bach".** Three parts carry lines; one RESTS from a half-bar seam to the
episode's end (Bach: the resting voice is silent a median half of the episode, the rest reaches the end .53 of the time,
and that voice states the next entry .61 of the time): the resting part is the NEXT ENTRY's lead voice
(`entries[k].lead_voice`, known at the gap) where that part is not the foundation, else another non-foundation part
(the bass never rests: `orbit` certifies no free part on the foundation).

**Certification and CPU** (round 2 build 7). The generator gates each SEGMENT as `_try` does -- `as_heard` (raises,
presence rests), `_window_faults` (the gate kinds and the veto, `beat_octaves` read from the same `check_piece` call),
overlaps -- and re-gates each seam when the next segment is appended (the speller reads the next note), spending ONE
budget node per segment gate, so the 20000-node wall still bounds wall time (a 6-bar 3-part window gate: 15.9 ms,
measured). Candidates per gap: textures (4) x cuts x arrangements (from the clean orders), ranked, capped at 12.
Before code: time a candidate and a gap's stream on organ_trio C 1 and register the budget. **Registered (S1(d),
2026-10-04):** one 6-bar window gate 12.5 ms median at three parts (organ_trio C 1), 16.8 ms at four (fugue4 C 1); a
gap spends at most 120 segment gates (~3 s) over at most 12 candidates, one search node each.

**Memory.** A coordinate kind `("spin", texture, cut, arrangement-content)`; the previous episode's texture and
leader are read from the prefix's `prov` (the novelty set is unordered): no two CONSECUTIVE episodes share (texture,
leader role). Each gap's kernel-vs-march outcome is recorded on `WovenBody` and logged, as planned-vs-parity marches
are (L021 visibility).

### 2.3 Stage S2 -- SUSPENSIONS, ported with their guarantee

Round 2 (build 8, music N5): the ritornello `plan_suspension` (`76c3e7117^`) chooses PITCHES -- a preparation a step
above a chord tone of the accent harmony, dissonant against the accent's bass, resolving down a step, never onto the
bass's octave, and only where the harmony changes at the accent. S2 ports those tests (not the retiming alone) onto a
Placed block: at a SEAM TIE (S1) or a weak-beat note held into a strong beat, a hold is kept only if it is a textbook
suspension by those tests, prepared by at least an eighth (Bach's are held longer than a 16th before the beat .98-1.00
of the time), and only where the delayed note is longer than the delay. Where Bach puts them: in a part that is NOT
lapping (his episode suspensions sit outside runs .38-.47, at lap seams only .07-.15; `sequence_trio_3v` finds no
suspension-chain idiom in sequence bars) -- so in SPIN segments and the non-carrying part, top or inner, never the bass.
One variant order: all suspended, then none.

### 2.4 Deferred, and what the goal requires that this design does not address

1. The ENTRY-SEAM LAW in the weave's entry and stamp branches: moves every piece; its own stage and E011 screen.
2. SUPPORTS DURING STATEMENTS (stretto dwells; fugue4's free part during an entry): still holds; F1 rules out the
   solver line as their engine; a later design.
3. THE PLANNER: modulating episodes planned as sequences (today a free walk in `from_key`, so they get spin only).
4. Inversion outside C; augmentation / diminution (`cell_transforms` verbs, PORT); beat-unit runs (Bach's commonest WTC
   unit, though 15-46% of them plain scales); the 1-bar subjects' motif quality (his later subject work).
5. A 2-bar complex (asserted out).

## 3. Prediction -- revision C (registered before code; `our_episodes.py` on organ_trio C 1/2/5/6 for the measures;
fugue4 C 1, trio_sonata C 2, sinfonia C 1 for errors, yield and Bob)

**S0:** marches inside MODULATING episodes move; everything before the first moved block byte-identical; after it a
block whose prefix is identical is identical, every other move attributed to last pitch, window or novelty.

**S1** (per PART, never only by role; the measures the build can FAIL, round 2 build 12 / music N7):
- no part states one half-bar cell more than twice in a row (laps measured per part at the half-bar unit): ours today
  4+ in 37% of runs -> 0;
- the share of episode half bars that sound a verbatim complex half with S in it: under .35 (K3 is one texture of four,
  S in at most one run, never in the landing); ours today: the march's cells are complex slices in every half bar;
- distinct cells per part per episode: at least 2 in episodes of 2 bars or more;
- the organ trio's PEDAL: windows of 8 notes inside a fifth .34 -> under .20 (Bach .11); attacks per beat 1.2 -> at
  least 1.4 (Bach 1.8; it carries CS1 / CS2 halves at its quaver pace);
- interlock (follower attacks struck with the leader): .83 -> under .75 (the lowest-interlock half first; Bach .53
  organ trios);
- imitation with plain-scale echoes excluded: .38 -> above .55 (C and the K3 / K2 exchanges);
- inverted share of matched notes: .06 -> above .15 (C);
- the leader's time in lap runs: .83 -> .30-.60; on sequenced episodes the realised lap transposition equals the
  plan's step in at least 90% of laps;
- no two consecutive episodes share (texture, leader role); fugue4: a resting part in at least half the episodes;
- yield: every composing seed composes; compose time under 2x; 0 errors; the kernel-vs-march share logged per piece.
**Must NOT appear:** a full subject statement inside an episode window (detected by `our_episodes.py`'s entry test as
an extra entry); a new checker fault class; a part leaping at an exchange seam beyond its join reach.
**S2:** textbook suspensions (dissonant against the bass, resolving down a step) per episode bar 0 -> .1-.3, in spin
segments and top / inner parts, none in the bass; 0 added faults.

**Hard stops:** a surprising measurement against these lines; a seed that composed now refusing beyond one in eight; a
follow-on fault class; a weight or band reached for to silence a named fault; Bob's solo-part answer still "notes that
avoid the lead" for any part, or "the subject again and again"; one failed attempt against a structural wall (the
node budget; the raise-only alteration; the one-bar complex's cuts too few for variety EVEN with K2, X and C).

**The Bob question** (blind; organ trio C 1, C 6, fugue4 C 1): "play each part solo through the episodes: a melody with
its own rhythm and direction, or notes that avoid the lead? does an episode spin on from the subject or bring it back?"

## 4. Tests (written with the code, run at the gate; each checker ships the input it must refuse)

- S0: `march_windows` refuses a modulating episode (the old predicate admits it), keeps a sequenced one.
- S1: a half is cut on the half-bar line with a seam tie, never a re-strike (must reject a re-struck crossing note);
  arrangements come only from the row's clean orders (must reject a non-clean order) and never give S to a paced part;
  K3's half 2 is a derangement of half 1 (must reject a two-part swap) and never HEAD->TAIL of S in one part (must
  reject the false entry); no part states one cell more than twice in a row over the episode plan (must reject a third
  restatement); C's follower enters one beat after the leader and is refused above the interlock bound (must reject a
  lockstep canon); a lap's level folds against the previous one (must reject a +6 for a -1); S never in the landing; a
  free-walk episode plans no lap; the fugue4 resting part is never the foundation; the generator spends one node per
  segment gate.
- S2: a hold is kept only when `plan_suspension`'s tests pass (must reject a consonant tie and a bass suspension) and the
  delayed note outlasts the delay.
- Targeted (flat `tests/`): `weave_march_four_part_test`, `weave_march_runner_test`, `weaver_search_test`,
  `weave_station_key_test`, `weave_support_test`, `episode_sequence_draw_test`, `weave_presence_test`,
  `weave_rest_pass_veto_test`, plus the new modules' tests. Byte-identity is checked by the before/after compose diff,
  never a stored output (E008).

## 5. Critique round 1 (2026-10-04) and its fold (revision B)

Critiques in the session scratchpad: `critique_0.md` (music), `critique_1.md` (build). Revision A:
`design_fortspinnung_revA.md`.

| finding | fold |
|---|---|
| F1 FATAL: support lines on the chord-tone-pulled solver master abandoned (trio_continuo S9.5) | no solver line anywhere; parts carry complex material |
| F2 FATAL: T2 (one motif in canon a unit later) is lockstep | T2 dropped; FRAGEN's canon returns in revision C at a ONE-BEAT stagger with an interlock bound |
| M1-M6, build 1-12 | folded into revision B (roles held per run, bar model, spinning, landing as a kernel, per-part measures, suspensions as a figure, rebase to `f0c905365`, segment gating, M008, path-dependent S0 identity) |

## 6. Critique round 2 (2026-10-04) and its fold (revision C)

Critiques in the scratchpad: `critique2_0.md` (music), `critique2_1.md` (build). Revision B:
`design_fortspinnung_revB.md`. Round 1's F1 resolved (both critics); F2 resolved per the music critic, its residue
(inherited interlock) per the build critic -- folded by ranking.

| finding | fold |
|---|---|
| N1 FATAL: a two-part swap leaves the third part restating one cell 4x per run (the pedal, always) | K3's exchange is a DERANGEMENT; no part restates a cell more than twice (plan check + test) |
| N2 FATAL: S in every half bar, two kernels -> "the same cloth" | K2 (S-free CS pair, a part resting), X (crossed halves, new verticals), C (FRAGEN canon); S in at most one run, never in the landing; verbatim-share + distinct-cell measures |
| N3 / build 1: 68% of rows have a line across the half bar; `sliced` cuts by index | the SEAM TIE (hold into the hole), never a re-strike; 1-bar complex asserted |
| build 2: `implied_root` contradicts the skeleton | the root is the frame skeleton's (I / i) |
| build 3 / N8: arrangements vs rotation owners; clean orders | owners carry the running line; arrangements from `triple_clean_orders` only |
| build 4 / N1 | derangement |
| build 5: interlock inherited | lowest-interlock half first; a 1.0 half refused in the trios |
| build 6: levels mod 7, seats per half bar | folded levels; one seat per (part, line) per run; seam joins; new seat module |
| build 7: segment gating outside the budget, not `_try`'s gate | as_heard + window faults + veto + overlaps per segment, one node each; window gate moved to its own module |
| build 8 / N5 / N9: S2 not a port, deletes notes, wrong place | `plan_suspension`'s pitch tests, prepared >= an eighth, delayed note longer than the delay, in non-lapping parts |
| build 9: (HEAD, A) -> (TAIL, A) is the subject whole | forbidden for the S-carrier; fixture |
| N4: laps on a free walk | spin only on a free walk |
| N6: the fugue4 rest is not Bach's | rest from a seam to the end; the resting part is the next entry's lead (not the foundation) |
| N7: predictions that cannot fail | replaced by restatement count, verbatim share, distinct cells, pedal reads, folded-step agreement |
| build 10 (minor): sinfonia sequences, memory order, coverage log, Sinv roles, resting foundation, short gaps | all folded (2.1, 2.2) |

## 7. Build record -- S0 and S1 (2026-10-04/05, session continue_fortspinnung_build_s0_s1)

Screen set (the same seeds before and after, one checkout): organ_trio C 1/2/5/6, fugue4 C 1, trio_sonata C 2,
sinfonia C 1 (`output/fortspinnung/screen/`: `s0_before`, `s0_after`, `s1abc`, `s1`, `s1b`, `s1c`).

### 7.1 S0 -- 0 notes moved

`march_windows` keeps an episode iff `sequence_step != 0`; fixture `episode_sequence_draw_test.
check_a_modulating_episode_is_no_march_window`. **0 of 7 pieces moved** (all byte-identical): in every screen piece
EVERY planned episode is same-key with a drawn step (the keys change at the entry seams, not inside episodes), so no
march read a modulating episode. As predicted for this set (S3: only marches inside modulating episodes move). A
latent verified defect, landed WITH S1 as the build prompt directs.

### 7.2 S1 -- what was built, and where it departs from S2.2

- (a)-(c) byte-identical refactors, confirmed on all 7 (`s1abc` == `s0_after`): `weave_window_gate` (the window gate,
  out of `weaver_search`), `weave_gap_stream` (the gap branch), `WeaveComplex.episodes` (`weave_episode_span`;
  `march_spans` derived from it under the same gate).
- (d) REGISTERED before the generator: one 6-bar window gate costs 12.5 ms median at three parts (organ_trio C 1),
  16.8 ms at four (fugue4 C 1) (`tools/fortspinnung/time_window_gate.py`). Per-gap budget: one search node per segment gate, at
  most 120 segment gates per gap (~3 s) and at most 12 candidates; the 20000-node wall unchanged.
- (e) The generator: `weave_spin` (stream), `weave_spin_build` (one candidate, half bar by half bar, each segment gated
  as `_try` gates a block), `weave_spin_pool` (models, ranking, spin pool), `weave_spin_texture` (K2, X, C),
  `weave_spin_rules` (layout, frame rules, owner lead, memory), `weave_spin_seat` (folded levels, seats once per
  (part, line) per run joining the part's last pitch, the seam tie), `weave_spin_cut` (halves, mirror). Coordinate
  `("spin", texture, frames)`; `WovenBody.spins` and the weaver's log line record the kernel-vs-march share.
  The canon bound is Bach's p90 interlock per population (`data/mined/nvoice/episode_texture`, mined by
  `tools/fortspinnung/episode_texture_mine.py` from `bach_episodes.json`: organ_trios .73, every other population 1.0), carried
  on the plan (`FormalPlan.episode_interlock`, `planner.episode_sequence_draw.load_episode_interlock`).
- Departures from S2.2, each with its reason:
  1. **K3 is NOT built.** At the second confirming compose (`s1b`) the must-NOT line fired: organ_trio C 5 grew three
     extra subject entries inside its episodes (bars 5, 6 and 36, `our_episodes.py`'s entry reader) -- every K3 bar
     sounds the subject's opening half in its own rhythm, which the Bach-calibrated reader (the subject's first 6-12
     notes) takes for a full entry. The subject's HEAD is never spun (any texture): episodes spin its TAIL and the
     countersubjects (Bach's leaders draw on the tail .17-.20 and the CS .22-.29 more than the head .06-.16). So no
     model needs the row's clean orders (they bound K3 alone).
  2. **The rotation owner leads its BAR, not each half bar.** The first confirming compose (`s1`) spun only 1-3 of
     7-8 episodes on the owner formations (organ trio, trio sonata) against 7/7 and 6/6 on fugue4 and sinfonia;
     `tools/fortspinnung/diagnose_spin.py` showed nearly every candidate dying on its first half bar by the owner rule: read per
     half bar it contradicts every EXCHANGE texture by construction. Now read as the checker's census reads a lead
     (`piece_checker_handoffs.leads_by_bar`: the most onsets in the bar, a tie absorbed).
  3. **The twelve candidates span the textures** (the best of each texture in turn): ranked texture-first, the cap was
     spent inside the first texture.
  4. A run the frame rules refuse (a two-lap subject-tail canon whose lap seam joins head to tail) is dropped before it
     costs a candidate.
  5. A free walk (sinfonia: its marches never follow the plan) laps nothing, as designed: its candidates are the spin
     pool rotated, one per first frame (texture "walk").
  6. The fugue4 resting part rests from the episode's start (the first seam) to its end.

### 7.3 S1 measured against S3 (organ_trio C 1/2/5/6 before -> after, `s0_after` -> `s1c`)

Spun episodes per piece (log): organ_trio C 1 6/7, C 2 7/8, C 5 3/8, C 6 2/7; trio_sonata C 2 2/8; fugue4 C 1 7/7;
sinfonia C 1 6/6. The rest are the march backstop (the counterpoint refuses the spun candidates: masked resolution,
unprepared dissonance, the exposed 2nd, the manuals' fusion veto, the owner's lead; or a later entry fails after them).

| S3 line | before | after | |
|---|---|---|---|
| a part stating a half-bar cell 3+ times in a row (half-bar runs) | 41 of 83 | 23 of 45 | MISS (predicted 0): C 1's and C 2's remaining runs all lie in their one marched episode (bars 9-12, 9-13); C 5 and C 6 march most episodes |
| runs of 4+ laps (any unit) | .37 | .24 | MISS (as above) |
| episode half bars sounding a verbatim subject half | .26 | .12 | pass (< .35) |
| distinct cells per part, episodes >= 2 bars | min 1 (.90 with >= 2) | min 2 (1.00) | pass |
| pedal: 8-note windows inside a fifth | .42 | .38 | MISS (< .20): the paced pedal carries CS halves at quaver pace or rests in X / C |
| pedal attacks per beat | 1.17 | 1.17 | MISS (>= 1.4), same cause |
| interlock p50 | .83 | .66 | pass (< .75) |
| imitation (plain scales excluded) | .38 | .67 | pass (> .55); fugue4 / trio sonata / sinfonia .88 |
| inverted share of matched notes | .06 | .06 | MISS (> .15) on the organ trio: C ranks the direct canon before its mirror at equal interlock; fugue4 / trio sonata / sinfonia .20 |
| leader time in lap runs p50 | .83 | .50 | pass (.30-.60) |
| extra subject entries in episodes | 0 | 0 | pass (after K3's removal; `s1b` had 3) |
| fugue4: a resting part | 6 of 6 | 6 of 6 | pass |
| yield / time / errors | 7 of 7 | 7 of 7, same subjects, wall time within 10% | pass |
| new warning kinds | -- | organ_trio C 5 `bar_shape_repeat` bars 35-37 (a C canon's leader states a countersubject whole for two laps after an entry that gave it the same line); fugue4 `exposed_second(_over_sustain)` bars 8, 32 (the four-part fugue's ruled admission off a cadence) | recorded |
| seam leaps > a major sixth | 31 of 492 | 21 of 409 | pass |

The misses are diagnostics, not targets (S2: "the S1 table is the DIAGNOSTIC"; his "we're writing music, not splitting
statistical hairs"): none was tuned. Two are the spin's YIELD on two subjects (the march backstop keeps its laps and its
pedal), one a ranking choice (direct canon first). Bob decides (S3's gate).

### 7.4 Bob, blind, per part (organ_trio C 1, C 6, fugue4 C 1 from `s1c`) -- REFUSED, all three

Pieces read as `output/fortspinnung/bob/piece_{A,B,C}.note` with their formation lines (`tools/bob_sheet.py`). Which
episodes were spun (the weave log, `tools/fortspinnung/diagnose_spin.py`): organ_trio C 1 all but bars 9-12 (K2 K2 K2 X K2 C);
C 6 only bars 9-11 (C, a mirrored canon) and 32-33 (K2); fugue4 C 1 all seven (K2 C K2 walk X K2 walk).

**His credit, every item on spun material:** C 1 bars 21-26 (X) -- "the only episode that does what an episode is
for": the subject's tail turned upward and sequenced, manual II "in bars 21-22 its rhythm complements track 0's (it
holds while track 0 runs)", the pedal "a bass with its own figure ... It sings as a bass"; C 6 bars 9-11 (C, mirrored)
-- "a melody. It imitates t0 in contrary motion a beat behind", "call-and-response good", the pedal's rest "welcome";
fugue4 bars 10-12 "spin on: a sequence rising by fourths", 23-24 "a new half-bar exchange". And in fugue4: "None brings
the subject back; the subject's own head never appears in any episode."

**Faults INTRODUCED by the spun episode** (each on spun bars; none is the march's, none the plan's):
1. **Same-register echo and collision.** The canon's follower is seated by the join rule into the leader's own
   register, so a one-beat canon (and a K2 exchange) between two parts of one range sounds at the SAME pitch: "a
   stutter, not an answer" (C 1 bars 7, 15, 29, 31), "jostle over four keys and neither leads" (C 6 bar 33), "land on
   each other's notes" (fugue4 bars 10-11, 23-24, 31-32).
2. **The same cells episode after episode.** The memory only bars a repeated (texture, leader); K2 gates most easily
   and took five of C 1's six spun episodes and three of fugue4's seven: "a kit of three one-bar cells, reassembled at
   new pitches ... each episode brings back the earlier ones" (fugue4; bars 14-15, 28-29, 31-32 = 6-8), C 1 bar 19 = bar
   7 a step lower.
3. **A bass-less texture.** X and C let their third part rest even when it is the FOUNDATION -- against S2.2 ("the bass
   never rests"), a transcription defect: fugue4 bars 10-12, 23-24 "nothing below them", their exposed struck seconds,
   "both dive more than an octave at once" (bar 24).
4. **Scraps before an entry.** C 1 bars 27-30: manual II rests a bar (K2's resting part), echoes a beat behind (a C
   spin frame), then leaps a seventh into its entry.
5. **Seam leaps**: augmented fifths and tritones at half-bar seams (fugue4 bars 8, 15, 26; C 1 bars 21-22): the join
   rule measures only the distance to the first note, so an augmented interval passes.

**Inherited** (the pre-change pieces carry them; discounted): C 1 bars 9-12 manual II filler (the march's dwell, the one
marched episode), the bar-8 inverted entry, the cadence halts (stamps), b20 = b17 and C 6's copied D-minor entries
(the plan), C 6's octave-doubled strong beats and the stalls in 27-30 (the march's held-note frame). The pedal circling
a third (C 1 bars 4-7, 13-15, 27-28) is the organ trio's open item, sounding now in the spun CS halves too. No fault
was shown to be Bach's from the corpus, so none is discounted on precedent.

**Verdict: S1 REFUSED at Bob on introduced faults. Per the build prompt the stage ENDS: recorded, not landed.**
S0 (0 notes moved) lands with S1 only, so it is held with it. Code, tests and data on `s/fortspinnung-s1-record`
(do NOT ff); this record on master.

### 7.5 What a next revision must answer (none of these is a structural wall; each is a design question)

1. **Canon and exchange register.** The follower of a canon (and the second part of an exchange) must not sound in the
   leader's octave when the two parts share a range: Bach's episode imitation is most often at the fourth or fifth
   (S1 fact 5), at the octave between a manual and the pedal. The join rule alone cannot give that.
2. **Memory across episodes** by cell, not by (texture, leader): FRAGEN's signature memory (S0.1 item 4: "never a
   signature again until all are spent") over the run's cells and arrangement.
3. **The foundation never rests** in X and C (a fix inside the build: the third part, when it is the foundation,
   carries the remaining line or the model is not offered).
4. **A resting part before an entry** rests to the entry (the next entry's lead, as fugue4 already does) rather than
   returning with scraps; and the entry-seam law (S2.4 item 1) for the join into the entry.
5. **Seam joins** refuse an augmented or diminished leap and a leap of more than a sixth (the join reach, measured as
   an interval, not only as semitones).
6. **The spin's yield** on some subjects (organ_trio C 5 / C 6, trio_sonata C 2 spun 2-3 of 7-8 episodes): the march
   backstop then keeps its held-note frame, which Bob refuses as before.
