# Fortspinnung for the woven genres (design record, 2026-10-04 .. 2026-10-09)

Session nvoice-remaining, 2026-10-04. The cure for NOODLING: "if i play the 2nd voice solo, there's no melody, no
rhythm, it's just notes that aren't dissonant with the lead voice." His rulings: free material is ALLOWED ("counterpoint
without fortspinnung is like ice cream without chocolate"; the weave's old ban was erroneous), gated by the same
counterpoint laws; 1-bar subjects kept; short sweeps while refining. Resume prompt:
`serenda-wt\_prompts\continue_noodling_fortspinnung.md`.

Status (2026-12-07): LANDED AND LIT as S8.14's construction -- the woven episodes of the four-voice fugue (genre
`fugue`, `data/genres/fugue.yaml`: `episode_idiom: wtc4`) and the sinfonia (`data/genres/sinfonia.yaml`:
`episode_idiom: sinfonias`; also the invention at three and four voices, `data/genres/invention.yaml`
`voice_count_settings`, and the suites' fugue movements, `data/taxonomy/suites.yaml`) are two sequenced run parts
over a walking bass, composed by the `src/weave/weave_ep_*` modules (pass 0-2 and verify, `weave_ep_episode`) and the
kept `weave_walk_*` / `weave_run_*` laws, called from
`weave_realise.realise_notes` through `weave_walk_record.walked_body`; the trio (`trio.yaml`, formation `organ_trio`) and
the trio sonata name no `episode_idiom` and keep the march. A walked episode with no lawful filling is now an
ASSERTION in `weave_realise` (plan_execute.md: the driver no longer substitutes subjects), so the "refuses the subject
and the driver substitutes" wording of S8.5.9, S8.13.5, S8.13.15 and S8.14.3 is that date's mechanism. Genre names in
this record are the names of their day: `fugue4` is now `fugue`, `organ_trio` (the genre) is now `trio`; the consorts
`harpsichord3`, `harpsichord4_hands`, `harpsichord4_woven` were consolidated into the layouts of
`data/consorts/harpsichord.yaml` (`three_fixed`, `four_fixed`, `four_hands`, `four_duo`; the fugue plays `four_duo`).
Superseded and kept as history: revision C (S2-S7: built 2026-10-04/05, refused at Bob, S7.4; its code on
`s/fortspinnung-s1-record`, never landed, so `tools/fortspinnung/diagnose_spin.py` is not on master), the FRAGEN port
and its seat plan (S8.1-S8.11: walled, abandoned), the copied-bass blocks (S8.12) and the budgeted walk search (S8.13,
deleted in S8.14.13).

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
| episodes with imitation between parts; delay (beats) (re-measured in S0, `episode_texture_reads.imitations`: WTC 4v, sinfonias, organ trios; trio sonatas .80, 1/6 / 1.25 / 2.5) | .63; 1/2/4 | .62; .7/2/3.8 | .63; 1/3/4 | .90; .38/1/3 | **.38**; 2/2.5/4 |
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
5. IMITATION inside the episode in ~two thirds of them (organ trios .90, 35/39; re-measured in S0): a part restates
   another's figure a median one beat later in the organ trios (p10 .38, p90 3 beats), two in WTC 4v, three in the
   sinfonias; the organ trios' answer is at the fourth/fifth as often as at the unison/octave (22 and 22 of 75), the
   trio sonatas' most often at the second/seventh (15 of 35), WTC 4v's and the sinfonias' at the fourth/fifth.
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

## 8. The engine port -- FRAGEN as the woven genres' episode engine (2026-10-05, prompt implement_fragen_episodes.md)

He approved the FRAGEN prototype by ear (v3, v4 on organ_trio C 1; `tools/fortspinnung/proto/`). This stage ports its
ALGORITHM (not its code) into the weave's search, for every woven formation. Revision C's textures (S2-S7) are not
ported; its byte-identical refactors are kept where FRAGEN needs them (`weave_window_gate`, `weave_gap_stream`).

### 8.1 What generalises, and how

- **Where.** `weave_gap_stream`: on a planned piece (a harmonic grid) EVERY gap between fixed blocks is FRAGEN's and
  nothing else's (his "fallbacks are illegal", 2026-10-05: the march is no backstop). A gap FRAGEN cannot fill yields
  no candidate, the search backtracks, and a piece that cannot assemble refuses honestly (the driver's subject
  substitution). The grid-free path (the certified examples and their tests: no plan, so no harmony to place on) keeps
  the march; it is a different path, not a ranked backstop.
- **Geometry** (`weave_fragen_geometry`). The gap is filled END-ANCHORED on the half-bar grid, as the march filled it;
  its units are whole bars, the first a half bar when the half-bar count is odd (figure P: leader and foundation, the
  follower enters with A). Chords and roots per half bar come from the plan's grid (`slot_at`,
  `chord_degrees_in_frame(declared_only=True)`, `degree_of_pc`) in the episode's STATION key; bands are the parts'
  seating bands widened as the prototype widened them, inside the hard compass.
- **Cells, chains, pools** (`weave_fragen_cells`, `weave_fragen_pools`): exactly S8 items 1-2 of the prompt, a pure
  function of the complex, memoised by its material.
- **Roles** (`weave_fragen_plan`). The FOUNDATION (the formation's, `cx.parts.foundation`) takes the pedal's role in
  every formation: it never leads and walks a leaping quaver chain (organ trio pedal, trio-sonata and sinfonia bass,
  fugue4 bass alike). The two upper parts lead in turn (figure A's leader alternates by episode count). Four parts:
  one more upper part rests through the whole episode (the next entry's where it is an upper part, else the one silent
  longest). The next entry's lead comes from `entries[k].lead_voice`; with none (the body's end) A's follower rests C.
- **Harmony / spelling.** The prototype's own minor rule is NOT ported: the block is heard through the weave's
  alteration channel (`as_heard` -> `weave_alteration.sounded`, the grid's `raised_natural_pcs`), so every part
  agrees (his bar-19 dissonances were parts deciding separately). Strong-beat chord tones read the slot's DECLARED
  chord, so a leading tone counts only where the slot raises it.
- **Gate.** The search's own window gate on the block as heard, plus added `metric_parallels` / `beat_octaves` and any
  unison (`FragenGate`). Read under the default pair input, as every weave gate is (it is the stricter one on crossing;
  the formation's final check reads the same parallels).
- **The join into the next block.** The prototype saw the next entry already placed; in the weave it is placed AFTER
  the episode. So the block that directly follows a FRAGEN episode (entry or interior cadence) is refused where it adds
  consecutive perfects across the seam or a part leaps more than a major sixth into it (`seam_faults`, in
  `weaver_search._try`); the search then takes the episode's next candidate.
- **Search.** Per figure: leader and foundation pre-selected by placement alone, combined and gated, then the follower;
  ATTEMPTS reorder the pools by a hash of chain and attempt (deterministic, no RNG -- the prototype shuffled with a seeded
  RNG, which CLAUDE.md forbids in realisation), each success one candidate in attempt order. The prototype ran its
  attempts on 16 workers and took the lowest-index success; the engine runs them in order and takes the same one, inside
  a compose that the screen already runs 16-wide (16 x 16 processes would exhaust memory, see way_of_working). A gap
  spends at most `_GAP_GATES` gates (one search node each).
- **Memory.** No chain label is used twice in a piece and no figure opens on the previous figure's opening family, read
  from the surface's provenance (`fragen.k<episode>.<figure>.<role>.<chain>.<family>`).

### 8.2 Registered prediction (before the confirming compose)

On the screen set (organ_trio C 1/2/5/6, fugue4 C 1, trio_sonata C 2, sinfonia C 1): every seed composes (one refusal in
eight is the hard stop); 0 errors; every planned episode FRAGEN-spun (no march chunk at all); the episodes add no
consecutive perfects (`metric_parallels` / `beat_octaves`), episode-internal or at their seams -- the kinds the
prototype's gate refused; other warning kinds are reported, not gated, as in the prototype (amended after the
organ_trio C 1 smoke compose, which showed one `exposed_second` in an episode: the prototype gates it no more than the
engine does; v4 had none by chance); compose time within 2x of before
(before: the 7-piece batch in 2m40s, organ_trio C 1 ~1m30s). Organ_trio C 1 sounds like v4: multi-cell leader chains,
the second manual imitating two beats later in A, a leaping quaver pedal, the next entry's part resting in C. Expected
new warning: `part_never_leads` on the organ pedal (his "the pedal never leads" is the design; Bach's organ-trio pedal
leads no episode). Every gap moves (> 2% of notes: E011 passes by construction).

### 8.3 Build record and the restructure (2026-10-05)

- **First port (inside the search) REFUSED by his ear and Bob**: "bass is noodling, the connective material is
  inconsistent, weird rest after the first note of bar 9 [C 6], not what the prototype sounded like". Root cause: the
  port moved FRAGEN into another CONTEXT -- the search's leftover gaps instead of the plan's episodes, the consort band
  instead of the episode's planned register, no next entry to land on (hence a seam gate, landing seats and aimed
  placement that biased the chains and cost 2.5-10x compose time), and the rest pass clipping its notes.
- **Restructured as the prototype ran** (`weave_fragen_pass`): the search places entries and cadences and fills no gap
  on a planned piece; FRAGEN then fills each planned episode (its bars, `EpisodeSpec.register`, the grid's roots), the
  neighbours fixed (a note sounding in is cut at the episode's start, a subject note held), refusing the weave if an
  episode cannot be spun; the rest pass leaves FRAGEN notes alone; the trace carries one `L2w FRAGEN` line per episode.
  organ_trio C 1: 0 errors, all 7 episodes spun in 8-573 gates, compose 1m23s (march ~1m30s). Delivered for his ear
  (FRAGEN_pass_organ_trio_C_1_20261005): "better".
- **Bob (per voice) on it**: the pedal walks in bars 9-12, 14-16, 21-22, 28-29; loops in 5-6, 19, 23-25; rests bar 7
  (the prototype's "pedal rests before its own entry"). Measured against Bach's trio bass (trio_continuo.md: 8ths
  46-86%, steps 33-65%, leaps >= 5 semitones 22-54%): 8ths .85-1.00, but steps .44-.77, leaps .13-.29, a-b-a turns up
  to .36 -- v4 the same. A fragment-based walking filter (walks + a rooted half bar) made the bar-9 episode
  unspinnable and the compose looped through subject substitutions: subject cells cannot be made to step between
  roots and leap at the changes. Reverted.

### 8.4 The walking foundation -- driven by the plan's chords (his "it must walk ... it absolutely mustn't noodle when
listened to solo ... the bass must provide rhythm ... surely the plan must tell the bass which chords it supports")

In an episode the foundation no longer plays FRAGEN chains: it WALKS the plan's harmony (`weave_fragen_walk`).
- Rhythm: steady quavers, four per half bar.
- Each half bar: the chord's ROOT on its half-bar line (the grid's slot); the note on the next beat a chord tone; the
  off-beat quavers chord tones or passing notes (stepwise in and out); the last quaver steps to, or leaps by a chord
  tone to, the next root.
- Never noodles: no repeated note, no turn straight back (a-b-a), any four consecutive notes span at least a fourth.
- Leaps at the harmony and steps between: per bar two to four leaps of a fourth or more and at least three steps
  (Bach's 22-54% / 33-65%).
- Inside the episode's planned pedal register; joins the part's last pitch within a major sixth; lands within a major
  sixth of its first note after the episode. It walks through every figure, C included (the prototype's "pedal rests
  before its own entry" is dropped: the bass provides the rhythm).
- Searched as the leader's partner (the "under" choice): candidates enumerated depth first in a deterministic order,
  gated with the leader as before.

**Registered prediction** (organ_trio C 1, one compose, then Bob's per-voice read): 0 errors; every episode spun; in
every episode the pedal has 8ths >= .95, no rest, a-b-a 0, steps .33-.65, leaps >= 5 semitones .22-.54; compose under
2 min; Bob hears the pedal WALK in every episode (a loop or a stall in an episode ends the attempt). The manuals'
collisions (bars 7, 23-24) and the planner's recycled entries are not addressed here.

### 8.5 FRAGEN as model and sequence -- the design (2026-10-05; one critique round folded, 8.5.17)

**Verdict.** The pass (S8.3-S8.4) has the right frame and the wrong selector: chains in crc32 order, each figure gated
by `check_piece`, the first survivor inside 1,500 gates, a refused episode redrawing the subject. The checker chooses
the music; the blind walk made it worse (walk1-4, s1506: 30 FRAGEN episodes attempted, 16 spun, 14 refused -- 8 after
412-1,500 gates on parallels and masked resolution, 5 at 0 gates, 1 at 10). This design KEEPS FRAGEN's material
(multi-cell chains of the subject's head and tail, CS1, CS2; free material allowed) and its P / A / B.. / C form, and
REPLACES the selector: the plan's chords seat the bass first (a SEAT PLAN per episode); per figure ONE model -- leader
chain, follower answer, the seats it sounds over -- is the top of a stated lexicographic ranking among the models the
construction law admits, laid on the plan's own sequence; the bass's connecting quavers are built last against every
fixed note; the result is VERIFIED once. Every kind the verifier reads is applied while composing by the checker's own
predicate on the same notes (L017), so a verify fault is a construction defect and asserts. One engine serves all four
woven genres; what differs is data. Supersedes S8.1's search, S8.2's prediction and S8.4's walk.

#### 8.5.1 What it rests on (this session's reads)

1. The plan's episode harmony is a TRUE sequence where a genre names `episode_sequences`: one bar's two half-bar roots
   moved by `sequence_offset(step, unit)` (44/44 lapped bars); only the LAST half bar leaves it; dominant_prep is
   overwritten V/V V/V | V V; no episode modulates (0/590); the sinfonia's links are free walks (`sequence_step` 0).
   16/88 lapped halves land on a diminished triad.
2. Bach's trio bass: quavers .58-.91, leaps of 5+ semitones .29-.33, octaves .10, the ROOT on .40-.60 of half-bar lines.
   The NOODLE is turning by steps: step-step turns .08 of Bach's pedal turns, a-b-a by step .05 of notes; ours .32 /
   .15 (v4 .27 / .15), octaves 0. The organ pedal never leads (0/39); the sinfonia/WTC4 bass leads 16/40 and 30/73, in
   16ths.
3. Bach's episode bass SEATS (attacked notes on the half-bar lines; organ trios / trio sonatas / sinfonias / WTC4):
   moves a step .31-.35, a third .17-.22, a fourth-fifth .21-.27, a sixth-seventh .08-.11, an octave+ .06-.09; turns
   by a sixth or more .35-.44; 3+-bar episodes span their seats p10 16 / 15 / 7 / 9 semitones (p50 19 / 20 / 21 / 12);
   an upper part sounds the seat's pc at the seat .08-.13; the part above sits 5-21 semitones over it at p10, crossing
   <= .009. Our circling's recorded root: seats NEAREST ONE ANCHOR (trio_continuo.md S9.5, which refuted spacing and
   interval prices as cures).
4. Against two chance nulls, plain at-value borrowing is the signal (E 3.4-7.8); inversion beats chance only in
   inversion pieces; retrograde, retrograde-inversion and augmentation sit at chance, diminution below it.
5. R2.6(a): a fourth is consonant only over a third below; a tritone needs treatment. Placement asking only "a chord
   tone" over a root-position walk faults by construction.

#### 8.5.2 Data

- `Frame` (extends `Geometry`): per half bar the slot (chord, `raised_natural_pcs`) and the LAP TABLE
  `o(u) = sequence_offset(step=EpisodeSpec.sequence_step, unit=u)`, u counted from the episode's first bar; the unit
  asserted one bar (the planner derives it from the statement span, `progression_planner._episode_harmony`). `_step`'s
  near-side fold (+3 every lap where the plan goes 0, 3, -1, 2) goes. Spelling is NOT precomputed: `spell_lines`
  depends on context (a natural 6 rising into a raised 7, the descent exception, the cross-voice suppression), so
  every candidate is built as natural-scale positions and spelled with its neighbours (8.5.5).
- `Seat(t, member, pitch)`; `Model(figure, leader, answer, seats, terms, signature)`, an answer an
  `Imitation(interval, delay, octave, inverted)`, a chain or None; `terms` the ranking key, kept for the trace.
- `Signature`: FINE = the leader's (durations, levels), the answer, the seats, the connectors, the unit's root pair.
  STAGED dimensions, each read where it is decided: M1 the leader's opening FAMILY (head, tail, CS1, CS2; plus I where
  I is tier 0), M2 its attacks per beat (`4-2-2-1`), MC its CELL shapes (rhythm and contour), M3 the answer (interval
  class, delay, direction; or an own chain's opening family), M4 the bass's figure-family pair and MODE (W3).
  Provenance is the memory's only source: `fragen.k<i>.<fig>.<role>.<M1>.<M2>.<M3>.<M4>.f<fine>.n<j>`.
- **The idiom** (`data/mined/nvoice/episode_idiom/episode_idiom.yaml`), one block per Bach population, named by each
  genre as `episode_idiom:` (routed as `episode_sequences` is, 8.5.12): `imitations` (ranked interval class x delay x
  direction), `rest` (`bar` | `beat` | `episode`), `seat_table` (W1), `seat_reach` (item 3's p10), `figures` (the pooled
  connector order, per-key counts published), `bass_borrows`, `tiers`, `return_share` (8.5.7). Mined by committed tools; a missing field
  asserts naming the file. No module or branch names a genre (M009/M010). Bach's interlock p90 is dropped: the approved
  prototype's 3/5 binds (every population's p90 is above it).

| | organ_trio | trio_sonata | sinfonia (wind_trio) | fugue4 |
|---|---|---|---|---|
| answer delays (approved half bar first) | + 1 beat | + 1 beat | half bar | half bar |
| next entry's part rests | `beat` (his Q-W1 2026-10-06, S8.13.7; was `bar`, v4, Q4; Bach 0/39) | `bar` | `beat` | `episode` (an upper part, as built) |
| `seat_reach` | 16 | 15 | 7 (n = 6) | 9 |
| `bass_borrows` | no (at chance) | yes | yes | yes |

#### 8.5.3 Order of composition (per planned episode, in plan order, neighbours fixed)

1. **Frame asserts**, each naming its planner rule: `from_key == to_key` and every slot's `local_key` the station key
   (`episode_planner_build`); metre (4, 4); a one-bar unit; every LAPPED unit's grid roots are the model's moved by
   `o(u) - o(u0)` (`sequence_progression`). The last bar is never lapped.
2. **Figures and roles** (8.5.8). FRAGEN's roles are the one authority over what sounds; `EpisodeSpec.lead_voice` and
   the rotation owners stay unread (traced; P1).
3. **The SEAT PLAN** (W2): every lawful seat state of the episode with its cost-to-go -- the plan tells the bass its
   chords before any upper note exists.
4. **C's reachable set**, end-anchored as the march filled: per upper part, the line pitches from which C lands lawfully.
5. **Per figure:** the MODEL (leader skeleton, answer, the seat states under it) by line arithmetic and the ranking;
   its realised notes over all laps through the pair law; then the bass CONNECTORS (W3) last, against every fixed note.
   Each is the top-ranked lawful choice given what is fixed; a leader is lawful only if an answer, a seat path, a
   connector completion and a join into C's reachable set exist, tried lazily in rank order (exactly argmax over the
   lawful set); every realised candidate read counts in `examined`.
6. **Laps:** upper parts and seats move by `o(u) - o(u0)`; the connectors copy the model's only in `lap` mode, whose last
   half bar before a new figure is rebuilt as a seam to that figure's first seat. B's upper parts lap; its connectors
   are built per unit.
7. **C** lands (8.5.8). 8. **Verify** once (8.5.9).

No backtracking across figures (the reachable set and the cost-to-go make every accepted figure completable), no gate
budget, no RNG. Written first: the seats; then the upper lines with them; then the bass's quavers. Parallels are avoided
by construction three times: no consecutive perfects between line notes (seats included), the pair predicate on the
realised upper parts, and at every connector quaver.

#### 8.5.4 The walk (constructed; replaces `weave_fragen_walk`)

His rulings (walk, provide rhythm, never noodle solo, be told the chords) bind all four genres (Q1); Bach's numbers
set rules, never targets.

- **W1 Member:** ROOT or THIRD, never the fifth (a 6/4, refused by R2.6(a)). Preferred by `seat_table`, by the root
  motion into the seat (organ trios, n = 1,008): diminished triad -> third; +3 (fifth-fall, root .71) or -3 (.58) ->
  root; a step -> third after a root seat, else root; a third -> root unless it repeats the previous seat's pc; the same
  chord -> the member the previous bass note is not. The other member stays admissible (rank MEMBER), so a model can
  re-seat a doubling. A lapped seat's member must be admissible in EVERY lap: one whose lap lands on a diminished triad
  is its third. **S0 measured the table (`episode_bass_mine.seat_table`) and it OVERRULES the class list above where
  they differ** -- the preference is the data's: organ trios on a diminished triad root 41 / third 27, a step after a
  root seat root 29 / third 19, a step after any other seat third 58 / root 53 (the prose had third for the first two).
  What stays law is ADMISSIBILITY: a root on a diminished triad sets a diminished fifth over the bass, admitted only in
  the vertical law's treated shapes (H4); so the root is preferred where Bach prefers it and admissible only where it is
  treated.
- **W2 The seat plan** (replaces "nearest"; the record's named cure, trio_continuo.md S9.5): an exact DP over the
  episode's seats (two per bar; states member x octave in band, at most six; A's seats lapped from its model's two;
  the state carries the previous two seats and the running min and max). LAW: the first seat a lawful `join_move`
  from the part's last pitch within a sixth; seat moves consonant as spelled, at most an octave, never a repeated
  pitch; the last seat joins the aim (the next block's first bass note); REACH: an episode of 3+ bars spans its seats
  at least `seat_reach` (Bach's p10); floor `MUDDY_FLOOR` (`weaver._MUDDY_FLOOR_MIDI` hoisted to `common/constants`, so
  `_demud` never moves a walk note). RANK per move, as a sequence: MEMBER; CIRCLE (a turn made by two moves each within
  a third: the rocking seat); the smaller move; downward first (Bach's drift p50 <= 0).
- **SPACING** (W2, W3, H7): the walk never crosses or meets a sounding upper part; every upper line note sits at least a
  fourth over its seat (Bach's p10 gap 5-21); a connector leap of a fifth or more never lands within a minor third of
  the lowest sounding upper note.
- **W3 Connectors** (three quavers after each seat): F1-F5 GENERATED from the two seats (scale; octave or seventh then
  steps; neighbour then leap; arpeggio; their mirrors), F6 a four-note source slice at value where `bass_borrows` is
  set (doubled slices last, 8.5.6); the mined table (Bach's four-quaver half bars as diatonic offsets by root motion
  and seat interval, pooled over the four populations) gives the ORDER only, so no key is empty. LAWFUL: the beat
  quaver a chord or passing tone, off-beats chord, passing or neighbour tones; arrival by step or a leap of a fourth or
  more; leaps consonant as spelled (`entry_seam_law.join_move`), within an octave, in band; no natural form of a pc its
  slot raises; N1-N5; SPACING; the pair predicates and the veto (8.5.5) against every fixed note. CHOSEN by an exact
  left-to-right DP whose state is everything a later rule reads: the previous half bar's shape and family, the bar's
  step-step turns and whether the previous half bar turned, whether the bar has its leap or scale, the min/max of the
  last three half bars, and per upper part the veto's chain counters (accent octaves per beat phase, the shadow link,
  the fusion run); lawfulness per (half bar, shape, entering pitch) memoised, dominated states dropped. RANK per half
  bar, summed lexicographically: no step-step turn; a family unlike the previous half bar's (lap copies excepted); an
  unspent M4 value; the mined order. MODE (M4): `free` (connectors built per half bar under the lapped seats: Bach's
  bass shares the upper step sequence in only .14-.27 of runs) ranks before `lap` (the model's connectors lapped with
  the uppers); memory alternates them.
- **W4 Noodle law** (`weave_fragen_noodle`, imported by the prediction tool): N1 at most one step-step turn per bar,
  none in consecutive half bars; N2 no a-b-a-b, an a-b-a by step only as the neighbour figure left by a leap; N3 each
  bar holds a leap of a fourth or more, or seats a fourth/fifth apart joined by one monotone scale; N4 no repeated note,
  no augmented or diminished leap; N5 any four consecutive half bars span an octave or more (Bach's p10 over 16 notes).
- **W5 Rhythm:** four quavers per half bar, except a crotchet rest on the last beat before the foundation's OWN entry
  (its planned `entry` mark; the uppers then attack every quaver point, A10). Bach's half bars are four quavers
  .47-.59 of the time: his ruling rules.

#### 8.5.5 The model: law, answer, ranking

**Line law**, arithmetic on the half-bar-line skeleton over ALL laps, before ranking (pools indexed by line levels: one
lookup per skeleton class and position). H1 every note of every lap in band. H2 every upper note SOUNDING on a line a
declared chord tone. H3 every join (into the episode, lap seam, figure seam, into C's reachable set, next block) a
`join_move` in `LAWFUL_MOVES` spelled in the arrival key, at most a major sixth, never augmented or diminished. H4 every
pair `chord_context_consonant` with the seat sounding; a tritone only in the checker's treated shapes (a diminished lap
turns a fifth into one); no consecutive line perfects; the leading tone never doubled. H5 no unison; in a shared band
(organ manuals, trio-sonata flutes, fugue4 alto/tenor) the answer sits a fourth or more away, at the octave only where
the spans do not overlap (Bob's "a stutter, not an answer"). H6 DOUBLING: an upper part sounds the seat's pc on a line
at most once per figure (all laps counted), never on consecutive lines, never both upper parts at once; the third of a
diminished triad in the bass is exempt (its standard doubling). H7 SPACING. H8 SPELLING: in a raising slot no part's
line sounds the natural form; no spelled line holds an augmented second.

**Pair law**, on realised notes, each candidate spelled by `weave_alteration.sounded` with every fixed note of its slot
window (a candidate whose spelling moves any note but its planned raise is unlawful): the window gate's own predicates
on the candidate and the fixed notes within each predicate's reach -- `PAIR_GATE_HARD_KINDS` (parallel perfects,
unprepared dissonance, masked resolution, exposed second over a sustain, literal repeat, range), `metric_parallels`,
`beat_octaves`, `veto_faults` whole (fusion, collision, strong strike, octave shadow, accent octaves on every beat
phase, hand reach) -- a unison at any attack; an own chain striking with the leader on at most 3/5 of its attacks; A10
every quaver point attacked (Bach .98-1.00). Run on leader and answer over all laps (with the seats), and per shape in
W3.

**Answer arithmetic.** For delay d and diatonic shift s, every leader note sounding at t - d whose copy lands on line t
needs (degree + s) in chord(t), passing H4-H8: at the half bar two constraints per lap, leaving 0-3 shifts per leader
skeleton (automatic only for a uniform half-bar step, 12% of plans; P2). Copies past the figure's end are clipped (the
clipped note joins the part's next note by H3); copies before a held part's end are not sounded, and the law reads only
sounded copies (none sounded: the figure is leader and walk, as P). Offered in `idiom.imitations` order: the approved
4th/5th, octave, 3rd/6th at the half bar, then the 2nd/7th (Bach organ trios .25, trio sonatas .43), each direct
before inverted (the contrary canon Bob praised, S7.4), then the one-beat delay.

**Ranking** (lexicographic small integers, lower first, no weights; each stage's memory filters first, 8.5.7).
LEADER: (1) KIN (B, C): 0 if it holds a cell (same shape, P or I) of the previous figure's leader -- one idea per
episode, his "connective material is inconsistent"; (2) ANSWER (A): the idiom rank of its best answer lawful by the
LINE law alone; (3) TIER (8.5.6); (4) PERFECT: lines on a perfect class with the seat (Bach's uppers sound the seat's pc
.08-.13); (5) MEMBER, then the seat path's cost-to-go; (6) TURNBACK: a-b-a-by-step triples; (7) SOURCE: opening family
Stail, CS1, CS2, Shead (Bach's leaders use the head least); (8) SEAM; (9) canonical (durations, levels, position),
never a hash. ANSWER in A: idiom rank, PERFECT, SEAM, canonical; in B and C (own chain): the interlock, OBLIQUE share
higher first (Bach .61-.66), TIER, an opening family not the leader's, PERFECT, SEAM, canonical. A pair-law failure on
realised notes moves to the next answer, then the next leader, and counts in `examined`.

#### 8.5.6 Material and transforms (his "what about augment, retrograde etc.?")

Every verb comes from `planner/cell_transforms` (A007) behind one guard: every result in `GENERATOR_DURATIONS`. That
repairs the running build's 3/16 -> 3/32 diminution (up to 13 of 399 rows) and `can_diminish`'s 1/16 -> 1/32. A shape
keeps ALL its origins (line, slice, verb chain, `Stail:I:x1/2`), credited to an unspent one: today's first-label dedup
hides the tail (on C 1's sounding `subject_C_1196_23`, 10 of 14 tail cells; no leader carries it). Every verb is
generated, labelled and offered under the pools' laws (stall, span, rocking, verbatim); the measurement sets its tier
(`idiom.tiers`: a ruling is a data edit):

| verb | Bach in episodes | tier |
|---|---|---|
| P | E 3.4-7.8 | 0 |
| I | beyond chance in inversion pieces | 0 where the plan's entries exhibit an inversion (organ_trio C 1 bar 8, fugue4 C 1 bar 9), else 1 |
| D | below chance | 2 (kept on his ear, v3/v4; Q2) |
| R, RI, augmentation | at chance (augmentation an ENTRY device, BWV 853, 871; P7) | 3: chain-interior only, never an opening, family or memory value; F6's doubled slices last |
| lift_rest, drop_anchor, step_run, subdivide | measured in S0 (`episode_transforms.transform_tiers`, strict, 5+ notes; beyond chance = E >= 1.5, above every shuffle replicate's E, >= 1.5 without the top movement, 3+ movements beating both nulls): drop_anchor BEYOND in WTC 4v (E 2.47, 5 of 14 movements); step_run BELOW in the organ trios (E 0.40); every other cell at chance (subdivide's raw E 2.4-5.6 is one piece's device: BWV 530, 874) | drop_anchor 1 in WTC 4v, else 3; step_run 2 in the organ trios (kept, Q2), else 3; lift_rest and subdivide 3 |

TIER third in the leader key: every transform is considered, Bach decides how often it wins.

#### 8.5.7 Memory (his "memory must be implemented") -- REVISED for new-or-return (S8.5.18 Q3)

**Bach's fact** (`workflow_journal.jsonl`, `rd_db_extra.out` / `rd_db_extra2.out`; S0 ports the reader). Recall is
EITHER-OR by episode. 8-note figures heard in an earlier episode of the movement (direct or inverted, any part, scales
excluded) cover .32 / .39 / .19 / .25 of a middle episode's notes (organ trios / trio sonatas / sinfonias / WTC4),
against .06 / .00 / .08 / .02 from another movement. Episodes at least HALF recalled: 15/39, 5/14, 4/35, 9/60; at most
a tenth recalled: 15/39, 5/14, 24/35, 31/60. Recalled notes come from another part only .18 / .16 / .59 / .49, from
both the same and another part .56 / .34 / .29 / .38. The lap unit alone recurs at chance (24/39 against 18/39), so a
return is a whole MODEL, never a cell.

**The decision is per EPISODE: NEW or RETURN.**

- **When.** Episode i (plan order, 0-based) is a RETURN SLOT iff i >= 1 and `floor(i * r) < floor((i + 1) * r)`,
  with `r = idiom.return_share` (Bach's half-recalled share: organ_trio .38, trio_sonata .36, sinfonia .11, fugue4
  .15, mined in S0 by `tools/fortspinnung/episode_texture_reads.py` (`recall`)). Deterministic and evenly spread, no RNG: a 7-episode
  organ trio has return slots at episodes 3 and 6 (2 of 7); a 6-episode sinfonia none until its ninth. Every other
  episode is NEW.
- **Which model returns.** The SOURCE is a figure A of an earlier NEW episode (a return is never the source of a
  return; each source returns at most once). In a return slot the candidates are those sources whose model -- leader
  chain and answer (interval, delay, direction, inverted) -- is LAWFUL re-laid on THIS episode's frame: its leader
  skeleton placed at this episode's first lapped root by line arithmetic, lapped by this plan's `o(u) - o(u0)`, every
  law of 8.5.5 (line law and pair law) on the realised notes, with a seat path and a completion into C's reachable
  set. Ranked lexicographically: (1) PARTS EXCHANGED (the leader in the other upper part from the source's), (2) the
  EARLIEST source, (3) canonical. The top lawful candidate is the return; a return slot with no lawful source holds a
  NEW episode (the return outranks new in its slot; it is not a backstop for a refused episode -- a NEW episode in a
  return slot is chosen by the same law and ranking as anywhere else).
- **What changes on return.** The KEY or ROOT STEP (it sounds at this episode's station and on its first lapped
  root), the octave inside the band, the parts where the roles allow (the leader alternation already moves A's
  leader), the seats and the bass connectors (the walk always walks this episode's chords; M4 stays a rank term). What
  stays: the leader's chain (durations, cells, opening family) and the answer. Only A (and A's laps) return; B and C
  are composed as in a NEW episode, KIN reading the returned leader. A return in the same key, on the same root step
  AND in the same parts is a LITERAL REPEAT and is unlawful (the fixture).
- **NEW episodes** stage memory as before: the FINE signature of a new figure is unspent in the piece (no figure over a
  returning chord: figure_memory, Bach 0 of 120); each staged dimension filters the stage that decides it, before that
  stage's ranking. A RETURN spends nothing new and restarts nothing.

Each
staged dimension filters the stage that decides it, before that stage's ranking: the LEADER stage on M1, M2 and MC (a
cell shape that opened or was lapped in the previous episode is spent for this one: Bob's "kit of three one-bar
cells"), B unlike A and C unlike B on M1 and M2 (KIN keeps them related); the ANSWER stage on M3; the connector DP
ranks unspent M4 values first (a rank term, never a filter: memory cannot empty the walk). Where a stage's lawful set
holds no unspent value, its dimensions are released one at a time, least audible first: M1, then MC, then M2 (rhythm,
heard first, kept longest). A dimension restarts when every value lawful at its stage is spent, so an unfit family
never blocks the reset. Spent values come from the sounding provenance. A pitch operation is an M1 value only where I
is tier 0; time-ops and R/RI are no memory values (else "unspent" would push devices Bach does not use).

**Provenance and trace.** A returned figure's token carries `ret.k<j>.A` beside its own `k<i>.A` and the same M1-M3
values as its source; the episode header traces `NEW` or `RETURN of k<j>.A (key <K>-><K'>, root step <s>-><s'>, parts
t<a>->t<b>)`, and a return slot holding a NEW episode traces the excluded sources with their rules. The fidelity check
F17 recomputes the signature from the SOUNDING notes (8.5.13, spec F17).

#### 8.5.8 Figures, roles, landing, special episodes

- **Figures:** an odd leading half bar is P; where `sequence_step != 0`, A over min(2, n - 1) units and each later
  figure over at most 2 (B, B2..; Bach laps twice .67-.75), C the last bar; where it is 0 (the sinfonia's walks) every
  figure is one unlapped unit. 2-bar episodes are A then C (26 of 66) until P2.
- **Roles:** A's leader alternates by episode, B swaps, C is led by the upper part not entering next, a part held over
  the start follows in A. SCRAP LAW (Bob's "scraps before an entry"): a part resting before its entry first sounds at
  least a bar of the episode, or rests it whole -- so in a 2-bar episode the next entry's upper part LEADS A (the
  alternation yields). fugue4 rests one upper part through the episode: the next entry's where it is an upper part,
  else the one silent longest (as built).
- **C** is composed over the plan's exception (V, V/incoming or the panel root), from B's last notes into C's reachable
  set; each part reaches its aim by a lawful `join_move`; a raised pc ending a part needs its aim a semitone above, else
  resolves inside the bar or (bass) is arpeggiated. The next entry's part rests for `idiom.rest`; before a foundation
  entry, W5's breath. Where a 1-bar interior cadence follows (18 of 66), the aims are the cadence's first notes and only
  a part it does not sound at its start rests -- none for an entry beyond it. No dominant approach is forced (Bach's
  last half bar is on V .21-.40).
- **dominant_prep:** A then C over held V/V and V; seats by W1's same-chord row.
- **Minor:** spelled with neighbours; ii° and vii° take the third in the bass; augmented seconds refused (H3, H8, N4); a
  line descending 8-7-6 over a raising V is refused, never reverted. **Modulation:** none planned, asserted; a per-slot
  key frame waits for P6.
- **fugue4:** a stretto-held part enters when its note ends (a held upper part is A's follower).

#### 8.5.9 Verification and refusal

VERIFY once per episode: `added_faults` over the episode and surround, `extra = {metric_parallels, beat_octaves}`, in
the FINAL gate's 6-bar window (`GATE_WINDOW_BARS`; a 4-bar window can miss what `realise_notes`' assert sees), the veto
whole, unison, and `sounded(block) == block`. A fault is an ASSERTION naming kind, onset, parts, figure, the model's
rank and terms and the construction rule that missed it -- never the next model, never a substitution. Every kind was
applied while composing by the same predicate to the same notes (H1-H8, the pair law, W2-W4).

REFUSAL, split by cause from the exclusion table per rule. PLAN-EMPTY (no lawful seat path for any ends in band, or no
skeleton class at all under the line law): no subject can cure it, so it ASSERTS naming the episode, the planner rule
and the exclusions; the seed refuses, never a substitution. MATERIAL-EMPTY (this complex's pools give no lawful
leader, answer or completion): None with the table; the driver substitutes the next pool subject as today, at most
TWICE per seed for FRAGEN (the third asserts with the three tables), so the redraw storm cannot run. RARE, argued: the
reachable set and the cost-to-go keep any accepted figure from stranding C; 3,169 leaders x 15 band positions on C 1;
about 10-20 generated connector shapes per half bar; seats that are chord members. Not assumed: S1a counts it (8.5.15)
before the yield lines are final.

#### 8.5.10 Trace

A header per episode (bars, key, step, offsets, figures, roles, the plan's unread pair, the seat plan); per figure each
part's choice, rank among the lawful, exclusions per rule, terms, seats, the connectors' families and mode; then the
verdict, `examined`, the spent values and the wall time (per episode and for the pass):

```
L2w FRAGEN A lead t1 <chain> @B4 rank 1/<n> (excluded H2 <k>, H4 <k>, H6 <k>, memory <k>) kin 0 answer 0 tier 0
    perfect 1 member 0 | answer t0 4th below, half bar, direct | seats G2(R) A2(3) | C3(R) D3(3) lap +3 |
    walk lap F4 F2 | examined 1 | 0.4 s
```

#### 8.5.11 Worked example: organ_trio C 1 bars 9-12 (`subject_C_1196_23`, the pass1 weave)

Link in G, step +3; grid I vii° | IV iii | vii° vi | iii V/ii (the pivot into A minor); offsets 0, +3, -1, +2; A A B
C. Manual II (t1) leads A; manual I (t0) answers, leads B and rests C (it enters bar 13, having sounded since bar 9:
the scrap law holds). Last pitches D5 / C5 / B2; aims E4 / C5 / C3; bands (54,78) and (40,60); `seat_reach` 16.

**Seats** (the DP): G2 root (I after I; bar 8 ended on its third) | A2 third (vii°) -> lapped C3 root | D3 third (iii,
the lap of vii°'s third) | A2 third (vii°) | E3 root (a step after a third seat) | B3 root (-3) | E3 root (fifth-fall)
-> aim C3. REACH forces the climb to B3 (the nearest path, D3 A2 E3 B2 E3, spans 9): range 16, root on 5 of 8 lines,
every seat turn with a move of a fourth or more (CIRCLE 0).

**Answer.** I -> vii° (root -1), then vii° -> IV (-3): the 4th below needs the leader's beat 1 on the third or fifth
of I; the 5th below, octave and 3rd below fail for every opening; the 3rd above works only from the fifth, the 2nd
below from any. D5 laps out of band (G5), so manual II opens on B4 and the 4th below ranks first; the follower's F#4 on
beat 3 leaves the leader's beat 3 only A4 (C5 an untreated tritone, F#4 a unison, F#5 laps to B5), lapping to D5. H6:
A4 over A2 is vii°'s exempt doubling, D5 over D3 manual II's one counted doubling in A (PERFECT 1); every upper line
sits a fourth or more over its seat. Pass1 found this skeleton after 142 gates; here arithmetic decides it.

**Walk** (illustrative; the build fits the real manuals and the spacing law):

| bar | half 1 | half 2 |
|---|---|---|
| 9 | G2 G3 D3 B2 | A2 F#2 A2 B2 |
| 10 | C3 C4 G3 E3 (lap +3, mode `lap`: `free` was spent by the episode before) | D3 B2 F#2 G2 (seam into B) |
| 11 | A2 C3 A3 F#3 | E3 B3 G3 A3 |
| 12 | B3 F#3 D3 F#3 | E3 B2 G#2 B2 -> C3 |

Steps .34, thirds .38, leaps of 5+ .28, octaves .06, step-step turns 0, a-b-a by step 0, any 16 notes span 15+; N3
in every bar. B: manual I leads a chain holding a cell of A's leader on unspent M1 and M2. C: manual II lands, a fourth
or more over B3.

#### 8.5.12 Modules (technique-named; M008 <= 80 statements, <= 30 per function, `check_m008`; today's count in [])

KEPT: `weave_fragen_pass` [20] -> 30 (refusal classes, timing), `_frame` [28] -> 35, `_geometry` [58] -> 45 (gate ->
`_verify`), `_cells` [73] -> 60 (origins out, the shared verbs in), `_pools` [43] -> 60 (+ line index), `_plan` [48] ->
65 (scrap law, cadence rest), `_episode` [39], `_trace` [28] -> 60; `weave_window_gate`, `weave_gap_stream`, the
rest-pass exemption, the role census, the trace plumbing.

NEW (about): `weave_fragen_idiom` 30, `_sequence` 35, `_seats` 65, `_connect_shapes` 45, `_connect` 60 (the DP),
`_connect_law` 55, `_noodle` 30 (absorbs `_walk_rules`), `_vertical` 60 (H1-H8), `_answer` 50, `_model` 60, `_rank` 50,
`_memory` 55, `_origins` 30, `_land` 50 (C's reachable set), `_verify` 35; `weave_fragen` rewritten as the episode
driver, 60.

The idiom's ROUTE: `episode_idiom` in `brief_keys._READ_BY_RESOLVER`; NEW `brief_resolver_episode` (12) takes
`_resolve_episode_sequences` out of `brief_resolver` [109 -> 106; over the cap, it may not grow]; `Brief.episode_idiom`
(`domain_brief` [78 -> 79]); `PlanSpans.episode_idiom` (`composition_model/base` [62 -> 63]; `imitative` [77] passes a
keyword in an existing call); `FormalPlan.episode_idiom` (`domain_form` [27 -> 28]; `formal_planner` [60] likewise);
`fragen_pass` reads `plan`. `weave_complex` [78] untouched; `driver_weave` [45 -> 48] holds the FRAGEN substitution
cap.

DELETED: `order()` (crc32), `_SCAN/_LEADS/_FOLLOWS/_VARIANTS/_EPISODE_GATES`, `_figures/_follows/_episodes`, `fits`,
`FragenGate` as selector, `IMITATIONS` (now data); `weave_fragen_walk`, `_walk_rules`, `weave_fragen_place` (with
`_step`); `cells(augment=)`, `Walk.label`; the two stale fixtures (5-argument `Pools`; "the foundation rests in C");
"0 of 0 march chunks"; the stale docstrings (`weaver`, `weaver_search`, `weave_fragen_trace`).

#### 8.5.13 Tests (each refuses an input; run at the gate; parameterised over `data/genres`, M010)

Frame: a two-bar unit; a lapped unit off the grid; a modulating episode; a folded +3 lap; an idiom block missing a
field. Cells: 3/16 or 1/16 halved; first-label-only origins; R opening a chain. Seats: a root on vii°; a root seat
lapping onto a diminished triad; a fifth; a repeated seat pitch; a 3-bar episode under `seat_reach`; the nearest
rule's circling path. Spacing: a fugue4 connector octave leap over the tenor; a seat a third under an upper line note.
Noodle: two step-step turns in a bar; turns in consecutive half bars across a bar line; an a-b-a by step not left by a
leap; a-b-a-b; a bar with neither leap nor scale; four half bars inside a seventh; an augmented leap. DP exactness: a
path breaking N1 or N5 only across half bars; a walk doubling a manual on beats 2 and 4 across two laps (accent
octaves); a leader in parallel sixths with the walk past `fusion_max_bars`. Line law: a bare fourth over a root seat;
an untreated tritone; a fifth turned d5 by a lap; consecutive line fifths; a shared-band answer under a fourth; a
natural 7 in a raising slot; a seat doubling in both halves of a bar. Spelling: a natural 6 rising into the raised 7
under a minor V; a leader descending 8-7-6 over a raising V; a composed augmented second. Answer: a copied line note
off its chord; an own chain over 3/5; a 16th unison between leader and answer; a held part's unsounded copies counted.
Rank: per term, two models differing only there. Memory: a reused fine signature on a NEW figure; a RETURN in the same key, root step and parts (a literal repeat); a return of a return; a source returned twice; a return outside its slot; a spent M1 beside a lawful unspent
one; a spent cell opening the next episode; M2 released before M1; a restart blocked by an unfit family; B equal to A
on M1. Roles and land: the next entry's part in its rest; a follower that is the next entry's part and sounds under a
bar before C; a foundation entry without the breath; a breath half bar leaving a quaver point unattacked; a part
resting for an entry beyond a cadence. Verify: a planted fault asserts; a plan-empty episode asserts (not None); a third
FRAGEN substitution asserts.

#### 8.5.14 Registered prediction and hard stops

Screen: organ_trio C 1/2/5/6, trio_sonata C 2, sinfonia C 1, fugue4 C 1 (51 planned episodes), same seeds; one
confirming compose, 16 workers, machine lock. Statistics pooled per piece and per genre; per-episode lines are floors.

- **Bass** (`tools/fortspinnung/episode_bass.py`, importing the noodle law), pooled: quaver IOI >= .95 (planned breaths
  excluded); steps .30-.55; leaps of 5+ .22-.40; octaves .03-.15; root on lines .45-.70. Per episode: step-step turns
  <= .15 of turns; a-b-a by step <= .05; every 3+-bar episode's seats span `seat_reach`; 0 crossings or unisons with an
  upper part; 0 `parallel_perfect` / `metric_parallels` / `beat_octaves` / veto hits added by an episode or at its
  seams. Seat moves of a sixth or more reported against Bach's .14-.19, not predicted.
- **Upper parts on the seat's pc** <= .20 of upper line notes per piece (Bach .08-.13).
- **Memory:** returns only as new-or-return allows (8.5.7: return episodes at most the return slots, the rest traced with their excluded sources; each return
  at least half of its notes recalled when A spans half the episode), no literal repeat, every NEW fine signature unspent; no two consecutive figures share M1; no family opens over .40 of a piece's
  figures (CS1 and the head open 100% of today's C 1 leader pool); no cell shape opens in more than 2 episodes;
  distinct leader attack profiles >= half the figures. **Imitation:** 0 unison or same-register answers; organ_trio C 1
  at least 4 of 7 A answers at the 4th/5th (pass1 2). **Material:** D, R, RI <= .10 of leader cells. **Laps:** 100% at
  `o(u) - o(u0)`.
- **Yield and time:** every seed composes; 0 verify asserts; 0 plan-empty; 0 planned episodes material-empty (counted
  per planned episode across substitutes); `examined` per figure median 1, p90 <= 3 (re-registered from S1a before
  S1b); organ_trio C 1 <= 1m45s (march ~1m30s, pass1 1m23s); the FRAGEN pass <= 20 s a piece (logged).
- 0 errors; no new warning kind but `part_never_leads` on the foundation; 0 extra subject entries in episodes; every
  episode moves (E011).
- **Bob**, blind per part (organ_trio C 1 pedal solo, trio_sonata C 2, fugue4 C 1): a walking, pulsing bass that
  travels; one idea per episode, unlike the last; a follower that answers, never stutters.

HARD STOPS: any verify assert or plan-empty; material-empty in 2 or more planned screen episodes; S1a showing an empty
figure, more than 2,000 reachable DP states in a half bar, or a DP over 2 s an episode; `examined` p90 > 3 (the search
creeping back); Bob naming a noodling or circling bass, filler octaves over the walk, "the same cells every episode",
scraps before an entry or a same-register echo, not shown Bach's from the corpus; a follow-on fault class; reaching for
a knob; time over 2x; one failed attempt at a structural wall (e.g. R2.6(a) or REACH emptying the lawful set) --
recorded and abandoned.

#### 8.5.15 Stages, questions, planner proposals

- **S0, byte-identical (7/7):** public aliases, logic unchanged, for `_check_pair_dissonance` and
  `_check_masked_resolutions`; `MUDDY_FLOOR` hoisted; the idiom route, every woven genre naming its block, unread;
  `bach_episodes.json` regenerated here (gitignored, today only in `serenda-wt\nvoice-remaining`); the idiom miner
  (with `seat_reach` and the per-key figure counts), `episode_bass.py` and the transform reader extended to the four
  unmeasured verbs, committed under `tools/fortspinnung/` with the idiom yaml; the stale fixtures; S1's stale imitation
  row and fact 5 (organ trios .90, delay .38/1/3).
- **S1a, go/no-go (read-only):** `tools/fortspinnung/fragen_dry_run.py` runs the construction modules in a counting
  mode over the 51 screen episodes of the screen's weave bodies: lawful seat paths, leaders, answers, completions and
  `examined` per figure, DP states, time. An empty figure is the wall (a hard stop, recorded); else the yield lines are
  re-registered from the count. The engine itself counted, not a second build: the one question only it can answer is
  whether the laws' intersection is empty (lane B's KB3.8a.4 method).
- **S1b, all four genres at once:** one confirming compose, Bob, organ_trio C 1 rendered to `d:\downloads\serenda\`.
- **OUTCOME (2026-10-05):** S0 built (8.6); S1a found the pre-registered wall at the seat plan -- 9 of 51 screen
  episodes PLAN-EMPTY, 8 of them by REACH -- so S1b was not built (8.7).
- **Questions for him** (with this design, before S1): Q1 does "the bass must walk" bind sinfonia and fugue4 (Bach's
  bass leads ~40% there, in 16ths)? On a no, those two leave S1. Q2 keep diminution, R/RI, augmentation and any verb S0
  finds below chance at the bottom tiers, or drop them? Q3 never-until-spent, or Bach's new-or-return? Q4 the organ
  trio's entering manual resting through C (v4) or playing into its entry (Bach)? Q5 "roots per half bar": the chord
  walked (root or third, as here) or the root on every line (S8.4's perfects)?
- **Planner proposals** (each his call, own E011 screen): P1 `EpisodeSpec` carries FRAGEN's roles (then
  `annotation/build_running`'s "episode" label, read from `EpisodeSpec.lead_voice`, names the real leader); P2
  half-bar-uniform models (automatic 4th/5th answers, laps in 2-bar episodes); P3 a sinfonias `episode_sequences`
  slice; P4 rarer pedal/bass entries (ours 2-4 a piece; Bach organ .03, trio sonatas .11; touches O7); P5 thirds (+-2)
  as steps; P6 modulating episodes (Bach .45-.90); P7 augmentation as an entry device; P8 a bass-member field on
  `HarmonicSlot`.

#### 8.5.16 What the goal requires that this design does not address

1. Bach laps two parts while the third moves (all parts lap in 1-11% of his episode beats); here the upper parts lap
   together in A, and the bass's `free` mode is the only moving part.
2. Sinfonia and fugue4 basses lead ~40% of Bach's episodes in 16ths; here they walk quavers (Q1), with no arrival cells
   (two crotchets; dotted crotchet and quaver).
3. All line notes chord tones, no suspensions (Bach .21-.60 per bar), no seat fifths, no repeated seats (Bach .03-.09),
   one bass rhythm cell.
4. The seat rank takes the smallest travel REACH allows: Bach's seat moves of a sixth or more (.14-.19) and his median
   travel are not targeted.
5. Returns are whole A models at an even, deterministic rate (8.5.7); Bach chooses WHICH episode returns by form,
   which no plan field states yet.
6. Bach's 5+-note plain borrowing (7-18% of notes) against 2-4-note cells and the verbatim refusal.
7. Unsequenced 2-bar episodes and sinfonia walks, no modulation, organ-trio episodes far shorter than Bach's: planner.
8. The entry search's 2-82 subject substitutions per piece; the plan's repeated entries; the engraved episode label
   until P1; the one-body variants (harpsichord3, harpsichord4_hands), unscreened.

#### 8.5.17 Critique round and fold (2026-10-05; critics build and music; one round, no FATAL)

Every MAJOR is cured in the text; every MINOR is folded or recorded in 8.5.16.

| # | sev | finding | fold |
|---|---|---|---|
| B1 | MAJOR | the veto sat in the line law, absent from the pair law and W3: a reachable verify assert; a three-part lap chains pc coincidences into accent octaves | `veto_faults` whole in the pair law (all laps) and in W3's DP with chain counters; fixtures (8.5.4, 8.5.5, 8.5.13) |
| B2 | MAJOR | memory and ranking needed the whole model set (M3/M4 known only after answer and DP): a hidden joint search | memory staged per decision; ANSWER rank from the line law alone; realised failures count in `examined` (8.5.5, 8.5.7) |
| B3 | MAJOR | a three-note DP state cannot enforce N1, N3, N5 or the veto; sparse table for fugue4/sinfonia; cost unregistered | explicit DP state; N5 over four half bars; families generated from the seats, the table orders only; cost a hard stop in S1a (8.5.4, 8.5.14) |
| B4 | MAJOR | the redraw storm stays reachable: plan-driven emptiness exhausts substitution; rarity argued on one genre; no look-ahead to C | plan-empty asserts, material-empty substitutes at most twice; C's reachable set first; S1a counts all 51 episodes (8.5.3, 8.5.9, 8.5.15) |
| B5 | MINOR | laps put a root on vii°; W2's turn rule unspecified; the example broke it | lapped members admissible in every lap; W2 replaced; example rewritten (8.5.4, 8.5.11) |
| B6 | MINOR | a static spelled frame cannot reproduce `spell_lines`; `sounded == block` weak on composed augmented seconds | candidates spelled with their slot window; H8; fixtures (8.5.2, 8.5.5) |
| B7 | MINOR | per-episode bands unmeetable on 2-bar episodes; breath breaks IOI; empty count ambiguous; no timer | pooled stats, noodle floors per episode; breath excluded; counted per planned episode; time logged (8.5.10, 8.5.14) |
| B8 | MINOR | "15 spun, 14 refused" wrong | "30 attempted, 16 spun, 14 refused" (Verdict) |
| B9 | MINOR | no route for the idiom; `interlock` dead data | route with counts, `brief_resolver` shrinks (8.5.12); `interlock` dropped, 3/5 binds (8.5.2) |
| B10 | MINOR | four verbs excluded unmeasured; upper-part augmentation silent | S0 measures them; augmentation tier 3; Q2 widened (8.5.6) |
| B11 | MINOR | fugue4 rest, cadence-follow rest, answer spill, held part, annotation unstated | each stated (8.5.2, 8.5.5, 8.5.8); annotation under P1 (8.5.15) |
| B12 | MINOR | test gaps; `_trace`, `_connect` budgets; unit not asserted | fixtures; `_trace` 60, `_connect` split in three; one-bar unit asserted (8.5.3, 8.5.12, 8.5.13) |
| M1 | MAJOR | W2 repeats the abandoned circling mechanism; the prediction cannot see it | the seat PLAN with REACH (Bach's p10) and CIRCLE; prediction line; Bob's "circling" a hard stop; the 6th+ share left to 8.5.16 item 4 |
| M2 | MAJOR | the top model doubles the bass pc on half its lines, lapped; seats fixed before the leader | H6 doubling law (vii°6's third exempt); member chosen with the model; PERFECT moved up; prediction <= .20 (8.5.5) |
| M3 | MAJOR | verify no formality for the veto, between-line unisons/strikes, contextual spelling | B1 and B6 folds; unison at every attack (8.5.5, 8.5.9) |
| M4 | MAJOR | no spacing or crossing law; overlapping bands; TC4a's follow-on | SPACING (8.5.4, H7); fixtures; 0 crossings predicted |
| M5 | MAJOR | release order against audibility; memory pushes inversion; the "kit of cells" uncovered | M1 the family; release M1, MC, M2; cell-level spent set; whole-model return as Q3 (8.5.7) |
| M6 | MAJOR | 2-bar episodes make scraps before an entry | SCRAP LAW: the next entry's upper part leads A; fixture (8.5.8) |
| M7 | MINOR | DP not exact | as B3 |
| M8 | MINOR | W1 against laps on diminished chords | as B5 |
| M9 | MINOR | storm, no look-ahead; go/no-go first | as B4; S1a is that count |
| M10 | MINOR | sinfonia/fugue4 walk before Q1; arrival cells | Q1 before S1, the two leave S1 on a no; arrival cells in 8.5.16 |
| M11 | MINOR | one choreography every episode | bass MODE `free`/`lap` in M4, alternated by memory; the uppers' all-lap in 8.5.16 item 1 |

#### 8.5.18 His answers (2026-10-05) -- binding on the build

- **Q1 YES**: the bass WALKS in all four genres, sinfonia and fugue4 included (both stay in S1).
- **Q2 KEEP**: diminution, retrograde, retrograde-inversion and augmentation stay as material at the bottom tiers (8.5.6
  table unchanged); every other verb S0 measures below chance is kept at the bottom tier too.
- **Q3 BACH'S NEW-OR-RETURN, not never-until-spent.** 8.5.7 is REVISED before code: a figure is either NEW (an unspent
  signature, as 8.5.7 stages it) or a RETURN of an earlier episode's model -- its signature recalled, in another key or
  on another root step, its parts exchanged where the roles allow -- at Bach's rate (19-39% of an episode's notes
  recalled, design S1 / the bach_episodes reader). The build session writes the revised 8.5.7 (when a return is chosen,
  which model returns, what may change on return, how the ranking and the trace state it, the fixture it must refuse:
  a return in the same key and parts, i.e. a literal repeat) and registers it in the prediction (8.5.14: "0 repeated
  fine signatures" becomes "returns only as new-or-return allows; no literal repeat") before S1.
- **Q4 v4**: the organ trio's manual that states the next entry RESTS through C, as v4 (the idiom's `rest: bar` for
  organ_trio stands).
- **Q5 ROOT OR THIRD** on the seats, as 8.5.4 W1 designs it.

### 8.6 S0 build record (2026-10-05, evening; after Stage F, `plan_fidelity_spec.md` S16-S17)

**Gate PASSED as registered.** Screen `output\fragen\screen\s0\` (log `s0.log`, all 7 exit 0) against
`screen\before\`: 7/7 `.note` byte-identical; every trace identical once its `L2a Fidelity` lines are removed; the L2a
set is Stage F's (with its post-gate check fixes) plus exactly ONE `L2a Fidelity REPORT: R4 ... FormalPlan.episode_idiom
populated at the plan: pending S1b` per piece. The only `UNRECORDED` lines left are the three explained in spec S17: the
paced pedal inversion at organ_trio C 1 and C 2 bar 8 (one deviation read by E3, E6, E9, E13), H4 at organ_trio C 6 bar
4 (the planned I's root never sounds), P1 at sinfonia C 1 bar 16 (an entry 5 above the planned apex).

Built (nothing reads the idiom yet; S1b is its first reader):

- **Plumbing.** `MUDDY_FLOOR_MIDI` hoisted to `common.constants`; public aliases `check_pair_dissonance` and
  `check_masked_resolutions` (logic unchanged) for the pair law.
- **The idiom route.** `brief/brief_resolver_episode.py` -> `ResolvedBrief.episode_idiom` -> `PlanSpans.episode_idiom` ->
  `FormalPlan.episode_idiom`; every woven genre names its population in an `episode_idiom:` block (organ_trios,
  trio_sonatas, sinfonias, wtc4).
- **The miners**, committed under `tools/fortspinnung/`: `episode_transforms.py` (the transform reader, the four
  unmeasured verbs added), `episode_bass_mine.py`, `episode_texture_reads.py`, the assembler `episode_idiom_mine.py` ->
  `data/mined/nvoice/episode_idiom/episode_idiom.yaml` (606 figures: organ trios 295, trio sonatas 144, sinfonias 47,
  wtc4 120), and `episode_bass.py`, the 8.5.14 bass-prediction tool. Its baseline on master's march is
  `output\fragen\s0_mine\episode_bass_before.out` (51 episodes, 716 bass notes: quaver .61, steps .61, step-step turns
  .42, aba-step .24, 526 noodle hits N1-N5 93/130/102/101/100, fugue4 17 crossings) -- the before-line S1b's bass is read
  against. `bach_episodes.json` regenerated: identical.
- **Design edits made with S0:** S1's imitation row and fact 5 re-measured; the 8.5.4 W1 note (the mined seat table
  OVERRULES W1's prose where they differ: organ trios root on a diminished triad 41/27, after a root seat by step root
  29/19; the root stays admissible only where the vertical law treats its diminished fifth); 8.5.6's four new verbs
  (`drop_anchor` tier 1 in WTC 4v, `step_run` tier 2 in organ trios, the rest tier 3); 8.5.7's tool name.

Next was S1a, then S1b (8.5.15): S1a stopped the build at the seat plan (8.7).

### 8.7 S1a record: NO-GO at the seat plan -- the S8.5 build stops here (2026-10-05, late evening)

**Verdict.** The go/no-go dry run found the structural wall the design pre-registered (8.5.14: "S1a showing an empty
figure"; "REACH emptying the lawful set"). **9 of the 51 planned screen episodes have NO lawful seat path** -- the
plan alone empties them (PLAN-EMPTY, 8.5.9: no subject can cure it, so every one of those seeds would refuse). All 9
are organ trios: **8 of the organ trios' 11 three-bar episodes** and one of their five four-bar ones. Per
`workflow/way_of_working.md` (one failed attempt against a structural wall: record it, abandon the line, move on, do
not ask) S1a's later counts (leaders, answers, completions, `examined`) and S1b are NOT built; the S1a code is deleted
(git_sop: parked work is recorded, then deleted). FRAGEN for the woven genres needs a new design; that is his call.

**What was built and measured** (deleted after this record; reproducible from it). The idiom loader (every field of
the population block asserted; `return_share`, `seat_table`, `figures` keyed by the miner's root-motion names), the
FRAME (8.5.2-8.5.3: station key, per-half-bar chord degrees / root / raises / diminished flag, the lap table
`o(b) = sequence_offset(step, b)`, bands as the record widened them, last pitches, aims, held parts, the figure plan
P / A x min(2, n - 1) / B.. / C, or one unlapped bar per figure at step 0) and the SEAT PLAN (8.5.4 W1-W2 as an exact
forward DP: state = the last two seats, the lowest and highest seat, the figure's free model seats; lexicographic
rank per seat MEMBER, CIRCLE, smaller move, downward; lawful paths counted). Two build choices, both stated: a root
on a diminished triad was refused outright (8.5.4 admits it where H4 treats the fifth; this only matters for the
ninth episode below), and a W1 class the data never measured (the sinfonias' `third_root_repeats_seat`, n = 0) reads
W1's prose (the data overrules the prose only where both speak). Input: each screen piece composed once on master's
march in-process (`weaver.weave_itinerary` spied; the last weave of the compose pickled), every planned episode
emptied as the pass would see it (its notes dropped, a note sounding in cut at the start unless a subject note).

| | episodes | seat plan found | lawful paths | widest DP | time |
|---|---|---|---|---|---|
| frame (8.5.3 item 1) | 51 | 51 frame-clean: no modulation, 4/4 one-bar unit, every lapped bar on the plan's sequence | | | |
| seats (W1-W2) | 51 | **42** (fugue4 7/7, sinfonia 6/6, trio_sonata 8/8, organ_trio 21/30) | 2-71 | 5-74 states (cap 2,000) | < 0.3 s |

**The nine empty episodes and their causes** (each law lifted alone, as diagnosis only):

- REACH (a 3+-bar episode spans its seats >= `seat_reach`, organ trios 16): organ_trio C 1 bar 5, C 2 bars 5 and 21,
  C 5 bars 5, 22, 26 and 31, C 6 bar 5. With REACH lifted each has 2-38 lawful paths, spanning at most 13-15.
- The first join under a lapped root on vii°: organ_trio C 6 bar 9 (G, step -1). The lap carries bar 9's model seat
  onto bar 10's F# vii°, which takes only its third, so the model seat must be bar 9's third B -- the pedal's last
  pitch B2 (a repeat) or B3 (an octave, beyond the first seat's sixth). (Under 8.5.4's own wording a treated root on
  vii° stays admissible; this one episode may survive that reading. The eight above do not depend on it.)

**Why it is a wall, not a tunable fault.** REACH is Bach's p10 seat range over MIDDLE episodes of six or more seats
(`episode_bass_mine.seat_reach`), and Bach's organ-trio episodes are far longer than the planner's (8.5.16 item 7). In
a planned three-bar episode the two A bars lap by the plan's own step (organ trios: +1 or -1, the seats moving one
diatonic step a bar), so only C's two seats are free; inside a 22-semitone pedal band (37-59), with the first seat
within a sixth of the last pitch and the last within an octave of the aim, 13-15 is the most any lawful path spans.
The limit is the planner's episode length and lap step meeting a rule measured on Bach's longer episodes. Lowering
`seat_reach` would be the knob 8.5.14 forbids; conditioning REACH on the episode's own length would be a second
design. Either belongs to the redesign, not to this build.

**HIS ANSWER (2026-10-05, late): LONGER EPISODES** -- the planner's organ-trio episodes made as long as Bach's, so
REACH is met where Bach meets it (not a re-measured REACH, not REACH dropped, not FRAGEN shelved). That is the next
FRAGEN design: the planner first, then S8.5's construction on it.

**What a redesign must answer** (recorded, not attempted): (1) Bach's seat range for episodes of exactly our lengths
(six and eight seats), or planner episodes as long as Bach's (8.5.16 item 7, a planner proposal); (2) whether a lapped
root on vii° is admissible where the uppers treat its fifth (8.5.4); (3) everything 8.5.16 lists. The rest of S8.5's
rulings (Q1-Q5), the plan-fidelity checks (Stage F, report mode) and S0's idiom route and miners stand and are on
master; the first port stays on `s/fragen-pass-record` as he approved it on 2026-10-05.

### 8.8 Longer organ-trio episodes -- the measured starting point of the next design (2026-10-05, late)

His direction past S1a's wall (8.7): the planner's organ-trio episodes as long as Bach's. Measured here, not built.

**How long Bach's are** (`output/fragen/design_scratch/bach_episodes.json`, MIDDLE episodes, the census the idiom
miners read; whole notes = bars x metre, subject lengths = bars / the movement's subject bars):

| population | episodes | whole notes p25 / p50 / p75 | subject lengths p25 / p50 / p75 |
|---|---|---|---|
| organ trios (BWV 525-530) | 39 | 6.0 / 9.0 / 16.0 | 2.0 / 6.0 / 9.0 |
| trio sonatas | 15 | 5.5 / 9.0 / 15.0 | 1.1 / 1.6 / 6.0 |
| sinfonias | 40 | 1.25 / 1.7 / 3.25 | 1.0 / 1.5 / 2.5 |
| WTC 4-voice fugues | 73 | 1.0 / 2.5 / 3.75 | 0.7 / 1.25 / 2.2 |

Ours (the 51 screen episodes): 2-5 whole-note bars on a one-bar subject -- organ trio median 3 (2-5), i.e. a THIRD of
Bach's organ-trio episode in time and half of it in subject lengths. The sinfonia and fugue4 episodes are already in
Bach's range: the gap is the organ trio's (and the trio sonata's, whose population is small, n = 15).

**Why they are short** (the root, read from the code): `organ_trio.yaml` (like `trio_sonata.yaml`) names
`device_grammar: inventions`, so its development panels, their lengths and its journey shape are the INVENTIONS'
(`planner.development_draw.load_panel_corpus`, `composition_model.imitative`'s journey shape): invention-sized
episodes (p50 3.25 of their own bars) on a trio.

**The route** (each step his to approve): (1) define an `organ_trios` population (BWV 525-530 movements, as
`tools/fortspinnung/bach_episodes.py` already selects them) and mine its device-grammar slice with the analysis engine
(`tools/analyse.cmd` / the banalyser: grammar, panel layout, walk panels, journey) into `data/mined/organ_trios/`;
(2) point `organ_trio.yaml`'s `device_grammar` at it; (3) the S8.5 construction (seat plan, models, walk) on the
longer episodes, S1a re-run first.

**Questions for him before step 1:**
- Q-L1 NORMALISE how? Bach's panels are counted in their own short bars (2/4, 3/8, 3/4); our complex is a one-bar 4/4
  subject. By WHOLE NOTES (median 9 bars of ours) or by SUBJECT LENGTHS (median 6 bars of ours)? Recommended: subject
  lengths -- the episode is heard against the subject's span, and it keeps the trio's proportions whatever the metre.
- Q-L2 The piece gets LONGER: seven episodes of ~6 bars instead of ~3 add ~20 bars (34-39 -> ~55-60 bars), or the
  plan keeps its length and drops entries. Recommended: longer pieces -- Bach's organ-trio movements are long
  (BWV 525-530: 100-200 short bars), and his rulings so far keep every planned entry.
- Q-L3 The trio sonata too? Its population is 15 episodes; recommended: the same slice question, after the organ
  trio is heard.

**HIS ANSWERS (2026-10-05, night):** Q-L1 SUBJECT LENGTHS; Q-L2 LONGER PIECES (every planned entry kept); Q-L3 the
trio sonata AFTER the organ trio is heard. And this is the FIRST thing to build (before R1, R12, R9 and the
stretto group).

**HIS EAR on today's woven pieces (2026-10-05, night) -- the listening criteria this redesign answers to:**
organ_trio C 1 "far too much stuttering, no continuity"; trio_sonata C 2 "mushy, noodling, characterless". Neither
comes from the day's two local fixes (bar 8, bars 16-19); they are the woven texture's (short marched episodes of
short cells between entries and stamps). Not to be patched rest by rest ("i smell whack-a-mole"): the longer
episodes and the FRAGEN construction on them are the cure, and Bob reads both pieces against these two sentences.

### 8.9 The organ trio's own development grammar -- built (2026-10-05, night)

**Mined** (`data/mined/organ_trios/`, BWV 525-530 THIRD movements): the analysis engine (`--catalog BWV --numbers
525,...,530 --ordinals 3 --name organ_trios`, green) and the four slice mines. The first movements were measured first
and dropped: the corpus states no subject length for four of the six (their answers overlap the head), so their entry
spacing held 2 works, under the planner's blend of 3. The finales: subject lengths 3 of 6 (BWV 525, 527, 530), entry
spacing 3 works, panel layout 5 (BWV 526 refused), grammar and sequences 6. The panel-layout mine now REFUSES and
records a work it cannot class (`panel_layout.classifiable`: a non-transition opening run with no subject length or
exact entry), as the entry-spacing mine refuses one; every slice that never hit the old assert is byte-identical.

**What lengthens, measured** (links = (entry gap - subject) / subject, the planner's own reading, positive links):
inventions p50 3.5 subject lengths (p75 5.9), organ-trio finales p50 6.7 (p75 9.5) -- the census's 6 (8.8). The panel
spans stay in Bach's harmonic bars (one sequence step per bar; sequences 3-6, modulations 2-3, pedals 2), as in every
slice: a subject-length span would put a sequence under the 3-bar floor. His Q-L1 (subject lengths) is the links'.

**Built:** `data/grammars/device_schedule/organ_trios.yaml` promoted; `organ_trio.yaml` names `device_grammar:
organ_trios`, `journey_shape: inventions` (his answer: the episodes only -- the finales read their exposition as 2% of
the piece, a station artefact; the new key `journey_shape:` defaults to `device_grammar:` in every other genre,
`brief_slice.journey_slice`, read by `CompositionModel.plan_spine` and `imitative`'s route guard) and `body_bars_range:
[40, 50]` (his answer). Tests: `tests/organ_trio_grammar_test.py`.

**Confirming compose** (organ_trio C 1/2/5/6, before = the r7 screen): 0 errors; 44-49 bars (34-39); entries 10 / 9 /
10 / 11 (10 / 11 / 11 / 10); development episodes 5-11 bars where the longest was 5 (C 2: 8, 6, 9, 7; C 5: 11, 11;
C 1: 7, 7), the episodes by the exposition and the close still 2-3. Predicted in kind; the per-piece median moved less
than predicted (3 -> 3-6.5) because only the development's links are the organ trios'. The weave still fills every
episode with its march: TRANSITIONAL, not for his ear -- longer marches noodle longer until the FRAGEN construction
fills them. Next: S1a re-run on these plans (the seat plan against REACH), then the FRAGEN build on them.

### 8.10 S1a re-run on the longer organ-trio episodes: still NO-GO -- the seat-plan line is abandoned (2026-10-06)

The S1a modules (8.7) were restored as recorded and run over the organ trios' new plans (8.9; organ_trio C 1/2/5/6,
captured from the confirming compose's planned weave). **12 of 29 planned organ-trio episodes have no lawful seat
path** (8.7: 9 of 30):

- **The short episodes still fail on REACH.** The new grammar lengthens only the development's links; the episodes by
  the exposition and the close stay 3 bars (AAC), and 8 of their 9 fail exactly as in 8.7.
- **Three LONG episodes fail too** (organ_trio C 2 bar 38, 7 bars; C 6 bar 35, 6 bars; C 6 bar 9, 5 bars). The
  first two have no path with REACH, the aim and the first join each lifted alone: the plan's own laps (the folded
  +-3 step), W1's member law (a diminished triad takes only its third) and W2's move law (a step or consonant leap,
  never a repeat, at most an octave) intersect empty -- a lapped seat cannot reach the only admissible member of the
  lapped chord. C 6 bar 9 fails on REACH alone.

**Verdict.** Longer episodes were his chosen new basis (8.8); the seat plan as designed (8.5.4 W1-W2: lapped seats,
REACH, root-or-third, the move law) meets the same structural wall on it, now from two sides (REACH on the short
episodes, the lap-member-move intersection on long ones). Per `workflow/way_of_working.md` (one failed attempt at a
structural wall: record, abandon, move on) the S8.5 construction is not attempted a third time; the S1a code is
deleted again (git_sop). What any further FRAGEN design must decide, recorded not attempted: whether the bass's seats
LAP with the plan's sequence at all (Bach's bass shares the upper step sequence in only .14-.27 of runs, 8.5.4 W3 --
the design's `free` mode for connectors, not for seats), REACH conditioned on the episode's own seat count, and the
admissible root on vii° (8.5.4's note). The organ trio's longer episodes (8.9) stand or fall on Bob's read of the
march-filled pieces, independently of FRAGEN.

### 8.11 The longer organ-trio episodes, REVERTED on Bob's read (2026-10-06)

8.9's switch (the organ trio on its own grammar, 40-50 bars) was committed as a step toward FRAGEN, without a Bob
gate. With FRAGEN walled (8.10) the longer episodes are filled by the weave's march, so they were read on their own
merit: Bob, blind, organ_trio C 1 longer (46 bars) beside the same seed before (34 bars). The old piece's faults
(repeated blocks at bars 17-24, the top circling E5-F5, leaderless episodes, manual collisions) are partly gone, but
the longer piece adds NEW faults inside the new long episodes: a four-bar slide of 6/4 chords that never lands (bars
31-33, pedal and manual II in parallel fourths), two bars treading water before the close (41-42), the pedal hopping
by sevenths through bars 25-30 "like a list of chord roots". Not inherited, not shown Bach's: his refusal ends the
change. Reverted: `organ_trio.yaml` back to `device_grammar: inventions` and the imitative default length, the
promoted `data/grammars/device_schedule/organ_trios.yaml` and the `journey_shape:` key removed (nothing uses them);
organ_trio C 1 recomposes byte-identical to the screen before 8.9. KEPT: `data/mined/organ_trios/` (the measurement,
8.9's numbers) and the panel-layout mine's refusal of an unclassable work (a bug fix, byte-identical on every other
slice).

What it shows: the episode LENGTH was never the organ trio's fault by itself -- the march that fills an episode is
(his "stuttering", "noodling"). Longer episodes need their FRAGEN filling first, and that filling is walled at the
seat plan (8.10). The next FRAGEN design starts from 8.10's three questions; it is his call.

### 8.12 Episodes as SEQUENCED BLOCKS of the certified complex -- a new basis (2026-10-06, his "yes, write S8.12 and run the dry run")

**Verdict sought.** Whether an episode can be a SEQUENCE OF A BLOCK cut from the subject's own certified three-line
complex -- not three lines composed note by note under laws -- on the plans the planner makes today. This section
designs the dry run that answers it; nothing in the engine is built until it reads GO.

**Why a new basis.** Every FRAGEN line so far composes the episode's lines note by note against many laws at once, and
both ways of doing that are closed: SELECTING among drawn chains by the checker is generate-and-test (refused by him,
S8.3, S8.5 verdict), and CONSTRUCTING under the laws met a wall twice (S8.7 REACH, S8.10 the lap x member x move
intersection). The walls are the laws' own: REACH is a statistic made a law (a Bach p10 as a floor), and the member
law (a diminished triad takes only its third) is a FREE-composition law that Bach suspends inside a sequence -- a
diatonic sequence copies its model through vii in root position because the MODEL's voice-leading licenses the copies.

**The idea.** Bach puts the craft into one short MODEL and copies it (S1 fact 2: two laps at a constant step, units a
beat or a half bar; fact 4: the leader draws on the tail and the countersubject more than the head). Every woven genre
(organ_trio, trio_sonata, sinfonia, fugue4) draws the `4-4_1bar_bar_3v` frame: subject, CS1 and CS2, one bar each,
every pair certified invertible at the octave (the grail rows: every ordering of the triple clean). So:

1. **The model** is a WINDOW of that complex -- the same half bar of all three lines, so its verticals are the
   certified ones -- in one of its line-to-part ORDERINGS (any part may carry any line; the foundation is whichever line
   it is given), each line at a seat octave.
2. **The copies** move the whole block by the plan's own harmony: per half bar `h` of the lapped bars, the block at
   level `L + o(u) + (r if h is a second half)` (`o` = `sequence_offset(step, u)`, the plan's bar step; `r` = the
   plan's first lapped bar's half-bar root interval, smallest signed). The episode's last bar is never lapped (its
   landing, not built here).
3. **Choice** is a stated ranking (window, ordering, seats, level), never a search; the checker VERIFIES.
4. **Memory** is new-or-return in kind (S8.5.18 Q3): a RETURN is an earlier episode's window in another ordering or key;
   a literal repeat (same window, ordering, key) is what the code refuses.

**What it removes.** No seat plan, so no REACH and no member law: the bass is the model's lowest line, copied. Plan
fidelity holds by construction where the copies follow the planned roots. Registers are the exposition's own seating
(Bob's same-register echo, S7.4 fault 1, has no mechanism to arise).

**What the goal requires that this design does not address** (stated before the dry run):
1. **The walk.** His ruling: the bass WALKS (S8.5.18 Q1). Here the foundation plays a countersubject or subject window,
   a melodic line, paced on the organ pedal; whether that is the walk he means is Bob's and his.
2. **The sequence licence.** A diatonic copy can turn a model's fifth diminished and seat a root-position vii. The
   gate admits what it admits; a licence for what Bach writes in sequences and our gate refuses is NOT assumed -- the
   dry run counts what the gate refuses, and a licence would need the corpus shown.
3. **The free part and the landing.** Bach's leaders spend a median 17-46% of an episode in laps; the free spinning,
   the episode's last bar and the join into the next entry need their own construction.
4. **Variety.** One subject's complex may not offer enough distinct windows for five to seven episodes.
5. **Beat-unit models** (Bach's commonest unit, WTC 4v .53): the plan's harmony moves per half bar, so a beat window
   would repeat literally inside each half bar; not offered.
6. **The planned harmony may disagree with the block's.** A window implies its own chord; where no level makes it
   agree with the planned roots, the plan's episode harmony would have to come FROM the chosen model (a planner change).

#### 8.12.1 The dry run (S1a's role for this basis)

Tools: `tools/fortspinnung/blocks_capture.py` (each screen piece composed in-process on master; the PLAYED weave's
pair, plan, scoring, homes and stamps and its woven notes pickled) and `tools/fortspinnung/blocks_dryrun.py` (every
planned episode enumerated, episodes on 16 workers). Screen: organ_trio C 1/2/5/6, fugue4 C 1, trio_sonata C 2,
sinfonia C 1 (the S16 set).

Per planned episode, the candidates are every
- WINDOW: the half bar from beat 1, 2 or 3 of the complex (a note sounding into the window starts at its edge);
- ORDERING: the three lines over the sounding parts (6; fugue4: an upper part rests through the episode, 3 x 6);
- LEVEL `L` in 0..6;
- SEATS: per part, the two seat octaves whose first note lies nearest the part's last pitch before the episode, the
  whole lapped line inside the part's compass;

placed by the weave's own placement (`weave_place.realize_line`, the part's pace), sounded through the plan's
alteration channel (`weave_alteration.sounded`), in the station complex of `EpisodeSpec.from_key`.

A candidate is LAWFUL when the weave's own block acceptance passes it (`weaver_search._window_faults`: the pair gate
with the cadence-scoped kinds relaxed off a cadence, plus the fusion/collision veto), read as the block's faults
beyond its context's, the context being the woven surface's bar before the episode (cut at the episode's start).
It FITS THE PLAN when, at every half-bar line of the lapped bars, the foundation's sounding pitch is the planned
slot's root or third (Q5) and every part's sounding pitch is a planned chord tone.

Read per episode: candidates, lawful, lawful-and-fitting, lawful without the context (the entry seam's share), the
fault kinds that refuse, distinct lawful (window, ordering) models; per lawful-and-fitting candidate, the foundation's
attacks per beat and step share; per piece, distinct lawful models over its episodes; wall-clock.

EXTRA read, added after the sinfonia smoke run and before the screen run: off a cadence the weave's gate refuses only
`parallel_perfect`, `range`, `literal_repeat` and the veto (inert on most formations), so the smoke run admitted 373
of 385 candidates in one episode -- LAWFUL is a weak floor. Each lawful-and-fitting candidate is therefore also read
by the piece checker at EVERY kind (errors and warnings, as added to its context): episodes with a fault-free fitting
candidate, the fewest faults per episode, and the kinds. Not part of the registered go / no-go; it says how much of
"lawful" the ear would still have to refuse.

#### 8.12.2 Registered prediction and the go / no-go (before the run)

- P1: at least one LAWFUL candidate in >= 90% of the screen's planned episodes.
- P2: at least one LAWFUL and FITTING candidate in >= 70% of them (the window's own chord meets the planned root at
  some level and ordering in most episodes; the misses are episodes whose planned halves do not move as a sequence).
- P3: the refusals are mostly `parallel_perfect` at the seams between copies (every line moves by the same step, so a
  perfect at a window's end and one at its start make a parallel), then `range` on long lapped drifts (the organ
  pedal's 22-semitone compass); veto hits few.
- P4: the entry seam refuses a minority of what the episode alone admits (< 30%).
- P5: every piece offers at least three distinct lawful models over its episodes.
- P6: the foundation attacks 1.5-3 times a beat in the fitting candidates (a line, never a hold), paced pedal included.
- Time: the whole run under 10 minutes on 16 workers.

**GO** (build the engine on it, beginning with the walk question to Bob): P1 and P2 hold. **GO WITH A PLANNER CHANGE**
(his call): P1 holds, P2 does not -- lawful blocks exist but the planned harmony must come from the model. **NO-GO**
(record and abandon, per way_of_working): P1 fails -- the certified complex does not sequence on our plans.

#### 8.12.3 Dry-run record (2026-10-06) -- GO as registered; strong in fugue4 and the sinfonia, thin in the trios

Run: captures `output/fragen/blocks/capture/` (7 composes in-process on master `9482e3915`, 2 min), dry run
`output/fragen/blocks/dryrun.json`, report `dryrun_report.txt` (51 episodes on 16 workers, 65 s). 46 episodes read; 5
skipped (every `dominant_prep` but organ_trio C 5's and trio_sonata C 2's: a 2-bar episode whose start offset leaves
fewer than two half-bar copies). Every planned sequence agrees with `sequence_offset` (41/41).

| | registered | measured |
|---|---|---|
| P1 lawful >= 1 | >= 90% | **46/46** |
| P2 lawful and fitting >= 1 | >= 70% | **35/46 (76%)**; the foundation alone fits in 45/46 |
| P3 refusals | seam parallels, then range | **WRONG in kind**: accented octaves 4,617 candidates, strong-beat strikes 807, parallel perfects 727, fusion/collision 435, range 31 |
| P4 entry seam | < 30% | 3% |
| P5 distinct lawful models per piece | >= 3 | 16-54 |
| P6 foundation attacks a beat | 1.5-3 | per-episode medians 1.5-3.5 (median 2.0); steps .57 |
| time | < 10 min | 65 s |

**P3, understood.** A sequence repeats its model's accented vertical at every lap, so a window whose downbeat doubles
a pitch class chains accented octaves on three or more accents by construction, and the veto (Bach's trios never
chain them) refuses it. In the trios most windows double on the downbeat; the fugue4 and sinfonia formations carry no
veto pairs and lose candidates only to parallels.

**EXTRA read, at the piece standard off a cadence** (every checker kind except those it silences there and the
surface-end `final_sonority`): an episode with a FAULT-FREE plan-fitting block --

| genre | episodes | fitting | fault-free fitting | what the rest carry |
|---|---|---|---|---|
| fugue4 | 6 | 6 | **6** | |
| sinfonia | 5 | 4 | **4** | (bar 14: no fitting block) |
| organ_trio | 27 | 23 | **11** | the long lapped episodes 9-41 faults each: crossing, exposed seconds over a sustain, unisons, beat octaves -- every lap repeats them |
| trio_sonata | 8 | 2 | **1** | 6 episodes no fitting block (the veto leaves 2-5 models) |

**The walk, seen once.** organ_trio C 1 bar 14's first fault-free fitting block (window from beat 1, S / CS2 / CS1 to
manual I / manual II / pedal) is correct and on the plan's roots, but its pedal plays `C3 D3 C3 | A2 B2 A2` -- a
neighbour turn copied, the circling Bob has refused, not a walk. S8.12 item 1 is live: the foundation's window must be
chosen for its line (or the foundation walks the plan beneath a two-line block), and that is a design question.

**Verdict.** GO by the registered criteria. The basis carries fugue4 and the sinfonia now; in the trios the certified
material rarely survives being sequenced (accented-octave chains, the shared-home pair crossing). Next, per S8.12.2:
the walk question first (Bob reads a few block episodes' foundations), with fugue4 and the sinfonia as the first
build targets; the trios need a material answer (windows chosen against the downbeat doubling, or the substitution
of subjects whose windows admit) before they are built.

#### 8.12.4 The ear: the copied bass REFUSED (2026-10-06)

Prototype `tools/fortspinnung/blocks_compose.py` (master's compose in-process; every episode's lapped bars replaced
by the top-RANKED block that verifies -- ranking: the foundation's a-b-a turns and repeats, new before return, its
attacks a beat nearest 2, the smallest join; verified against the bar before AND the episode's kept last bar). fugue4
C 1: blocks in all six lapped episodes (bars 6-7, 10-11, 14, 19-20, 23-24, 28), 0 errors. sinfonia C 1: one (bar 14):
the other four failed the seam into the kept last bar, which the dry run never read (S8.12 item 3, the landing).
Delivered as `.mid` (harpsichord) to `d:\downloads\serenda\fragen_blocks\`.

**His ear:** fugue4 -- "no, the bass doesn't walk at all, noodling"; an ugly dissonance at bar 15; a strange rest in
bar 19. The sinfonia "ok". **Bob, blind:** fugue4 NOT FIT; sinfonia NOT FIT.

| fault | where | whose |
|---|---|---|
| the bass circles: each half bar dips two steps and returns (E D C E, G F E G), in lockstep with another part | fugue4 blocks 6-7, 10-11, 14, 28 (his "noodling", Bob's "circles") | **the basis**: the foundation copies a complex line, and the countersubjects' half bars are neighbour figures; a copy repeats the circle every lap |
| one episode machine reused: two parts in one dotted rhythm meeting at the octave every other note | the same four episodes (Bob fault 3) | **the basis**: all four play the window from beat 3; "new" was keyed by (window, ORDERING), and a reordered window is the same music |
| a quaver of silence in every part | fugue4 bar 19 beat 2 (his "strange rest", Bob fault 4) | **the prototype**: the episode starts a quaver in (`start_offset` 1/4) and the first copy waits for the half-bar line, leaving the gap empty |
| C3 under G#4 and B4 | fugue4 bar 15 beats 3-4 (his "ugly dissonance", Bob fault 7) | **inherited**: the kept march bar, identical in the pre-change piece |
| the bass drops its seventh (C2 under D7, then up a tenth) | sinfonia bar 14 into 15 (Bob fault 3) | the block's foundation into the kept bar: the landing |

Where the SUBJECT's window is the bass (fugue4 19-20, 23-24) Bob hears a walk ("the best bass in the piece"); he
hears the countersubjects' windows circle. The operator heard no walk anywhere. His ear rules.

**Verdict.** A block's foundation that COPIES a line of the complex does not walk: REFUSED by his ear, a wall of the
basis (the lines are what the frame certified, and a sequence repeats whatever its window does). Left standing,
unrefuted: the UPPER parts as a sequenced block (his "ok" on the sinfonia's one block bar) and the dry run's numbers
for them. What a next design must answer: the foundation WALKING the plan's roots beneath a two-line block (S8.12
item 1's alternative; S8.4's walk without the seat plan's REACH and member laws), memory keyed by WINDOW (never by
ordering), the episode's part-bar before its first half-bar line, and the landing into the episode's last bar.

### 8.13 The walking bass under a two-line block -- the design, revision B (2026-10-06, his "design the walking bass under the block")

**Verdict sought.** An episode whose two UPPER parts play short sequenced RUNS of the certified complex (S8.12's block,
which his ear passed on the sinfonia) over a foundation that WALKS the plan's roots (his rulings: it walks, provides
rhythm, never noodles solo, is told the chords -- S8.5.18 Q1), with a composed landing into what follows -- built by
construction and ranking, verified once, never searched. Revision A drew 2 FATAL from each critic; every finding is
folded here (8.13.8).

**What it keeps.** S8.12's block, now of TWO lines; S8.5.4's walk law -- W1 members, W3 connectors from Bach's mined
figures, W4 noodle law, W5 rhythm, SPACING -- never refuted by the ear, only walled by the seat plan's lapped seats and
REACH (S8.7, S8.10). **What it drops.** Lapped seats across the episode, REACH as a law, the planned register band as a
law (a rank now: it emptied fugue4 bar 6, critique B1). **What it adds.** Runs capped at Bach's two laps; memory by
CELL; harmony checked on every beat; a contour law aimed at what was refused; a composed landing; the lead-in part by
part; every verified fault kind a construction law.

#### 8.13.1 Order of composition (per planned episode, in plan order, its neighbours fixed)

1. **Parts.** The foundation walks. The two other parts of a three-part formation carry the runs; in fugue4 two of the
   three upper parts carry them and the third RESTS through the episode -- the next entry's part where it is an upper
   part, else the one silent longest before the episode (S8.5.8, as built; Bach: a part rests in .78 of his four-voice
   episodes).
2. **The lapped bars** (all but the last): one RUN per bar (8.13.2) -- a half-bar window of two lines, played at the
   bar's first half-bar root and again at its second (TWO laps, Bach's .73-.75), the next bar a NEW run at the plan's
   bar step. Never a third lap of one window (S1: 4+ laps 6-11% in Bach, 37% in ours: Bob's "one machine").
3. **The landing** (the last bar, 8.13.4): composed, the next entry's part resting.
4. **The walk** (8.13.3) under the fixed upper parts through the whole episode, lead-in and landing included, from the
   foundation's own last note to its AIM.
5. **Verify once** (8.13.5).

**Copy levels** (critique B5). Per half bar k of the lapped bars: `offset_k = offset_{k-1} + fold(hp[k] - hp[k-1])`,
`fold` the smallest signed diatonic interval, except across a BAR seam of a planned sequence (`sequence_step != 0`),
where the bar's offset is `sequence_offset(step, u)` (its folded alternation); the unit is asserted one bar. A level is
thus never a seventh's leap from its neighbour (organ_trio C 2 bar 25's 0, -2, -3, -5, +1 is refused by construction).

**The lead-in** (critique B6, M9). Each part begins the episode where ITS OWN previous material ends: a block part's
first run is laid from the half-bar line at or before the episode's start, the notes it would sound before its own
previous note ends dropped; the walk begins at the foundation's own end, on the quaver grid, its partial half bar
(no seat) an approach to the first seat by step or a consonant leap (F1's scale or a single leap). No part is silenced
that was sounding (S8.12.4's bar-19 gap cannot form).

**After the episode** (critique B7). The AIM is the next span's first notes: an entry's, or an interior cadence's
stamp. Before an entry, its part rests as the idiom says (`bar`: organ trio, trio sonata -- his Q4, put to him again,
Q-W1; `beat`: sinfonia; fugue4 `episode`); before a cadence, only a part the cadence does not sound at its start rests,
none for an entry beyond it (S8.5.8). The foundation's breath (W5) only when the NEXT span is its own entry.

#### 8.13.2 A run -- two lines, ranked

**Candidates:** WINDOW (the half bar from beat 1, 2 or 3) x LINE PAIR (S+CS1, S+CS2, CS1+CS2, every pair certified
invertible at the octave) x WHICH ABOVE x PRIME or INVERTED (both lines mirrored diatonically -- Bach inverts a third
to a half of his matched notes, S1 fact 4; the gate decides, nothing is certified) x LEVEL (0..6) x SEATS (each upper
part's two seat octaves nearest its last pitch inside its COMPASS; the planned band a rank).

**ADMISSIBLE** (each a stated law):
- HARMONY ON EVERY BEAT (critique M4): each upper note sounding on a beat is a planned chord tone of its slot, or a
  passing or neighbour tone entered and left by step.
- ROOM FOR THE WALK (critique B1): the lower upper note at every half-bar line at least 14 semitones above the
  foundation's compass floor (so a root or third lies a fourth or more below it).
- CLEAN: no fault of the 8.13.5 list between the two upper lines over the run, read with the bar before AND the next
  span's first bar where the run is the last before the landing.

**RANK**, lexicographic:
1. **NEW before RETURN, by CELL** (critiques M6, B8). A CELL is (line, beat, prime or inverted); a run is NEW when
   none of its four cells was played in this piece; a RETURN plays played cells -- by exchange (the other line above),
   in another key, or at another level. A LITERAL repeat (same cells, above, key and level) is refused. Inversion makes
   up to six NEW runs per piece from the twelve prime cells' mirror; past them every run is a return, which Bach writes
   in .19-.39 of an episode's notes (S8.5.18 Q3): the share is measured, not targeted.
2. **Material:** a window from beat 3 or 2 before beat 1 (the tail and the countersubject first, S1 fact 4), prime
   before inverted.
3. **Complement with the bass** (critique M7): the share of the bass's quaver points at which at least one upper line
   SUSTAINS, highest first; then the upper pair's own oblique share (Bach .62-.66). Two lines in one rhythm with the bass
   is lockstep, Bob's fault.
4. The planned band (fit inside first), the smallest join; then window, pair, above, prime, level, seats.

#### 8.13.3 The walk -- free, constructed, ranked

- **Seats (W1).** The bass note on each half-bar line is the planned chord's ROOT or THIRD (Q5), the mined
  `seat_table`'s preferred member first; on a diminished triad the THIRD only. Seat octave in the foundation's COMPASS
  (the planned band a rank), at least a fourth below the lower upper note (SPACING).
- **Connectors (W3).** Three quavers after each seat from F1-F5 (scale; octave or seventh then steps; neighbour then
  leap; arpeggio; their mirrors) in Bach's mined order where the key `motion|interval` exists, else F1..F5 in that order.
  A partial half bar (the lead-in; the one before the foundation's own entry: seat, one quaver, a crotchet rest) takes
  the first one or two notes of a lawful figure.
- **Noodle law (W4), LAW:** N1 at most one step-step turn a bar, none in consecutive half bars; N2 no a-b-a-b, an a-b-a
  by step only as a neighbour left by a LEAP (a fourth or more); N3 each FULL bar holds a leap of a fourth or more, or
  two seats a fourth/fifth apart joined by one scale; N4 no repeated note, no augmented or diminished leap.
- **CONTOUR law (critique M1, aimed at what was refused):** a CIRCLE is a return to a pitch within five quavers with
  every note between within a third of it (Bob's `E D C E`). At most one circle a bar, never in consecutive half bars,
  never in a figure that laps (8.13.3 mode). Measured: Bach's own half bars hold a circle .39 of the time (606 figures;
  a ban would forbid him: 62% revisit a pitch within five quavers, mostly arpeggios and octave returns); what was
  refused was the circle REPEATED every half bar, which this law makes impossible.
- **Rhythm (W5).** Four quavers a half bar through the episode; a crotchet rest on the last beat only before the
  foundation's own entry.
- **Mode (critique M3).** Within a run the bass's first half-bar figure may LAP with the window (copied at the second
  root: the whole texture sequences, Bach's bass in laps .46-.53); a lapped figure must be circle-free and pass every law
  at both laps. Ranked first where lawful; else the second half bar is FREE.
- **Spelling (critique B4).** The walk is built with each slot's raise applied by pitch class (`raised_natural_pcs`),
  no contextual exception; after the walk, `sounded(runs + walk)` must leave every upper note unchanged (asserted).
- **The DP** (critique B3): left to right over half bars, state = (seat pitch, the last two notes, the bar's turn and
  circle counts and whether the previous half bar turned or circled, whether the bar has its leap, the previous half
  bar's figure family, the lapped figure if any, per upper part and beat phase the accent-octave chain counter, the
  shadow link and the fusion run against each upper part). Each transition is lawful only if the checker's own
  predicates, run on the notes the state holds plus the half bar (and the fixed upper notes over that span), report
  nothing of the 8.13.5 list -- so every kind is a construction law and its reach lies inside the state. RANK per half
  bar, TIME-lexicographic (the earlier half bar dominates): lapped before free; the seat_table member; no step-step
  turn; no circle; a family unlike the previous half bar's; the mined order; ties downward first. The N5 range (the
  widest four-half-bar span) breaks the final tie. Depth-first in rank order with failure memoised on the state:
  exactly the top-ranked lawful walk, or EMPTY.

#### 8.13.4 The landing (critique M5)

The last bar, over the plan's last two slots (whatever they are: the data's dominant_prep roots are (1,2,5,6) and
(1,6,4,1), so nothing assumes V/V V):
- **Upper parts.** The next entry's part rests (8.13.1). The other upper part: the last run's window SHRUNK -- its first
  BEAT copied at the first slot's two beats (Bach's shrink, 15-27% of runs) -- then a held approach tone over the second
  slot (a planned chord tone reached by step or a consonant leap, at most a minim), left by step or a consonant leap
  within a sixth to its own aim. A raised pitch class it holds resolves to its aim a semitone above, or the tone is
  refused.
- **The walk** lands: its last seat the second slot's root or third, its last quavers approach the AIM by step or by a
  fourth or fifth (a cadential bass into the next span).
- In a 2-bar episode with a `bar` rest the resting part plays only the run (the scrap law, S8.5.8).

#### 8.13.5 Verification, refusal, trace

**The verified list** (critique B2), on the notes as sounded: every hard kind of the weave gate (`parallel_perfect`,
`range`, `literal_repeat`), the veto's hits, and every kind the piece checker reports as an error or a warning off a
cadence -- `metric_parallels`, `beat_octaves`, `voice_crossing`, `voice_unison`, `exposed_second`,
`exposed_second_over_sustain`, `cross_relation`, `monotone_pitch_field` and any other it emits -- except the two the
piece standard silences there (`masked_resolution`, `unprepared_dissonance`, operator ruling 2026-08-24) and the
surface-end `final_sonority`. Each is a law at run admission (8.13.2) or in the walk's DP (8.13.3), read with both
neighbours, so a fault at verify is a construction defect and ASSERTS. EMPTY at a run (no admissible candidate) or at
the walk tries the next-ranked candidate of the latest choice that leaves the walk lawful -- argmax over the admissible
set; an episode with none is PLAN-EMPTY (the weave refuses the subject, S8.5.9). One trace line per episode: each run's
cells, above, level, NEW or RETURN; the landing; the walk's mode per run.

#### 8.13.6 The gate (dry run, then the ear)

1. **Dry run** (`blocks_dryrun.py` grown, the S8.12 captures, 46 episodes), timed.
2. **Prototype** (`blocks_compose.py` grown): fugue4 C 1 and sinfonia C 1, every episode runs + landing + walk; `.mid`
   to `d:\downloads\serenda\fragen_blocks\` for his ear; Bob, blind, asked whether the lowest part between statements
   "goes somewhere, or around". The organ trio and trio sonata only after both pass.

**Registered prediction** (before code):
- P1: a complete episode in >= 90% of the 46; >= 80% of the organ-trio and trio-sonata ones.
- P2 (the walk, every episode): quavers on every attack but a planned breath; steps .40-.60; a leap of a fourth or more
  in every full bar; 0 repeated notes; circles <= 1 a bar, 0 consecutive; net seat motion over each lapped run equal to
  the plan's root motion; a half bar returning within a step of its seat <= .30 (Bach's circles .39 bound it above).
- P3: no run repeats a cell set in its key and level; NEW runs first; the return share reported.
- P4: 0 checker errors in the two prototype pieces; no warning kind the march-filled pieces lack.
- P5: his ear and Bob hear the bass WALK, going somewhere, in every block episode of fugue4 C 1.
- Time: the dry run under 3 minutes; each prototype compose within 2x of master's.

**Hard stops.** "Noodling" or "circling" from him (P5) ends the line. A dry-run P1 under 70% ends it before the
prototype. The first follow-on fault the episodes introduce (neither the bar before nor the march had it) stops the
build for re-analysis. An assert at verify is a construction defect: re-analyse, never relax.

#### 8.13.7 What the goal requires that this design does not address

1. **The bass that leads** (Bach's fugues: about half the episodes, in semiquavers): his Q1 rules a quaver walk.
2. **Suspensions** (Bach .2-.6 per episode bar): only what a window holds.
3. **Imitation inside the episode** (Bach .62-.90): only what a window holds; no answer is composed.
4. **Free spinning** beyond runs and landing; and more NEW material than six inverted runs per piece -- longer pieces
   return more than Bach.
5. **The planner**: episode lengths, steps, and whether the planned harmony should come from the runs (S8.12 item 6).
6. **keyboard_4_hands** (one harpsichordist's fugue4, hand span 12): the walk-to-tenor distance is not capped; the
   reach veto may refuse. The default consort is unaffected.

**Q-W1 -- HIS ANSWER (2026-10-06): "rest the last beat".** The organ trio's next-entry manual rests the LAST BEAT
before its entry (Bach's organ trios: the last bar 0 of 39, the last beat .18); his Q4 (`bar`) is superseded for the
organ trio. `episode_idiom_mine.RESTS` and the idiom's `organ_trios.rest` read `beat`.

#### 8.13.8 Critique round (2026-10-06; critics build and music; two FATAL each, folded)

| # | sev | finding | fold |
|---|---|---|---|
| M1 | FATAL | N1-N4 admit a transposed circle (`E D C E \| A G F A`); 'leap' undefined | CONTOUR law (circle once a bar, never consecutive, never lapped); leap = a fourth or more; Bach's .39 measured so the law is not a ban |
| M2 | FATAL | copies fill the episode: 4-16 laps of one half bar | runs of two laps, a new run each bar, a composed landing |
| B1 | FATAL | the planned band empties fugue4 bar 6, sinfonia bar 5, trio sonata bar 9 | compass as law, band a rank; the lower upper note >= floor + 14 |
| B2 | FATAL | verify asserts kinds no construction applies; after-seam unread | the verified list stated; each kind a law at admission or in the DP; both neighbours read |
| M3 | MAJOR | the walk barred from sequencing with the block | lapped mode inside a run, ranked first where lawful |
| M4 | MAJOR | harmony checked only at half-bar lines | every beat: chord tone or stepwise passing/neighbour |
| M5 | MAJOR | no landing | 8.13.4: shrink, held approach, cadential walk into the aim |
| M6/B8 | MAJOR | memory by (start, pair) not new to the ear | memory by cell (line, beat, prime/inverted); inversion doubles NEW material |
| M7 | MAJOR | lockstep with the bass | complement measured against the bass's quavers |
| B3 | MAJOR | the DP state cannot enforce chains, families, N5 | state enlarged; time-lexicographic rank; N5 the final tie |
| B4 | MAJOR | contextual spelling vs a left-to-right DP | per-pitch-class raise; block unchanged by `sounded`, asserted |
| B5 | MAJOR | copy offsets ambiguous, a seventh at bar seams | the offset recurrence stated |
| B6/M9 | MAJOR | the lead-in silences sounding parts | each part begins where its own material ends |
| B7 | MAJOR | the next span may be a cadence | aims and rests per S8.5.8 |
| M8 | MINOR | the organ trio's `bar` rest: Bach 0/39 | Q-W1 to him |
| M10/B10 | MINOR | the prediction cannot see circling; a-b-a contradiction; literal repeat by key only | P2 extended; literal = cells, above, key and level |
| B9 | MINOR | partial half bars, missing figure keys | partial figures; F1..F5 order where Bach's key is missing |
| B11 | MINOR | keyboard_4_hands reach | 8.13.7 item 6 |

#### 8.13.9 Second critique round and fold (2026-10-06; one critic, build and music; no FATAL; BINDING on the build)

The round ran because the first returned FATALs. Its probes on the S8.12 captures: admissible runs per bar exist in 50
of 51 episodes (4-203 a bar), and a walk looser than this design's (any scale connector) under every stated law in 49
of 51 -- the laws do not intersect empty (the S8.7 / S8.10 failure mode). Each MAJOR is folded below; where this
table and 8.13.1-8.13.6 differ, THIS TABLE RULES.

| # | finding | binding amendment |
|---|---|---|
| R1 | a kit inside each episode, the machine across them; "six" NEW runs is wrong (at most two prime and two inverted) | **KIN inside an episode:** bar k+1's run CONTINUES bar k's pair (the same two lines, the next window in the lines' own order, beat b -> b + 2, wrapping), else is its EXCHANGE (the other line above), else its INVERSION, in that rank; a kin run never repeats bar k's cells at bar k's level. **NEW or RETURN per EPISODE**, read at its first run: NEW (no cell played) first; else the LEAST-USED cells (summed plays, then least recent) -- above the material rank. Four NEW runs per piece at most. |
| R2 | the landing: one stutter-and-hold template, unspecified for two run parts, under no law | **Every** run part that does not rest takes the landing: its last run's first-beat cell on beat 1 at the first slot's level, on beat 2 one diatonic step further in the run's own step direction (a beat-unit sequence, Bach's fragmentation), then the held approach tone. The landing is an ADMISSION stage: harmony on every beat, ROOM, CLEAN against the last run and the next span's first bar. |
| R3 | spelling: `sounded` can move the walk's own notes | every walk transition is sounded with the fixed uppers and the walk so far and refused if ANY note moves; at the end every note, walk included, is asserted unchanged. |
| R4 | the DP state misses fusion's bar slice, the accent test's previous pitch pair, and whole-piece kinds | the state holds the bar's last eight bass notes (the first-half figure and every per-phase previous pitch); the whole-piece kinds (`part_never_leads`, `monotone_pitch_field`, `unmarked_handoff`, `bar_shape_repeat`) are read at PIECE level, reported, never asserted. |
| R5 | refusal is chronological backtracking | one left-to-right pass over bars whose step admits a RUN TOGETHER WITH its lawful walk segment, depth-first in rank order with failure memoised on (bar, walk state, run); a bar with no (run, walk) jumps back to the previous bar's next run. Wall-clock measured, the prediction stands. |
| R6 | nothing makes the walk go somewhere | LAW: no half bar repeats the previous half bar's bass pitch sequence. RANK, above the family term: the seat moves in the direction of the plan's root motion; N5's span (the widest last-four-half-bar range); toward the aim in the landing. "Downward first" is dropped. |
| R7 | harmony on every beat refuses suspensions and appoggiaturas | an upper note on a beat is a planned chord tone, or a non-chord tone that RESOLVES BY STEP to a chord tone on its next note (passing, neighbour, prepared suspension, appoggiatura alike). |

#### 8.13.10 Build record

- **The bass's beat consonance against a treated upper dissonance (found building, 2026-10-06).** R7 admits an upper
  non-chord tone on the beat (sinfonia C 1 bar 5: D4 over the planned I, resolving to E), and 8.13.3's "every bass
  quaver on a beat is consonant with every sounding upper note" then refuses EVERY seat under it (C or E against D:
  a second or a seventh): 0 of 1,979 first-half candidates lawful. Bach's suspension dissonates against the bass and
  the upper part resolves it. AMENDED: the bass is held consonant with the CHORD tones sounding above it; an upper
  non-chord tone (admitted only where it resolves by step, R7) carries its own dissonance. After: 67 lawful.
- **Search time, three root causes found (his "a compose should take tens of seconds, not minutes").** (1) The
  first build interleaved runs and walk, so an UPPER dead end (a run with no landing) was found only under every walk
  of the run's bar, and re-found per walk: restored 8.13.1's order -- complete upper plans first (runs, landing), the
  walk under each, the next plan when it fails (R5). sinfonia bars 14 and 17: 45-50 s at the node guard -> 1.3-1.9 s.
  (2) The walk sank to its compass floor, out of reach of the AIM, and every path died at the last half bar: C's
  REACHABLE SET (S8.5.3 item 4) for the walk, computed backwards per upper plan, and the register line toward the aim
  as a rank. (3) The reachable set ignored the fixed upper parts, so a landing whose held tones leave the bass no
  consonant arrival (fugue4 bar 10: both upper parts on E over V/ii) still looked reachable: every history-free law
  now applies in it, and an upper plan with an empty set is refused before any walk. Plus the slot lookup memoised
  (14,000 grid scans an episode). sinfonia C 1: all six episodes in ~23 s. fugue4 C 1's 3-bar episodes: STILL minutes
  after (3) -- not yet understood.
- **The ear's first read (Bob, blind, sinfonia C 1 composed with five walking episodes; bar 8 kept the march, its
  plan EMPTY in the live compose): NOT FIT.** The walk WALKS in bars 12, 14, 17-18 ("a stepwise descent to the
  dominant", "a two-octave fall onto the dominant", "an arch") and CIRCLES in 5-6, 11, 15, 20-21 -- by octave hops
  and arpeggios that return to their start (A2 A3 C3 E3 A2; C2 C3 E3 C3; a D triad falling twice and resetting), which
  the contour law's CIRCLE (a return within a third) does not see. Inherited and not the walk's: a subject that
  cadences every bar, the plan's replayed last third, the clipped ending, the march bars 8-9. Counterpoint correct;
  0 errors, 4 warnings (the march-filled piece 10). Measured: the walk steps .13-.33 (P2 predicted .40-.60): it
  leaps more than Bach's trio bass.
- **S8.13.11 GOES SOMEWHERE (Bob's "goes around, not somewhere"; LAW).** GS1: no pitch recurs within a half bar and
  its arrival at the next seat (five distinct pitches: kills A2 A3 C3 E3 A2, C2 C3 E3 C3, the resetting triad); GS2:
  each bar's first seat a minor third or more from the previous bar's, toward the aim while the aim is beyond a fifth.
  Stricter than Bach (his half bars revisit a pitch within five quavers .62); his ruling and Bob's sentence are the
  spec. **Bob's second read** (sinfonia C 1 with GS1-GS2, `WALK2_sinfonia_C_1`): the bass GOES in 5-7, 11-12, 14-15
  ("genuinely walks: the best bass in the piece"), 21; still "goes around" in 17-18 (C2 ... back to C3) and "noodles
  on a D chord" in bar 20 (the plan HOLDS V/V over the bar). Folded: GS2 counts an octave return as no move (the seats
  must differ in pitch class); GS3 under a chord the plan holds across two half bars the bass moves in ONE direction.
  His remaining faults are inherited (the plan's replayed last third, the material's octave-doubled countersubject
  heads, the bass recorder as filler) or texture ("no breathing": the episodes run three busy parts throughout).
- **Off-beat arpeggiation (found building).** An off-beat bass quaver a fourth under an upper chord tone was refused
  as an untreated dissonance even when it is itself a chord tone (fugue4 bar 10: B2 under E4 over V/ii, the chord's
  fifth): every figure reaching the aim died so, and every upper plan's reachable set was empty. AMENDED: an off-beat
  bass CHORD tone is free (arpeggiation through the chord, the walking bass's commonest move); the passing rule binds
  only a bass non-chord tone; on the beat the bass stays consonant (no 6/4 on a beat).
- **Bob's fugue4 read** (`WALK2_fugue4_C_1`, GS1-GS2): the bass walks in 6-8, 23-25 ("the best of the episode
  basses"), 28; it PUMPS OCTAVES in 10-12 and 14-16 ("a broken chord with an octave leap every two beats ... pumps more
  than it walks"); and "every phrase ends with the same formula", the upper parts parked on half notes while the bass
  breaks a chord (bars 8, 12, 15, 25, 29, 32): the landing's held approach tone (the critique's R2 warned). Both
  introduced; folded (S8.13.12). His faults at bars 4, 17-18, 30 (entries, stretto) and 19-21 (the kept march) are
  inherited.
- **S8.13.12 (Bob-named, LAW / construction).** GS4: at most one octave leap a bar, never in consecutive half bars
  (Bach's episode bass .10 octaves). The LANDING: the last run's first-beat cell sequenced over THREE beats in the
  run's direction (Bach's fragmentation), a crotchet approach tone on the fourth (the entering part, `beat` rest,
  rests it) -- never a parked half note.
- **The registered dry run (S8.13.6 step 1; 46+5 screen episodes on the S8.12 captures, before S8.13.12): HARD
  STOP.** Complete episodes 27/51 = 53% (registered >= 90%, the 70% floor fired): sinfonia 6/6, fugue4 5/7, organ trio
  11/30 (12 at the 600-node guard, 4 verify faults, 3 empty), trio sonata 5/8; the walk steps .31 (registered
  .40-.60), circles <= 1 a walk, 0 repeats; 324 s on 7 workers, an episode's median 7 s, max 123 s. **Decision
  (unattended, his goal "make sensible decisions"): the line STOPS for the organ trio and the trio sonata** -- their
  plans and shared-register upper pairs do not admit the walk within the laws and the time; the guard cases are
  search, not proof, but his "tens of seconds" fails there either way. fugue4 and the sinfonia (the design's first
  build targets, 11/13) got ONE more round on Bob's two named faults (S8.13.12), then a final read.
- **The fault reader** runs the piece checker ONCE per read (the gate's selection taken from the same call) and
  memoises the context's faults: four checker runs a walk node became one (fugue4: 0.2 s a node -> ~0.05 s).

#### 8.13.13 Verdict -- the walking bass under a block STOPS here (2026-10-06, unattended under his goal)

**The last round** (S8.13.12; `WALK3_fugue4_C_1`, `WALK3_sinfonia_C_1` in `d:\downloads\serenda\fragen_blocks\`; 0
errors each; fugue4 5/7 episodes walked, the sinfonia 4/6, the rest kept the march): Bob, blind, NOT FIT both. The
landing formula he named is gone. The bass: sinfonia 17-18 "walks: the best span", 14-15 walks ("the honest walking
bass"), 11-12 goes somewhere "by striding broken chords", 5-6 goes around; fugue4 23-26 somewhere, 6-8 walks then
circles, 10-12 "jumps from chord root to chord root ... octave leaps", 19-21 around (G2 back to G2), 28 "a leap every
eighth". New and introduced: in the sinfonia "everyone busy at once" (5-6, 17-18: the runs keep three parts running).
His top faults in both pieces are inherited (the material's octave-fused subject/countersubject, the plan's replayed
last third, ten bars in one key, the tritone head of a sharpened entry, the clipped close).

**Why it stops.** Three Bob rounds moved the bass from circling (S8.12.4) to going somewhere in about half the
episodes, but every round he names it LEAPING where it should walk, and the cause is now plain: the laws make the
leap the easy lawful path -- N3 demands a leap every bar, GS1 five distinct pitches a half bar, GS2 a seat move every
bar, and Bach's pooled figures are two thirds leaps (606: .67 hold a leap of a fourth or more). Every span Bob praised
is a SCALE ("C2 D2 E2 F#2 G2", "leap-up, step-down pairs", "B-A-G-F#"). With the registered dry run's hard stop
(53%, S8.13.12 record) and his "tens of seconds" met only for 2-bar episodes, the line stops as registered; nothing is
patched further.

**What stands (on master):** the design S8.13 with its two critique rounds; the prototype `tools/fortspinnung/walk_*`;
the measured facts above; his Q-W1 (the organ trio rests the last beat). **What a next design must answer** (his
call): (1) STEPWISE by default -- a walk whose half bar is a scale toward the next seat, a leap only AT a harmony change
(S8.4's "leaps at the harmony and steps between", never N3's leap-every-bar), Bach's steps .33-.65 as the read; (2)
THINNING: a run part rests (Bach: a part rests >= 2 beats in .25-.48 of three-voice episodes), so the episode is not
three parts running; (3) the trios' plans and shared-register pairs (the dry run's 11/30 and 5/8); (4) search time on
3-bar episodes, which only the upper-plan count and the walk's distributed laws still drive.

#### 8.13.14 HIS EAR: APPROVED -- the line reopens (2026-10-06)

**His verdict on `d:\downloads\serenda\fragen_blocks\`: "fragen_blocks approved except BLOCKS_fugue4_C_1 the same old
problem: strange rest in bar 19."** Approved: `BLOCKS_sinfonia_C_1` (S8.12.4) and every walking-bass render --
`WALK_sinfonia_C_1`, `WALK2_sinfonia_C_1`, `WALK2_fugue4_C_1`, `WALK3_sinfonia_C_1`, `WALK3_fugue4_C_1`. Refused:
`BLOCKS_fugue4_C_1` only, for the bar-19 rest he had already named -- the S8.12 prototype's gap before the first
half-bar line of an episode that starts a quaver in (S8.12.4); the walk's lead-in (each part begins where its own
material ends, S8.13.1) cured it in every WALK render.

**What this overrules.** S8.13.13 stopped the line on Bob's three NOT FIT reads; Bob judges correctness, his ear
judges taste and releases the music (the operator may overrule anything, way_of_working item 4). The stop is LIFTED:
the walking bass under a two-line block is his approved episode texture for fugue4 and the sinfonia. S8.13.13's
analysis stands as the improvement list, not as a refusal: stepwise motion as the default (Bob's praised spans are
scales), thinning run parts, the trios (dry run 11/30, 5/8), and 3-bar search time.

**Next (his call on order):** (1) the ENGINE -- the prototype's construction (`tools/fortspinnung/walk_*`) moved into
the weave as the planned episodes' filling for fugue4 and the sinfonia, replacing the march there, with its tests;
(2) search time on 3-bar episodes (his "tens of seconds"); (3) the trios.

#### 8.13.15 The engine port (2026-10-06/07; his order item 1, the prompt "port the APPROVED FRAGEN episode texture")

**What moved.** The prototype's construction (`tools/fortspinnung/walk_{frame,runs,laws,bass,episode}.py`, deleted) is
now 23 technique-named weave modules, each under M008: the pass and its splice `weave_walk_fill`, the record
`weave_walk_record`, verify-once `weave_walk_episode`, the upper plans and the node budget `weave_walk_plans`, the walk
search `weave_walk_search` (+ `_step`: the DP state, the half-bar verify and spelling), the frame `weave_walk_frame` /
`_frame_build`, the half bar and its rank `weave_walk_half`, C's reachable set and the figure supply `weave_walk_reach`,
the laws `weave_walk_laws` / `_somewhere` (GS1-GS4) / `_contour` (N1, N2, N4, the circle) / `_against` (against the
fixed uppers), seats and spelling `weave_walk_seat`, the verified list `weave_walk_faults`, the mined idiom
`weave_walk_idiom`; and the run parts `weave_run_{window,place,admit,rank,runs,landing}`. `weave_realise.realise_notes`
calls the pass after the rest pass and before the final gate (`weave_walk_record.walked_body`), so the gate, the veto,
the leading-tone check and his R16 home check all judge the walked surface. The record keeps its contract: the
replaced march notes' edits and spelling rows leave it, each episode's notes enter as one spelling row, owned by
`EpisodeOwner`; the composed piece's attestation carries no breach the walk could cause (no unrecorded edit, no
re-spelling, no added note). `tools/fortspinnung/walk_run.py` is now the engine's measurement tool (`capture` a piece's
walk inputs; `dryrun` every episode with its status, nodes and seconds), `walk_report.py` its report.

**The switch is the genre's `episode_idiom:`** (a data decision, M009/M010). A dedicated `episode_walk:` key was built
first and reverted: `ResolvedBrief` stands at the M008 cap (80 statements) and a field is a statement. The existing
key already says what the walk needs ("the FRAGEN episodes follow this Bach population's idiom") and was unread
(`PendingField`, since S8.7), so naming a population now MEANS the episodes walk: fugue4 `wtc4`, sinfonia `sinfonias`.
organ_trio and trio_sonata dropped the line they named (unread, so byte-identical): the walk there is his item (3).

**Port equivalence** (a harness ran the prototype and the engine on the same frames, episode by episode, each chain
spliced on its own successes; fugue4 C 1-2, sinfonia C 1-2, 27 episodes): identical notes and identical verdicts
(OK / EMPTY / guard) on every episode but two, both explained by the defect below; the chains rejoin after them.

**Found porting: the prototype deleted planned notes** (fugue4 C 1 bar 19, fugue4 C 2 bar 22). Its splice dropped every
note the woven surface STARTS inside the episode window -- including an ENTRY's notes that run on into it (a stretto
follower's tail, `weaver_search_steps.overhang`). The approved `WALK*_fugue4_C_1` bar 19 walked only because the
subject's tail was gone. The engine replaces only MARCH notes; planned material inside the window stays and is fixed
context (`weave_walk_frame_build`: each part begins where its own material ends). With the tail kept, fugue4 C 1 bar 19
has no lawful filling.

**Found porting: the last episode had no aim.** The final cadence is stamped after the weave, so an episode ending the
body was composed with no next span and no aim; the first engine piece whose last episode walked (sinfonia C 1, bar 20)
met the close in parallel fifths (G6/C4 -> D6/G2, the checker's warning at bar 22). The prototype never walked a last
episode (both approved pieces kept the march there). Fixed at source: the final close is rendered from plan-time facts
only (`cadence_notes`), so `driver_weave_attempt.final_close` hands it to a walking plan's weave (`realise_notes(close=...)`) as
the last episode's next span -- its aim and its verify context, never placed.

**Found by the dry run: the LEAD-IN escaped every check** (the verify assertion fired, fugue4 C 4 bar 23: parallel
octaves C6/C2 -> B5/B1 between the soprano and the walk's first two notes). The lead-in -- the partial half bar from
where the foundation's own material ends to its first seat (here after a stretto tail ending mid-beat) -- was passed to
every check as HISTORY: `checked` subtracted its faults as the context's and `metric_ok` read only faults from the seat
on. Same code in the prototype. Fixed at source: the lead-in is new material of its first half bar, to the laws and to
the verified list (`weave_walk_search`, `weave_walk_half`). With it, R3 in full (S8.13.9: the engine's spelling may move
NO note -- the prototype compared only the walk's own; `weave_walk_step.unmoved` now compares the runs too, and verify
asserts it). Neither moves the delivered sinfonia C 1 (recomposed, byte-identical).

**The node budget** (`weave_walk_plans.WALK_NODE_BUDGET = 600`, the prototype's guard, now a stated bound on
`weave_search_budget.SearchBudget`): one node per upper plan tried and per half-bar candidate of a walk. The OK
episodes measured spent 4-542 nodes (fugue4 median 19); an episode past 600 costs 35-85 s and is
refused like an empty one. Search time is his next item (2); the bound is its baseline, measured below.

**The figure width** (`weave_walk_reach.FIGURES_TRIED = 120`): the prototype tried the first 120 of the 177 pooled
figures (all 84 Bach wrote twice or more, then singletons ordered by their offsets). Kept, stated, so the port
reproduces the approved renders; its tail is arbitrary among singletons and is the search-time item's to revisit.

**The unfillable episode -- measured, then decided.** The design's answer (S8.13.5) is PLAN-EMPTY: an episode with no
admissible runs, landing and walk refuses the subject and the driver substitutes the next; his ruling forbids keeping
the march (S8.1, "the march is no backstop"). Measured before choosing, on fugue4 and the sinfonia, seeds 1-6:

- **Per episode** (`walk_run.py dryrun` over the first subject each seed's weave assembles, every episode read even
  past an EMPTY one; `output/fragen/walk_port/dryrun/`, `dryrun_report.txt`; PARTIAL: six of the twelve pieces --
  fugue4 C 1-4 and C 6, sinfonia C 1 -- the other six, long sinfonia pieces with 5-9-bar episodes, were stopped after
  40 minutes; the tool resumes them): 25 of 43 episodes walk (58%). fugue4: 21 OK, 4 EMPTY, 12 at the 600-node
  BUDGET (every 3- and 4-bar episode at risk; the OK ones spent up to 542 nodes, median 19); no fugue4 piece walks all
  its episodes. sinfonia C 1: 4 of 6 (bars 8 and 20 EMPTY). The walks step .35 (S8.13.6 registered .40-.60), 0
  repeated notes, at most one circle a walk. Seconds per piece 14-369.
- **The causes, diagnosed** (none a port defect; each reproduces in the prototype): (1) the LANDING when both run
  parts land -- the foundation states the next entry, so neither run part rests, and both fragment their first-beat
  cells by the same steps: parallel perfects and beat octaves by construction (sinfonia C 1 bar 8: of ~70 landing
  candidates 42+ refused so, the rest on harmony); (2) the walk's laws intersecting EMPTY on a plan that holds one
  chord a bar (sinfonia C 1 bar 20, V/V | V: GS3's one direction over the held chord with GS1, GS2 and N3 leaves the
  second half bar no lawful figure -- 1 node a plan) -- subject-dependent, not structural: a later subject walked it;
  (3) the node budget on long episodes (4-9 bars: fugue4 C 2 bars 10 and 15, sinfonia C 2's 9-bar episode), whose
  upper plans multiply bar by bar; (4) a planned stretto tail inside the window (fugue4 C 1 bar 19).
- **Per compose** (the real engine path, the refusal policy, BLAS-capped, three at a time beside his re-sweep; capped
  at 20 minutes): sinfonia C 1 COMPOSED in 126 s, its 17th subject walking all six episodes (16 refused: 14 by the
  weave, 2 PLAN-EMPTY), 0 errors, 6 warnings; sinfonia C 2 did not compose within 20 minutes (44 subjects refused);
  fugue4 C 1, C 2, C 3 FAILED -- the pool exhausted after 416, 595 and 415 s: of 36-37 subjects only 2-3 a seed pass
  the weave at all, and every one of those reaches a PLAN-EMPTY episode (fugue4 C 2: bars 10 and 15, the 4-bar
  episodes). The remaining seeds were stopped once the answer was plain. (The march-filled composes take 30-120 s.)

**Decision (unattended under his goal "make sensible decisions", the rule registered before the composes ran): the
walk lands DARK.** A seed that cannot compose fails the registered rule (every seed composes within 20 minutes, else
dark), and three of four fugue seeds cannot -- no subject in the pool both weaves and walks. Keeping the march where
the walk fails is the fallback his ruling forbids; switching the walk on would make fugue4 uncomposable. So the engine
lands complete -- 23 modules, the record, 40 tests, the measurement tool -- and the genre files carry the switch
commented out (`# episode_idiom: wtc4`, `# episode_idiom: sinfonias`): the march plays, byte-identical to master (12
of 12 `.note` files: fugue4, sinfonia, invention, organ_trio, trio_sonata, duetto, seeds 1-2), and the walk is one
uncommented line away. HIS QUESTION (asked in the report, not blocking): keep it dark until the walk fills every
episode, or rule otherwise.

**Bob, blind, on the one engine piece that composed** (sinfonia C 1, fully walked; `WALKPORT_sinfonia_C_1.mid` in
`d:\downloads\serenda\fragen_walk\` with a README): NOT FIT. Against his reads of the approved renders (S8.13.10-13):
INHERITED -- the C-major bar four times (bars 3, 4, 16, 19: the plan's replayed last third, S31), the crowded entry
bars 7, 10, 19, a unison at bar 4; ALREADY KNOWN -- "nobody leads" in a walked episode (11-12; S8.13.13's "everyone
busy"); NEW, the walk's -- (a) bar 20: the LAST episode's lapped run with the walk lapping under it moves all three
parts up a step as one block, twice (parallel 7ths and 9ths); (b) bar 21: its landing arrives dissonance into
dissonance before the close; (c) bar 14: a walked seat on the third of V doubles the leading tone the flute sounds
(D#3 with D#5). (a) and (b) are the first last-episode walk anyone has heard (the approved pieces kept the march
there); (c) is a law the walk lacks (no seat on a raised pitch class an upper part sounds). Recorded as the next
design round's inputs, not patched here (the walk is dark, and each changes the approved construction).

**Checker warnings the walk cannot see.** Two of the piece's six warnings sit inside walked episodes (bar 6 parallel
fifths, bar 11 parallel octaves) though every checker kind is a walk law: the BREATH pass (`playability.breath.
apply_breaths`, after the body) shortens a wind part's note to open a rest (the run's C6, 3/16 -> 3/32) and the
checker then pairs the verticals across that rest. Downstream of the weave, the same for a march; recorded, not the
walk's.

**What the next design must answer** (his order: the search time; then this list): the STEPWISE walk (S8.13.13 item
1) -- the laws' empty intersections are leap-driven; the LANDING when both run parts land (contrary motion, or one
part holding); the LAST episode into the final close (Bob's bar 20-21); the doubled leading tone; long episodes
(4-9 bars) and the search budget; fugue4's pool (2-3 weave-admissible subjects of 37 a seed leave the walk no room).

#### 8.13.16 Search time -- where the budget goes, and the cure (2026-10-07; his item (2), "tens of seconds, not minutes")

**Measured** (every fugue4 BUDGET episode of S8.13.15's dry run, the engine instrumented on its captures: plans tried,
plans the reachable set refused, walk nodes per plan, the half bar each walk died in, the kinds refusing; a plan is a
REPLAY when its walk died in a run bar whose runs an earlier dead plan already shared):

| episode | plans | reach-refused | replays (their nodes) | refusing kinds |
|---|---|---|---|---|
| C 4 bar 6 x3 | 384 | 334 | 47 (257) | -- |
| C 4 bar 10 x3 | 601 | 0 | 598 (598) | none: the first half bar admits nothing |
| C 4 bar 14 x3 | 409 | 217 | 191 (382) | beat_octaves, parallel_perfect at half bar 0 |
| C 4 bar 30 x4 | 95 | 48 | 45 (540) | -- |
| C 2 bar 10 x4 | 9 | 0 | 7 (525) | parallel_perfect, half bars 0-1 |
| C 2 bar 15 x4 | 10 | 0 | 8 (528) | parallel_perfect stamped AT THE EPISODE'S END (118 of 127) |
| C 3 bar 21 x3 | 3 | 0 | 1 (159) | parallel_perfect, 93 of 254 at the end |
| C 6 bar 6 x3 | 76 | 0 | 74 (592) | parallel_perfect, half bar 0 |
| C 6 bar 27 x4 | 1 | 0 | 0 | exposed_second_over_sustain, half bars 4-5 (181 of 222) |
| C 6 bar 32 x2 | 122 | 0 | 96 (290) | parallel_perfect (112 at the end) |
| C 1 bar 31 x2 | 235 | 0 | 185 (275) | metric_parallels, parallel_perfect, half bar 0 |
| C 3 bar 6 x3 | 5 | 0 | 5 x 129 nodes | exposed_second(s) in the LAST half bar, every history |

**Three root causes, one per row class** (none is the figure width; ``FIGURES_TRIED`` only multiplies the cost of a
node, below):

1. **REPLAYS (about 4,100 of the 6,600 nodes).** The upper plans enumerate the landing fastest, and the walk's failure
   memo is keyed by the WHOLE plan, so a walk that dies in bar 1 is re-proven under every landing and every later run.
   fugue4 C 4 bar 10: the bass's last note is D4, and every seat a fourth below the first run lies beyond an octave
   below it -- N4 refuses all 1,472 first-half candidates -- proven 600 times, once per landing.
2. **PHANTOM REFUSALS: the checker reads the end of the walk-so-far as the end of the line.** ``checked`` judges a half
   bar's four quavers with nothing after them but the hole the walk has not yet filled, and the next span beyond it.
   The checker then pairs the last quaver ACROSS the hole with the next span's first bass note (D013's consecutive
   common offsets: parallel_perfect stamped at the episode's end, fugue4 C 2 bar 15), and reads a second the last
   quaver forms over a sustain as "the 2nd ends the line, never resolved" (exposed_second_over_sustain, fugue4 C 6 bar
   27; and exposed_second's "not left by step"). A refusal no finished walk can have: lawful half bars refused. This
   is a FILL-RATE cause, not only a time cause; it is in the approved prototype too.
3. **The reachable set is blind to the verified list.** It reads ``against_uppers`` only, so a half bar every history
   dies in (fugue4 C 3 bar 6: exposed seconds in the last half bar) is found by the forward search after it has
   enumerated every history (129 nodes a plan).

**And the cost of a node** (35-270 ms): ``half_options`` runs every law on every (next seat x 120 figures) candidate
before ranking them, though the depth-first search mostly takes the first; and each ``checked`` refusal is a full
checker run.

**The cure** (fixes at source; the argmax over the admissible set is unchanged except by F2, which corrects it):

- **F1 -- the FORWARD CHECK (cause 1; S8.13.9 R5's "a bar with no (run, walk) jumps back to the previous bar's next
  run", without re-finding upper dead ends under every walk).** ``upper_plans`` admits bar u's run only if the walk has
  a lawful prefix through bar u under the runs so far: every walk law and the verified list, with what is not yet
  known unread -- the reachable set (it needs the landing), the next bar's runs, the spelling check R3 (the later runs
  could re-spell) -- so the check is a RELAXATION and a run it refuses has no lawful plan. Its dead states are
  inherited down the prefix and read by the full walk (a state with no lawful continuation through bar u has none
  through the episode). Nodes are spent as the walk spends them.
- **F2 -- the half bar judged WITH ITS ARRIVAL (cause 2).** ``checked`` reads the half bar's quavers together with the
  pending next seat (the arrival its figure was chosen with), and counts only faults stamped BEFORE that arrival;
  everything stamped at or after it is the next half bar's to judge, where the seat is new material with its own
  continuation. The last half bar's arrival is the next span itself, read whole as now. Complete: every fault a
  finished walk can carry is stamped before some half bar's arrival or in the last half bar; the verify-once still
  asserts.
- **F3 -- the laws in rank order (the cost of a node).** ``half_options`` ranks every candidate (the rank reads only
  the notes) and runs the laws lazily in that order: the same sequence of lawful candidates, the laws run only on
  what the search reaches.
- **Cause 3 (the reachable set) waits on F1-F3's measurement:** strengthening it costs a checker read per figure; it is
  built only if the remeasure leaves budget-bound episodes it explains.

**Registered prediction** (before code; the dry run on the same captures, budget 600):
- F1 + F3 alone: every OK episode BYTE-IDENTICAL (same trace, same notes); at least 8 of the 12 BUDGET episodes resolve
  (OK or EMPTY) inside the budget; a run whose walk cannot start (C 4 bar 10's kind) costs under 20 nodes.
- With F2: some OK episodes MOVE (a phantom-refused higher-ranked candidate becomes lawful) -- at most a third; no
  verify assertion; fewer EMPTY; fugue4 complete episodes >= 75% (was 57%).
- Time: an episode's median under 3 s, its max under 30 s; a fugue4 piece's episodes under 60 s together.
- **Hard stops:** a verify assertion (F2's completeness refuted); an OK episode moved by F1 + F3 alone (a prune proved
  unsound); a BUDGET episode whose nodes are still mostly replays.

**F1 + F3 measured: REFUTED** (the six pieces, `output/fragen/walk_port/dryrun_f13/`). F3 held -- every episode whose
chain was unchanged sounds identical, and a node costs about half (fugue4 C 6 bar 6: 601 nodes in 47 -> 19 s). F1 did
not: 2 of the 12 BUDGET episodes resolved (C 2 bar 10, C 4 bar 10 -- the replay class) but FOUR OK episodes went to
BUDGET (C 1 bar 6: 83 -> 602 nodes; C 2 bars 6 and 25, C 4 bar 20); every moved OK episode follows such a change in
its own chain (no prune proved unsound). The cause: the check ran on EVERY admitted run, and without the reachable
set -- so a run the full walk refused in a few nodes (the reach set cut its histories) cost an exhaustive enumeration
of every history through its bar, and a run that walks paid its walk twice. **F1 REVISED -- the BACKJUMP:** a prefix is
checked only after a plan's walk has FAILED with its deepest half bar's arrival inside a run bar u (not the landing):
the walk through bar u under runs 1..u, against the PREFIX'S reachable set (computed backward from bar u+1's line, every
seat there open -- a relaxation of the full set, as sharp as it inside the prefix), the spelling unread. None: every
plan sharing the prefix is skipped (``upper_plans`` consults the refused prefixes before it descends or lands). One
check per prefix; a plan whose walk succeeds pays nothing. Re-registered: no OK -> BUDGET transition; every OK episode
whose chain is unchanged sounds identical; the replay-class BUDGET episodes (C 4 bar 10, C 1 bar 31, C 6 bar 6, C 4
bar 14) resolve or spend under a tenth of their nodes on replays.

**The backjump measured (`dryrun_f13b/`): sound, and not enough.** All 25 OK episodes identical, several far cheaper
(C 6 bar 10: 542 -> 161 nodes; C 2 bar 25: 292 -> 77; C 3 bar 10: 426 -> 188); no OK -> BUDGET; but 0 of the 12 BUDGET
episodes resolved. C 4 bar 10 says why: HUNDREDS of first-bar runs are dead at the walk's first half bar (the D4
join), and the backjump still pays a whole plan for each -- a node, two reachable sets, a landing -- before refusing
it; the first F1 had skipped each for no node at all, and failed only by checking without the reachable set. **F1
FINAL -- the forward check per admitted run, against the PREFIX'S reachable set:** both measured failure modes
answered -- a dead run costs no plan (its first half bar has no candidate), a failing check prunes as sharply as the
full walk would (the prefix set is the full set's relaxation, built the same way), a passing check finds one path. The
backjump is withdrawn (the check subsumes it). Registered as before: OK episodes identical, none to BUDGET, the
replay-class BUDGET episodes resolve.

**That measured (`dryrun_f13c/`): REFUTED, and it refuted the diagnosis above.** With the prefix's reachable set the
check behaved almost exactly as without it -- the same four OK -> BUDGET (C 1 bar 6: 83 -> 602), the same two
resolved (C 2 bar 10 OK at 315, C 4 bar 10 OK at 476). So the first check's cost was never its exhaustive failures: it
is its PASSING checks. Every (run, run) prefix ranked ahead of the episode's plan pays a walk path, where the full
reachable set -- which knows the landing and the aim -- refuses most of those plans for one node and no walk. A
per-run check is dearer than the plans it would spare wherever the full set refuses cheaply, which is most OK
episodes. **Decision: F1 is the BACKJUMP** (`dryrun_f13b/`), the one variant never worse on any episode -- every OK
episode identical, its nodes equal or fewer -- though it resolves no BUDGET episode alone. The dead-start class (C 4
bar 10: hundreds of first-bar runs no walk can start under, each still paying a plan) is recorded, not cured: the
check that cures it at no cost is a START check (the first walking half bar under the first run, the join from the
foundation's own last note), measured only inside the per-run check above.

**F2 as first built: the verify ASSERTED (hard stop), and the completeness claim above was wrong.** sinfonia C 1 bar 14:
the walked episode added parallel octaves at bar 15 (the episode's end) between the flute and the bass. The mechanism:
``checked`` kept the next span's FOUNDATION notes in the context, bridged across the unwalked hole to the walk-so-far,
and the checker read a phantom parallel along that bridge, stamped at the episode's end -- with the same key (kind,
onset, parts) as the real parallel the last half bar then wrote, so ``added`` subtracted the real one as the
context's. Before F2 the earlier half bar refused every walk that formed the bridge (the over-refusal F2 cures), so
the mask never formed. **F2 CORRECTED:** the foundation's next-span notes are never context; before the last half bar
the arrival is the next seat (faults stamped before it count), in the last it is those next-span notes themselves,
read as new, less the next span's own faults read alone. A must-reject fixture holds the masked case.

**F1 (backjump) + F2 (corrected) + F3 measured (`dryrun_f123/`, against `dryrun_f13b/`):** no assertion; every OK
episode whose chain is unchanged identical; four OK episodes MOVED, each the first move in its chain (fugue4 C 1 bar
19, C 3 bars 10 and 26, sinfonia C 1 bar 14: a phantom-refused higher-ranked candidate now lawful -- registered "at
most a third", 4 of 25); fugue4 C 3 bar 21 resolved (601 -> 44 nodes). But 11 BUDGET episodes remain, EMPTY did not
fall (6), fugue4 complete 23/37 = 62% (registered >= 75%), an episode's median 3.7 s and max 172 s (registered 3 s
and 30 s). The phantoms were real refusals but not the binding limit where they were counted (C 2 bar 15, C 6 bars
27 and 32 stay BUDGET).

**The START check** (registered before the build): the backjump's prefix check run on each FIRST-BAR run before its
first plan -- the bar where the walk's join from the foundation's own last note and its lead-in live, which the
reachable set (history-free) cannot see. Prediction: the dead-start episodes (C 4 bar 10; C 1 bar 31, C 6 bar 6 and
C 4 bar 14, whose walks died at half bar 0) resolve or spend under half their nodes on plans; OK episodes identical in
notes, their nodes up by at most a few per first-bar run tried; no OK -> BUDGET. Refuted if any OK goes to BUDGET.

**Measured (`dryrun_f1s/`): REFUTED, withdrawn.** C 4 bar 20 went OK -> BUDGET (253 -> 601: the passing checks again);
none of the four predicted episodes resolved -- the start check made them far cheaper in TIME (C 6 bar 6: 52 -> 11 s,
C 4 bar 10: 172 -> 92 s, C 4 bar 14: 79 -> 32 s) but each still spends its budget past the dead starts; C 4 bar 6
resolved, unpredicted.

**Verdict on his item (2) -- STOPPED at the hard stop, four F1 variants measured.** What lands (sound by measurement:
every OK episode whose chain is unchanged sounds identical; no verify assertion): F1 the BACKJUMP, F2 CORRECTED, F3 the
lazy laws. Against S8.13.15's engine on the six pieces: a node costs about half (F3); OK episodes cheaper (C 6 bar 10:
542 -> 161 nodes; C 2 bar 25: 292 -> 77; C 3 bar 10: 426 -> 221); fugue4 C 3 bar 21 resolved (601 -> 44); four OK
episodes better-ranked (F2: lawful candidates no longer refused). His "tens of seconds" is NOT met: 11 of 43 episodes
still exhaust the budget (35-170 s each), fugue4 complete 23/37 = 62%, EMPTY unchanged. **What the measurements say
the budget is now spent on** -- not search waste a pruning can recover: every variant that pruned harder paid it back
in passing checks, and every variant that pruned softer left the same episodes at the budget. On 3-4-bar episodes
the ADMISSIBLE set is thin and deep in rank order: hundreds of first-bar runs no walk can start under (the join from
the foundation's last note -- C 4 bar 10), plans whose every walk dies at a half bar no reachable set foresees (C 6 bar
27), landings the full reachable set refuses by the hundred (C 4 bars 6 and 14: 334 and 217 plans). That is the
design's own question (S8.13.13 item 4, S8.13.15 "the next design must answer"): the walk's leap-driven laws and the
runs chosen without the walk's join make lawful (runs, walk) pairs rare -- a CONSTRUCTION that chooses the first run
with the bass's join in hand (or a stepwise walk whose laws intersect wider), not a faster search. The walk stays DARK.

**The real engine path, walk switched on for the measurement only** (`output/fragen/walk_port/engine2/`, the genre
lines commented again after): sinfonia C 1 COMPOSED fully walked in 97 s (S8.13.15: 126 s), 0 errors, 6 warnings, no
verify assertion -- its `.note` byte-identical to the render Bob read in S8.13.15, so his read stands and nothing new
needs his ear; fugue4 C 1 still FAILS (313 s, was 416 s): two subjects pass the weave and both meet bar 14 (2 bars, A
minor) PLAN-EMPTY -- the fill-rate wall, not search time (the dry run reads that episode EMPTY in 14 nodes). The rule
of his item (4) -- every fugue4 and sinfonia seed 1-6 composing within tens of seconds with 0 errors -- is not met:
the walk stays dark, and the fill-rate causes (S8.13.15's list, now led by the first run chosen blind to the walk's
join) are the next design round, not started here.

#### 8.13.17 HIS RULINGS on the walk's laws (2026-10-07, after the constraints survey)

The survey (`workflow/survey_2026-10-07_constraints.md`) put the walk's laws to him one by one. His answers, for the
next build (the walk stays dark until it composes):
- **Every checker WARNING kind in the verified list becomes a COST** (`weave_walk_faults.py`): the parallels
  (parallel_perfect, metric_parallels, beat_octaves), crossing and unison, fusion and collision, exposed_second,
  cross_relation, chord_not_stated, unrooted_arrival. *"i want them to all be costs."* The ERROR kinds stay hard.
- **The walk's own melodic laws:** **N4** (a step or a consonant leap within an octave, nothing repeated, augmented or
  diminished) STAYS HARD. **N1, N2, the circle, R6, GS1-GS4** become PREFERENCES in the ranking. **N3** (a leap every
  bar) is DELETED: it suppressed the scale-wise walking Bob praised.
- **Against the uppers:** **beat consonance** and **passing-tone treatment** STAY HARD. The bass staying below the
  uppers, and parallels with them, become costs.
- **The landing THINS:** one run part rests through it (Bach .25-.48), and its faults are costs.
- **Out of budget** (`WALK_NODE_BUDGET`), an episode returns its best-ranked walk instead of PLAN-EMPTY (his general
  ruling the same day).

#### 8.13.18 The rulings built -- the design (2026-10-07)

**Baseline** (the S8.13.16 engine on the re-swept library, every episode of the captured first subject of fugue4 C 1-6
and sinfonia C 1-4 classified by why it does not walk; `output/fragen/walk_port/why/`): fugue4 walks 19 of 44
episodes (17 BUDGET, 8 EMPTY). The causes, in order of reach:
1. **The LANDING's harmony law** -- the largest. Three EMPTY 2-bar episodes have NO plan at all (fugue4 C 1 bar 14, C 2
   bars 22 and 36: every first run's landing refused on harmony), and the budget-bound ones lose most runs there (C 2
   bar 6: 399 of 501 runs without a landing; C 5 bar 6: 612 of 801; sinfonia C 4 bar 5: 1,408 of 1,555). The cause is
   the landing's construction: the last run's first-beat cell copied a diatonic step further on each of beats 1-3, under
   a bar of two planned chords, cannot open on chord tones twice (two triad tones are never a step apart), so beat 2
   opens on a non-chord tone that R7 admits only where the cell's next note resolves it by step.
2. **The walk dies at its first walking half bar with no checker kind refusing** (C 2 bar 6 101 of 101 walks, C 4 bar
   20 85/85, C 5 bar 6 188/189, sinfonia C 2 bar 24 55/55, sinfonia C 4 bar 5 80/80): the walk's own laws and the join
   from the foundation's last note.
3. **Checker WARNING kinds** at the run bars (parallel_perfect, voice_unison, exposed seconds), refusing whole bars.

His rulings dissolve all three: (1) the landing thins and its faults cost; (2) N1-N3, GS1-GS4, R6, the circle and the
spacing soften; (3) the warnings cost. **What stays HARD** (S8.13.17 and the general ruling): checker ERROR kinds
(`PIECE_ERROR_KINDS`, read through the checker's own severity table -- one reader, L017, `checker/fault_cost.py` when it
lands); a cadence-scoped kind inside an interior cadence's span; playability (the veto's reach hits); N4; beat
consonance and passing-tone treatment against the uppers' chord tones; the seat on the chord's root or third (his Q5);
the compass (`range` is an ERROR); the spelling that moves no note (R3: an unspelled note is a wrong note).

**What becomes a COST** -- one unit per occurrence, every kind equal (a weight would be a knob): each checker WARNING
fault the episode adds (and a cadence-scoped one off a cadence span); each beat a run or landing note breaks R7's
harmony; each run note under ROOM; each walk note at or above the lowest upper note or within a fourth below it at a
seat (SPACING; a crossing is the checker's `voice_crossing` as well); each parallel the walk's own pair predicates
find. **What becomes a PREFERENCE** (one unit per breach, the same currency): N1, N2, the circle, R6, GS1-GS4, the
cadential arrival into the aim. **Deleted:** N3.

**The search** keeps its order and becomes BEST-FIRST BY COST: the upper plans and the walk are enumerated in their
present rank order (so where the old laws held, the old walk is found first and its cost is 0 -- the approved renders
reproduce); each candidate's cost is read as it is drawn (lazily: the laws in rank order, F3); a path whose cost
reaches the best complete episode's is cut (branch and bound; costs only grow along a path); a complete episode of
cost 0 returns at once; out of budget the best complete episode found returns, its costs traced in the trace line. Only
an episode with NO complete episode inside the budget is PLAN-EMPTY (then only hard laws refuse it). The reachable set
reads only the hard laws (N4, beat consonance, compass, seats), so it stays a relaxation of every walk.

**The landing thins** (S8.13.17): one run part RESTS through the landing bar -- the next entry's part where it is a run
part, else the run part whose last run note lies further from its aim (both ranked; the other second) -- and the other
lands as built (the cell's three beats, the crotchet approach tone), its breaches costs. The fugue4 part resting
through the episode is unchanged.

**Verify** (S8.13.5) asserts the HARD list only; the costs the finished episode carries are traced, never asserted.

**Registered prediction** (dry run of the 12 captures, budget 600, then composes of fugue4 and sinfonia C 1-3 in
parallel):
- Every episode returns a walk except where a hard law empties it: >= 95% of the 12 pieces' episodes walk; 0 EMPTY
  from the landing.
- Episodes whose S8.13.16 walk was found with cost 0 reproduce it note for note.
- The costs traced: median 0 per episode, mostly parallel/unison/exposed kinds where the old laws refused.
- Composes: every seed of fugue4 and sinfonia C 1-3 composes with 0 checker ERRORS; time per compose under 3 minutes
  (an exhausted episode costs its budget, ~30-60 s).
- Bob grades one piece per genre; a BLOCKER ends it, FLAWs are logged and grouped by cause across the seeds.
- **Hard stops:** a verify assertion on a hard kind; an ERROR in a composed piece; a BLOCKER Bob names that recurs.

**Critique round (one critic, build and music; 2 FATAL, 6 MAJOR, 2 MINOR -- folded; where this list and the text
above differ, THIS LIST RULES):**

| # | sev | finding | fold |
|---|---|---|---|
| C2 | FATAL | the weave's final gate (`weave_realise`) still asserts on `parallel_perfect` and the veto's fusion/collision: a costed walk crashes the compose | a WALKED body's final gate reads the verdicts (`FaultReader`, `fault_cost.hard`, veto reach hard); R23 (his ruling, `dropped_slots`) stays hard and is checked on each complete episode inside the search too, so a thinned landing cannot drop a minor dominant's leading tone |
| C3 | FATAL | "best-first" was depth-first in the OLD rank order: the first walk found carries every cost the old laws prevented, and the budget never revisits the early half bars | every candidate (half bar, run, landing) is ORDERED by (estimated cost, preferences, rank): the cost ESTIMATED cheaply from the checker's own at-source pair predicates (`find_pair_parallels`, beat octaves, metric parallels -- L017's at-source authority), the crossing/unison and R7; its TRUE cost read from the checker as it is drawn. The first complete episode is the cheap dive; branch and bound continues inside the budget; a complete episode is returned whenever one exists |
| C1 | MAJOR | preferences in one currency with costs | LEXICOGRAPHIC: (cost, preferences), costs first; preferences rank below every cost |
| C4 | MAJOR | the failure memo is unsound under a bound | the memo records only HARD-dead states (a subtree fully explored with no completion and no bound cut); every law counts only the breaches the NEW notes add |
| C5 | MAJOR | one fault charged by the checker and again by the walk's own pair predicates | the checker is the one authority for cost (L017); the walk's predicates only ESTIMATE, for the order |
| C6 | MAJOR | crossing soft breaks the hard consonance arithmetic | the consonance law reads the interval from the LOWER of the two notes; SPACING (a fourth below the uppers at a seat) is a PREFERENCE, seats any root or third in the compass (his Q5 stays hard) |
| C7 | MAJOR | cadence-scoped hardness lost; veto reach indistinct | the reader passes the interior cadences as span context and marks each fault with the checker's verdict; veto reach hits hard, the rest costs; the two silenced kinds stay silent |
| C8 | MAJOR | the prediction refuted by construction | re-registered below |
| C9 | MAJOR | listener-named faults made cheaper | Bob's DOUBLED LEADING TONE (S8.13.15 (c)) is a cost: a walk note on a raised pitch class an upper part sounds. His last-episode block motion: the walk lapping with the run is Bach's (his bass laps .46-.53, S8.13.3 M3) -- logged, not costed; the dissonance-into-dissonance landing is rebuilt by the thinning |
| C10 | MINOR | the rester choice backwards | both choices enumerated, ordered by the landing's cost; the entering part first on a tie |
| C11/C12 | MINOR | the backjump under costs; N3's flag in the memo key | the backjump fires only on a hard-dead walk; the flag goes |

**R7 and ROOM** (not named in his rulings; the general ruling decides): R7 (harmony on every beat -- a wrong note on
the beat) is a COST; ROOM is a PREFERENCE.

**Re-registered prediction** (dry run of the 12 captures, budget 600; then fugue4 and sinfonia C 1-3 composed in
parallel):
- >= 90% of episodes return a walk (baseline fugue4 19/44 = 43%); EMPTY only where a hard law empties an episode.
- Cost 0 in >= 40% of episodes (the lawful ones of the baseline plus those the thinned landing and N3's deletion free);
  a costed episode spends the budget (12-80 s) -- so a fugue4 compose may run 3-6 minutes: his "tens of seconds" is
  NOT predicted met by this build and is reported as the next item.
- Composes: 0 checker ERRORS in every seed that composes; fugue4 C 1-3 compose (baseline: none).
- Refuted if any verify asserts, any composed piece carries an ERROR, or fewer than 80% of episodes walk.

**Build record.** The FaultReader marks each fault with the checker's verdict (`checker.fault_cost.hard`, the stamps
passed as cadence spans so the in-cadence kinds stay hard and the two silenced kinds stay silent; veto reach hits hard).
N2 and GS1-GS4/R6 became breach COUNTS in their own modules (`weave_walk_contour.aba_breaches`,
`weave_walk_somewhere`), summed in the new `weave_walk_prefs`; `weave_walk_against` keeps only the HARD treatment (the
interval read from the lower note) and the doubled leading tone; `weave_walk_laws` the hard laws and the order's
ESTIMATE; seats any root or third in the compass. Runs and landings are SCORED, the landing THINNED; the walk and the
plans are branch and bound; the walked body's final gate (`weave_realise._gate_walked`) asserts only hard faults; the
march's gate is unchanged (`_gate_woven`).

**Surprise at the smoke run (sinfonia C 1), understood before going on:** every episode returned BEST at the budget
with small preference scores, where the baseline walked four of them at no cost. The breach counted was GS1 (a pitch
recurring within a half bar and its ARRIVAL): charged to the NEXT half bar, it was invisible to the order at the half
bar that chose the arrival, so the search walked greedily into it and spent its budget backtracking -- the old law
refused it there. Fixed at source: the walk's line ends on its PENDING arrival, each half bar charging its notes after
its seat plus its own arrival (each breach once, where its choice is made); the arrival's spacing likewise.

**The dry run** (`output/fragen/walk_port/dry18/`, the 12 captures on the re-swept library, budget 600, against the
baseline `why/`): **104 of 104 episodes walk** (fugue4 baseline 19/44); **cost 0 in 58 (56%)**; scores (0, 0) in 22;
costs, read at verify: voice_crossing 33, voice_unison 32, metric_parallels 29, parallel_perfect 19, exposed_second
18, exposed_second_over_sustain 18, beat_octaves 8 -- a tail of ten episodes costs 6-16; no verify assertion; an
episode's median 6.5 s, max 79 s; a piece's first-subject episodes 32-109 s (fugue4), 19-212 s (sinfonia). P2: steps
.28 (Bach .33-.65), circles up to 6 a walk -- the preferences now trade against costs.

**The real path** (the walk switched on for the measurement only; fugue4 and sinfonia C 1-3 composed in parallel,
`output/fragen/walk_port/engine3/`): ALL SIX COMPOSE, 0 checker ERRORS (baseline: fugue4 C 1-3 could not compose);
fugue4 C 1-3 in 1,249 / 155 / 65 s, sinfonia C 1-3 in 70 / 403 / 326 s; warnings 7, 10, 9 / 2, 43, 6. fugue4 C 1's
time: two fully walked subjects refused afterwards by his R16 (the walking bass's body median 45 under its home window
47-57) -- one seed, logged as a cause to watch (the walk does not read the part's home window), not fixed. The
budget-bound sinfonia C 2 holds the run's worst episode (bar 59, 9 bars, 15 metric_parallels).

**Bob, round 1** (graded, blind, one piece a genre chosen for risk): fugue4 C 2 -- "competent fugal craft", one
BLOCKER at bar 9 (two low parts sliding in seconds: the inverted subject against the second countersubject) --
INHERITED: bar 9 is byte-identical with the walk dark; FLAWs logged (the bare two-part landings at bars 8, 13, 18, 23,
27, 31, 34, 37 carry exposed ninths and fourths; parts parked on one note at bars 16, 22, 36, 38; contrary fifths at
11 and 26). sinfonia C 2 -- "competent three-part imitative writing", one BLOCKER at bar 36: a walked episode's
landing, the flute's A4 leapt into from C5 and leaving UP to B4, struck on the beat over the walk's G#2 -- a bare minor
ninth. The WALK'S: the treatment law exempted any upper non-chord tone that moves by step, in either direction (an
exemption older than the rulings). FLAWs logged: the 9-bar episodes circling (29-35, 41-47, 59-66, "everyone chatters
at once"), the final bass handed to the bassoon in the tenor, several two-part bars with exposed dissonance.

**Fix (Bob's BLOCKER, his ruling keeps beat consonance and passing treatment hard):** an upper non-chord tone carries
its own dissonance against the bass only where it is TREATED -- a passing tone continuing by step in one direction, or
an appoggiatura or suspension resolving DOWN by step (`weave_walk_against.upper_treated`); any other is judged as a
chord tone (refused on the beat). Must-reject fixture: Bob's own bar.

**Measured (`dry18c/`): REFUTED, withdrawn -- HARD STOP (a follow-on fault).** Episodes walking fell 104 -> 83 of 104
(21 out of budget with no walk: sinfonia C 3 lost ten, sinfonia C 2 five), cost 0 fell 56% -> 32%, and the long
sinfonias' episodes went from ~200 s to ~2,300 s a piece. Two causes, both understood: the rule refused the LOWER
NEIGHBOUR (stepped into downward, left upward), the commonest upper figure of the runs, which the old R7 text
admits by name ("passing, neighbour, prepared suspension and appoggiatura alike"); and placed in the walk's hard law
it refuses whole plans under every half bar, not only the landing. The tree is back on the measured build (the
refactors byte-identical to `dry18/`, 104 of 104 episodes). **Bob's bar-36 BLOCKER is OPEN** (CLOSED by S8.13.19): an upper non-chord tone
LEAPT INTO and leaving UPWARD by step (an appoggiatura resolving up) over the bass, on the beat -- a narrower cure
(refuse only that shape and a tone left by leap, at the LANDING where it arose) is the next attempt, his call.

#### 8.13.19 Bob's bar-36 BLOCKER -- the narrow cure at the landing (2026-10-07)

**The fault, read from the notes** (`engine3/sinfonia_C_2`, bar 36, the bar-28 episode's landing): the flute lands
C5 D5 | B4 C5 | A4 B4 | E5 (the first-beat cell sequenced down a step a beat, then the approach tone) over the walk's
A2 C2 B1 E2 | G#2 B1, the recorder resting (the thinned landing). Beat 3: A4 is no tone of V, LEAPT INTO from C5 and
left UPWARD by step to B4, struck over G#2 -- the bare minor ninth. Beat 2 is the same shape (B4 leapt into from D5,
left up to C5) over B1, an octave: Bob heard nothing there. So the fault is the SHAPE AND the bass under it, never the
shape alone.

**The choice: the walk's treatment law, for the LANDING bar's upper notes only** -- not a refusal inside the landing.
The order of composition (S8.13.1) plans the uppers (runs, then the landing) BEFORE the walk and builds the walk
against them fixed: when a landing candidate is drawn, no walk note exists under it. A landing-side refusal could only
be bass-blind -- refuse the shape outright -- and that refuses beat 2 of Bob's own bar, which he passed, and every
landing whose walk could sit consonant under the tone. In the walk's law the refusal is exact (the shape AND a
dissonant bass on the beat), it lives in the one module holding the treatment law (L017), and it is cheap where the
refuted fix was dear: the reachable set reads `treated_ok` per upper plan (S8.13.10), so a landing that leaves the
bass no lawful note on that beat empties the set and the plan is refused before any walk is tried; the plans'
enumeration draws the next landing (two landers, two seat octaves, the approach tones).

**The law** (`weave_walk_against`): an upper non-chord tone sounding in the episode's LAST bar is UNTREATED when it is
not left by step (left by leap, repeated, or not left at all), or when it is LEAPT INTO (more than a step) and left
UPWARD by step. An untreated tone is judged as a chord tone: a bass note struck on the beat under it must be
consonant with it, and an off-beat bass non-chord tone dissonant with it must pass by step. Every other upper
non-chord tone keeps its exemption, in the landing as everywhere: the passing tone and both NEIGHBOURS (entered by
step -- the lower neighbour the refuted fix killed), the appoggiatura resolving DOWN, the prepared suspension (entered
by repetition) resolving by step. Outside the landing bar nothing changes. R7 (`_beat_ok`, a cost) is untouched: the
shape is still admitted by the landing's own order; only its dissonance against the walk is refused.

**Registered prediction:**
- Fixtures: Bob's bar (A4 leapt from C5, left up to B4, over G#2 on the beat) REFUSED; the same bar with the walk on
  E2 under A4 (a fourth) refused too, and on A2 (an octave) ADMITTED; the lower neighbour B4-A4-B4 over
  G#2 at the landing ADMITTED; the same leapt shape outside the landing bar ADMITTED; a landing tone left by leap over
  a dissonant bass REFUSED.
- Dry run of the 12 captures against `dry18/`: episodes walking >= 102 of 104 (the floor: at most two lose their
  walk); the episodes whose digest moves are a minority -- 3 to 15 -- and the sinfonia C 2 bar-28 episode is among
  them; summed piece time within +25% of dry18's 1,083 s; no verify assertion.
- Composes (fugue4 and sinfonia C 1-3, the walk on): 0 checker ERRORS in every seed; sinfonia C 2 no longer sounds an
  upper non-chord tone of that shape over a dissonant walk note in any landing bar (bar 36 itself may move).
- Bob (blind, sinfonia C 2 first, then fugue4): no BLOCKER the walk causes at a landing.
- **Hard stops:** a verify assertion; an ERROR; more than two episodes losing their walk; a BLOCKER that recurs.

No critique round: one predicate in one module, scoped to one bar of each episode (way_of_working § *Process weight*).

**The dry run** (`output/fragen/walk_port/dry19/`, the 12 captures, budget 600, against `dry18/`): **104 of 104
episodes walk** (floor held); summed piece time 1,083 -> 1,179 s (+9%); no verify assertion; cost 0 in 47 (was 58).
**SURPRISE -- 47 episodes moved, against 3-15 registered.** Stopped and measured before composing
(`dry19_direct.txt`: the dry run replayed under the OLD law reproduces `dry18/` in 104 of 104 digests, and each old
result is read against the new law): **32 of the 104 old results carried Bob's shape** -- an untreated landing tone
struck over a dissonant walk note, every one inside its landing bar. The fault was not one bar's: it was in a third of
the episodes, and the cure moved every one of them. Of the 15 other movers, 14 follow a hit earlier in the same piece
(the run memory and the spliced surface carry the change on), one (fugue4 C 6 bar 27) is the budget-bound search's
trajectory. The 11 episodes that lost cost 0 had been free only because the fault went uncounted. The prediction's
MECHANISM was wrong (the shape is common, not rare); its floor held. (One further read in the replay, fugue4 C 4 bar
38 at 299/8, failed the OLD passing law: the replay's artefact, not the engine's -- that walk begins off the beat at
299/8, stepping G2 from the foundation's own A2 at 149/4, which the search reads as its predecessor and the replay's
whole-episode read did not. That episode did not move.)

**The real path** (the walk switched on for the measurement only; fugue4 and sinfonia C 1-3 composed in parallel,
`--walk-workers 1`, `output/fragen/walk_port/engine5/`): ALL SIX COMPOSE, **0 checker ERRORS**; fugue4 C 1-3 in 752 /
146 / 71 s, sinfonia C 1-3 in 71 / 388 / 347 s (engine3: 1,249 / 155 / 65, 70 / 403 / 326); warnings 8, 10, 6 / 2,
43, 18. Sinfonia C 2 bar 36 is rebuilt: the flute rests and the recorder lands, its beat-1 B3 held over from bar 35
and resolving down (a prepared suspension), beat 3 G#3 over E2 -- the minor ninth is gone.

**Bob, round 2** (graded, blind, `output/fragen/walk_port/bob19/`): sinfonia C 2 -- **PASS, no BLOCKER**, "competent
three-part fugal writing"; his one BLOCKER-if (the flute's C4 at bar 70, below a traverso) is INHERITED (the same note
in engine3) and inside the engine's own flute compass (`flute_concert.yaml`, C4-G6). FLAWs logged: the episodes
looping at pitch (11-18, 30-35, 59-66), the bassoon tangling with the recorder at the close (74-75, also 58, 67-68),
bar 4's stall, bar 26's hollow bridge, exposed rubs (40, 30/32/34, 52, 59-66). fugue4 C 1 (the walk's subject:
draw_offset 10, `prize_C_1537_343`) -- one BLOCKER at **bar 9** (the inverted subject sliding in seconds against the
countersubject), **INHERITED**: bar 9 is byte-identical with the same subject composed with the walk DARK
(`dark19/`), as are bars 13, 18 and 30 (his held-pair FLAWs) -- the same entry fault round 1 found inherited in fugue4
C 2. **No BLOCKER the walk causes: the fix is released.**

**A FLAW cause recurring across seeds (the next item, not this change):** the thinned landing's TWO-PART bars put
accented dissonances against the walk -- treated, but bare: fugue4 C 1 bar 12 (the lander's crotchet passing line A4
G4 F#4 E4 over D3 and E2 on V/ii: a fourth and a ninth on beats 2 and 3), bars 8 and 29; round 1's fugue4 C 2 landings
(8, 13, 18, 23, 27, 31, 34, 37); sinfonia C 2 bar 40. A design question (what Bach's two-part landing bars admit on
the beat over a walking bass, read from the corpus), for his call.

**HIS EAR (2026-10-07):** `d:\downloads\serenda\fragen_walk_s19` (sinfonia C 2 and fugue4 C 1, walked, each through
its consort) -- *"lovely"*. The walk stays DARK: lighting it is his separate decision on compose time (71-752 s against
his "tens of seconds").

#### 8.13.20 Compose time -- measured to the cause, four byte-identical cures, one correction, two questions for his word (2026-10-07)

**His lighting condition:** every fugue4 and sinfonia seed composes in *"tens of seconds, not minutes"* with 0 checker
errors. **Measured on master `49153ef04`** (the walk lit through the brief, `--walk-workers 1`, key C, seeds 1-3, six
composes side by side; a second run reproduced every time within 2%; the instrumentation is an in-process compose
with timestamped phase events and no engine change, `_prompts/walk_time_tools/timed_compose.py`):

| seconds | fugue4 C 1 | C 2 | C 3 | sinfonia C 1 | C 2 | C 3 |
|---|---|---|---|---|---|---|
| walk ON | 864 | 160 | 73 | 76 | 429 | 355 |
| walk OFF (the dark baseline) | 92 | 107 | 35 | 55 | 245 | 109 |

Two problems: (I) the walk adds 40-770 s a seed; (II) three of six seeds take 92-245 s DARK. The walk alone cannot
meet him: sinfonia C 2 is 245 s with no walk. **Where the lit seconds go** (the subject that plays was the 26th woven
in fugue4 C 1, the 3rd, 1st, 13th, 25th and 3rd in the others):

| bucket | f C 1 | f C 2 | f C 3 | s C 1 | s C 2 | s C 3 | six | share |
|---|---|---|---|---|---|---|---|---|
| walk of the subject that plays | 58 | 102 | 40 | 21 | 180 | 246 | 647 | 33% |
| walk discarded by a later refusal (R16 x3, PLAN-EMPTY x1) | 522 | 0 | 0 | 0 | 0 | 0 | 522 | 27% |
| weave of refused subjects | 156 | 14 | 0 | 23 | 86 | 0 | 279 | 14% |
| rest pass, every woven subject | 71 | 14 | 12 | 5 | 64 | 67 | 233 | 12% |
| planning, every subject | 25 | 6 | 3 | 10 | 58 | 10 | 112 | 6% |
| weave of the subject that plays | 11 | 13 | 10 | 4 | 11 | 15 | 64 | 3% |
| startup, output, engraving | 20 | 10 | 9 | 13 | 30 | 17 | 99 | 5% |

**Cause I-a, the budget is always spent.** Of 87 episodes walked: 71 BEST (the 600 nodes run out, the best found
stands), 15 OK, 1 BUDGET (nothing found). The first complete episode comes at node 5-25 in every episode but one
(sinfonia C 3 bar 72: node 79); the final best by node 50 in 26 of 71, by 300 in 46, by 400 in 56. **What a smaller
budget would have CHOSEN** (each BEST episode's best at the cut against its final; an episode with no complete walk by
the cut is PLAN-EMPTY and refuses its subject):

| budget | PLAN-EMPTY | same walk | worse walk | extra cost units (checker warnings) | extra preference breaches | BEST episodes' seconds |
|---|---|---|---|---|---|---|
| 50 | 1 | 26 | 44 | 37 | 39 | 66 of 793 |
| 100 | 0 | 28 | 43 | 34 | 31 | 132 |
| 200 | 0 | 35 | 36 | 21 | 30 | 264 |
| 300 | 0 | 46 | 25 | 15 | 20 | 395 |
| 400 | 0 | 56 | 15 | 10 | 9 | 527 |
| 500 | 0 | 66 | 5 | 3 | 3 | 659 |

The late improvements are real and small: 1-2 units, half of them COSTS (a checker warning fewer: fugue4 C 1 bar 28
went (7, 0) -> (1, 1) between nodes 5 and 369). No stopping rule is principled in the PRESENT order: a path's score
only grows, so the bound cuts, but a fresh plan starts from its own score and nothing bounds the preferences a
remaining subtree can save, because the plans are enumerated in rank order, not score order -- drawn in score order
there is one (Q1 (b)). The budget is a time/quality trade -- **his** (Q1).

**Cause I-b, the per-node cost is the PREFERENCE COUNT.** A node costs 7-15 ms in 2-3-bar episodes and 34-75 ms in
7-9-bar ones; the checker is not the scaling term. cProfile of sinfonia C 2 (12 episodes, 667 s in `search_episode`;
pure-Python shares, indicative): `half_options` 77% (6,498 calls, 119,572 candidates, about 19 a node) -- of it
`weave_walk_prefs.half_breaches` 54% (3 ms a candidate), inside that `weave_walk_somewhere.gs2` 25% (93 M
`Fraction.__eq__` from `n.onset in fr.halves`); `hard_ok` 9%, `estimate` 8%, `_figure_notes` 3%; `checked` (the
checker's window plus the spelling) 11% -- 833 reads for 6,237 scored nodes, the bound cuts most before the checker;
`upper_plans` 10% (`runs_for` 59 s); `reachable` 2%. **The mechanism:** `half_breaches` calls `added`, which is
`breaches(line + new) - breaches(line)`, and `breaches` recomputes EVERY preference law over the WHOLE walk so far --
twice per candidate, for every candidate of the half bar before the sort, though `breaches(line)` is the same for all
of them and every law is local (a half bar, a bar, or two adjacent). Per-candidate cost is O(walk length); that is the
growth with episode length.

**Cause I-c, walks discarded by a subject-level refusal (fugue4 C 1: 522 of 864 s).** Four fully walked subjects
(attempts 6, 9, 11, 23: 44-50 s each) refused by **his R16** afterwards, every time the WALKING BASS (part 3) with a
body median of 45 or 43 under its home window 47-57; and attempt 7 PLAN-EMPTY at bar 19 after 332 s, 319 s of it in
that one episode (BUDGET: 601 nodes at 531 ms a node, no complete episode). **The R16 drift is SYSTEMATIC, not
seed-specific** (the three walked fugue4 pieces that composed, each part's time-weighted body median against its drawn
window, and inside the walked episodes' bars the foundation's notes below its window):

| piece | p0 (window / median) | p1 | p2 | p3, the walk (window / body median) | walk notes in episodes below the window |
|---|---|---|---|---|---|
| fugue4 C 1 | 69-79 / 71 | 59-69 / 64 | 53-63 / 59 | 47-57 / **47** | 98 of 142 (69%), episode median 43 |
| fugue4 C 2 | 69-79 / 72 | 60-70 / 64 | 54-64 / 57 | 45-55 / **45** | 109 of 174 (63%), episode median 42 |
| fugue4 C 3 | 66-76 / 72 | 61-71 / 64 | 54-64 / 59 | 44-54 / 48 | 76 of 121 (63%), episode median 41 |

The accepted pieces pass R16 by one semitone or none; the refused ones missed by two to four. The walk reads no home:
its register rank runs a straight line from its first pitch to the aim (`register_target`), SPACING prefers a seat a
fourth or more under the lowest upper note, the seats are enumerated upward from the compass floor, and ROOM holds the
runs only 14 semitones over the foundation's floor -- so the walk sits a fourth under its home. The sinfonia formation
draws no homes (R16 never fires there). Moving R16 before the walk is no shortcut (measured: the march surface fails
where the walk passes, fugue4 C 2 attempt 3, and passes where the walk fails, C 1 attempts 9, 11, 23).

**The 319 s episode, profiled in isolation** (`_prompts/walk_time_tools/prof_one_episode.py` on the captured attempt
7, episodes 1-3 spliced first as the engine does; 1,221 s under cProfile): **it is not a search.** 601 upper plans
drawn, one node each; 499 refused by the reachable set (`reachable` 701 calls at 0.88 s, 51% -- 44% of that
`pitch_of`'s `fr.slot` bisect over `Fraction`s, 12.4 M calls, the rest `sounding`'s scan of the uppers); the 101
plans that passed the set ALL died at their first walking half bar with NO lawful candidate -- zero nodes spent in
any full walk -- each paying one `half_options` call that ranks about 570 candidates (`half_breaches` 69% of it,
`lowest_upper` scanning every upper note per seat) before `hard_ok` refuses every one, then a backjump prefix check
that dies the same way (1,010 `half_options` calls at 0.52 s, 43%); the plans themselves 5%. **Why they die, read
candidate by candidate** (`probe_fits.py`, the first plan that passed the set): the reachable set is NOT the
relaxation S8.13.10 and S8.13.18 claim. `weave_walk_reach._figure_fits` tests N4's spelling on the figure's three
internal pairs and only "not the same pitch" into the NEXT SEAT, while `hard_ok` tests N4 on every join. At bar
19's first walking half bar (V of E minor, D raised) the set's only reachable next seat is F#1 (pos 8, pitch 30): the
three seats whose join from the foundation's last note (F#3, 54, a quaver before) is lawful -- B2, D#3, D#4 --
reach it only by leaps of 15 to 24 semitones, unspelled; the two seats whose figures reach it lawfully, B1 and D#2,
lie more than an octave under that last note, the join `hard_ok` reads and the history-free set cannot. So every
plan is admitted by a set no lawful figure witnesses and refused at zero nodes -- the "dead-start class" of
S8.13.16, half of it a predicate defect and half the join.

**Cause II, the dark floor.** The REST PASS runs `_clip` once per division key: one whole-piece `standing_faults` and
one or two whole-piece `fault_keys` (each a full `check_piece`), 179 clips in sinfonia C 2 for 64 s, on every subject
that weaves and on march notes the walk then replaces (fugue4 C 1's captured surface: 35 of its 53 accepted clips sit
on notes the walk deletes). The WEAVE of refused subjects and their PLANS are the admission rate: 13-25 subjects drawn
before one weaves in the slow seeds (sinfonia C 2: 24 refused, 144 s, 59% of its dark time) -- plan fidelity's lane,
named here because it sets the floor and this design cannot reach it.

**The cures -- four that leave every chosen note byte-identical, built and gated FIRST:**

- **C1 -- the preference count from the TAIL, the prefix counted once.** `breaches` is unchanged; `half_breaches`
  evaluates both of `added`'s calls on the SAME SUFFIX of the line: every note from the bar line (`fr.bar_index`, the
  episode's grid, negative in the woven bar before) two bars before the first NEW note (`lead[0]`, else `notes[0]`,
  else `notes[1]` when the seat is pending), extended backward to at least the last eight notes of the line and
  ALWAYS to include the foundation's note before the episode (`prev_bass`, at most one note, wherever it began), the
  lapped-figure index rebased by the cut (every law's reach: circles four notes, N2 three, N1 two, GS4 one plus a half
  bar, GS1/R6 the previous PRESENT half bar, GS2 the previous SEATED bar, GS3 two half bars, `spread`'s per-bar count
  the whole bar -- the two-bar start is bar-aligned so no bar straddles it). The adversarial read found the one line
  shape where eight notes are one short -- `prev_bass`, a three-quaver lead-in, one walked half bar and the pending
  seat, `prev_bass` dropped by the bar rule, a circle at the first walked seat closing against it four notes back --
  and found it unreachable only because `hard_ok` refuses the diminished join that shape needs; keeping `prev_bass`
  in the suffix removes that dependency on another module's law, and the shape is a fixture. Why the difference is
  exact: every breach is an event over a bounded
  note window; an event touching no new note is counted identically in both calls and cancels; an event touching a
  new note lies inside the suffix with every earlier event of its bar (`spread`'s "first in the bar" needs them) and
  its full note window. And `breaches(line)` -- identical for every candidate of one `half_options` call (same
  `bass`, same pending seat; `added`'s second call passes no `lapped_from`) -- is computed ONCE per call and passed
  down. The ranking is the same tuple, so the same candidates are yielded in the same order. Per-candidate cost falls
  from O(walk) to a constant; `gs2`'s `Fraction` membership runs over about twelve notes instead of seventy. The same
  call computes SPACING's lowest upper note once per onset (the seat's and the arrival's are the same for every
  candidate of the call) instead of scanning the uppers per candidate. **Where it lives:** `half_options` stands AT
  the M008 function cap (30 statements, the module 71 of 80), so its candidate-building loop moves out as
  `_candidates` (the ranked list) and `half_options` computes the base once and hands it to `half_breaches`; the
  positional signature the lazy-order test calls is kept.
- **C2 -- the reachable set memoised on what the law reads, and the pitch table.** Measured where it matters: the
  set is 2% of sinfonia C 2's search but 51% of the dead episode (701 computations, 601 of them one per plan), and
  S8.13.16's reach-refused class (334 of 384 plans, fugue4 C 4 bar 6) is the same shape. `_figure_fits` is a pure
  function of (half bar, seat, figure, next seat, last) and the upper notes `treated_ok` reads: for each run part the
  note sounding at each of the figure's five onsets -- its (pitch, onset) or None -- and, where the bass note lies in
  the landing bar, that note's own previous and next in its voice (pitch or None each; `_untreated` reads the NOTE's
  onset bar, so a tone held in from the bar before is never untreated, and the key says so by carrying the onset).
  The context is built ONCE per half bar per `reachable` call, before the seat loop (not per figure: `sounding` is a
  linear scan and would cost what the memo saves), and the memo -- `fits: dict[tuple, bool]` on the frozen `Frame`,
  declared L022-exempt as the `FaultReader` is, built in `frame_for` -- is keyed on (k, seat, offs, next seat, last,
  that context). Three details the adversarial read fixed before the build (it found no counterexample): the
  landing-bar test is the UPPER note's bar, `fr.bar_index(u.onset) == fr.ep.bars - 1`, exactly as `_untreated` reads
  it, and a resting part records None; the memo's soundness rests on the per-voice monophony `check_piece` asserts
  on every run and landing before it is yielded (`voice_lines`), which `reachable` inherits and a new caller must
  not void; and the sharing is less than "every plan sharing a bar's runs", because `heard` spells to a cross-voice
  fixpoint and a slot window reaching across a bar line can re-spell a shared bar -- the key then differs, the
  verdict stays right, the hit is lost. Every plan whose half bar sounds the same heard context as an earlier plan's
  pays dictionary lookups for it; only the half bars whose context is new are evaluated. The sets computed are the
  same sets. (A memo on the whole plan would never hit: the landing varies fastest.) **Its must-differ fixtures:** two upper contexts sharing every
  sounding pitch at the half bar's five onsets but differing in a landing tone's next note (step down against leap)
  MUST give different verdicts; the same pitch sounding at the landing's beat once struck in the landing bar and once
  held in from the bar before MUST differ. And `pitch_of(fr, pos, t)` -- a pure function of the frame, 75 positions
  by the episode's quaver grid -- is read from a table filled on first use instead of a `Fraction` bisect per call
  (12.4 M calls in the dead episode, 44% of the set's time; it is also `_figure_notes`' and `seats`' cost).
- **C5 -- a walk that cannot START is not enumerated.** `hard_ok`'s join from the foundation's last note
  (`prev_bass`) through the lead-in to the seat depends on the frame alone, never on the plan: J, the seats at the
  first walking half bar with some lead-in whose joins are lawful (N4 as spelled, no repeat -- `hard_ok`'s own pairs
  up to the seat), is computed once per `WalkSearch`. A walk whose reachable seats at that half bar meet none of J
  returns None at once with `deepest` at that half bar and nothing cut -- exactly what enumerating its candidates
  produces today (`half_options` yields nothing, no node is spent, no memo entry is made), so the backjump and the
  prefix check that follow run unchanged, and the prefix check (its own `WalkSearch`, its own relaxed set) takes the
  same shortcut on the same J. Nothing is skipped that could have yielded a candidate. In the dead episode this is
  the 101 walks and their 101 prefix checks (43%).
- **C3 -- the rest pass judges a clip on its WINDOW, the parallels on the pair's whole streams.** As first written
  ("every other part's notes sounding within two bars of the clipped note") this was REFUTED by the critique's
  adversarial read with a concrete surface: D013's walk pairs CONSECUTIVE simultaneities of a voice pair with no
  bound on their distance, so when the other voice RESTS at the clipped note's attack and re-enters inside its tail,
  the clip deletes the tail's simultaneity and re-links the pair's previous one -- the last moment both sounded,
  three bars back in the counterexample -- with the successor's; the whole-surface read finds a parallel fifth there
  and refuses the 1/8 clip, a two-bar window never sees the earlier simultaneity and accepts it. The rest pass
  manufactures exactly that shape (it opens rests in every voice, the bottom part first). **Corrected:** `_clip`
  reads TWO things, the same way for the standing read and the trial. (a) `parallel_perfect` on the WHOLE STREAMS of
  every pair that holds the clipped voice, by the checker's own at-source predicate `find_pair_parallels` (L017:
  "identical to what check_piece reports for the same pair"; a pair of two other voices is untouched by the clip and
  cancels) -- O(n) a pair, three pairs at most. (b) `check_piece` over the WINDOW for the five other kinds: the clipped
  voice's whole stream (`literal_repeat` reads three copies of a cell, per voice) plus every other part's note
  SOUNDING within two bars either side of the clipped NOTE'S SPAN (its onset to its unclipped end, not the clip
  point), and for each such note its contiguous predecessor and successor in its own stream whatever their distance
  (the second hole the read found: a note longer than two bars whose successor lies outside the window flips the
  three neighbour-reading kinds); its `parallel_perfect` faults discarded in favour of (a). Why
  `fault_keys(trial) - standing` is then unchanged: the five windowed kinds reach -- `range` the note;
  `unprepared_dissonance` the strong-beat vertical, each voice's contiguous neighbour, and the chord-context read of
  every voice sounding at that beat; `masked_resolution` the note, its contiguous successor and the other voices
  sounding at its onset; `exposed_second_over_sustain` the vertical, the attacker's successor and the pedal
  exemption's chain of same-pitch contiguous notes (a bar or more; exact at two bars). A truncation artefact at the
  window's edge (another voice's pedal chain cut short, its literal repeat lost, a 2nd that "ends the line") is the
  same in both reads and cancels; the beat grid is phased on the piece's bar lines (`beat_onsets_in_range`), so a
  window starting mid-bar moves no strong beat; faults are keyed by voice index and absolute onset; `check_piece`
  asserts nothing about continuity or a first note at zero. The window is fixed at two bars and never shrunk.
  `veto_faults` stays whole-surface (free on the sinfonia: no vetoed pair, no reach body; measured on the fugue4
  composes and windowed on the same notes if it shows). The final gates (`_gate_woven`, `_gate_walked`) still read
  the whole surface once. The docstrings C3 falsifies move with it in the same commit: `weave_gate.standing_faults`
  ("a whole-surface EDIT") and `weave_rest_pass`'s module docstring. The weaver's own demud and block gate
  (`weaver._demud`, `weaver_search._window_faults`) are the same pattern and are NOT touched here (the weave lane's).
- **Not proposed: skipping the march clips the walk will replace.** Not byte-identical -- each clip is judged on the
  surface as the earlier clips left it, so skipping a march clip can change a later kept clip's verdict (the kept clip
  was judged against a march the walk deletes either way) -- and after C3 a clip costs milliseconds, so there is
  nothing left to save.

**One cure that CORRECTS the search and is therefore not byte-identical, built second and gated on its own:**

- **C4 -- the reachable set tests N4 into the next seat.** `_figure_fits` takes the next seat's POSITION and refuses a
  figure whose last quaver reaches it by an unspelled interval or a repeat, exactly `hard_ok`'s join (the last half
  bar is unchanged: `hard_ok` tests no pair into the aim; the arrival there is a preference). The set becomes the
  relaxation the design states: every seat on any lawful walk is kept (a lawful transition witnesses its seat, by
  induction from the episode's end), and no seat is kept that no lawful figure reaches. What changes: the search no
  longer spends nodes walking into subtrees that cannot complete, so under the budget it reaches further. The
  argmax over the admissible set is unchanged; the budget-bound result can only improve by the search's own measure.
  **Its gate** (the twelve captures, old against new): every OK episode identical in digest, its nodes equal or fewer;
  every BEST episode's score equal or lower, never higher; no EMPTY or BUDGET episode that was OK or BEST; the movers
  counted and listed. A moved episode is a musical change: Bob blind on one composed piece a genre among the movers,
  BLOCKER refuses; his ear on the same. In the dead episode C4 refuses every one of the 101 plans at the set, one
  node each, and the episode is PLAN-EMPTY after about 600 memoised set computations instead of 319 s.

**The gate for C1, C2, C3 and C5 (the determinism proof, before any time is claimed; every identity below is a ONE-OFF
MEASUREMENT in `output/`, never a committed test -- E008's one carve-out is exclusive, and what is committed is the
falsifiable fixtures):** (1) `walk_run.py capture` of fugue4 and sinfonia C 1-6 on the OLD engine -- the build's base
commit, named in the dry-run output with the captures' sha; `capture` fixed to pass `walk_workers=1` (landing with
this section) and lighting the walk through the BRIEF as `timed_compose.py` does, never by editing the genre yaml;
(2) the DIFFERENTIAL, the instrument S8.13.19 used (`dry19_direct`): the new engine run in a dual-read mode over the
twelve captures computing, for EVERY candidate of EVERY `half_options` call, both the whole-line count and the suffix
count and asserting equality (C1), and for every `reachable` call both the memoised and the fresh verdict per figure
(C2) -- a digest identity alone could pass a count that differs only on a candidate the search never draws; (3)
`dryrun` old and new on the same twelve captures at 12 workers under the machine lock (one process per piece):
every episode's status, score, nodes and digest identical, the end-to-end smoke; (4) C3's dual read on the SAME
composes as (5): every `_clip` computes the whole-surface difference beside the windowed one and asserts equality,
wrapped by the instrumentation (`timed_compose.py`, which emits each clip's key and verdict); (5) the confirming
composes, FOUR by E012 -- two major, fugue4 C 1 and sinfonia C 2 (the slow ones), and two minor, fugue4 Am 1 and
sinfonia Am 1 (the minor path runs R23 on every complete episode and the leading tone in `checked`'s spelling,
which no C seed times) -- each dark old and new (`.note` byte-identical: C3 touches the dark path) and lit old and
new, timed; (6) `pytest tests/weave_walk_*_test.py tests/weave_rest_pass_veto_test.py` plus the new fixtures -- a
line where a circle, a turn and a bar-seat pair straddle a too-short suffix (the count MUST differ, proving the
reach; the chosen suffix MUST agree), a `prev_bass` three bars back whose pitch equals the first seat (GS1 at the
first half bar MUST count it), the nine-note shape above (a suffix of eight MUST lose the circle; the chosen suffix
MUST keep it), the critique's own counterexample -- a voice resting from bar 1 to inside the clipped
note's tail in bar 4, re-entering a fifth above the successor (the whole-stream parallels read MUST refuse the 1/8
clip and take the 1/16; a two-bar window of notes alone MUST accept the 1/8, proving the reach), a clip whose only
added fault is a parallel formed at the successor's attack across the opened rest (MUST be seen), a literal repeat
a clip completes three bars back (the whole-voice read MUST see it), an other-voice note three bars long whose
successor decides a masked resolution at a beat inside the clipped span (the neighbour rule MUST see it), C2's two
must-differ contexts above, a frame whose first-half-bar seats all fail the join (C5 MUST
return None with nothing cut and no node spent, and a frame with one lawful seat MUST enumerate), and for C4 the
dead episode's own shape (a seat whose only reaching figures leap more than an octave into the next seat MUST leave
the set; a seat with one spelled transition MUST stay). The dry run of twelve is a measurement (E012 exempts it)
and keeps its size.

**Registered prediction (C1, C2, C3, C5; the twelve captures and the four confirming composes, the same
instrumentation):** every chosen walk, every dark `.note` and every clip verdict identical (above). Per bucket, from
the profile's shares: `half_breaches` under a tenth of its cost per candidate (the suffix is a sixth of the line on a
9-bar episode, and the base is read once); what C1 does not touch -- `checked` with its re-spelling, `hard_ok`,
`estimate`, `_figure_notes`, the rank, `upper_plans` -- is about 46% of a node and stays, so a node in a 7-9-bar episode
lands at 45-60% of its cost (15-45 ms, was 34-75) and in a 2-3-bar episode at 60-80% (5-12 ms, was 7-15); the walk
buckets (647 + 522 s) under 650 s together; the rest pass under 25 s over the six (was 233); the PLAN-EMPTY attempt's
bar-19 episode under 60 s (was 319; its 600 set computations remain, memoised, until C4 refuses the 101 at the set,
and the plans' own cost -- `landings` and their checker reads, 5% -- is what is left). The per-node residual is
re-profiled after C1 before anything further is claimed of it. Per compose, by bucket arithmetic (the dark row after
C3 is today's dark minus nine tenths of its rest pass; the increment is what the WALK itself adds):

| seconds | f C 1 | f C 2 | f C 3 | s C 1 | s C 2 | s C 3 |
|---|---|---|---|---|---|---|
| lit now | 864 | 160 | 73 | 76 | 429 | 355 |
| lit, predicted after C1, C2, C3, C5 | ~360 | ~95 | ~45 | ~60 | ~280 | ~170 |
| dark now | 92 | 107 | 35 | 55 | 245 | 109 |
| dark, predicted after C3 | ~72 | ~76 | ~25 | ~50 | ~188 | ~49 |
| the walk's own increment after the cures | ~290 | ~19 | ~20 | ~10 | ~92 | ~121 |
| of which the admission floor (refused weaves + plans), both rows | 181 | 20 | 3 | 33 | 144 | 10 |

The two minor confirming seeds (fugue4 Am 1, sinfonia Am 1) are not in the table: the only prediction this section
can register for them is the majors' ratio (lit after the cures within a half of lit before), and a minor-only cost
(R23 refusing complete episodes, the leading tone in the spelling) arriving as a surprise is a stop, not a number
to fold. So the byte-identical cures alone meet "tens of seconds" as a whole compose on two seeds of six (fugue4
C 3, sinfonia C 1) and as the walk's own increment on four. What remains is NOT search
waste: it is the admission floor (f C 1, s C 2), the budget times the episode count (s C 3: 16 episodes, 14 at the
budget; sixteen episodes at 600 nodes of 10 ms is two to three minutes whatever a node costs), and fugue4 C 1's
discarded walks (R16, three of the four, about 190 s of its increment). Those are the two questions. And one
structural fact on record: a walked piece's episodes are SERIAL by construction (each framed on the surface the
previous episode's splice left, the run memory carried forward), so no in-process parallelism recovers wall-clock
inside one compose without changing the frame. **Hard stops:** any digest, `.note` or clip verdict that moves under
C1, C2, C3 or C5, or any differential inequality (a cure proved unsound); `half_breaches` not under a tenth of its
per-candidate cost; a node in a 7-9-bar episode above 60% of its cost; a verify assertion; under C4, any OK episode
moved or any BEST score higher.

**THE LIGHTING QUESTION, in one line for his word:** the walk is lit on its own INCREMENT -- within his tens of
seconds on four seeds of six after the cures (19, 20, 10 s and sinfonia C 2's 92 s against a dark floor of 188 that
is plan fidelity's), not on fugue4 C 1 (R16, Q2) or sinfonia C 3 (the budget, Q1) -- or it stays dark until the
floor and Q1/Q2 fall; the floor being another lane's (S21, S28), the increment is this one's number.

**The two questions for his word -- each a MUSICAL change (the chosen walks move), each its own prediction, Bob
blind on one piece a genre, and his ear; none built with C1, C2, C3 or C5:**

- **Q1 -- what a node buys: the budget's size, its unit, or a principled stop.** Four options, each measured on the
  twelve-capture dry run before his word, and put to him as NUMBERS -- never a listen of two budgets side by side
  (E008; his 2026-09-19 ruling: he judges B alone):
  (a) **a budget of 300.** The table above is the trade: 46 of 71 BEST episodes keep their walk, 25 take one that is
  15 checker warnings (the dry18 mix: voice_crossing, voice_unison, metric_parallels, parallel_perfect) and 20
  preference breaches worse in all, none newly PLAN-EMPTY (1 at 50, 0 from 100 up: registered 0), the BEST episodes'
  time halves. The E011 screen passes by construction (25 of 71 episodes' walks move).
  (b) **plans in own-score order, the bound as the stop -- a complete rule with no number in it.** A plan's own score
  (its runs' and landing's) is a LOWER BOUND on any episode under it (costs and preferences only grow along a path),
  and `search_episode` already skips a plan scoring at or above the best; drawn best-first by partial score (a
  priority order over run prefixes, the landing last), the search ENDS the moment the next plan's score reaches the
  best complete episode's -- the exhaustive optimum, found sooner, with a sound termination and no budget to spend.
  Its cost is the enumeration: `runs_for` scores each bar's runs as drawn (59 s in sinfonia C 2) and a best-first
  order wants each bar's candidates scored before the first descends, so the order is paid up front per bar; under a
  budget it is still a different exploration, so a musical change wherever the budget binds.
  (c) **a plateau stop**, N nodes without an improvement: keeps his best-ranked semantics, is the one lever that scales
  with the episode count (sinfonia C 3's sixteen), and is a number.
  (d) **the node's unit** (was Q3): `search_episode` spends one node per upper plan drawn, refused by the reachable set
  or not; after C2 a refusal costs milliseconds, and after C4 more plans are refused there, correctly -- in the dead
  episode all 600 nodes go to plans that never walk, and in the reach-refused class (S8.13.16: 334 of 384 plans in
  fugue4 C 4 bar 6) the budget is spent on nothing walked. Charging only plans that WALK searches more plans in the
  same budget: a change to what a node COUNTS, not to what the search can find.
  **Prediction for the measurement** (the twelve captures, each option against the base): which episodes move, by
  name, with their score before and after; (a) moves at most the 25 of the table and none to PLAN-EMPTY; (b) and (d)
  move only BEST and BUDGET episodes and only to a lower score or from none to one; (c) moves BEST episodes only.
  Faults that must not appear: a checker ERROR, an episode losing its walk. Hard stops: a verify assertion; any OK
  episode moved by (b), (c) or (d); any episode newly PLAN-EMPTY. Then Bob blind on ONE piece a genre composed under
  the option he picks, judged fresh, delivered alone to `d:\downloads\serenda\`; a BLOCKER inside a moved episode
  refuses. The author's lean: (b) if its enumeration is affordable on the dry run, else (a).
- **Q2 -- the walk reads its HOME (R16 at the walk, as a preference).** R16 is his ruling over a drawn part's
  TIME-WEIGHTED BODY MEDIAN, hard at the body gate (`weave_realise`, `home_outliers`), and it stays exactly there.
  What the walk gets is a PREFERENCE in SPACING's own unit: **each SEAT outside the foundation's drawn home window**
  (`fr.plan.part_homes`; none where the formation draws no home) is one preference breach -- per seat, two a bar, as
  SPACING charges, so the two trade one for one at the half bar where the register is chosen, and neither out-votes
  the other by count; not per note (eight a bar would silence SPACING, and a bass whose quavers range past a tenth
  is Bach's), not hard (the window is a tenth wide), not a cost (a register preference is not a fault). Considered and
  rejected: charging the quantity R16 reads -- the running weighted median of the kept notes and the walk so far,
  one breach per half bar that leaves it outside -- is INERT at the half bar: four quavers cannot move a body median
  across a boundary, so every candidate of a half bar ties and the preference never chooses. **Registered: no
  weighting follows.** A seed R16 still refuses after this is a WALL (one attempt, abandon, record, way_of_working
  Hard stops), never a second unit a seat. **Prediction:** the walk's seats on fugue4 C 1-3 move into the window where
  SPACING and the aim allow (their episode median rises from 41-43 toward 47-54; today 63-69% of the walk's notes lie
  under it, so well over 2% move -- the screen passes by construction); fugue4 C 1's four R16 refusals fall to at
  most one (about 190 s of its increment); the run parts, the landings and every sinfonia episode byte-identical (no
  homes drawn; the runs are chosen before the walk). Faults that must not appear: a checker ERROR; a walk note at or
  above the lowest upper where none was (SPACING is still charged); an episode losing its walk. Hard stops: a verify
  assertion; the R16 refusals on fugue4 C 1 not falling to at most one; any OK episode gone to BUDGET; a sinfonia
  digest moving. Then Bob blind on one fugue4 piece, judged fresh, and his ear. Also measured, not proposed: the
  pre-walk necessary condition (the kept notes alone putting more than half the body's final weight outside the
  window) would have saved only attempt 6.
- **Q3 -- folded into Q1 (d).** One ruling on what a node buys.

**What this design does not reach** (stated, way_of_working "what the goal requires"): the admission floor -- 13-25
subjects drawn before one weaves in the slow seeds, each paying its plan (2.3 s) and its weave (3.6 s) -- is plan
fidelity's (`plan_fidelity_spec.md` S21, S28), and sinfonia C 2 cannot reach "tens of seconds" without it whatever the
walk does; and "more workers" is no answer -- the speculative substitute walk saves wall-clock, not CPU, and he judges
a single compose.

**Process.** Built in the `walk-time` worktree off master: C1, C2, C3 and C5 as one change with one gate (above),
then the confirming composes; C4 second, on its own gate; targeted tests only; each touched module measured with the
project's own counter (`workflow/tools/lawcheck/check_m008.py`) before the gate is trusted -- `half_options` is at
the 30-statement cap today and `weave_walk_half` at 71 of 80, so the candidate loop moves out (C1); the memo and the
pitch table are small modules of their own, never a statement over the cap. Measurement scripts beside the brief:
`_prompts/walk_time_tools/` (`timed_compose.py`, `prof_one_episode.py`, `cut_table.py`, `walk_register.py`,
`march_share.py`, `dead_start.py`, `probe_fits.py`).

**Critique round (2026-10-07; two critics, build and music/gate; 0 FATAL, 10 MAJOR, 10 MINOR -- every one folded above;
where this table and the text differ, the TEXT above rules, it is the fold):**

| # | sev | finding | fold |
|---|---|---|---|
| G1 | MAJOR | a digest identity can pass a count that differs on a candidate the search never draws | the per-candidate DIFFERENTIAL over the twelve captures is the instrument; the digests the smoke; every identity a one-off measurement, never a committed test (E008) |
| G2 | MAJOR | the confirming composes (six lit, twelve dark, all key C) breach E012 and time no minor seed | four confirming composes, two major two minor; the dry run of twelve is a measurement; the minor seeds registered as a ratio with a surprise as a stop |
| G3 | MAJOR | Q1 offered as a 300-versus-600 listen (E008; "he judges B alone") with no hard stops | Q1 is numbers, Bob fresh on one piece a genre, hard stops written |
| G4 | MAJOR | Q2's per-note breach generalises the ruling and out-votes SPACING by count (the knob path) | per SEAT, SPACING's own unit; the running-median variant examined and rejected as inert; "no weighting follows" registered |
| G5 | MAJOR | Q2 and Q3 carried no prediction, no faults-that-must-not-appear, no hard stops | written for each; Q3 folded into Q1 as the node's unit |
| G6 | MAJOR | the lighting decision had no number: no dark-after-C3 row, no increment | both rows added; the lighting question stated in one line |
| B1 | MAJOR | `half_options` is AT the M008 function cap; C1's base count has no room | the candidate loop moves out as `_candidates`; re-measured with the counter |
| B2 | MAJOR | C2 rested on an unmeasured cause (2% in the one profile) | the dead episode's profile landed: 51%; C2 gated on that class |
| B3 | MAJOR | the node hard stop ("under half") was tighter than the profile's own 46% residual | re-registered per bucket; the node a range; the residual re-profiled after C1 |
| B4 | MAJOR | no must-differ fixture for C2's hand-enumerated key | two fixtures and the key stated; the context built once per half bar |
| G7, B5, B6, B7, B8, B9, B10, B11, G8, G9 | MINOR | the pending profile; C1's rebased index and bar grid; C3's two bounded reads and docstrings; `veto_faults` whole-surface; the clip log's mechanism; 3 of 16 workers; the memo on the frozen frame; the baseline unpinned; a principled stop beside the budget; Q3 as the node's unit | each folded in place |

**Adversarial reads of the three byte-identity claims (the same round; one refuter each, told to refute):** C3's
two-bar window REFUTED with a concrete surface (D013's unbounded walk between a pair's consecutive simultaneities;
folded: the parallels read on the pair's whole streams by the checker's own predicate, the neighbours of every
windowed note included); C2 not refuted, three build details folded (the upper note's bar, monophony inherited,
the sharing overstated); C1 not refuted, its one weak point closed (the eight-note floor was one note short in a
shape only `hard_ok`'s join made unreachable; the suffix now always carries `prev_bass`, and the shape is a fixture).

**Build record -- change 1 (C1, C2, C3, C5), 2026-10-07: SOUND; two registered magnitudes MISSED -- a hard stop, held
for his word before the confirming composes.** Built in `walk-time` on the OLD engine `5cd335a05` (= master
`bf9ce6a20` plus this section). Where it lives: C1 `weave_walk_prefs.Base`/`base_of`, `weave_walk_half._candidates`;
C2 `weave_walk_memo.WalkMemo` (the frame's `memo`), `weave_walk_fits`, `weave_walk_reach._fits`, the `pitch_of`
table; C5 `weave_walk_start.lawful_starts`, `WalkSearch._starts`; C3 `weave_rest_window.clip_faults`. `prev_bass` is
kept in the suffix as a HEAD note (not by extending the cut back to it, which would read the whole line again); the
junction it makes lies at least two bars and eight notes before any new note, so its artefacts cancel -- the
differential is the proof. Every touched module under the M008 caps (`weave_walk_search` 77/80, `weave_walk_half`
76/80, `_halves` 29/30). Fixtures: `tests/weave_walk_prefs_suffix_test.py`, `weave_walk_fits_test.py`,
`weave_walk_start_test.py`, `weave_rest_window_test.py` (each must-differ / must-see fixture passes), with the walk and
rest-pass tests: 79 green.

- **The differential** (`_prompts/walk_time_tools/differential.py`, the twelve captures): 2,465,000 candidate counts
  (suffix against whole line) and 1,108,000 figure verdicts (memoised against fresh) -- **no inequality**.
- **The dry run** (old `gate/dry_old` against new `gate/dry_new`, 12 workers each): **104 of 104 episodes identical in
  status, score, nodes and digest**; 1,957 s -> 997 s (51%); fugue4 C 4 905 -> 321 s, sinfonia C 3 245 -> 137 s.
- **Node cost, new against old** (episodes of 100+ nodes): 2-3 bars median 78% (registered 60-80%: met); 4-6 bars
  75%; 7-9 bars median 59% (registered 45-60%) **but three of eight above 60%** (sinfonia C 2 bar 59 61%, sinfonia C 4
  bar 54 63%, **sinfonia C 4 bar 22 80%**) -- the registered hard stop fired.
- **`half_breaches` per candidate: 3.03 -> 0.85 ms (28%)**, registered under a tenth -- the second stop fired.

**What the two stops mean (diagnosis, profiled: sinfonia C 4 bar 22, old and new, `gate/prof/`).** Neither is a
soundness failure; both are the design's own arithmetic. (1) The suffix starts at the bar line two bars before the new
note's bar: two to three bars of quavers, 17-24 notes. On a 7-9-bar episode the walk so far averages 3.5-4.5 bars, so
the suffix is about HALF the line, not a sixth; read once instead of twice, a candidate costs about a quarter -- 28%
measured. A tenth was never in reach of a two-bar suffix (`gs3` also loops every half bar of the frame per call). (2)
The node's residual is NOT what C1 touches where the bound does not cut: in bar 22, 599 of 600 nodes reach the checker
(sinfonia C 2's profile, the design's source, read it on 833 of 6,237), and `checked` costs 55.6 s of the episode's 87 --
**41 s of it `unmoved`**, which re-spells the runs plus the WHOLE walk so far (`weave_alteration.sounded`, 68 ms a
call) on every node: the same O(walk) shape as C1's, one term further down. C1 halved `half_options` there (44 -> 22
s) exactly as built. So the long-episode node lands at 59-80% where the bound rarely cuts, and the re-spelling is the
next per-node cause (a candidate C6, not designed: the spelling of a half bar reads its slot's window, so the
re-spelled span is bounded the way C1's suffix is -- a claim to prove with its own differential).

**Not yet run (held at the stop):** the four confirming composes (fugue4 C 1, sinfonia C 2, fugue4 Am 1, sinfonia Am
1; dark and lit, old and new, timed; C3's dual clip read on the new), and C4. **His word (2026-10-07): "next cure"** --
C6 below, before the composes.

**C6 -- the spelling check answered where the walk is INERT, the full re-spell kept for the rest (byte-identical by
construction).** `weave_walk_step.unmoved` re-spells the episode's runs plus the whole walk so far on every node
(`weave_alteration.sounded` -> `grid_harmony_spelling.spell_lines`: per-line passes, then a fixpoint of cross-line
suppression whose witness search scans every line's notes for every raised note) -- 41 of sinfonia C 4 bar 22's 87 s.
It is O(episode) and worse whatever the walk's progress, because the runs are the WHOLE episode's. **Why the walk is
almost always inert there:** walk notes enter the speller already spelled (`weave_walk_seat.pitch_of` sounds each
position with its slot's raise), so to `spell_lines` every walk note reads as a natural it did not raise. Read pass by
pass:

- `spell_line` pass 1 raises a note whose INPUT pitch class is in its slot's `raised_natural_pcs` (a drawn walk note
  is that only where the station key's naturals and the slot's local key disagree); pass 2 raises a natural only
  before a note pass 1 raised. So if `spell_line` over the walk line alone returns it unchanged, no walk note is ever
  raised -- and suppression (it tests only raised notes) and `_revert_augmented_seconds` (only raised ones) never
  touch the walk line: it stays as drawn, and it is settled in every sweep.
- A run note moves from its runs-alone spelling only if the walk changes what a sweep reads. The only read that
  crosses lines is `_sounds_natural`: a note of ANOTHER line sounding, in the same slot (`slot.start`), the run note's
  INPUT pitch class in its natural form (`out == input`). An inert walk note always reads natural, so it is a WITNESS
  iff (its slot's start, its pitch class) is (the slot's start, the input pitch class) of a run note that is RAISED at
  that sweep. Raises only ever revert (suppression and the revert set `out` back to the input), so every run note
  ever tested is in RAISED0 -- the run notes `spell_line`'s two passes raise over each run line alone. **If no walk
  note matches a RAISED0 key, the walk witnesses nothing in any sweep**, every run line's sequence of mutations is the
  runs-alone sequence (the extra line contributes no change and no witness; line order is irrelevant when it does
  neither), and the fixpoint ends with every run note as the runs alone sound it.

So `inert` -- (1) `spell_line` over the walk line is the identity, and (2) no walk note's (slot start, pitch class) lies
in RAISED0 -- IMPLIES `unmoved` is True. C6: `checked` reads `inert(...) or unmoved(...)`: inert answers True at the
cost of one per-line pass over the walk and a set lookup a note; anything else computes exactly today's `unmoved`. A
sufficient condition with the exact fallback cannot change a verdict; RAISED0 is a pure function of the plan's runs,
computed once per plan (`WalkSearch.walk`). Not touched: `compose_episode`'s verify (once an episode, the full
re-spell) and the backjump's prefix check (`spell=False`, it never re-spells).

**Its instrument:** the differential gains a third dual read -- for every `checked` call, `inert or unmoved` against
`unmoved` alone, equality asserted, and the inert share counted; then the dry run against `gate/dry_old` (digests,
scores, nodes identical). **Fixtures** (`tests/weave_walk_spell_test.py`): a walk note sounding the natural pitch class
of a raised run note in its slot MUST NOT be inert (and `unmoved` there MUST be False -- the witness is real); the same
pitch class one slot later MUST be inert; a walk note whose drawn pitch class the slot raises (a station-key /
local-key disagreement) MUST NOT be inert.

**Registered prediction (C6 on top of C1, C2, C3, C5):** every digest identical; the inert share of `checked` calls
above 95% on the twelve captures (the fallback is the exception: a slot whose local key's raises the station key does
not share); `unmoved` in sinfonia C 4 bar 22 from 41 s to under 3 s (profiled), so the episode at about half its old
cost or less; a node in a 7-9-bar episode at 40-55% of its OLD cost in the dry run (was 43-80% after C1); the dry run
total under 900 s (1,957 old, 997 after change 1). **Hard stops:** any differential inequality or moved digest; the
inert share under 80% (the premise -- walk notes enter already spelled -- would be wrong).

**C6 critique (one adversarial reader, told to refute): NOT REFUTED** -- the walk is its own line (the foundation's
voice; run parts and landers exclude it), never mutates, never witnesses; line order and the first sweep's own-line
read change nothing. Folded: a guard on the grid and an assert that no two run notes share a part and an onset
(`unmoved` keys them so), both in `raised_runs`. Built as `weave_walk_spell` (`raised_runs`, `inert`, each walk
note's verdict read from the engine's `spell_line` over the note and its next, memoised as `WalkMemo.spelt` -- a pair
can over-report a raise, never hide one); `checked`/`scored` take `raised`, `WalkSearch.walk` computes it per plan.

**Build record -- C6 and the confirming composes (2026-10-07).**

- **Differential (C1, C2 and C6, the twelve captures):** 7,382 `checked` calls read both ways -- no inequality --
  **7,380 of them inert (99.97%)**; the C1/C2 reads again equal. Dry run against `gate/dry_old`: **104 of 104
  identical**; 1,957 s -> **944 s** (registered under 900: MISSED by 5%). Node cost against OLD: 2-3 bars median 75%,
  4-6 bars 69%, **7-9 bars median 49% (39-59%)** -- registered 40-55%, met, none above 60%. Sinfonia C 4 bar 22
  (profiled): `unmoved` 41 s -> 0.1 s (registered under 3 s: met); the episode 110 -> 87 (C1) -> 47 s.
- **The dead episode** (fugue4 C 1 attempt 7 bar 19, unprofiled): 319 -> **102 s**, still BUDGET -- registered under
  60 s: MISSED. Profiled (`gate/prof/f1_a7_bar19_new.prof`): the 101 dead walks still rank their candidates
  (`half_options` 606 calls, 140 s of 340 profiled) because their seats' JOINS are lawful -- C5 does not reach them;
  they die on figures that leap unspelled into the next seat, which is C4's defect, not the join -- and the 701
  reachable sets still cost 170 ms each (119 s): every plan's landing changes the landing bar's context, so C2's memo
  shares only the earlier half bars. The design's "C5 is the 101 walks" was wrong; C4 is.
- **The four confirming composes** (`gate/compose/`, old `5cd335a05` against the new tree, side by side): **every
  `.note` byte-identical, dark and lit, 0 errors**. Seconds, old -> new:

| | fugue4 C 1 | sinfonia C 2 | fugue4 Am 1 | sinfonia Am 1 |
|---|---|---|---|---|
| lit | 861 -> **536** | 437 -> **319** | 86 -> **65** | 95 -> **84** |
| dark | 103 -> 88 | 255 -> 220 | 33 -> 26 | 19 -> 17 |
| the walk (lit's walk bucket) | 573 -> 286 | 179 -> 97 | 53 -> 39 | 29 -> 22 |
| rest pass (lit) | 70 -> 30 | 65 -> 28 | 11 -> 4 | 8 -> 5 |
| refused weaves + plans (lit) | 197 -> 200 | 163 -> 164 | 13 -> 13 | 42 -> 42 |

  Against the registered table: fugue4 C 1 lit 536 (~360 predicted), sinfonia C 2 319 (~280), dark 88 and 220 (~72,
  ~188) -- MISSED, because the rest pass fell to about 42% where a tenth was registered (the windowed read keeps the
  clipped voice's WHOLE stream in `check_piece`, and a stream is a third of the piece), and the dead episode stayed
  at 102 s. The minor seeds follow the majors' ratio (76% and 88% against 62% and 73%) with nothing minor-only:
  sinfonia Am 1's time is its 17 drawn subjects' weaves and plans, not the walk.
- **C3's dual read** (the same eight composes on the new tree, every `_clip` judged windowed AND whole-surface by the
  old code, `timed_compose.py --dual-clip`): **1,076 clip verdicts, every one equal**, and every `.note` identical to
  the timed run's.

**Verdict on change 1 + C6: SOUND and released** (no note moves, so E011 and Bob have nothing to judge: every chosen
walk, every dark and lit `.note` and every clip verdict is the old engine's). The walk's own time roughly halves (the
increment, lit minus dark: fugue4 C 1 758 -> 448 s, sinfonia C 2 182 -> 99, fugue4 Am 1 54 -> 39, sinfonia Am 1 76
-> 67). His "tens of seconds" is met as an increment on the two minor seeds and as a whole compose on none of the
four: what remains is fugue4 C 1's discarded walks (R16, Q2, and the dead episode, C4), the budget (Q1), the rest pass
at 42%, and the admission floor (another lane's). C4 next, on its own gate.

**Build record -- C4 (2026-10-07): sound, and it moved NOTHING -- a surprise, diagnosed.** `_figure_fits` takes the
next seat's position and refuses a figure whose last quaver reaches it unspelled or by a repeat (fixtures:
`tests/weave_walk_reach_join_test.py`). Its gate (dry run against C6's, `--correction`): **104 of 104 episodes
identical** (no mover: nothing for Bob), 944 -> 950 s. The dead episode stays BUDGET, 102 -> 90 s, with the SAME
shape: 101 walks, 606 `half_options`, zero nodes (probe `probe_start.py`, the first 40 plans: the set's first-half
seats now include three whose joins are lawful -- 18, 20, 27 -- and every candidate still dies: 16,954 at a join or N4,
4,536 at the treatment). **Why the prediction was wrong:** for a (seat, figure, next seat) the set certifies (C4), what
`hard_ok` still reads that the set does not is the HISTORY at the first half bar -- the joins from the foundation's
last note through the lead-in into the seat (C5 reads them) AND THE TREATMENT of that note and of the lead-in against
the uppers (nobody reads it before the candidates are ranked). Those depend on the start and the plan, never on the
figure.

**C5b -- a start is lawful only where its history is treated (byte-identical by construction).** At the first walking
half bar `hard_ok`'s treatment window is the whole line (`line[-max(6, len(new) + 1):]` with `bass` = the one note
before the walk), and `_treated` of that note and of each lead-in note reads only its neighbours in the line --
which, for every note before the seat, are the note before, the lead-in and the seat: never the figure. So a start
whose earlier notes are untreated against the plan's uppers fails `hard_ok` under every figure and yields no
candidate; `lawful_starts` also takes the uppers and drops it, per plan (`WalkSearch.walk` resets the cache). The
seat's own treatment reads the figure's second note and stays with the candidates. **Prediction:** every digest
identical; the dead episode's 101 walks and their prefix checks rank nothing (`half_options` calls there near zero),
the episode under 50 s; fugue4 C 4 (332 s, the slowest piece) faster if its dead class is this one. **Instrument:**
the dry run's identity, and a differential that, for every start C5b drops and C5 kept, runs `half_options` and
asserts it yields nothing.

**Build record -- C5b (2026-10-07): SOUND, and the largest single gain.** `weave_walk_start._opens`
(`weave_walk_against.treated_before`), `lawful_starts` taking the plan's uppers, `WalkSearch` resetting its start cache
per plan; fixture `check_a_lead_in_dissonant_on_the_beat_drops_its_start`. **Differential:** 2,649 starts C5b drops
that C5 kept, each run through `half_options` against EVERY next seat (a superset of the search's) -- **none yields a
candidate**; with it the C1/C2/C6 reads all equal again. **Dry run: 104 of 104 identical; 1,957 (old) -> 950 (C4) ->
710 s**; fugue4 C 4 905 -> **122 s**, fugue4 C 2 100 -> 40 s; long-episode nodes 49% (39-58%). **The dead episode:
319 -> 45 s** (registered under 50: met), still out of budget with no walk -- its subject is refused in 45 s, not
5 minutes. **The four confirming composes, lit, recomposed** (`gate/compose/c5b_lit/`): every `.note` identical to
C6's, 0 errors; fugue4 C 1 **462 s** (861 old), sinfonia C 2 **299** (437), fugue4 Am 1 **59** (86), sinfonia Am 1
**78** (95). C4 moved no episode on the captures and no note in the composes: nothing for Bob.

**Where the time stands, and what is his.** fugue4 C 1 lit: 462 s, of which about 200 s is the admission floor (21
refused weaves and their plans, plan fidelity's lane) and most of the walk is still discarded on R16 (three of four
walked subjects, Q2). sinfonia C 2: 299 s, of which 164 s is the admission floor and about 95 s the walk, 10 of 12
episodes spending the whole budget (Q1). The two minor seeds: 59 and 78 s whole, the walk's increment 33 and 61 s.
His "tens of seconds" is not met by any of the four as a whole compose; the byte-identical work in reach of this lane
is done, and the rest is Q1, Q2 and the floor.

**C3b -- `literal_repeat` read on the clipped voice's line alone, the clipped voice windowed like the rest
(byte-identical by construction; 2026-10-07).** The rest pass stood at 42% because the clipped voice rode WHOLE inside
the windowed `check_piece` -- for `literal_repeat` alone, the one kind that reads three copies of a cell in one voice.
That kind has one producer (`checker.piece_checker_repetition._check_literal_repeats`, `open_strings` None at the
gate, as `check_piece` passes it there) and it reads each voice's line on its own (`find_loops` per voice), so it is
read over the clipped voice's line (`theory.voice_line.voice_lines`, `check_piece`'s own reading) and discarded from
the window, and the clipped voice is windowed like every other part (its own notes' reaches are the other kinds' --
C3's argument, unchanged). **Proof:** C3's dual read over the same eight composes -- 1,076 clip verdicts, every one
equal, every `.note` unchanged; the fixtures (the repeat three bars back among them) green. **The final table**
(`gate/final/`: the old engine `5cd335a05` against the full new tree, sixteen composes side by side, every `.note`
identical, 0 errors):

| seconds, old -> new | fugue4 C 1 | sinfonia C 2 | fugue4 Am 1 | sinfonia Am 1 |
|---|---|---|---|---|
| lit (the walk on) | 852 -> **468** | 429 -> **301** | 83 -> **61** | 92 -> **80** |
| dark | 98 -> 80 | 246 -> 199 | 31 -> 23 | 18 -> 16 |
| the walk's bucket | 570 -> 233 | 178 -> 99 | 51 -> 38 | 27 -> 21 |
| the rest pass (lit) | 70 -> 18 | 64 -> 14 | 10 -> 3 | 8 -> 3 |
| refused weaves + plans (lit) | 192 -> 196 | 158 -> 158 | 13 -> 13 | 41 -> 41 |

**Where it ends for this lane.** Every remaining second is either the admission floor (fugue4 C 1: 21 refused
subjects, about 200 s; sinfonia C 2: 24, about 160 s -- plan fidelity's), R16 discarding walked subjects (fugue4 C 1:
three of four, Q2), or the budget spent in full (Q1). The walk stays DARK until he rules on Q1, Q2 and the lighting
line; the four composes' lit times are the numbers for that ruling.

**Q1 (a) measured after the cures, for his word** (the twelve captures, `walk_run.py dryrun --budget`, against the
600-node run `gate/dry_c5b`; `_prompts/walk_time_tools/q1_budget.py`; a measurement, nothing built):

| budget | same walk | another walk (all twelve pieces: extra cost units = checker warnings, extra preference breaches) | without a walk | dry run seconds |
|---|---|---|---|---|
| 600 (today) | 104 | -- | 0 | 710 |
| 300 | 71 | 33 (+12 warnings, +30 breaches) | 0 | 468 |
| 150 | 51 | 53 (+31 warnings, +57 breaches) | 0 | 350 |

Options (b)-(d) need code and are not measured; each is stated above with its prediction.


### 8.14 The walking-bass episode by CONSTRUCTION -- two exact dynamic programs and one verification (2026-10-07, his "take a step back. the algorithm is inappropriate and faulty. rethink from scratch a deterministic solution")

**Verdict.** S8.13's engine is a budgeted search: thousands of upper plans (runs, then a landing) enumerated in rank
order, blind to the walk, and under each a branch-and-bound walk that calls the piece checker per node, stopped after
600 nodes. Its answer is "the best found in 600 nodes of that order" -- change the number and 33 of 104 episodes change
(S8.13.20 Q1 (a)). It is replaced by a CONSTRUCTION whose answer is a stated objective's optimum, in bounded
polynomial time, with no budget (revision B, after critique round 1, 8.14.8): (0) each bar's run nodes and their
walk-blind facts, (1) the WALK by an exact dynamic program over half-bar contents that knows, per bar, exactly which
runs it admits and the cheapest cost they can carry, (2) the UPPER PARTS (runs and the thinned landing) by an exact
dynamic program over bars with the walk fixed, never empty, (3) ONE verification by the piece checker, which asserts. The musical contract --
the texture S8.13 built and his ear approved (S8.13.14, S8.13.19), his rulings on what is hard, a cost and a
preference (S8.13.17) -- is kept; only the way the notes are chosen changes.

#### 8.14.1 What is faulty in S8.13's algorithm (each measured in S8.13.16-S8.13.20)

| fault | measured |
|---|---|
| F1 **A global black-box evaluator in the inner loop.** Every walk node runs `check_piece` on a window plus a re-spelling; the order uses estimates, the truth is read lazily. | a node 7-75 ms; the cures C1-C6 removed the re-counting, not the design |
| F2 **An anytime search: the answer is whatever the budget reached.** | 71 of 87 episodes spend the whole budget; at 300 nodes 33 of 104 episodes take another walk |
| F3 **The wrong order of composition for the search: the wide side first.** Runs (about 580 a bar) are enumerated before and blind to the walk, whose lawful space is narrow; a plan's walk is discovered dead only by searching it. | dead episodes: 600 plans tried, none walks (fugue4 C 1 bar 19, fugue4 C 4 bar 10) |
| F4 **Laws applied after generation, by different readers.** The reachable set, `hard_ok` and the spelling check disagreed (C4, C5, C5b, C6 were each such a disagreement). | 30 of 380 half bars hold no lawful walk content under the engine's first plan |
| F5 **Work refused after it is done.** R16 and PLAN-EMPTY discard whole walked subjects. | fugue4 C 1: 522 of 864 s discarded |
| F6 **No stated objective.** "Lexicographic (cost, preferences, rank), costs from the checker, ordered by estimate, time-lexicographic rank, within 600 nodes" has no closed form; two runs of the same episode under different budgets disagree. | Q1 table |

#### 8.14.2 The contract kept (from S8.13 and his rulings; nothing here is new music)

- **Texture.** The foundation WALKS (seats on the plan's chord root or third, Bach's mined four-quaver figures in his
  order, a lead-in from its own last note, a breath before its own entry, an arrival into the aim). Two parts play
  RUNS of the certified complex (a half-bar window of two lines, prime or inverted, at a level, two laps a bar, the next
  bar's run kin to this one, memory by cell, no literal repeat); fugue4's third upper part rests. The LANDING THINS: one
  run part rests, the other lands (the last run's first-beat cell sequenced over three beats, a crotchet approach tone).
- **HARD** (his rulings; never traded): every checker ERROR kind (`range`, `literal_repeat`; a cadence-scoped kind
  inside an interior cadence's span); N4 (a step or a consonant leap within an octave as spelled, nothing repeated);
  the seat on the root or third; beat consonance and passing treatment of the walk against the uppers' chord tones (the
  landing's untreated tones judged as chord tones, S8.13.19); the compass; the spelling moves no note (R3); his R23 (a
  minor dominant sounds its leading tone); playability (the veto's reach).
- **COSTS** (one unit each): checker WARNING kinds; R7 (a run note on a beat off the harmony); Bob's doubled leading
  tone. **PREFERENCES** (one unit each, below every cost): N1, N2, the circle, R6, GS1-GS4, the arrival into the aim,
  SPACING (against the real walk; ROOM, its stand-in, is deleted -- 8.14.8 X9). N3 stays deleted, N5 dropped.

#### 8.14.3 The construction (revision B -- critique round 1's two FATALs folded, 8.14.8)

**The order: the walk first, told which runs it can stand under.** The foundation is told the chords and walks the
plan's roots; its lawful space is the NARROW one (a median 224 contents a half bar, 30 dead half bars in 380), the runs'
the WIDE one (a median 580 a bar). Revision A chose the walk blind to the runs and was refuted (X1, X2): a walk can
leave a bar no lawful run, and it is chosen on its preferences without the costs it forces on the uppers. Revision B
keeps the order and gives the walk two exact facts about each bar's runs, computed BEFORE it: which runs each content
admits under the hard laws (a BITSET), and the cheapest cost an admitted run can carry (a LOWER BOUND). Every hard law
that reads the walk and a run together reads one bar only, so the uppers' pass can never be empty.

**Pass 0 -- each bar's run NODES, before the walk.** A node of lapped bar u is a run (window x ordered line pair x prime
or inverted x level 0..6) at EVERY seat octave per run part whose placement fits the part's compass -- not the two nearest
the previous run's last pitch (X3: the join is a pairwise rank) -- the first run part's line above the second's (as
built), no literal repeat of the piece's memory (as built). A node of the LANDING bar is a lander (either run part; the
entering part only under a `beat` rest, then without its approach tone), a first-beat CELL (window x line x prime or
inverted) sequenced over three beats at a level in the plan's direction (as built), a seat octave and an approach tone
(as built) -- the cell free, its kin to the last run (the cell S8.13.4 shrinks) a pairwise RANK (X3: a landing tied to
its parent run makes the last two bars one joint choice). Per node, once and walk-blind: its notes as the plan spells
them alone (`heard`); its WALK-INDEPENDENT COST -- R7 on every beat (the last beat's resolution assumed: it reads the
next node, pass 2), and the faults between its two run parts inside the bar by the checker's own pair predicates
(`find_pair_parallels`, beat octaves, metric parallels; crossing and unison) -- the nodes of a bar numbered in order of
that cost, so the cheapest admitted node is the LOWEST SET BIT of a bitset; and its treatment keys (below).

**The bitsets (exact, bar-local).** Treatment (`weave_walk_against._treated`) reads a walk note, its walk neighbours and
the upper note each run part sounds at its onset (and, in the landing bar, that upper note's own neighbours in its
line). A walk content fixes its notes and their neighbours (its seat, its connector quavers, its arrival); a node fixes
its upper notes. So for every onset t of the bar and every walk pitch p, whether p is lawful at t (on the beat; or off
the beat and not passing by step) is a function of the node alone: `admit[t][p, constrained]`, a bitset over the bar's
nodes, built once per bar. A content's bitset is the AND over its notes; a bar's lawful nodes under a walk are the AND
of its contents' bitsets (two half bars; the first walking half bar's lead-in reaches the bar before). Three more hard
laws join the AND, each per slot: his R23 (a node attacking a minor dominant's natural leading-tone degree and not its
raise is admitted only under a content that sounds the raise -- the walk is built raised, `pitch_of`), the spelling's
witness (S8.13.20 C6: a node whose per-line raise at (slot, pitch class) a walk note there would witness is refused
under it), and the spelling across the bar line, made bar-local PESSIMISTICALLY: a run part's LAST note in a node is
the one note a later node can re-spell (`spell_line` pass 1 reads the note and its next; pass 2 raises a natural before
a raised next), so a node is admitted only where BOTH its last notes' spellings (as drawn, and raised or lowered where
the slot's raise or the ascending sixth allows) pass. The landing's untreated tones (S8.13.19) read the lander's
previous note, in the last run: a landing tone is judged LEAPT INTO wherever its previous could be, so the landing
bitset is the same under every last run (pessimistic, sound).

**Pass 1 -- the walk, an exact Viterbi over half bars.** A CONTENT of walking half bar k is (seat, figure, next seat,
the lead-in at the first walking half bar; S8.14.2), existing only if every walk-only hard law holds (compass, N4
inside the figure, into the next seat and from the foundation's own last note, the seat's member, the figure never
repeating the aim, the walk inert in the spelling -- C6's per-note verdict, a pair law -- and no LITERAL REPEAT the
transition completes: a three-note cell three times inside two contents, or a half bar the third time in a row, a state
bit; X7(e)). A transition joins contents whose seats agree and, inside a bar, whose bitsets meet (AND not empty). The
state is (content, the spread laws' running summary -- per law the half bar's events, the bar's so far -- and the
literal-repeat bit): the per-bar counts are the only laws reaching past two contents (X7(a), 8.14.4). The objective is
lexicographic (8.14.4): COST -- each bar's LOWER BOUND, the walk-independent cost of the cheapest admitted node, raised
by one where no admitted node is CLEAN (no upper note at or below the walk at any of the bar's walk onsets, so a node
neither crossing nor sounding a unison with it; `clean[t][p]`, a second bitset family) -- plus the walk's own costs
against the fixed context (the planned material sounding into the episode: the checker read on the content); then the
walk's PREFERENCES; then its RANK. PLAN-EMPTY is proved where no walk exists, in milliseconds.

**Pass 2 -- the uppers, an exact Viterbi over bars, the walk fixed.** Each bar's nodes are its lawful set under the
walk (non-empty by construction). Unary per node: the checker's faults the node adds to the walk's bar and the fixed
context (every WARNING kind priced, read on the bar it lies in: the bar before the episode with bar 0, the next span's
first bar with the landing; one checker read a node, X5), R7, Bob's doubled leading tone, SPACING (each walk seat
less than a fourth below the node's lowest upper note: ROOM is deleted, X9 -- it stood in for a walk not yet known),
the run rank (memory: NEW before RETURN, read from the memory before the episode, unary -- X13; material, prime first,
complement with the bass, the planned band). Pairwise across each bar line: the parallels, beat octaves and metric
parallels by the checker's pure pitch predicates on the exact keys -- per voice pair its LAST vertical, per part the
notes sounding at the last beat and the last subdivision point, each as spelled, against the next node's first (X4);
the metric kind drops what the other two report, as the checker does; R7 on the last beat's resolution; and the rank's
kin (continue, exchange, inversion; the landing's cell kin to the last run) and join (each part's leap from its last
note into the next node). Exact optimum of the uppers given the walk.

**Verify once.** The finished episode is read once by the piece checker with both neighbours (S8.13.5): a HARD fault, or
a note the engine's spelling moves, ASSERTS -- every hard law is a construction law of one pass, so it is a construction
defect (X11). The costs are traced; the trace gives the objective vector.

**What is exact and what is not** (X1's last sentence). Pass 1 is the exact optimum of ITS objective, in which the
uppers enter as their exact feasibility and a lower bound of their cost; pass 2 is the exact optimum of the uppers given
the walk. The pair is not the joint optimum of the whole episode: a joint DP over (run node, walk content) is about
580 x 11,360 states a bar -- out of reach in Python. If the gate's traced costs exceed S8.13.20's, the registered next
step is the ALTERNATION (re-solve the walk against the fixed uppers, then the uppers, while the verified objective
falls: monotone, finite, no number) -- not built in this stage.

**What is gone.** The node budget, the upper-plan enumeration, the reachable set, the backjump, the failure memo, the
lazy checker reads, the estimate-ordered candidates, ROOM: replaced, not patched. N5 (the widest span over four half
bars, a last tie-break reading sixteen notes) is DROPPED (X7(c)).

#### 8.14.4 The objective, term by term (lexicographic over per-term SUMS: COST, then PREFERENCE, then each RANK term)

| term | kind | pass | reach (what it reads) |
|---|---|---|---|
| compass, N4, seat member, no repeat of the aim, the walk inert in the spelling, no literal triple | HARD | 1 | the content (and the previous one; the history at the first half bar; a state bit) |
| treatment, R23, the spelling witness and the bar line's spelling (pessimistic), the landing's untreated tones (pessimistic) | HARD | 0+1 | the bitsets: a node and the contents of its bar |
| each bar's lower bound (cheapest admitted node's walk-independent cost; +1 where none is clean) | COST | 1 | the bar's two contents (the AND) |
| the walk against the planned material sounding into the episode | COST | 1 | the content, the checker read |
| N1 turns, the circle, GS4 octave leaps -- each "at most one a bar, none in consecutive half bars" | PREF | 1 | the transition plus the running summary in the state |
| N2, GS1, R6, GS2, GS3, the arrival into the aim | PREF | 1 | two consecutive contents (GS2: the bar seats a bar apart are a content's seat and its successor's arrival) |
| lapped (the second half bar's figure the first's), the seat table's member, the seat moving with the root, the register line, a family unlike the previous, Bach's figure order | RANK | 1 | the content and the previous one; the register line from the foundation's last pitch to its aim |
| the node's faults with the walk's bar and the context (every WARNING kind), R7, the doubled leading tone | COST | 2 | the node, the walk's bar (one checker read) |
| parallels / beat octaves / metric parallels across the bar line; R7's last-beat resolution | COST | 2 | consecutive nodes, by the exact keys of X4 |
| SPACING (a walk seat a fourth below the node's lowest upper note) | PREF | 2 | the node, the walk |
| AUTHORED (2026-10-08, toccata_implement.md S4c items 2 and 5: a plain second lap where the plan varies it; a run other than the planned return's), first of the pass-2 ranks; 0 wherever the plan asks neither, so every other genre's order is unchanged | RANK | 2 | the node, the plan's laps and return, the memory's runs per episode |
| memory, material, prime first, complement, band; kin, join, the landing's kin | RANK | 2 | the node; kin and join pairwise |
| a fault whose reading crosses a bar line otherwise (an exposed second resolved in the next bar, a cross relation across it, a fusion run) | traced | verify | the whole episode |

**Rank is a vector of per-term sums, compared lexicographically** (X8): additive per term, so Viterbi is exact, with no
weight between terms in different units. What is lost is S8.13's TIME-lexicographic order (an earlier half bar
dominating a later one): the one deliberate change of taste. Ties break by the enumeration order (contents: seat
member, seat upward, next seat, Bach's figure order, lead-in from above first; nodes: their cost order, then their
spec), the first minimum kept (X12).

#### 8.14.5 Size and time (measured on the twelve captures and re-registered after X6)

Measured: a checker read of one node with the walk's bar, 1.3-2 ms (28-48 notes, `checker_speed.py`); a node's
spelling 0.3 ms. Pass 0: about 1,000 nodes a bar with every seat octave (580 with two), each spelled and priced by pure
pair predicates (well under 1 ms) -- about 0.5-1 s a bar, shared by octave transposition where the spelling allows.
The bitsets: per onset and walk pitch, one pass over the nodes (8 onsets x 24 pitches x 1,000 nodes a bar). Pass 1: a
median 11,360 seat-consistent transitions a half bar (max 142,441), each a few dozen integer operations on a ten-note
window, the AND and the lowest set bit; the summaries multiply the states by a small factor. Pass 2: one checker read
per ADMITTED node (a fraction of the bar's) and the bar-line keys grouped. Re-registered: a median episode 2-6 s, the
longest (11 bars) under 30 s; the twelve-capture dry run under 600 s (S8.13.20 after every cure: 710 s) -- the time win
is no longer the point; the deterministic answer is.

#### 8.14.6 Registered prediction (before code)

- **Determinism:** the same inputs give the same episode; no number in the engine changes which episode is chosen.
- **Coverage:** every episode of the twelve captures returns a walk except where pass 1 proves none exists; pass 2 is
  never empty (asserted); the verify never asserts.
- **Time:** the twelve-capture dry run under 600 s; no episode over 60 s.
- **Music:** every walk differs from S8.13's (the objective differs) -- so the gate is musical: 0 checker ERRORS in
  every composed piece; the costs the verify traces per episode at or under S8.13.20's (total over the twelve; the
  gate's own run `gate/dry_c5b`); Bob blind on one piece a genre, a BLOCKER refuses; the pieces to
  `d:\downloads\serenda\` for his ear. R16 refusals on fugue4 C 1 reported (the register is now the walk's own line, not
  a fourth under the uppers' ROOM).
- **Hard stops:** a verify assertion; an empty pass 2; any episode slower than 60 s; a BLOCKER Bob names that the new
  engine introduced; the traced costs above S8.13.20's in total (then the alternation, 8.14.3, is the next stage).

#### 8.14.7 Build (additive until it passes)

New modules beside the old (`weave_ep_*`: contents, the preference events, the walk DP, nodes, the landing nodes, the
bitsets, the uppers DP, verify), `weave_walk_fill` choosing the engine by one module constant during the gate; the old
engine deleted in the same change that switches the constant for good, once the gate passes. Fixtures: each hard law
refuses its must-reject content or node; the walk DP's optimum on the synthetic frame (`tests/weave_walk_fixture.py`)
equals exhaustive enumeration over its walks, and its preference sum equals `weave_walk_prefs.breaches` over the whole
line for every walk enumerated; a bitset admits exactly the nodes `treated_ok` admits. M008 caps per module. The trace
states each episode's objective vector.

#### 8.14.8 Critique round 1 (2026-10-07; one critic, build and music; 2 FATAL, 7 MAJOR, 4 MINOR -- folded above)

| # | sev | finding | fold |
|---|---|---|---|
| X1 | FATAL | pass 1 ranks the walk's preferences above the costs it forces on the uppers (a walk D on a beat under C refuses every upper chord tone there; only non-chord tones survive, each an R7 cost): "exact optimum" was false | pass 1's COST carries each bar's exact LOWER BOUND (the cheapest admitted node, +1 where none is clean); what is exact is stated |
| X2 | FATAL | "the wide side always has room" unmeasured; a pass-2 failure is a conflict of several walk choices, so forbid-and-resolve is unsound or a search | the BITSETS: treatment, R23, witness, the bar line's spelling and the landing's tones made bar-local (two pessimistically), so pass 2 is non-empty by construction; the learned-constraint loop is deleted |
| X3 | MAJOR | a node is not a fixed set: seats follow the last pitch, landings the last run, spelling crosses the bar line; `inert` is sufficient only | every compass seat a node, the join a pairwise rank; the landing cell free, its kin a rank; the bar line's spelling pessimistic; `inert` IS the walk's law (S8.13.20: 99.97% of reads), the verify still asserts `unmoved` |
| X4 | MAJOR | the bar line's terms need each pair's last vertical, the last beat and subdivision, as spelled; metric parallels drop what D013/W4 report | the exact keys, the pure predicates, the checker's subtraction |
| X5 | MAJOR | tracing contradicts "i want them to all be costs" | every WARNING kind priced on the bar it lies in (one checker read a node); only a reading that crosses a bar line otherwise is traced, and named |
| X6 | MAJOR | the time prediction ungrounded | measured and re-registered (8.14.5) |
| X7 | MAJOR | the per-bar counts reach past two contents; the register anchor; N5 and the lapped mode dropped silently; literal_repeat in the walk | the summary in the state; the anchor the foundation's last pitch; N5 dropped by name; lapped the first rank term; the literal triple a hard transition law |
| X8 | MAJOR | additive rank brings back weights | a vector of per-term sums, lexicographic |
| X9 | MAJOR | register: no spacing in pass 1, ROOM a stand-in charged twice, R16 unaddressed | the clean bitset in pass 1's bound; SPACING against the real walk in pass 2; ROOM deleted; R16 reported |
| X10-X13 | MINOR | R23 preference; learned constraints; ties; memory | R23 hard in the bitset; asserts kept; ties by enumeration order; memory unary, stated |

#### 8.14.9 Critique round 2 (2026-10-08; one critic, build and music; 0 FATAL, 5 MAJOR, 4 MINOR) and a measured stop -- the fold (BINDING on the build; where it and 8.14.3-8.14.7 differ, THIS RULES)

**Measured before the round reported (a hard stop on the time line, understood):** pass 1 as first built -- the
transition read note by note in Python, the state carrying the spread laws' COUNTS and the literal-repeat counters --
took 230 s on one 2-bar episode (fugue4 C 1 bar 14) with every node admitted: 663 and 553 contents at its first two
half bars, 16,940 states after the second (thirty a content), 863,787 transitions at 270 us (`Fraction` arithmetic in
`bar_index`, the laws re-read per transition). Two causes, both structural, both cured:
1. **The state was not canonical.** The spread laws' future charges read only, per law, WHETHER the half bar had an
   event (the never-in-consecutive-half-bars rule) and WHETHER the bar already had one (the once-a-bar rule:
   `max(0, had + n - 1) - max(0, had - 1)` is `n` when `had >= 1`, else `max(0, n - 1)`) -- six bits, the second three
   only where the next half bar shares the bar. The literal-repeat counters leave the state (item 4 below).
2. **The transition terms are evaluated per (predecessor STATE, content) in Python.** They depend only on the PAIR
   (previous content, content) -- read once per pair -- and, of the previous content, only on its four notes, its
   figure and its half bar. Built as a BATCH: per half bar, per seat, the pair terms of every (previous, next) content
   pair by numpy broadcasting over their note arrays (turn at the seat, the circles closing on the three connector
   quavers, N2's two windows straddling the seat, R6, GS2, GS3, lapped, the figure family, the bitsets' AND and the
   bound), the per-content terms (the events wholly inside a content, GS1, the arrival, the rank) once per content,
   and the argmin per (content, next state) by a lexicographic sort. The batch form of `weave_walk_contour` /
   `weave_walk_somewhere`'s laws is held EQUAL to them by a fixture (every pair of a frame, and the sum over every
   enumerated walk equal to `weave_walk_prefs.breaches` over the line).

**The fold:**

| # | sev | finding | fold |
|---|---|---|---|
| Y1 | MAJOR | the bar line's spelling reaches past a part's last note in both directions (`_revert_augmented_seconds` reverts the next node's first note; pass 2 of `spell_line` the second-last) | the bitsets are pessimistic over the FIRST TWO and LAST TWO notes of each run part in a node: such a note whose pitch class the slot can sound natural or raised (its raised_natural_pcs, their raise, the ascending sixth) admits a walk pitch only where both forms do; pass 2 prices on each node's own spelling; the verify spells the whole episode and its `unmoved` reference stays the runs spelled together without the walk |
| Y2 | MAJOR | playability is hard but absent from the bitsets; fugue4's consort is ONE harpsichord (`harpsichord4_woven`) | a reach bitset: per walk quaver and walk pitch, the nodes every vertical of whose window (each attack in it, the walk note held) the body's two hands can hold -- `playability_hand_reach.reach_faults`' own reading (hands only, as the woven veto reads it; the one-key rule stays the checker's WARNING, lane C's wall), cached on (walk pitch, upper pitches) |
| Y3 | MAJOR | `literal_repeat` (an ERROR) across nodes and in the walk past period four; a pass-2 node read finding a HARD fault | BOTH passes enumerate complete paths BEST-FIRST (A* over the layers, each partial path's priority its exact best prefix value -- the forward DP's -- plus the suffix so far: complete paths come in exact objective order) and test each whole path's path-global hard laws: the walk's `literal_repeat` with the foundation's notes before it (`checker.repetition.find_loops`, hard mode); the uppers' path with the walk by the verify's own read (every HARD kind, `literal_repeat` included, and the walk unmoved). The first path passing is the optimum of the lawful set; the paths tried are traced. The literal-repeat state bits are deleted |
| Y8 | MAJOR (music) | kin and join sink below every cost: one warning anywhere outweighs the kin of every bar; every compass octave a node lets a part leap an octave to save a unit; the landing's tie to the last run (his "lovely" fragmentation) a rank | kin broken (the next run neither continuing, exchanging nor inverting the last), the landing's cell not the last run's, and a join wider than an octave are PREFERENCES (one unit each, below costs, above rank); kin's class and the join's size stay rank terms |
| Y9 | MAJOR (music) | pass 1 cannot see spacing | a SPACED bitset (per walk seat, the nodes whose lowest upper note at the seat lies a fourth or more above it): pass 1 adds one preference per bar where no admitted node is spaced against both its seats |
| Y4 | MINOR | the bound can exceed pass 2's node cost (raw metric parallels; crossing runs keyed once; a crossing started in the context) | pass 0 prices the run pair by the checker's own reading -- the metric kind less what D013/W4 report (`metric_members`' `reported`), crossing and unison by `voice_crossing_faults` / `voice_unison_faults`; a fixture asserts the bound at most pass 2's cost for every admitted node of the synthetic frame |
| Y5 | MINOR | the first half bar's summary must be seeded from the lead-in's halves | `weave_ep_events.spread_charge` over every half bar the first content's line holds (built so) |
| Y6 | MINOR | the foundation's note before the walk was judged for treatment (C5b) | IN: its treatment reads its next note, the content's first, so it joins the first content's bitset at its onset |
| Y7 | MINOR | the time unmeasured at the worst half bar | measured above; re-registered below |

**Time, re-registered** (the batch built, every node admitted -- the worst case for pass 1): a 2-bar episode's pass 1
under 3 s, the longest (11 bars) under 20 s; with the bitsets the transitions only fall. The whole twelve-capture dry
run stays under 600 s; an episode over 60 s stays a hard stop.

#### 8.14.10 Build record (2026-10-08, unattended under his goal)

**Built** (additive beside S8.13's engine; `weave_walk_fill.CONSTRUCTION` selects it, True during the gate):
pass 0 -- `weave_ep_nodes` (run nodes at every compass seat, spelled and read once a run and transposed), `weave_ep_land`
(landing nodes, the cell free), `weave_ep_sound` (what treatment reads of a node at a walk onset, the spellings at a
part's ends, the landing's untreated tones), `weave_ep_bits` / `weave_ep_sets` (the bitsets per bar, per content);
pass 1 -- `weave_ep_content`, `weave_ep_events`, `weave_ep_trans` (the scalar transition), `weave_ep_layer` /
`weave_ep_pairs` (its batch), `weave_ep_walk` (the forward), `weave_ep_walk_paths` (best-first); pass 2 --
`weave_ep_feats`, `weave_ep_join` (the bar line's tables), `weave_ep_pack` (the packed vector), `weave_ep_uppers`,
`weave_ep_upper_paths`; `weave_ep_episode` (the passes, the verify, the trace). Seams made public in the old run
modules (`harmony_inside`, `resolves`, `kin_class`, `memory_rank`, `approach`). Every module under the M008 caps.
`walk_run.py dryrun --budget 0` runs the construction engine. Fixtures (`tests/weave_ep_*_test.py`, 10 checks): the
scalar transition charges exactly `weave_walk_prefs.breaches` over the whole line, and the batch's best-first walks
come in the sorted order of exhaustive enumeration (two frames, one with a lead-in); `admit` IS the treatment law
wherever a note has one spelling and never admits what the law refuses under any; a literal repeat refused, the
same notes varied admitted; the packed vector round-trips and refuses an overflowing term; the uppers' best-first
paths come in exhaustive order and a refused path gives way to the next.

**Stops met on the way, each understood and cured at its cause:**
1. *Pass 1's time* (S8.14.9, before round 2 reported): the batch and the canonical three-bit state -- 288 s to 1.2 s on
   a 3-bar episode.
2. *Pass 0's time*: 1,821 nodes a bar at 2.5-4 s; each run placed, spelled and R7-read once and its seatings
   transposed (spelling and R7 read pitch classes and step sizes only) -- 0.5 s; the bitsets' readings cached per
   part line an octave apart, the landing's spelling per placement an octave apart.
3. *A MemoryError at 12 workers*: pass 1's pair arrays (predecessors x contents x words) -- a seat's contents in
   chunks of 32; pass 2's best-first search grew without bound (147,061 heap entries after 3,000 pops on sinfonia C 4
   bar 22): its bound was loose in the FIRST term alone (the checker's cost read lazily), so it had to enumerate every
   path the bound under-priced, and with the rank below cost they are combinatorially many. Cure: every admitted
   node read EXACTLY before the forward (one checker read a node; a node with a HARD fault leaves its bar), so the
   first popped path is the optimum and a second is read only where the verify refuses -- peak 131 MB on the longest
   piece.
4. *An EMPTY episode the old engine walked* (fugue4 C 2 bar 10): the pessimistic spelling margin (Y1) read the
   natural SIXTH as re-spellable in every key, so a landing's approach tone on E in a G-major slot "witnessed" the
   walk's seat on E and refused all 400 landings. The ascending-sixth raise fires only in a minor key (in a major key
   the raised seventh is the tonic): `weave_ep_nodes.respellable`, one helper both readers share.

**The dry run** (`output/walk_time/construct/dry2`, the twelve captures, 12 workers, against S8.13.20's
`gate/dry_c5b`): **104 of 104 episodes walk** (old 103: fugue4 C 4's dead episode now walks); **the verify's traced
costs 166 -> 63** -- voice_crossing 37 -> 3, voice_unison 24 -> 3, exposed seconds 45 -> 2, metric parallels 30 -> 10,
beat octaves 8 -> 9, parallel_perfect 22 -> 36 (the remainder: parallels inside run bars the uppers' optimum still
pays, and a resting part's D013 link across the landing into the next span, traced as 8.14.4 states); no verify
assertion; every episode the first walk and the first upper path (no path refused); the slowest episode 36 s (a
9-bar sinfonia under 12-way load), the wall 170 s, the summed piece time 1,110 s against the old 710 s (registered
"under 600 s": MISSED on the sum, met on the wall; under load a piece runs about 1.6x its time alone). Per piece, cost
old -> new: fugue4 C 1-6 10->3, 10->9, 9->1, 24->5, 15->3, 20->3; sinfonia C 1-6 2->3, 34->8, 20->10, 12->15, 9->3, 1->0.

**The four confirming composes** (`output/walk_time/construct/compose1`, the walk lit through the brief, four side
by side; against S8.13.20's final lit composes): **0 checker ERRORS in every piece**.

| | fugue4 C 1 | sinfonia C 2 | fugue4 Am 1 | sinfonia Am 1 |
|---|---|---|---|---|
| seconds, old -> new | 468 -> **120** | 301 -> 351 | 61 -> 80 | 80 -> **32** |
| warnings, old -> new | 2 -> 10 (another subject plays) | 46 -> **19** | 15 -> **9** | 1 -> 5 |
| the walk's own seconds | 66 | 164 | | |

fugue4 C 1 loses no walked subject to R16 any more (five weaves refused, the sixth subject walked and accepted; the
old engine discarded three walked subjects on R16): Q2 dissolves as registered -- the walk's register is its own line,
no longer pushed a fourth under the uppers by ROOM and SPACING. Q1 dissolves: there is no budget. sinfonia C 2 is
slower (its 12 episodes' walk 164 s against 99 s): the price of reading every admitted node exactly.

#### 8.14.11 Bob, round 1 (blind, graded; one piece a genre) -- two BLOCKERs, one cause each, cured at the law

**fugue4 C 1** (`construct/bob1/piece_A`): "the fugal plan is competent" -- one **BLOCKER, bar 15** (the bar-14
episode's landing): the lander's A5 G#5 | G5 F5 | F5 E5 over the walk's E3 E4 G#3 B3 | E3 D3: on beat 2 the lander's
G natural 5 is struck against the walk's G-sharp 3 -- "a plain wrong note" -- and its F5 over E3 "moves down to E5,
but the bass has already moved to D3, so the 'resolution' is another ninth". FLAWs: entries landing on three-note
clusters (17, 22, 27; the complex's own countersubjects, not the walk), bar 13's low entry, bars 23-24's rootless
two-bass texture, bar 10's outer voices, bare two-part landing dissonances (21, 25, 29, 12, 32), bar 4, bar 26's
octaves, held notes at 18 and 30, a false relation at 19, repeated-note scales in the episodes (8, 14, 15, 28, 29,
32), the compass.

**sinfonia C 2** (`construct/bob1/piece_B`): "competent music ... a real three-part fugue" -- one **BLOCKER, bar 67**
(the bar-59 episode's landing, flute and bassoon alone): F5 over E3, then E5 over D3 -- parallel ninths -- then
A5/B3 to G5/A3 -- parallel sevenths -- the G left by leap. FLAWs: the downbeat note-swap between the two upper parts
(the runs' own material at its window's head: 5-8, 16-18, 25-26, 30-31, 34-35, 38-39, 42-47, 61-62), the flute
sinking into the recorder's octave in seconds (46, 55, 59, 64, 66), the close's crossing (74-75, the final
cadence's, not the walk's), few interior full cadences (the plan's), bar 33, bars 11 and 21.

**The causes, read from the notes and the laws** (both BLOCKERs in a THINNED landing bar, two bare parts):
1. **One mode a slot (fugue4 bar 15).** The slot at bar 15 beat 2 declares G raised (a forward-declared raise) with no
   G-sharp in its chord. The lander's line spells G natural (the speller's descent exception); the walk is built
   raised wherever the slot raises (`pitch_of`) and enters the speller already spelled, so the speller's ONE MODE A
   SLOT suppression -- which would have lowered a drawn walk G to G natural beside the lander's -- never reaches it.
   Spelled by the engine, the walk's G-sharp would MOVE: it is an unspelled note, and R3 (his ruling: the spelling
   moves no note) is HARD. The old engine had the same hole (`unmoved` cannot see it: the walk is inert by
   construction). **Cure** (`weave_ep_spelling.naturals`, the bitsets): a walk note sounding a raised natural refuses
   every node sounding that natural, in any spelling, in its slot.
2. **A resolution must resolve (both bars).** The treatment law (hard) exempts an upper non-chord tone that steps away
   (an appoggiatura, a passing tone) and leaves the walk free off the beat on a chord tone -- so the step that
   RESOLVES the dissonance can be struck against a new walk note a ninth or seventh from it. Three parts hide it; two
   bare parts cannot. **Cure** (`weave_ep_sound`, the landing bar only, where S8.13.19 already sharpened the law): a
   note stepping from a non-chord tone of its slot is judged against the walk note struck under it, on the beat or
   off it -- a dissonance is treated only when it resolves onto a consonance.

Fixtures (`tests/weave_ep_bits_test.py`): off the beat, `admit` refuses exactly the nodes whose resolution struck under
the walk note is dissonant with it; a walk note sounding G-sharp over V refuses every landing sounding G natural
there; `admit` on the beat is still the scalar treatment law plus the resolutions.

**The FLAW causes logged, not this change** (way_of_working: a FLAW is fixed only as a cause recurring across
seeds, and these are the material's or the plan's, not the walk's): the downbeat note-swap and the seconds between
the upper parts are the certified complex's own windows at their heads (S8.13.2's runs, his ear approved the
texture); the entries' clusters are the countersubjects'; the cadences are the plan's.

**Measured after the two cures** (`construct/dry3`, the twelve captures; `construct/compose2`, the four composes):
104 of 104 episodes walk, every one on its first walk and first upper path; the traced costs 166 (old) -> 63 (before)
-> **74** (parallel_perfect 44, metric 12, beat octaves 9, unison 4, crossing 3, exposed 2: the two laws remove
options, the optimum pays a little more); wall 156 s, summed 1,021 s. Composes, 0 checker ERRORS each: fugue4 C 1 113
s (9 warnings), sinfonia C 2 330 s (20), fugue4 Am 1 74 s (10), sinfonia Am 1 29 s (5). Bob's two bars moved: fugue4
bar 15's lander is D5 C5 | C5 B4 | B4 A4 | E4 over the same walk; sinfonia bar 67 is rebuilt.

**Bob, round 2** (blind, fresh, the same two pieces composed after the cures, `construct/bob2`): **fugue4 C 1 -- PASS,
no BLOCKER** ("competent music, and I would release it"); his top FLAW is the entries' unprepared clusters (the
complex's countersubjects, bars 2-3, 5, 13, 17, 22, 27), then murky patches (9, 10, 23, 24, 28), the bald two-voice
bars (8, 12, 15, 21, 25, 29, 32), hollow parallels (7, 31-33), middle-register crowding at entries (4, 30).
**sinfonia C 2 -- PASS, no BLOCKER** ("competent music ... a properly built three-part fugue"); his top FLAW is the
episodes' upper figure grinding in sevenths and ninths on the beat (the runs' own windows, as round 1 found), then the
equally busy episode texture, few interior cadences (the plan's), the close's crossing (74-75), outer-voice passing
parallels (35, 43), and a walk bar repeated verbatim in three episodes (14, 24, 47: the same harmony, the same best
walk -- the walk reads no memory across episodes; logged as a FLAW cause to watch). **The change is released**; both
pieces delivered to `d:\downloads\serenda\walk_construction_s814\` for his ear.

**What remains for his word:** the walk stays DARK in the genres (lighting it is his call, on these times: fugue4 C 1
113 s, sinfonia C 2 330 s lit); the S8.13 search engine is still in the tree behind `weave_walk_fill.CONSTRUCTION`
-- its deletion is the next change, once he has heard these.

#### 8.14.12 The walk's MEMORY -- a bar heard before (2026-10-08; Bob's round-2 FLAW, his "memory must be implemented")

**The fault** (Bob, sinfonia C 2 round 2): "the bassoon plays the same bar, G2 B1 C2 E2 C3 E2 F#2 A2, verbatim in bars
14, 24 and 47". **Measured** across the twelve captures (`_prompts/walk_time_tools/ep_repeat_bars.py`): 7 of 308 full
walked bars recur verbatim, all in the two long sinfonias (C 2: 3 bars, C 4: 4), none in fugue4. **The cause:** the walk
reads no memory across episodes, and the same chords in the same context give the same optimal bar.
**The cure:** a PREFERENCE, one unit for a full walked bar repeating, pitch for pitch, a bar an earlier episode walked
-- the run memory's sibling (`RunMemory.walked`, each bar packed as one integer, `weave_ep_trans.bar_code`), read by
pass 1 at the transition that closes the bar (the scalar `step` and the batch `weave_ep_pairs` alike; fixture:
the batch's best-first order equals the scalar enumeration's under a planted memory, and the old best is charged
its repeats). **Registered:** the ten pieces with no recurrence byte-identical; only the episodes holding a repeat
move; the recurrences fall to about none. **Measured** (`construct/dry4` against `dry3`): exactly as registered --
the ten byte-identical, sinfonia C 2's episodes 24, 42, 59 and C 4's 22, 38, 66 moved, nothing else; recurrences 7 ->
2, the two left repeating INSIDE one long episode (C 2 bars 13/17, C 4 bars 15/19: a memory across episodes cannot
see them -- recorded); traced costs 74 -> 76 (C 4 +2). The four composes: 0 errors, three byte-identical, sinfonia
C 2 moved from bar 24.

**Bob on the moved sinfonia C 2** (blind, fresh, `construct/bob3`): "competent three-part fugal writing"; the
runs' semitone swap between the upper parts the recurring FLAW (as before); one **BLOCKER "only just", medium
confidence, bar 6** (recorder B3 over the walk's C3, then E4 over F3: two major sevenths, the B left by leap). **Not
this change's:** bar 6 is byte-identical to the round-2 piece he passed (the memory moved bars 24 on). **Not a cause:**
the shape -- an upper non-chord tone left by leap over a walk note dissonant with it, in a run bar, which only the
landing judges (S8.13.19) -- occurs 326 times over the twelve captures (44 in this piece, about 6% of the run bars'
upper notes) and Bob named one, once; refusing it everywhere is the tightening S8.13.18 measured and refused. Left
for his ear; the piece is re-delivered with the moved bars.

#### 8.14.13 The S8.13 search DELETED (2026-10-08, as 8.14.7 registered: "the old engine deleted in the same change that switches the constant for good, once the gate passes")

The gate passed (Bob, two pieces, no BLOCKER the construction introduced). Deleted: `weave_walk_plans`,
`weave_walk_search`, `weave_walk_start`, `weave_walk_laws`, `weave_walk_fits`, `weave_walk_prefs`,
`weave_walk_episode` (`EpisodeFill` moved to `weave_ep_episode`), `weave_run_runs`, and the search-only parts of the
modules the construction still reads -- `weave_walk_half` (the candidates and their rank; kept: the arrival, the
lead-in, the register line), `weave_walk_reach` (the reachable set; kept: the figures, the arrival test),
`weave_walk_step` (the DP state, the checked and scored half bar; kept: as-placed, `unmoved`, the note before the
walk), `weave_walk_spell` (`inert`; kept: the runs' raises), `weave_walk_against` (the crossings estimate and the
history treatment; kept: the treatment law and the doubled leading tone), `weave_walk_memo` (kept: the pitch table),
`weave_run_landing` (kept: the approach tone), `weave_run_admit` (ROOM and the old harmony count; kept: R7 inside a
node, the resolution, the complement), `weave_run_rank` (the old rank; kept: the memory, kin, the memory rank), the
`weave_walk_fill.CONSTRUCTION` switch, and `walk_run.py`'s `--budget`. The whole-line preference count, the
specification the walk's transitions are held to, moved to `weave_ep_events.whole_line`. Tests of the deleted
search went with it; `tests/weave_walk_episode_test.py` is ported to the construction (its R7, landing, episode,
memory, splice, record and spelling checks). **Proof that nothing moved:** the twelve-capture dry run (`construct/dry5`)
identical in every one of 104 episode digests to `dry4`, and the four confirming composes (`construct/compose5`)
byte-identical `.note`s to `compose4`, 0 errors.


#### 8.14.14 Compose time -- what was measured, what was refused, and the one cure built (2026-10-08, his "we need ... a vastly more efficient walk")

**Where the time goes** (the four confirming composes' events, lit): a piece's time is the subjects the weave refuses
BEFORE the walk (sinfonia C 2: 24 of them, ~150 s, the walk not yet run) plus the walk itself, about 2.5-3 s a walked
bar. Per episode, timed in one process (`_prompts/walk_time_tools/ep_preselect.py`): pass 0 30% / 48%, pass 1 18% / 22%,
pass 2 51% / 30% (fugue4 C 1 / sinfonia C 2).

**Measured and refused** (each read-only, on fugue4 C 1 and sinfonia C 2, every episode the engine's own by digest):
1. *A pre-select of each bar's runs* (`ep_preselect.py`). Keeping only the runs that are some content pair's cheapest
   (cheapest clean, any spaced) leaves pass 1 exact and cuts pass 2's reads to 10-16% -- but the chosen run survives in
   7 of 18 and 32 of 58 bars, the episode in 1 of 7 and 1 of 12 (adding the five R7-cheapest of every material class:
   1 of 7, 4 of 12). The chosen run is R7-clean in 70 of 76 bars, among hundreds tied there; the walk-dependent faults,
   the memory and the join decide it, which no walk-blind cut sees. And the cut is computed FROM pass 0, so it saves
   none of pass 0. REFUSED: it changes nearly every episode for about 2x.
2. *Choosing the walk blind, then fitting the uppers* is the engine already (pass 1, then pass 2); the bitsets' AND is
   a part of pass 1's 18-22%. Dropping it saves at most that and brings back X1/X2. REFUSED.
3. *A model bar copied across the episode*: Bach's runs are two laps at a constant step (73-75%, 85-90%), three or more
   only 6-11% (S1); copying a bar across a longer episode is Bob's "one machine". REFUSED. (The walk's no-repeat laws
   forbid only LITERAL repetition, D019; a transposed copy passes, and the laws cost nothing measurable.)
4. *The run tables' symmetries* (`ep_symmetry.py`). Octave: 34,123 nodes are 4,143 pitch-class nodes in fugue4 C 1
   (8.2x), 2.8x in sinfonia C 2 (narrower compass) -- pass 0 already spells a run once and transposes its seatings.
   Transposition: 0% (fugue4 C 1) and 35% (sinfonia C 2) of a bar's pitch-class nodes held by an earlier bar with the
   same root-relative harmony -- dropped. The checker read's split: of the eight kinds pass 2 prices, only beat octaves
   is octave-invariant; the parallels vary with the octave in 3-21% of groups (crossing the bass turns a fifth into a
   fourth); crossing, unison, the exposed seconds and range are register kinds. A split read is possible but a second
   reader of the checker (F4) -- not built.

**Built: `slot_at` bisects** (`theory.grid_harmony.slot_at`, `HarmonicGrid.starts`). Pass 0's profile
(`ep_pass0_prof.py`): `slot_at` -- a front-to-back scan of the whole piece's slots, comparing Fractions, 727,173 calls
from the spelling -- held 68% of sinfonia C 2's pass 0 and 39% of fugue4 C 1's. The grid's slots ascend without
overlap (its contract, now asserted at construction), so a bisection of their starts returns the same slot; every one
of its 79 callers gains. Fixture `tests/grid_slot_at_test.py` (the scan's answer at every 1/24 onset of an uneven,
gapped, triplet-bounded grid; uncovered onsets refused; overlapping, descending and empty slots refused at
construction). **Proof that nothing moved:** the twelve captures (re-pickled with the index, `cap_upgrade.py`) dry-run
identical in all 104 episode digests to `dry5`; the four confirming composes' `.note`s byte-identical to `compose5`, 0
errors. **Time:** sinfonia C 2's walk 142 -> 103 s (the compose 321 -> 289 s), the other long sinfonias 19-29% faster,
the fugues 3-9%; the twelve captures' summed episode time 1,012 -> 843 s.

**Next: Fraction itself.** Re-profiled after the cure (`ep_walk_profile.py`): own time inside `fractions.py` 39-41% of
the walk, its `isinstance` machinery a further 15-17%; the hottest site the checker's timeline
(`piece_checker_timeline._sounding_index_walk`, `_onset_end`) under pass 2's reads. The integer carrier is
`docs/Tier3_Design/ticks_duration.md` (another session, `92abae3d4`): its own measurement is 2-4x a hot operator; the
order of magnitude needs the hot loops over raw tick ints, profile-led -- the checker's timeline first, then the walk's
passes 0 and 1.

**Then (same day).** The ticks migration landed (`ticks_duration.md` S6, `8ea59fa70`..`51df35f52`: the walk 35-44%
faster, every episode identical). Its profile's top remaining cost was ours: `weave_ep_nodes.moved`, one
`dataclasses.replace` per note per seat octave (1.3M copies on fugue4 C 1). **Built:** a node is its run's `Seating`
(the placed and heard notes, the open beats and the per-part lines at ONE reference seating, shared by every seat
octave of the run) moved by whole octaves per part (`Node.by`); `placed`, `notes` and `open_beats` are built only
where read -- the path's verify and pass 2's admitted nodes. The bitsets read the seating: the readings key on the
line an octave apart and move by the node's octave (as before), R23 reads pitch classes, the voice order and the band
are sums and bounds moved by the octave. **Proof:** twelve fresh captures (`cap3`, on the Ticks tree) dry-run with
all 104 episode digests and traces identical, master's code against this; the four confirming composes' `.note`s
byte-identical, 0 errors. **Time:** the twelve's summed episode time 413 -> 384 s (fugues 9-12%, sinfonias 3-5%);
fugue4 C 1's compose 60 -> 57 s, sinfonia C 2's 179 -> 175 s. Over the day: sinfonia C 2's compose 321 -> 175 s, its
walk 142 -> 50 s; fugue4 C 1's compose 111 -> 57 s.

#### 8.14.15 LIT (2026-10-09, his word: "switch on both")

His ear closed the delivered pieces (`walk_construction_s814`: "heard, fine" -- Bob's borderline bar-6 grade on
sinfonia C 2 with it), and he lit the walk on these times. `data/genres/fugue4.yaml` (now `data/genres/fugue.yaml`)
names `episode_idiom: wtc4`,
`sinfonia.yaml` `episode_idiom: sinfonias`. The capriccio's slow imitative section (`suites.yaml`
`capriccio_imitation_fugue`, a fugue4 movement on the MARCH by design, toccata_implement.md S4e) now names
`episode_idiom: ""` -- the brief overlays the file, so it marches exactly as before; the capriccio fugues already named
`wtc4`. **Registered:** the four confirming composes lit by the yaml byte-identical to the same tree lit by the brief,
0 errors. **Measured:** identical `.note`s, 0 errors; fugue4 C 1 63 s, sinfonia C 2 144 s, fugue4 Am 1 41 s, sinfonia
Am 1 22 s (four side by side). Fixtures: `tests/assembly_test.py` (the preset walks; the slow section names the march).

#### 8.14.16 Bob's GRIND -- an upper note struck with the walk's seat a second, seventh or ninth from it (2026-10-09, his "beat grind")

**The fault** (Bob, sinfonia C 2, rounds 1-3, S8.14.11-12): "the episodes' upper figure grinding in sevenths and
ninths on the beat". Logged then as the runs' own windows; **measured now, it is the run AGAINST THE WALK.** One read
on both sides (`tools/fortspinnung/bach_episodes.py` `beat_grind`, `our_episodes.py` the same over `.note`s): every
beat of every episode, every upper part against the lowest sounding part, split by beat (the half-bar line strong) and
by which note arrives on it. Bach (coda left out) -- a strong-beat 2nd/7th/9th against the bass STRUCK with it: WTC
four-voice 1.1%, sinfonias 0.3% (organ trios 3.4%, WTC three-voice 1.9%); HELD into the beat over a struck bass, the
suspension: 12.9% and 15.4%. Ours, the four confirming composes lit: struck **25.3%** (fugue4) and **16.0%**
(sinfonia), held 0.0% and 0.5%. Between the upper parts the same holds (struck on any beat: Bach 2.5% / 1.1%, ours
7.2% / 5.6%). The weak beats are not the fault (Bach 4.4% / 3.9% struck, ours 3.1% / 7.1%).

**The cause.** Every one of the 54 instances is an upper note on the half-bar line -- most LEAPT INTO and left by step,
an appoggiatura (fugue4 C 1 bar 6: A4 D6 C6 over C3) -- struck with the walk's SEAT (the chord's root or third). R7
and the treatment law admit it (an upper non-chord tone carries its own dissonance where it is treated, S8.13.10;
R015 justifies an attacked note resolving down by step whatever its approach, and off a cadence the checker drops
`unprepared_dissonance`), so pass 2 paid nothing for it. Bach's strong-beat dissonance against the bass is prepared.

**The cure: a COST** (`weave_walk_struck.struck_on_seats`, in pass 2's unary `cost` beside Bob's doubled leading
tone): one unit for each upper note attacked with a walk seat a second, seventh or ninth from it. A held upper note
is not counted (Bach's shape); no veto (CLAUDE.md, out of the rut -- S8.13.18's HARD treatment law starved the walk
and is not re-proposed). Pass 1 is untouched. Fixture `tests/weave_walk_struck_test.py` (a struck ninth and seventh
cost one each; a held dissonance, a consonance and an off-seat clash cost nothing).

**Registered:** the walks unchanged; only the walked episodes' upper notes move; the strong-beat struck grind under
5%; 0 errors; warnings may rise a little. **Measured** (the four composes, against the lit compose before): 0 errors
each; strong-beat struck grind **25.3% -> 4.0%** (fugue4), **16.0% -> 4.4%** (sinfonia); between the uppers 7.2% ->
0.6% and 5.6% -> 2.2%; warnings 11 -> 12, 9 -> 13, 13 -> 16, 8 -> 10 (fugue4 C 1, sinfonia C 2, fugue4 Am 1,
sinfonia Am 1); notes moved 114/706, 673/2072, 164/663, 12/489, every moved bar inside a walked episode; the walk
unchanged but for one bar's connectors in sinfonia C 2 (bar 52: pass 1 reads the material sounding into its episode,
whose uppers moved -- the seats the same); times 56 / 136 / 36 / 20 s. The capriccio fugues walk on the same engine:
their episodes' uppers move with it (not composed here, E012).

**Bob** (blind, graded, one piece a genre: the two pieces most moved). **sinfonia C 2 -- PASS, no BLOCKER**
("competent three-part fugal writing"); the grind of three earlier rounds is no longer named, nor the bar-6 borderline
(bar 6 moved). His top FLAW: every block's joint thins to one bare line on beat 4 (eleven times; the plan's rests);
then the bars 17-24 episode circling without arrival, passing outer parallels (21, 26, 37, 38, 54), bar 71's closing
stretto rubbing in sevenths and ninths (subject against subject: inherited, not a walked episode). **fugue4 Am 1 --
PASS, no BLOCKER**; top FLAW: hollow octave episodes, three parts landing in octaves on the beat (6, 19-20, 27-28).
**Read against the notes:** partly THIS change's -- the moved bars' semiquaver points with three parts on one pitch
class went 2 -> 11 in this piece (bar 6 0 -> 4; 19, 20, 24 0 -> 2 each), the optimum paying an octave where it paid a
grind; 27-28 and the two-part shadowing in 19-20 were there before. One seed of three (fugue4 C 1 9 -> 9, sinfonia C 2
0 -> 0): a FLAW, logged as a cause to watch, not chased (out of the rut, rule 3). **Released**; both pieces delivered
to `d:\downloads\serenda\walk_grind_s81416\` for his ear -- **APPROVED** by his ear 2026-10-09 ("approved. land it").
