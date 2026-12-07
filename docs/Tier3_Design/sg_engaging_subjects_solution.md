# Engaging subjects for the imitative genres: the way out of the rut

Written as a study; nothing in the repository was changed by it. *(Corrected 2026-09-15: this line read "Study only";
its §6 build order has since landed in part — Session 1 (product A) @`a20aab6d` and Session 2 (product B, the `solo`
rung) @`b3e7b86d`, 2026-09-03; the subject shape operations (§4.2 step 2, `gesture_shape`) @`2a243665`, 2026-09-04,
whose commit records Session 3's per-genre eighth-base canon currency as built, auditioned and reverted. Session 4's
§5 deletions landed 2026-09-16 (§5, §6): the joint subject solve, its enumerated head pool and the head-memorability
score are gone, and every sweep composes its subjects. Its ruler floor was built the same day
(`gesture_floor.md`) and FAILS the composed inventions (§6).)* *(2026-12-07: since 2026-11-27 the offline sweep
composes unmetered lines and then certifies each in the frames that carry it; see `subject_search_meterless.md`. The
library composer of §4.2 and §4.8, `counterpoint.subject_library_compose`, is its Stage 1.)*
Sources read: `docs/Tier3_Design/subject_gesture_first.md`,
`D:\Downloads\sg_implementation_instructions.md`, `D:\Downloads\sg_study_report_draft.md`, findings #0349 and
#0350, the nine SG session logs of 2026-09-01..03, the live `counterpoint_solver_legal_set.md` (all of §11
to §19), the retired `subject_generator.md` spec, every module under `src/counterpoint/` and the
`subject_dcp_*` bridge, the canon engine (`src/canon/`, `canon_engine.md` §8/§11), the consumers
(`imitative.py`, the exposition recipes, `subject_source_dcp.py`), the mined data (`data/mined/inventions/`,
`data/mined/canon2v/`, the `head_source` / `leaps` / `contour` / bigram tables of `subject_geometry.yaml`),
the Bach subject extracts under `corpus/subjects/bach/` (BWV 772 family, 775, 778, 780, 784, 785, the
sinfonias, the AoF canons), the gesture A/B demos in `d:\downloads\serenda\gesture_ab`, and the operator
memories on subjects, gestures and taste.

---

## 0. Verdict

**The rut is structural, not a matter of the next stage.** Every SG improvement since 2026-08-17
(objective layer, rhythm draws, bass profile, per-attack terms, head pools, gesture heads) has changed a
*marginal* of the same generative process: draw a rhythm note by note, then let CP-SAT pick the pitches that
maximise a sum of per-transition rewards under the legal set. That process has exactly one optimum shape for
a tail, the longest stepwise run the laws allow, because step (40) plus continuity (40) per sixteenth beats
anything a leap or a restatement can earn. Character in a Bach subject is *order-borne*: a head cell restated,
sequenced, inverted, filled, closed. A sum of local terms cannot see order, and no weight can make it. The
operator's ear has said the same thing four times ("random notes", "tails all scalar runs", "characterless
runs", "noodles"), and the design doc itself calls the objective "backwards". Continuing to A/B variations of
this process is the rut.

**The fix is to stop solving the subject and start composing it.** A subject is constructed as one idea
developed: a head chosen from the corpus's characterful classes (not only the resolved-leap class: the
arpeggio head of BWV 784, the operator's own north star, is the class the current selector excludes), a
Fortspinnung built by a small authored set of spin operators (sequence at a step, inversion, leap-fill,
neighbour/arpeggio decoration, hold) whose parameters are drawn from the mined figure distributions, and a
Kadenz that arrives. Legality is *checked* on the constructed line, never solved into it. This is the
"reverse of enumerate-then-rank" that finding #0349 asked for, applied to every imitative genre.

**Two products, one composer.** The operator's point is the architectural key: a subject used alone (the
canon family, any future fugue-type opening) needs no countersubject, no answer, no invertibility, and can be
much freer; a *complex* (subject plus CS1, plus CS2 for three voices) needs those certificates. Today one
joint solve produces one product and both jobs suffer: the canon draws a subject bent by CS-invertibility it
never uses, and the invention's subject is bent to make a CS feasible. The solution composes the **subject
first and freezes it**, then solves the countersubject(s) against the frozen line, exactly the way the
existing `solve_layered` already freezes S and CS1 to solve CS2. The intricacy ladder gains a bottom rung
(`solo`) and every rung above it keeps its meaning: ordinary (answer-clean pair), rich (10th and 12th),
tour de force (plus self-stretto), grail (plus mirror stretto), triple (three voices). "Varying amounts of
cs/cs2/answer/invertibility/strettos" is that ladder, now with a subject at its foot.

**The selection regime is already proven feasible.** The gesture-head probe (2026-09-03) showed characterful
heads invert less (2406 to 1801 invertible) but reach the grail more (42 to 60). A library is a sweep, so a
subject that admits no invertible CS is not a loss: it is a `solo` row.

What must be measured before the build is one probe (§7); the build is four sessions (§6), each ear-gated,
each additive behind a switch until the ear approves, then the old path is deleted.

---

## 1. Where the campaign stands (2026-09-03)

| Stage | What it changed | Ear verdict |
|---|---|---|
| Objective layer (§11.10) | argmax replaces feasibility sampling | "much better, but heads all descending, tails all scalar runs" |
| Rhythm draws (§11.11) | tail/CS rhythm drawn i.i.d. from corpus mixes | rhythm variety yes, runs stay |
| Stage D | tonal answer bounded to the head, CS transported | approved ("nice") |
| Stage E | minor leading tone by melodic direction | approved |
| Stage I | per-attack objective, bass-profiled CS | approved (2-voice A/B) |
| Stage G1 | anacrusis-corrected extraction, `head_source` tables | data only |
| Stage G2 | frequency-drawn corpus heads | **refuted** ("mined are worse") |
| Gesture-first step 1 | resolved-leap × distinctive-rhythm head selection | demos 100% resolved-leap; tail still a run |
| Stage H (rhythm cells + motif term) | not built | |
| Stage J (opening degree 3, closing term) | not built | |
| Gesture-first steps 3, 4, 5 (tail, close, ruler) | not built | |

The operator's summary verdict on the whole arc: "nothing is an improvement over the old sg." The old SG's
bare free subjects were "all perfectly acceptable" (2026-07-01). The old SG had zones (Kopf, Fortspinnung,
Kadenz), curated head rhythms, and a figure-placement term at weight 100. The DCP rewrite kept legality and
invertibility and dropped the character layer. That trade is the rut's origin.

---

## 2. Why it is a rut: the root, with evidence

### 2.1 The generative process never changed

Every landed stage sits inside `solve_drawn`: pin a drawn rhythm, `add_objective`, one maximised solve. The
melodic half of the objective rewards, per move, step 40, leap 10, continuity 40, repeat −25. On a sixteenth
grid a tail of N moves therefore earns about 80N for a monotone scale and strictly less for any shape that
turns, leaps, or restates. The optimum *is* a run; the ear reports a run. Stage I's continuity-across-held-notes
and the bass profile are real improvements to the CS, and were approved as such, but they do not touch this
arithmetic for the subject line.

The retired spec's figure-placement term (weight 100 per placement) was the one non-local term, and the one
term that could outbid the run. It was not carried over. The gesture-first design settles fork 2 as "hard
constraint, not objective"; §4 below goes one step further and makes placement the *construction*, so there is
nothing left for the run reward to own.

### 2.2 One product, two jobs

| Consumer | What it reads from the pair | What it actually needs |
|---|---|---|
| invention (imitative, 2v, 1-bar frame) | subject, answer, CS1 (transported), zones, stretto offsets, `invertible_at` | an answer-clean, developable pair |
| sinfonia (imitative, 3v, weaver) | subject, CS1, CS2, all three pairs octave-invertible | a triple |
| duetto (imitative, grail intricacy) | both strettos, 10th and 12th | the grail |
| canon (shipped Form, 2-bar frame) | subject degrees/durations/pitch levels **only** | a subject whose bars re-tile into cells |
| canon_engine / third / contrary / fifth | subject only (drawn at voice_count 2); the surface *is* subject slices | a subject with a head leap, an 8th base, breath, self-consonance at the delay |

The canon family never reads a countersubject, yet it draws from a library whose every row was shaped by a
joint S+CS1 solve under an invertibility mode. Finding #0349 measured the result on the canons: 38 to 45%
dissonant dyads against Bach's 12 to 27%, onsets staggered 50 to 53% against 75 to 79%, a sixteenth base
where Bach's non-octave canons are eighth-based. No surface lever fixed it (run cap: 45% to 41%; augmentation
called "papering over"). The subject is the surface, so the subject must be composed for it.

### 2.3 Head-first pins four notes and then forgets them

`law_head` pins the head's onsets and contour; the tail is then whatever the objective likes. Nothing in the
model references the head again. D020's own sentence names the failure: "a head opening and a spinning
subject are different species; a spun head stutters." The corpus does the opposite (§3): the tail is the head
cell, spun.

### 2.4 Rhythm has no gesture

`rhythm_draw.draw_durations` draws each duration independently from a note-value share, with no metric
position and no memory. The study measured the consequences (60 to 87% of long notes off the crotchet grid;
mean same-value run 4.1 against Bach's 6.2; eighth/sixteenth alternation three times Bach's rate). Stage H was
designed to fix this with half-bar cells and was never built. In the construction of §4 rhythm stops being a
separate draw: each figure carries its own currency and length (the mined `figure_recipes.yaml` already
records both), and the breath is a figure (`F.hold`).

### 2.5 No close

676 of the 982 one-bar prizes stop mid-run; the frame is a bar-end cut. There is no Kadenz zone and no closing
predicate. Stage J and gesture-first step 4 both name it; neither is built. (Since built for product A:
`counterpoint/gesture_close.py`, which from 2026-09-15 lands on a chord tone of the frame's final slot,
refused otherwise by `gesture_legal.arrives`. *Ruling E1, 2026-09-29 (§4.8): from the 2026-09-29 re-sweep the
LIBRARY path draws its final degree from Bach's full subject endings and may end off the final chord; the canons
keep this close.*)

### 2.6 The shoulder is wider than "resolved leap"

The head selector admits only a leap of a fourth or wider followed by a step back. Two corpus facts say that is
too narrow:

| Fact | Value | Source |
|---|---|---|
| Bach head3 shapes: resolved leap | 10.5% | `head_source`, design §2b |
| Bach head3 shapes: leap unresolved (arpeggio, leap chain) | 18% | design §2b |
| Leaps followed by a step in the opposite direction, whole extract | 15.4% | `leaps.post_leap_step_opposite_share` |
| Subjects opening with a leap, whole extract | 61.9% | `leaps.subjects_opening_with_a_leap_share` (extract is top-line, so an upper bound) |
| Invention bar figures: leap→leap succession | 71% | `gesture_grammar.yaml` |

The operator's named north star, BWV 784 (A E A C B, E B D C), is an arpeggio head; BWV 785 (C, C D E D C,
G E C G) is a turn then an arpeggio; BWV 772 (C D E F D E C, G C B C) is a scale head with a leap-back
close. None of the three passes the current gate. Character is a set of *classes* to select across, each with
its own share, never one class and never the frequency peak.

---

## 3. What a subject is, in generation terms (from the corpus, not asserted)

Read from `data/mined/inventions/`, `data/mined/canon2v/`, the Bach-only `head_source` tables, the subject
extracts, and the study's library-versus-corpus table.

**Structure.** Three zones, exactly the retired spec's: a **head** (3 to 6 notes, one identifiable gesture), a
**spin** that develops the head's cell, a **close** that arrives. The invention extracts show the spin inside
even a one-bar subject: BWV 784 restates a four-note arpeggio cell one step up within the bar; BWV 775's
whole subject is one cell `[6,-1,-1,-1,-1]` (a sixth leap filled by a descending run) restated at +12 and
+7 across bars 1, 5, 26, 44; BWV 774's cell `[-1,2,-1,-1,-1]` tiles 58% of the piece.

**Head classes (Bach-only head3/head4 shares).**

| Class | Example shapes | Share (head3) |
|---|---|---|
| scale run | (0,1,2) 12.1%, (0,-1,-2) 4.9%, (0,1,2,3) | the peak, ~30% |
| neighbour / turn | (0,-1,0) 8.6%, (0,1,0) 4.1%, (0,1,2,1) | ~15% |
| repeated note (hammer) | (0,0,0) 6.7%, (0,0,-1) 3.8% | ~12% |
| arpeggio / leap chain | (0,2,4) 4.9%, (0,3,5), (0,2,4,7), (0,4,7), (0,2,4,7,4) | ~10% |
| resolved leap | (0,3,2) 2.9%, (0,7,6), (0,-3,-2), (0,5,4,3,2) | 10.5% |
| octave / wide frame leap | (0,7,8), (0,7,9), (0,7,6,7) | ~4% |

**Spin operators (the operations), each with a corpus figure behind it.**

| Operator | What it does to the head cell | Corpus figure and currency |
|---|---|---|
| sequence(step, reps) | restate the cell at ±1 (or ±2) diatonic steps, 1 to 3 times | the descending-step sequence engine; canon corpus: ~1-beat motif at −2 semitones, several reps; BWV 784 within a bar |
| invert | mirror the cell's contour | `cell_images` sign-flip; mirror stretto |
| leap-fill | a leap resolved by a run in the opposite direction | BWV 775's cell; `F.scale` (16ths 84%, 3–5 notes, 60% descending) |
| decorate: neighbour / turn / oscillation | 3 to 6 notes around an axis | `V.neighbour` (342 cells, 16ths 82%), `F.osc_axis` (203, 16ths 67%, axis a 3rd/4th/5th), `V.turn` |
| decorate: arpeggio | broken chord, 3 to 4 notes | `F.arpeggio` (216 cells, **eighths 67%**, chord tones 100%) |
| hold (breath) | one long note at a seam | `F.hold` (150 cells, crotchet 84%); canon corpus threads halves between eighths |
| close | broaden and land on a chord tone of the final slot | Kadenz (spec: durations increase toward the end). *Measured 2026-09-29: 40.9% of Bach's tonic-opening imitated subjects end OFF the tonic triad; the library draws its final degree from those endings (ruling E1, §4.8), the canons keep the chord tone* |

**Two planes, decoupled (the operator's method).** Tonal plane: the head class and the operator chain.
Rhythmic plane: the base currency (inventions run on sixteenths 75% of bars; the non-octave canons on
eighths, 684 eighths to 453 sixteenths in BWV 1080/177), the figure currencies above, the breath. The two are
combined at realisation, both drawn per seed from distributions (D018), never fixed.

**The gap this closes, measured.** The library's 3-note-cell restatement rate is 0.27 against Bach's 0.63;
its repeated-note rate 0.002 against 0.10; long notes on the beat 0.45 against 0.57; arch contours 0.23 against
0.39. These are the falsifiers of §6: a constructed library must land inside the corpus band on each, as a
distribution test, not a mean.

---

## 4. The solution

### 4.1 Two products, one composer

- **Subject** (product A, rung `solo`): degrees, durations, pitch levels, alteration, truthful zones, a gesture
  provenance string, and the solo capabilities measured post hoc: self-stretto offsets, mirror-stretto
  offsets, and `canon_admits` per canon preset (the column `canon_engine.md` §8 already anticipates).
  *(Struck 2026-09-16 by operator approval, never built: a `solo` brief composes its subject on demand, so no
  solo row is listed to carry these capabilities, and `canon_admits` served only the canon family, which is
  closed.)* Legality: at least six notes with at least two note values before the close (operator ruling
  2026-09-15), compass, the melodic leading-tone spelling (`theory.leading_tone`), the stylistic leap
  ceiling, D006 asymmetry. No CS, no answer, no invertibility.
- **Complex** (product B, rungs `ordinary` and above): a subject row plus CS1 (plus CS2), with the existing
  certificates: `answer_clean`, `invertible_at` / `inversion_shifts`, stretto and mirror stretto, the triple
  admission. Built on top of a subject, never the other way round.

The composer produces product A; product B is product A frozen into the existing solver with the CS lines
free. A subject that yields no clean CS stays a `solo` row; a subject whose CS certifies at ≥1 distance and is
answer-clean becomes an `ordinary` row, and so on up the ladder. Every consumer keeps reading what it reads
today; the canon family additionally gains a `generate_subject` seam that returns product A directly.

### 4.2 The subject composer: construct, do not solve

The composer is a pure function of `(frame, seed, class quota, currency)`, deterministic (A005/A008), no
CP-SAT, under 80 SLOC per module (M008). Its steps, in the order they run:

1. **Head.** Draw a head class by a *soft, proportional* schedule over the class quota (largest-remainder over
   authored weights per genre, per #0350's lesson: never drop a class, never rank the rare class first).
   Within the class, draw a shape from the Bach-only `head_shape_top` table restricted to that class, and a
   rhythm from `opening_rhythm_firstN` restricted to the distinctive shoulder (long-first, dotted,
   long-then-pair), with the uniform mode admitted only at its quota. (Built 2026-09-15 as a caller's
   `head_rhythm_policy`: the 1-bar library frame draws `corpus` -- every listed regular rhythm by Bach's
   count, uniform 8th/16th openings at their share, which gives a 1-bar subject 0.7 more notes over the sweep's
   population (8.60 against 7.88; five notes or fewer 5.1% against 8.6%); the canon family keeps
   `distinctive`. The thin 1-bar library the change answered, a fifth of its listed rows five notes or fewer,
   was mostly the RANK's doing, not the head's: see §4.5.) An arpeggio head is built on the
   opening slot's chord tones (the leaps *are* the harmony). ~~A scale head takes a leap or a turn as its second
   gesture so it is never a bare run.~~ *(Withdrawn 2026-09-15 on measurement, struck by operator approval
   2026-09-16, never built: Bach's own heads are bare runs. Of the 181 five-note heads listed in
   `subject_geometry.yaml` `head_source.head_shape_top`, 36 (19.9%) are bare stepwise runs, 64% of the 56 that
   classify as scale heads, and every listed 3- and 4-note scale head is one. The thin subjects the blind ranking
   punished are refused by the six-note rule instead.)* The head's cell is the head's own interval list (fork 4 as
   ruled). *(2026-09-29, §4.8: the LIBRARY gets its own head source -- Bach's heads read one part at a time,
   `counterpoint.subject_heads_library`, with its own class prior and `draw_library_head`; since 2026-09-30 the
   library composer draws its heads from it, seated on the frame's downbeat, on rhythms only from heads Bach
   started on a beat; the canons keep this step exactly as written.)*
2. **Spin.** Draw an operator chain from a per-genre distribution (a sequence at a step for the invention's
   `sequence` archetype; leap-fill and arpeggio for `triadic`; neighbour/turn decoration for `scalar`), each
   with its parameters drawn (step, reps, direction, figure length, currency). Apply the chain to the head cell,
   filling the frame's whole-note budget minus the close. Links between figures are at most one beat and by
   step (the canon engine's own rule), seated on the current slot's scale. *(The canons keep this. The
   LIBRARY, since 2026-09-30 (`subject_quality_first.md` P5/P6 and addendum A2/A3/A6), draws a CHAIN of
   authored operations -- run, neighbour/turn, broken chord, leap-fill, pedal, and the head's motion cell
   restated, inverted, retrograded, modified or fragmented, or a fresh cell stated twice -- from Bach's spin
   census at the head's length (`data/mined/_corpus/subject_spin.yaml`): k distinct operations drawn from his
   band, each kind by POSITION ROLE (no transition table), then non-adjacent reuse of a laid run, neighbour,
   leap-fill or pedal, at most one broken chord; each operation's parameters from his marginals, drawn under a seam
   contract (no unison entry, no zero interval, a clean seam, the leading-note duty carried), its values laid
   on the metric grid; the leftover absorbed in time (the hold, the last run or neighbour re-laid, a run
   extended in notes), never by a fresh figure. No cell is stated three times by construction.)*
3. **Harmony under the line.** Each figure lands its accented notes on chord tones of the slot it falls in
   (the tonic slot for a one-bar frame, tonic then dominant for two bars). This is a construction rule, not a
   solver law: the operator ruled chord coverage out of the *pair* solver because two voices imply harmony;
   a solo line must imply its own, and BWV 784 is the demonstration that harmony is the engine.
4. **Close.** The last figure broadens (durations non-decreasing, the final note at least a crotchet on the
   frame's final strong position) and lands on a chord tone of the final slot, reached by step or by the
   head's own leap-back. The kadenz is a zone with a truthful boundary, so `zones` stops being a proportional
   heuristic. *(The canons keep this. For the LIBRARY, ruling E1 of 2026-09-29 (§4.8) draws the final degree
   from Bach's subject endings over all seven degrees, so from its re-sweep a library subject may end off the
   final chord; its close is `subject_quality_first.md` addendum A5, built 2026-09-30 as
   `counterpoint.library_close`: the (lead, final) values drawn from Bach's close table before the chain, then
   EXACTLY ONE lead onto the drawn degree, reached by a step or clean leap, the approach drawn by Bach's counts,
   a final on the subject's first pitch avoided where another seat of its degree qualifies. No broadening is
   imposed: the two values are Bach's, and his final is usually as short as its lead.)*
5. **Breath.** A hold is placed where the operator chain has a seam and the currency distribution asks for one
   (the canon draws eighth-based currency with holds; the invention runs). The subject's duration window is
   drawn per D018 (`longest` mostly a crotchet, sometimes a minim, as the design's §3 allows), so the canon's
   dotted-half heads become possible. *(The canons keep this. The LIBRARY's hold, since 2026-09-30 (addendum
   A2), is no rest and no seam breath: its presence is drawn at Bach's held odds for the continuation's band
   only where a seat exists, and it LENGTHENS one laid on-beat note of the chain to the drawn breath, inserting
   nothing (`counterpoint.spin_lay`).)*
6. **Legality.** Realise the line (degrees, pitch levels, spelled by the leading-tone rule) and check: at least
   six notes, at least two note values before the held close (both operator ruling 2026-09-15, on a
   four-crotchet 1-bar subject: "unacceptable, shouldn't even be generated"), compass,
   the leap ceiling, no augmented second, D006 (no four-note oscillation, no palindrome across the spin). A
   line that fails is refused and the composer draws again; nothing is patched (D008, L021). *(The LIBRARY,
   since 2026-09-30, judges its finished line with the same legality check WITHOUT `arrives` (E1), plus
   developable zones, at most one re-struck note (R1), no cell stated three times in sequence (Q3(a)), and the
   addendum's A7 whole-line falsifiers -- a metre break, an unclean seam, a tritone into the final, a broken
   leading-note duty, two broken-chord figures -- 16 drafts per subject
   (`counterpoint.subject_library_compose.draft_faults`).)*
7. **Provenance.** The `gesture` field already on the pair DTO (currently dead) carries the recipe:
   `arpeggio(0,2,4,7)+seq(-1,x2)+fill+close`. The composition trace prints it (`imitative.generate_pair`
   already traces `pair.gesture`).

Why construct rather than encode placement as a CP-SAT constraint (the design's open fork): a restatement
needs the *rhythm* to hold the cell at the right cells, so the rhythm must be constructed anyway; once rhythm
and cell positions are fixed the pitch freedom left is the connective notes, which the solver would again turn
into runs; a constructed subject is predictable on paper (the way of working's one rule) and carries its own
provenance; and the three working references in this repository already do it (`canon_generator.append_cell`,
the ear-approved fortspinnung circle's threaded spin, `counterpoint.diminish`). The hybrid (pin the cell
skeleton, solve the links) is kept as a fork in §8, not recommended.

This is not template pastiche. The head is a shape class from a corpus table, not a piece; the operators are
operations polymorphic under transposition, inversion and re-rhythmisation; only distributions are read from the
corpus. That is the split the operator ruled for gesture work (authored alphabet, corpus distributions,
authored grammar, deterministic realiser) and the opposite of the two rejected paths (G2 sampled a frequency
peak; `gesture_stream` walked a Markov chain with no motif).

### 4.3 The complex: countersubjects solved against the frozen subject

`solve_layered` already builds a 3-voice grid, pins S and CS1 with `add_frozen_voice`, draws CS2's rhythm from
the bass mix, and solves CS2 under the pair laws, an invertibility mode per new pair and the per-attack
objective. Product B is the same mechanism one voice down: a 2-voice frame, voice 0 frozen to the composed
subject, voice 1 drawn and solved per invertibility mode (`plain`, `octave`, `tenth`, `twelfth`, `triple`),
then `pair_export` measures the profile and `answer_profile` exactly as today. The joint S+CS solve
(`solve_drawn` with a free tail) retires for the subject line once the ear approves; the per-attack objective
stays, now owning only the CS, which is the voice it was built for.

Two consequences, both intended:

- The subject is never bent for its countersubject. Yield per subject drops; the sweep compensates with more
  subjects, and the probe already showed the grail rate rising with character.
- Capability can be *designed toward*, not only measured. For a `grail` request the composer can prefer, among
  its constructed candidates, those whose head cell is consonant with its own copy at a beat's delay
  (`evaluate_stretto_offset` is cheap), which is how Bach builds a stretto subject. This is selection over
  constructed candidates, not a constraint on construction.

### 4.4 Per-genre requirements the composer must honour

| Genre | Frame | Rung | Currency / breath | Head classes favoured | Close |
|---|---|---|---|---|---|
| invention | 4/4, 1 bar today; draw 1 or 2 bars per D018 (Bach's inventions are 1–2 bars) | ordinary, line frame (§4.6) | sixteenth base, few holds | scale+leap, arpeggio, resolved leap | arrives on a chord tone of the final slot, drawn uniformly (the tonic triad on the 1-bar frame; built 2026-09-15); from the 2026-09-29 re-sweep the final degree is drawn from Bach's subject endings over all seven degrees and may lie off the final chord (ruling E1, §4.8; the canons keep the uniform chord-tone draw) |
| sinfonia | 1 bar, 3 voices | triple | as invention | as invention, octave-invertible triple | as invention |
| duetto | 1 bar | grail | as invention | stretto-friendly heads (arpeggio, hammer) | as invention |
| canon (shipped) | 2 bars, cells re-tiled per bar | solo | eighth base with holds | frame-setting leap, spin, decoration | tonic (the coda is appended) |
| canon_engine family | 2 bars | solo (+ `canon_admits` per preset) | **BUILT 2026-09-05: a SIXTEENTH base with HOLDS and RESTS, drawn per subject from the canon rhythm mine** | head leap of a 5th/6th/octave, stepwise spin, neighbour/arpeggio | as above |

**The "eighth base" in that row was wrong, and the correction is measured** (`canon_breathing_solution.md`
§2.1). It came from the AoF-heavy `canon2v` slice; over the thirteen canons the base is a SIXTEENTH in
eight of them, including six of the nine Goldberg canons the `_accompanied` genres model. That is why the
S3 eighth-base currency slice was auditioned "boring" and reverted — it slowed the base, which Bach does
not, and omitted what he does: hold and rest. What is built instead is `subject_rhythm_source: canon`,
which leaves the base alone and draws the duration WINDOW (a minim admitted 36.5 % of the time), the seam
BREATH, that breath's REST (34.6 %) and the close ARRIVAL from `data/mined/_corpus/canon_rhythm.yaml`.
Measured over 100 draws at the 2-bar 4/4 frame: 24.3 % of composed subjects hold longer than a crotchet
and 30.0 % rest, against 0 % and 0 % on the invention grammar.

The genre YAMLs already carry `archetype_bias` (`scalar`, `sequence`, `triadic`, `compound`), inert on the DCP
path today; it becomes the class-quota key. The currency distribution is per mined slice (`inventions`,
`canon2v`), read from the mined grammars, never a constant.

### 4.5 Library and source contract

- The frame folder gains a subject manifest beside `subject_prizes.yaml` (suggested name `subject_solo.yaml`),
  listing product A rows with their solo capabilities and provenance. Complex rows reference their subject by
  stem. *(Struck 2026-09-16 by operator approval, never built: a `solo` brief composes its subject on demand
  (`DcpSubjectSource.generate_subject`), so there is no solo row to list, and a complex row carries its subject
  whole.)*
- `GeneratedSubjectPair` is untouched for consumers; a small frozen `Subject` DTO is added, and
  `DcpSubjectSource.generate_subject(brief)` returns it. The canon model and engine take it through a
  `subject_line(subject)` overload (they read only subject fields today).
- The intricacy constants gain `solo` below `ordinary`; `_meets_intricacy` is unchanged above it.
- The sweep tool gains `--product {joint,complex}` (built; the manifest header stamps the product as
  `subject_source`, 2026-09-15); `--head-source` and the enumerated pool stay as the byte-identical
  default until the ear approves, then both retire in their own commit. *(Retired 2026-09-16, Session 4:
  `--product`, `--head-source` and `--per-mode-limit` are gone and every sweep composes. The stamp stays, and a
  manifest stamped `product: joint` is refused wherever it is read, before promotion writes anything.)*
- `zones` become truthful for every row; the episode planner and exordium already read them.
- **The listed order is density-neutral** (operator ruling 2026-09-15, measured the same day). A compose draws
  `seed % n` over the library -- the `subjects:` span unioned with the prizes it does not list (#0497,
  2026-09-21) -- so which survivors get listed IS the non-prize library. Rebuilding the
  promoted complex 1-bar sweep's composed population exactly (every logged survivor found in it) showed that
  certification passes 98% of composed subjects without thinning them (7.85 notes), while the rank listed
  6.79 notes from a 7.91-note survivor pool and doubled the five-notes-or-fewer share to 18.8%. Two keys did
  it: the stretto rungs favour sparse lines (6.9 notes), and the rich rung listed only its top tenth by CS
  rhythmic life, a score that rises against a sparse subject (dovetail 8.4 at five or six notes, 7.2 at
  eight). Inside each head class the rank now alternates note counts at the class's own survivor shares
  (`subject_dcp_result_rank`). The grail and tour rungs are listed whole, so they stay as thin as the
  composer makes their members. A Bach density target was considered and dropped: no two-part invention has
  a 1-bar subject, and the composer's own distribution is already corpus-grounded.
- **The listed order is SUBJECT QUALITY FIRST** (operator rulings R5 and Q2, 2026-09-29; §4.8). Every sweep frame
  lists one row per subject: fault-free subjects (no listener-named fault) before faulted ones, one boolean; inside
  each stratum head classes alternated at the library's Bach prior (`library_prior`); inside a (stratum, class)
  group the density-neutral note-count alternation above; inside one note count SWEEP ORDER. The rung no longer
  leads and no longer lists: capability only chooses which countersubject an invertible frame's subject keeps, and
  every grail stays in the always-full prize span. The committed frames predate it and await the re-sweep.

### 4.6 The `invertible` genre flag: a countersubject chosen for its line (operator rulings 2026-09-15)

**Status (2026-09-15, end of session).** The plain-mode line solve designed below is REFUTED by measurement:
its countersubjects plunge whatever is picked (see *Found after the sweep*), and Bob judged its confirming invention
not fit to audition. Operator rulings after the checkpoint: the line frame's countersubject is to be CONSTRUCTED,
the way product A composes subjects, from Bach's counter-line figures and then checked (a design session of its
own); until it exists the invention draws the invertible frame (`invertible: true`) -- it exists since 2026-09-16
(4.7), and the invention draws it. What landed is the plumbing:
the genre flag and brief field, the `_line` frame key and manifest header, the draw, `DcpCertification.admits` (the
octave gate), and the rung-free listed order (each subject's first-drawn countersubject, in sweep order). The
objective-based line pick (items 3 and 5) was withdrawn, and the paired A/B was set aside unheard. Its replacement,
the CONSTRUCTED countersubject, is designed and measured in 4.7 and LANDED there by operator ruling (2026-09-16),
with its own rulings still owed: a `false` sweep now constructs (item 3 below is superseded).

**Ruling.** Asked whether a nice countersubject beats a feat of maths, the operator ruled: genre YAML
`invertible: true|false`; the invention `false`, the duetto and the sinfonia `true`; canons carry no
countersubject. `false` solves each composed subject's countersubject WITHOUT the invertibility modes and keeps,
per subject, the best countersubject for LINE QUALITY rather than for intricacy rung; it may still measure
`invertible_at`. Each flag has its own library frame: `4-4_1bar_bar_2v` stays the invertible frame, the invention
draws from the `false` one. A blind A/B against the current frame comes before promotion.

**What "no invertibility at all" would leave unaddressed: the invention inverts every pair at the octave
itself.** `standard_exposition` sounds the transported countersubject in voice 0 over the answer in voice 1, which
`exordium_span_octave.choose_octave` stacks an octave below; every body entry the lower voice leads seats its
countersubject above it (`entry_planner_lines._fit_and_assign`, `cs_above`); the genre declares
`inversion_distances: [7]`. A pair that fails the octave certification turns a strong-beat fifth into a struck
fourth, and parallel fourths into parallel fifths, at the second entry: the struck dissonance stage D refuses
(operator ruling 2026-09-02). So the octave survives as a GATE on the realised pair, never as a solve mode. The
claim in the `evaluate_pair` and sweep docstrings that every statement-clean pair certifies at the octave by
construction was false: the committed invertible frame lists a `[10, 12]` row, and a strong-beat fifth that is
clean upright inverts to a fourth.

**The design.**

1. *Flag.* `invertible:` is optional, default `true`: every frame swept before it used the modes.
   `ResolvedBrief.invertible` carries it. The resolver refuses a non-boolean, and refuses `false` with an
   intricacy above `ordinary`: `rich`, `tour_de_force` and `grail` query the tenth and twelfth, which a `false`
   frame never selects for.
2. *Frame key.* `false` appends `_line` to the frame folder (`4-4_1bar_bar_2v_line`); every `true` name is
   unchanged. A line frame is 2-voice. The manifest `frame:` header records `invertible`, and promotion keys the
   folder on it (a header without the key reads `true`).
3. *Solve* (superseded by 4.7: a line frame's countersubject is now CONSTRUCTED, never solved).
   `--invertible false` (complex product only) solved the countersubject in the `plain` mode alone, 20
   corpus-rhythm draws per subject: the budget of four draws in each of the five modes.
4. *Gate.* The statement walk, span ceiling, countersubject motion floor and answer-clean check are unchanged;
   certification requires the octave. `true` keeps "at least one of 8/10/12". The tenth and twelfth are measured
   and stamped either way.
5. *Line quality, per subject.* A candidate's pitches are already the per-attack objective's best for its drawn
   rhythm. Between one subject's candidates the sweep compares `cs_line_score`: that objective summed over the
   realised statement (`objective_realised.objective_score`, the ear-tuned scale that already ranks episode
   arrangements), and only among candidates whose countersubject has as many notes as the subject's first-drawn
   survivor. The score is not density-neutral. Raw, it rises with every countersubject attack, so the busiest
   bass would win (the fast-bass defect, `counterpoint_solver_legal_set.md` §11.11); per attack, it favours the
   sparse bass, whose held notes collect imperfect-consonance credit at every subject attack. Holding the note
   count keeps the density the corpus draw made, the skew class §4.5 removed from the listed order.
6. *Listed order.* No rung. One group, alternated over head class and then note count exactly as in §4.5; within
   one class and count, sweep order (seed, then mode, then opening degree), a uniform sample with both modes and
   both openings interleaved. Capability, stretto and countersubject rhythmic life do not order it, and neither
   does the objective: across subjects it scores the subject's own soprano profile, which prizes steps, the heads
   the step-3 blind ranking rejected (6 wins in 23). *(2026-09-29: this rung-free tail is now EVERY frame's order,
   under a subject-quality stratum and at the library's head-class prior -- §4.5, §4.8.)*
7. *Draw.* `DcpSubjectSource` resolves the folder with the brief's flag; `_select_row` is unchanged. The
   sinfonia's layered sweep names the invertible 2-voice frame explicitly.

**Predictions for the confirming sweep** (complex product, 100 seeds, both modes, 1 bar, 32 workers; the
invertible frame's figure in brackets):

- S1: wall time no longer than the invertible sweep's [about 10 min]: plain solves are the least constrained.
- S2: at least 3,810 distinct subjects survive [3,810]: every composed subject gets 20 draws in the freest mode
  and needs only the octave.
- S3: every row certifies at the octave; under 80% of survivors certify at the tenth and under 80% at the twelfth
  [97%, 98%]. Nothing now forbids the parallel thirds and sixths that break the tenth or the strong-beat sixths
  that break the twelfth, and the objective rewards both. At 80% or more the plain solve already lands in the
  invertible set and the flag changes nothing audible.
- S4: listed subjects average 8.4 to 9.0 notes [8.68], none below six.
- S5: 45% to 55% of listed rows are major [49%].
- S6: listed countersubjects average fewer than 8.93 notes [8.93]: the invertible pick ranked countersubject
  rhythmic life, which rises with its attacks; the line pick holds the drawn count.
- S7 (after promotion): invention C/1000 draws a `_line` row and composes with no checker error.

**Confirming sweep (2026-09-15, `output\subjects_line`): three predictions failed, a hard stop the operator
reviewed before the A/B.** Held: every row certifies at the octave; 76% of survivors certify at the tenth and
50% at the twelfth (S3); 50.4% of listed rows are major (S5); listed countersubjects average **6.61** notes against
8.93 (S6), so the invertible pick had favoured busy countersubjects. Prizes fall from 70 to 30. Failed:
- S1, 14.7 min. The premise confused feasibility with cost: a constrained draw with no solution is refuted
  cheaply, while a plain draw usually has one, which the solver optimises in full and export certifies three
  times. 90,367 pairs were collected against 75,896 (+19%). The rest of the gap is unmeasured, and the 10-minute
  baseline was the handoff's figure, not a same-day measurement.
- S2, 3,693 subjects. A subject now survives only if a plain draw inverts at the octave, and the objective does
  not avoid the strong-beat fifths that the octave mode forbade: 117 composed subjects (3%) found no such draw in
  20. The prediction was right in direction and wrong in size.
- S4, listed subjects average 9.06 notes (none below six). Dropping the rung changes which 500 are listed. The
  invertible frame lists its thin grail and tour_de_force rungs first; without them the listed span moves toward
  the survivors' own density. The sign was predictable, but the band was set around the old figure.

The gap in (a) below is measured and filed as #0391: 45 of the invertible frame's 500 listed rows, and 30 of the
line frame's, pass `answer_profile` but fault with the countersubject above the answer.

**Found after the sweep (2026-09-15): the line frame's countersubjects plunge, so the premise of item 5 is wrong.**
Its listed countersubjects span 13.4 diatonic steps on average against 7.2 in the invertible frame. 76.8% move in
one direction only (13.6% in the invertible frame), and 94.8% of their consecutive moves keep direction (78.1%).
Invention C/1000 shows it: `prize_C_10_484`'s countersubject is a descending arpeggio over two octaves in one bar
(pitch levels `[0, -3, -5, -8, -12, -15]`), where the invertible frame gives the same subject a neighbour figure
within two steps. Root: the per-attack objective pays the countersubject's step and leap alike (25 each) and every
same-direction continuation 40, so its best line is the longest one-way leaping run the laws allow (the rut of §0,
now in the bass profile). The octave, tenth and twelfth modes clamp the two-voice span, and the invertible frame's
picks stay within about an octave. The plain mode removes the clamp, leaving only the line-span safety ceiling, and
the line pick then prefers the most continuous candidate. The objective's ear approval was earned inside the span
the modes imposed, so it does not measure line quality outside it. The paired A/B therefore compares a mode-bounded
countersubject with an unbounded one, not a nice line with a feat of maths. **The plain solve makes the plunge; the pick adds nothing**
(re-run of the sweep's own units, seeds 0 and 1, both modes and openings; worktree
`output\step4_line_ab\measure_plunge_source.py`, prediction held). Every gate survivor: 84-86% one-way, 96-97% of
moves keep direction, span 13.5-14.1 steps. The first-drawn survivor per subject: 84-86% / 96-97% / 13.2-13.9. The
line pick: 84-88% / 96-97% / 13.1-13.8. No choice among plain-solve candidates can make a Bach-like line.

**A pick over the MODE-BOUNDED solves has headroom, not a match** (the invertible sweep's own units, seeds 0 and 1;
worktree `output\step4_line_ab\measure_mode_bounded_headroom.py`). All survivors: span 6.9-7.3 steps, 30-32%
one-way, 77-78% keep direction; the rung pick: 6.8-7.3 / 21-23% / 74-78%; the least-continuous survivor per subject:
4.6-5.0 / 7-11% / 59.5-60.7% (Bach: 5.8 / 11-14% / 44-45%). The prediction (at most 60% and at most 8 steps) held on
seed 1 and missed narrowly on seed 0 (60.7%). Minimising continuation also over-narrows the span below Bach's, so
the pick would need Bach's span as well as his turning, and would still keep direction more often than he does.

**Bach's counter-lines, measured the same way** (the subject+bass extracts under the main checkout's
`corpus/subjects/bach`, track 2 over the subject's opening bars; script and output in the worktree's
`output\step4_line_ab\measure_bach_bass_contour.py` / `bach_bass_contour.out`):

| counter-line | span, diatonic steps | one direction only | consecutive moves keeping direction |
|---|---|---|---|
| Bach, two-part inventions (7 extracts with a bass) | 6.4 | 14.3% | 44.9% |
| Bach, every extract with a bass (601) | 5.8 (p90 10) | 13.6% | 45.0% |
| Bach, one-bar extracts (254) | 5.8 | 11.0% | 43.6% |
| invertible frame, listed countersubjects | 7.2 | 13.6% | 78.1% |
| line frame, listed countersubjects | 13.4 | 76.8% | 94.8% |

Bach's counter-line turns more often than it continues. The invertible frame already over-continues (78% against
45%), but its span and one-way share sit near Bach's, because the modes clamp the span. The line frame is outside
on all three. The same continuity reward drives both. So a line frame needs a line criterion grounded in these
figures, not the objective's argmax, before it is swept again.

**The A/B.** Paired and blind: subjects listed in both frames (the two sweeps compose the same subjects from the
same seeds), each rendered twice, once with its invertible and once with its line countersubject, on one surface
(subject, countersubject, upright, inverted at the octave), random file names, the key outside the listening
folder; the operator names the better file of each pair.

**What this does not address.** (a) The second-entry gate judges the orientation that does not sound:
`certify.answer_profile` realises the answer above the transported countersubject, while the exposition sounds the
countersubject above the answer, so a tonal answer's mutated head is checked upside down, in both frames. (b) The
objective is ear-approved as a pitch preference for a fixed rhythm; nothing asks the countersubject for a motif or
a rhythmic identity of its own. (c) Episodes re-certify fragments at 8/10/12 (`episode_exchange.certified_exchanges`);
a line countersubject offers fewer tenth and twelfth exchanges, which the subject-demo A/B cannot hear and the
confirming compose must.

### 4.7 The line countersubject: constructed from Bach's countersubject figures (design 2026-09-15)

**Status (2026-09-16): LANDED by operator ruling ("commit, merge, ff"). The rulings below are GIVEN; the unmet claim
(#0418) was closed the same day by relaxing the envelope's clash rules to the gate's exact detectors ("The clash rules
relaxed to Bach's practice", after the rulings). A blind A/B of that relaxation, and the line frame's promotion, wait
for the ear.** **The ear kept the relaxation (11-8); the line frame `4-4_1bar_bar_2v_line` was promoted from
confirming sweep 2 and the invention switched to `invertible: false` (operator ruling, 2026-09-16).** History as
first written: Landed: the countersubject figure mine and its table (`tools/research/mine_countersubject_figures.py`,
`data/mined/_corpus/countersubject_figures.yaml`), then the composer (`counterpoint.cs_build_*`), its sweep wiring
(`--invertible false`; it also needed `--product complex` until the joint product retired on 2026-09-16) and tests. It is reachable from that sweep only: every genre stays
`invertible: true`, so no composed piece changes. The one unmet claim -- moves into a beat step within 15 points of
moves inside one -- is tracked as #0418, and its test is `xfail(strict=True)` against it, so the marker fails the day
the gap closes. Its first confirming sweep met the goal the plain solve missed -- no plunge, Bach's span, turning
and strong-beat thirds and sixths -- and failed the local motion mix; three corrections followed, each from a written
diagnosis, and the fourth check of the same claim missed (the stops below). A blind paired A/B of the FIRST sweep's
countersubjects against the invertible frame waits for the operator's ear.

**Bob's isolated read of those 20 blind pairs (2026-09-16, notes only, no key).** SOLVED 11 wins, CONSTRUCTED 9 -- and
by mode it reverses: major solved 7-3, minor constructed 6-4. His summary: "none of the forty lines is distinguished."
What he says won: a direction (an arch, a V, a descent that ends on the cadence), contrary motion to the subject,
taking turns (moving where the subject holds), and few bare fifths, which the octave swap turns into exposed fourths.
What lost: circling inside a third or a fourth, pedals, a hammered repeated note at the end, and doubling the subject
in parallel tenths. He faults the winners too: augmented fifths, minor ninths and sevenths made by an octave-displaced
step, and lines lifted two or three octaves in the swap so the voices stop talking to each other. **This is a
perceptual read, not the ear gate** -- ruling (1) below is still owed, and a near-split on twenty pairs decides
nothing on its own. **One claim of his is wrong and is not recorded as fact:** he reports minor pairs 7 and 9 as
identical note for note; the keys name four different subjects and the four `.note` files have four different md5s.

**Two defects in the A/B material itself, which he did catch and which bound what the operator's ear can settle.**
In two INVERTIBLE rows the upright section already has the lower line on top -- the solved countersubject crosses
above the subject in the statement gate's seat, so the upright section and the inverted one look alike, and the
demo cannot show the swap it exists to show. In two further rows the upper line sits an octave higher in section 3
than in section 1. Both are demo-builder faults (`paired_cs_demos.py`), not composer faults, but they weaken the
pairs the operator hears tomorrow: on those four rows he is judging a broken demonstration, not the countersubject.

Operator ruling 2026-09-15: "construct the CS". A line frame's countersubject is built against the frozen composed
subject, the way product A builds a subject (4.2), then checked by the sweep's unchanged gates: the statement walk,
the countersubject motion floor, answer-clean, and the octave (`DcpCertification.admits(invertible=False)`).

**The corpus fact, and a correction to the handoff's target.** The target the plain-mode refutation used (4.6, the
table above) measured track 2 of the subject extracts: the lowest part over the subject's opening bars. That line is
mostly an accompanying bass (trio sonatas, suites), and in the inventions it is often the imitation itself (bwv0772
track 2 is the subject in the left hand). Bach's GENUINE countersubject is the line the first voice plays against
the first answer. Measured over the preferred movements of BWV 772-801 and the WTC fugues in `canonical.db` (P1: 48
fugues and 6 inventions; the sinfonias and nine inventions enter within a beat and have no such window) and set
beside the extracts (P2), one script, one set of definitions (worktree `output\step4_line_ab\
measure_bach_countersubjects.py`, `bach_countersubjects.out`, `bach_countersubjects_split.out`):

| measure | P1 all (54) | P1 inventions (6) | P1 4/4 (26) | P2 extracts (601) |
|---|---|---|---|---|
| span, diatonic steps (p90) | 6.2 (9) | 5.7 (7) | 6.2 (9) | 5.8 (10) |
| one direction only / continuations | 3.7% / 48.4% | 0% / 42.1% | 7.7% / 49.0% | 13.6% / 45.0% |
| step / leap / repeat | 75 / 21 / 4 | 68 / 27 / 5 | 78 / 20 / 2 | 45 / 43 / 12 |
| octave leaps, share of leaps | 3% | 0% | 2% | 21% |
| CS : answer onsets (median) | 0.96 | 1.02 | 0.95 | 0.62 |
| attacks while the answer holds | 36% | 24% | 41% | 17% |
| strong-beat attack: 3rd+6th / 8ve / 5th | 76 / 3 / 6 | 50 / 10 / 10 | 68 / 3 / 9 | 50 / 27 / 16 |
| dissonance stepped both sides / neither | 67% / 9% | 58% / 13% | 58% / 10% | 40% / 37% |
| beat figure: single / two-note / run+turn+mixed | 32 / 29 / 29 | 40 / 12 / 36 | 37 / 24 / 33 | 47 / 20 / 8 |

Span and continuation share do not separate the populations, so the handoff's contour target stands (span about 6,
one direction rare, continuations about 45%). Everything else does: Bach's countersubject moves by STEP (the handoff's
"18% repeat, 39% step, 43% leap" is the bass), runs about as fast as its answer, fills the answer's held notes, puts
thirds and sixths on the strong beats, and treats its dissonances by step. The invention subset agrees with the fugues
on every row that its 66 moves can carry. This is also why the per-attack objective's bass profile (STEP 25 = LEAP 25,
grounded in the P2-like bass mix, `counterpoint_solver_legal_set.md` 11.12) is the wrong prior for a countersubject:
it was grounded in the accompanying bass.

**The design.** Authored operations, mined distributions only (the operator's gesture method), deterministic in the sweep
unit's rng (A005), no CP-SAT.

1. *Tables* (`data/mined/_corpus/countersubject_figures.yaml`, mined by `tools/research/mine_countersubject_figures.py` over P1,
   read live like `peer_rhythm` and `canon_rhythm`): `beat_attacks` (per whole beat: answer attacks 0/1/2/3/4+ against
   countersubject attacks 0/1/2/3/4+, counts); `beat_patterns` (every CROTCHET beat on the 16th grid, 4/4, 3/4 and 2/4 alike:
   which slots a beat of k attacks strikes, counts; off-grid beats excluded and counted); `figures` (per whole beat:
   rest, hold, single, two-step, two-leap, two-octave, repeat, run, turn, arpeggio, mixed); `skeleton_moves` (the
   pitch sounding at consecutive beat onsets: repeat, step, third, fourth-fifth, sixth+) and `skeleton_turns`
   (continue/turn on that beat line), CHECKED against, not drawn (see the hard stop below); `note_moves`
   (repeat/step/leap) and `note_turns` (continue/turn) over consecutive attacks; `leap_sizes` (diatonic, a third to
   an octave).
2. *Rhythm, the conversation.* Per beat, the countersubject's attack count k is drawn from `beat_attacks`' row for
   the subject's own attacks in that beat (the first beat draws k >= 1: the countersubject enters with the subject),
   the struck slots from `beat_patterns[k]`, and the figure from `figures` restricted to k's class (k = 0 hold, 1
   single, 2 the two-note figures and repeat, 3+ run / turn / arpeggio / mixed). A draft under the motion floor is
   redrawn, never patched. THE CLOSE (2026-09-30, `countersubject_close.md`): the beat holding the subject's last
   onset draws a mined beat CUT at that onset -- its attacks before it kept, the close struck with the subject's
   last note -- and every later beat holds; the final pair is two different notes of the home chord or IV.
3. *Pitch, the skeleton and its figures.* Absolute diatonic positions in the statement gate's seat (subject anchor
   octave 5, countersubject octave 4, so the first note lies in octave 4, ordered by `strong_attack_verticals`). Beat
   by beat, left to right, every move is a NOTE move: the beat's first note is reached from the previous note by a
   move ranked from `note_moves` (a leap's size from `leap_sizes`) times `note_turns` against the line's last move
   (the first design drew a separate beat-line move here; see the hard stop below); the figure's further notes follow
   the operation (two-step one step; two-leap a size from `leap_sizes`; run k-1 steps one way; turn k-1 steps
   with at least one reversal; arpeggio k-1 thirds or fourths one way; mixed at least one step and one leap, each move's
   kind from `note_moves`), its first direction continuing or turning the move into the beat by `note_turns`, the
   mirror as the only alternative. Each candidate note is admitted by the envelope (item 4) or the next candidate is
   tried; a beat with no admissible candidate fails the draft, and the composer draws again (16 attempts, as 4.2).
   The last note ARRIVES: a note move onto a chord tone of the final slot (the subject's arrival degrees), never a
   re-strike of the note before it (the third hard stop below).
4. *The envelope: what the pair gate and the octave inversion make illegal, prevented at source* (D010; the gate
   stays the authority and re-checks everything; the simultaneous false relation, #0463, is judged there alone --
   a walk-time veto reads a provisional spelling and re-routes the shared draws, see `cs_build_envelope`). A vertical is CONSONANT when it is a diatonic third, sixth or
   octave and sounds 0, 3, 4, 8 or 9 semitones (fifths are excluded: an octave inversion turns them into fourths).
   A countersubject note is admitted when (a) it lies strictly below the subject at every offset it sounds through,
   (b) wherever a vertical in its span is not consonant, the gate's own clash detectors are satisfied, in the
   statement seat and with the countersubject lifted as the octave certification lifts it (`cs_build_clash`, since
   ruling 3 -- see "The clash rules relaxed to Bach's practice" below): the subject's own treatment refuses the
   candidate when it is a masked resolution or an exposed second over the held countersubject; the
   countersubject's treatment becomes the DEPARTURE its successor owes (a step, a falling step, or a widest leap),
   and a strong-beat dissonance the subject does not justify is owed by the countersubject; (c) a leap into it or
   out of it starts and lands on a consonance, is at most an octave, and a diatonic step is never an augmented
   second; (d) (retired into (b): it was the masked resolution, then demanded at every leap from any
   non-consonance); (e) where both voices attack, the vertical does not repeat a unison/octave, fifth or FOURTH
   class in similar motion (parallel fourths invert to parallel fifths). The minor leading tone is spelled by `theory.leading_tone` on the whole line, provisionally
   raised while its successor is unknown; the finished line is re-verified with its final spelling.
4b. *The KEEP-MOVING obligation: the pair may not go limp together* (#0498, operator ruling 2026-09-21,
   `counterpoint.cs_build_motion`). Across a half bar in which the SUBJECT sounds ONE pitch, the companion must
   sound at least THREE; a draft that does not is refused and the composer draws again, like any other refusal.
   A half bar starting inside the subject's last note is the close (2026-09-30) and is not judged.
   It counts PITCHES, not attacks -- a held note and a restruck one are the same stillness, and so is a two-note
   alternation, which is the figure blind Bob named ("the same two-note alternation, played twice ... both marking
   time in the same beat"). The mined `beat_attacks` table cannot make that distinction, which is why the draw
   already never rested against a resting beat and the pair still went limp. MEASURED on Bach first
   (`tools/research/probe_joint_stall.py`, the figure mine's own 54 windows): over the 35 x/4 movements the construction
   builds for, the subject sounds one pitch through 11 of 126 half bars and the companion sounds three or more in
   10 of those 11, never standing still with it (0 of 11, and 0 of 5 whole bars). Two conditions the corpus
   REFUTED, which is why the rule is stated per HALF BAR on the subject sounding exactly ONE pitch: at the crotchet
   beat there is no spine (both voices stand still together in 20 of 71 x/4 beats, 33 of 135 over every metre), and
   "the subject merely slows" is no condition either (at most two pitches over an x/4 half bar: the companion
   sounds three or more in only 26 of 37). Screening the committed library instead was REFUSED by the same ruling.
   Reach: the sweep's countersubjects at the next sweep, and -- today -- the inversion entry's free counter-line,
   which `inversion_counter` constructs through the same composer at COMPOSE time (4 of 200 line-frame rows and 6
   of 200 invertible-frame rows draw a different one; one of the 200 stops admitting an inversion entry). It costs
   no yield: 52 of 240 drafts against a still-tailed subject are refused and all 240 still build.
5. *Pairs and the gate.* Each subject gets the invertible sweep's per-subject budget, four draws in each of the five
   modes, as twenty constructed countersubjects, deduplicated by content; each becomes a `GeneratedSubjectPair`
   through `pair_export.to_generated_pair` (profile, answer, answer-clean stamped exactly as for a solved pair),
   `cs1_transform: cs_constructed`, and `evaluate_pair` gates it unchanged. The line rank keeps each subject's
   first-drawn survivor (4.6 item 6). The manifest header's `subject_source` records `countersubject: constructed`.
6. *Refusals lifted.* `--invertible false` sweeps with `--product complex`; the joint product still refuses a line
   frame (it has no frozen subject to construct against). *(Since 2026-09-16 the joint product is retired, so every
   sweep is the complex product and that refusal went with it; a 3-voice line sweep is still refused.)*

**What the goal requires that this design does not address.**
- *A motif of the countersubject's own.* Figures are drawn beat by beat; P1's figure SUCCESSION (single>single 15.6%,
  two-step>two-step 6.3%, more than independent draws give) is not modelled, and no cell of the countersubject is
  restated. Its identity is its figure mix and its conversation with the subject, not a recurring motif.
- *The population.* P1 is 48 fugues and 6 inventions, no sinfonia; its three per-beat tables come from the 244 crotchet
  beats of its 420 whole beats (#0493).
  Windows run 2 to 24 beats, longer than the 1-bar frame. BWV 873's catalogue key is wrong (C# major for a C# minor
  fugue; its 7 countersubject attacks are spelled three accidentals off) -- a catalogue defect, filed apart.
- *Beat, not metre.* All three per-beat tables are the CROTCHET beat on the 16th grid -- the beat is what they are
  distributions of, so every x/4 metre feeds them and no other beat width does (#0493, measured). A denominator other
  than 4 refuses, naming the table.
- *Entries.* The countersubject starts on the downbeat with the subject; Bach's is held over into the answer or
  enters after a rest in 26% of windows.
- *Stricter than Bach.* Untreated fifths, leaps into dissonance (38% of P1's leap targets) and rests are not
  constructed. (The claim that the gate's masked-resolution and exposed-second rules are stricter than Bach was
  measured on 2026-09-16 and is mostly FALSE as he sounds: see the relaxation below.)
- *Harmony.* The one-slot skeleton gives consonance, not root motion: nothing asks the countersubject to act as a bass
  (4.6 (a)-(c) stand, #0391 and #0368 unfolded).

**Predictions for the confirming sweep** (`--product complex --invertible false`, 100 seeds, both modes, 1 bar,
the same units as `output\subjects_complex_v3`; Bach P1 in brackets, the refuted line frame and the invertible frame
after them):
- C1 contour of the listed countersubjects: span 4.5-8 steps [6.2; line 13.4, invertible 7.2]; one direction only
  <= 15% [3.7%; 76.8%, 13.6%]; continuations 38-58% [48.4%; 94.8%, 78.1%].
- C2 motion: steps >= 60%, octave leaps <= 5% of leaps [75%, 3%].
- C3 density: listed countersubject mean 7.0-10.0 notes against a subject mean near 9 [onset ratio 0.96; line 6.61,
  invertible 8.93].
- C4 strong beats (`measure_frame_beats.py`, the verticals sounding at beats 1 and 3): third+sixth >= 70% [67%
  sounding at the strong beat, 76% at strong-beat attacks; line 81.9%, invertible 58.9%]; the beat-line continuation
  38-58% [44.6%; line 87.6%, invertible 52.1%].
- C5 yield: at least 3,600 subjects survive [the invertible sweep 3,810, the plain line sweep 3,693]; every listed row
  certifies at the octave.
- C6 wall time no longer than the plain line sweep's 14.7 min at the same worker count.
- C7 no listed subject changes: the listed subjects are a subset of the composed batch the invertible sweep composes
  from the same units, so the paired A/B finds at least 10 shared subjects per mode.

**Confirming sweep 1 (2026-09-15, first design, `output\subjects_line_cs`, 4.3 min): HARD STOP on C2.** Held: C1
(span 6.58, one direction 3.4%, continuations 47.1% -- Bach's 6.2 / 3.7% / 48.4%), C3 (8.32 notes against a 9.07-note
subject), C4 (strong-beat third+sixth 74.9%, beat-line continuations 44.6%), C5 (3,993 subjects, every listed row at
the octave), C6, C7 (39 and 36 shared subjects). Failed: C2, steps 52.1% (Bach 75%) and octave leaps 5.5% of leaps
(Bach 3%). The plunge is gone; the line leaps too much. Splitting the listed countersubjects' moves by where they land
(worktree `output\step4_line_ab\measure_cs_entry_moves.py`, `cs_entry_moves.out`; Bach's table 12 in
`bach_countersubjects_split.out`), predictions written before either ran and both held:

| moves | into a beat: step / leap / octave | inside a beat: step / leap | into the close: repeat / step |
|---|---|---|---|
| constructed, first design | 30.5% / 57.0% / 5.4% | 71.2% / 27.6% | 53.4% / 37.4% |
| invertible frame (solved) | 67.8% / 27.7% / 0.5% | 60.4% / 34.6% | 1.8% / 60.6% |
| Bach P1 | 75.2% / 18.9% / 2.6% (6th+) | 75.0% / 22.9% | -- |

*Root.* The first design drew a beat-line move from the previous SKELETON tone, independent of the figure notes
between. The move actually heard into the beat is then whatever closes the gap the figure left, and that is a leap.
Bach's beat line is the sum of his note moves: his moves into a beat and inside a beat share one motion mix. A second
defect, same table: the close took the NEAREST chord tone of the final slot, which is the previous note whenever it
already is one, so 53% of lines ended on a repeat. *Redesign (item 3 as now written):* every move, into a beat,
inside it by its operation, or into the close, is a note move from the mine's note motion; the close only filters its
targets to the arrival degrees; the beat-line tables become what the output is checked against. No weight, band or
threshold changed: the redesign removes an independent draw the corpus does not support.

**Predictions for confirming sweep 2** (same command, `output\subjects_line_cs2`): C2' moves into a beat >= 55%
steps, all moves >= 60% steps, octave leaps <= 5% of leaps, close repeats <= 15%; C1, C3, C4, C5, C6 and C7 as above.
The beat line is no longer drawn, so C4's beat-line continuation is now a genuine check of the emergent line.

**Second hard stop (2026-09-16, the targeted gate, before any sweep).** The redesign's own falsifier failed: over the
test batch (24 major and 24 minor composed subjects), 44 of 88 moves into a beat were steps (50%; C2' said >= 55%).
*Root, from the detector source.* At a beat onset the subject nearly always attacks as well, and a countersubject
step lands on a non-consonance more often than not. The first envelope then required BOTH attacking voices to be
passing notes. No detector asks that: `_check_pair_dissonance` accepts a dissonance either voice treats; the masked
resolution only forbids the subject leaping AWAY from it; the exposed second over a sustain only needs the subject to
resolve by step. A subject beat note approached by leap -- about half of them -- therefore refused every stepwise
countersubject entry that met it on a dissonance, roughly a third of the step candidates, which is the gap measured.
*Correction (item 4 (b) as now written):* when both voices attack a dissonance, the countersubject's passing note
plus the subject leaving by step suffice; the held-countersubject case keeps its passing subject. *What the prediction
got wrong:* Bach's 75% is not a target under this gate -- its masked-resolution and exposed-second rules are stricter
than his practice (the "stricter than Bach" item above) and still cost stepwise entries -- so C2' measured the wrong
claim. The design's claim is one note-motion mix: moves into a beat step about as often as moves inside one.
**Predictions for confirming sweep 2, restated:** moves into a beat 52-62% steps and within 15 points of the moves
inside a beat; close repeats <= 15%; octave leaps <= 5% of leaps; C1, C3, C4, C5, C6, C7 as above. All moves >= 60%
steps is kept as written and will be reported, held or failed.

**Third hard stop (2026-09-16, the targeted gate).** With the envelope corrected, the test batch's moves into a beat
stepped within 15 points of the moves inside one (that prediction held), but 10 of 40 lines still closed on a repeat
(25%; <= 15% predicted). *Root, on paper, missed before the run:* the close filters the note-move candidates to the
final slot's chord, and from a chord tone every step leaves the chord, so the filter strips the 75% step mass and the
mine's 4% repeat weight becomes a large share of what remains. *Rule (item 3 as now written):* the close arrives -- a
move onto the final chord, never a re-strike -- the same stance as the subject's close (4.2 step 4, reached by step or
by a leap). Repeats at the close are then absent by construction, so the test's close guard becomes a regression
guard, not a falsifier. This is the last correction this session makes to the composer: if confirming sweep 2 misses
any restated prediction, the composer stops for the operator's ruling.

**Fourth miss, and the stop (2026-09-16, the targeted gate).** With the close rule in, the same batch's random draws
changed, and the moves into a beat stepped 57% against 72% inside one: a gap just over the 15 points the redesign's
claim allows. The claim that passed one draw of 40 lines failed the next, so it is not established; no sweep 2 was
run. *What is and is not known.* Known: construction cures the plunge (sweep 1: span 6.6, one direction 3.4%,
continuations 47.1%, strong-beat thirds and sixths 74.9%, all Bach-like) at a yield above the invertible frame's (3,993
subjects) and a third of its wall time. Not known: whether the gate's own masked-resolution and exposed-second rules
leave room for Bach's stepwise entries at all, or whether the remaining gap is the forced-step departure a passing
entry imposes on the figure after it. That is measurable (count, at every beat entry of a batch, which envelope rule
refuses each step candidate) and the next session should measure it before any further change (#0418).
**Rulings owed:** (1) the ear on the first sweep's constructed countersubjects against the invertible frame (the blind
pairs); (2) whether a leapier-than-Bach but non-plunging countersubject is acceptable for the invention, or the
entry-step gap must close first; (3) whether the project gate's masked-resolution and exposed-second rules, stricter
than Bach, should bind a constructed countersubject at all.

**Rulings given (operator, 2026-09-16).**

1. **Ear: the constructed countersubject wins.** The blind pairs set sweep 1's constructed countersubjects (the
   FIRST design, before the three corrections above) against the invertible frame's solved ones, on the same
   subject. The key was read only after both rounds were answered.
   - *Major:* a pick in every pair; constructed 7, solved 3.
   - *Minor, pairs 6-10:* "least worse"; constructed 4, solved 1. The one solved win is a demo whose lower line
     already sits on top.
   - *Minor, pairs 1-5:* "pretty awful" in both versions. Both files share the subject, so the fault is the minor
     subject, or how those demos were built, not the countersubject. Its diagnosis is deferred by his ruling.
   - *Where he chose:* constructed 11, solved 4. Bob's notes-only read had major the other way, solved 7-3.
   - The answers and the unblinded result are in the main checkout's
     `output\pruned_worktrees\subject-library-repair\step4_line_ab\cs_ab_keys\` (deleted 2026-10-06).
2. **The leaps are acceptable.** A leapier-than-Bach but non-plunging countersubject is fine for the invention. The
   entry-step gap (#0418) is no longer a blocker; it is a measurement to report.
3. **The clash rules relax to Bach.** The gate's masked-resolution and exposed-second rules, stricter than Bach's
   practice, do not bind a constructed countersubject beyond what Bach does.

*Next, one session, measure first:*
- measure Bach's own practice at countersubject beat entries for those two rules, from the corpus, with the census
  #0418 names;
- relax `cs_build_envelope.admit` to that practice;
- re-sweep a line frame (`--invertible false`) and report the entry-step gap;
- promote the frame after the ear, and let the invention draw it (`invertible: false`, as ruled 2026-09-15).

**The clash rules relaxed to Bach's practice (2026-09-16, #0418).** Measured first, predictions written before each
run (worktree `serenda-wt\sg-constructed-cs`, `output\cs_bach_practice\`: `predictions.md`, and the scripts and
`.out` files named below).

*Bach* (`measure_bach_entry_clashes.py`; P1, the 54 windows above, 387 countersubject beat entries, 275 of them
stepwise). The gate's real detectors, run on his two lines:

| at his beat entries | masked_resolution | exposed_second_over_sustain |
|---|---|---|
| as he wrote them | 2 (0.5%) | 0 |
| countersubject moved an octave across | 12 (3.1%) | 1 (0.3%) |

The envelope's former proxy rules refused 49 of his 275 stepwise entries (17.8%): an answer note attacking inside
the entry note's span that is not a passing note 28, the entry note not left by step 12, both voices attacking and
the answer leaving by leap 9. A real detector (masked / exposed / unprepared) fires on only 5 of those 49 as he wrote
them, and on 14 with the countersubject an octave across. **So the §4.7 premise was wrong as he sounds: the gate's
masked-resolution and exposed-second rules are close to his practice (0.5% and 0%); what was stricter than Bach was
the envelope's own proxy.** (The octave-across column is harsher than the gate, which lifts the countersubject as
far as `certify.exchange_shift` needs, usually two octaves.)

*The constructed line* (`census_entry_refusals.py` on the cs_build_test batch, 24 C + 24 Am subjects): at every beat
entry the walk reached, 60.0% of the step candidates were refused -- both voices attacking and the subject leaving by
leap 57.1% of the refusals, a subject attack inside the note not passing 20.1%, parallels 12.8%, at or above the
subject 10.0%. With the countersubject lifted as the gate lifts it (24 semitones at 392 of 548 candidates, 36 at 66,
12 at 88), the exact detector conditions refuse only 33 of the 188 both-attack refusals and 9 of the 66 inside ones.
Three predictions missed and are recorded as misses: the refusal rate (said 35-50%), the parallel share (said 3-8%),
and, in a first census that lifted by one octave only, the detectors' share of the both-attack refusals (said
<= 30%, measured 53%; 18% once the lift is the gate's). The composed subjects leave beat notes by leap far more than
assumed, and 214 of the 415 non-consonant verticals met were seconds and sevenths.

*The relaxation* (`counterpoint.cs_build_clash`, item 4 (b) as now written). At a non-consonant vertical the envelope
now asks exactly what `masked_resolution`, `exposed_second_over_sustain` and `unprepared_dissonance` ask, in the
statement seat and with the countersubject lifted by the octave certification's exchange shift (a lower bound from
the notes placed; a lower later note only lifts it further, widening every lifted distance). A fault in the subject's
own treatment refuses the candidate; the countersubject's becomes a DEPARTURE its successor owes (a step, a falling
step, or a widest leap), and a last note that owes one fails verification. The equidistant-masker threshold moved to
`common.constants_piece.PIECE_MASK_EQUIDISTANT_MIN_SEMITONES`, shared by the detector and the envelope. Unchanged:
below the subject, parallels (fourths included), and rule (c), so a non-consonant countersubject note is still never
left by leap (the departure's widest leap binds only if (c) is ever relaxed). Unprepared dissonance is in the
relaxation though ruling 3 names only the other two: the old proxy anticipated all three detectors at once, and
relaxing it for two while keeping the proxy for the third would keep the refusals the ruling removes.

*What it does not address.* The gate itself is not relaxed: its hard kinds still refuse Bach's residual 0.5% (and
the octave certification the line frame requires, 3.1% for his lines). The detectors' pedal and arpeggiated-tritone
exemptions are not anticipated (stricter, rarely met). Leaps into dissonance (rule (c)), the fifth as a
non-consonance, rests and entries after a rest stay outside the construction.

*Confirmed on the test batch* (`entry_gap.py`): 48 of 48 lines built; moves into a beat step 78.0% and moves inside
one 78.4% (Bach 75.2 / 75.0); no line closes on a repeat. The gap is closed and #0418's strict xfail XPASSed as
predicted, so the marker is removed. Both shares landed above the predicted bands (62-72 / 66-75): with a fifth of the
refusals the walk mostly takes its first-ranked candidate, and the lines converge on the mine's own note motion
(75% steps). The census on the relaxed envelope refuses 21.8% of step candidates (predicted 18-30%).

*Confirming sweep 2* (`--length-bars 1 --metre 4/4 --harmonic-rhythm bar --mode both --seeds 100 --invertible false`,
sweep 1's units, 8 workers, 4.39 min, `output\subjects_line_cs2`; `check_sweep2_predictions.py`). Every restated
prediction held:

| measure | sweep 2 | predicted | sweep 1 | Bach P1 |
|---|---|---|---|---|
| moves into a beat / inside one: steps | 78.2% / 74.5% | >= 70%, within 10 | 30.5% / 71.2% | 75.2% / 75.0% |
| all moves: steps; octave leaps of leaps | 73.3%; 2.7% | >= 65%; <= 5% | 52.1%; 5.5% | 75%; 3% |
| close repeats | 0 | 0 | 53.4% | -- |
| span / one direction / continuations | 5.40 / 5.2% / 49.6% | 4.5-8 / <= 15% / 38-58% | 6.58 / 3.4% / 47.1% | 6.2 / 3.7% / 48.4% |
| CS notes (subject) | 8.13 (9.11) | 7-10 | 8.32 (9.07) | ratio 0.96 |
| strong-beat third+sixth; beat-line continuations | 61.6%; 48.6% | 60-75%; 38-58% | 74.9%; 44.6% | 67%; 44.6% |
| subjects; shared with the invertible frame per mode | 4,082; 38 / 38 | >= 3,900; >= 10 | 3,993; 39 / 36 | -- |

The strong-beat thirds and sixths fell 13 points, to the bottom of the band and below Bach: the relaxation admits
treated strong-beat dissonances (appoggiaturas, accented passing notes, suspensions) the proxy refused. Whether that
is heard as life or as roughness is the ear's question, not a checker's.

*Blind A/B for the ear* (`paired_relaxed_demos.py`, adapted from the step-4 builder). The same subjects, the envelope
before the relaxation (a sweep of the branch base `ecb03a82`, same units: into a beat 50.5% steps, inside 75.0%, span
6.41, strong-beat third+sixth 71.8%, 4,062 subjects) against the relaxed one; pairs whose two countersubjects are
identical are excluded. 10 pairs per mode in `d:\downloads\serenda\cs_relaxed_ab_blind\{major,minor}` (`pairs.txt`);
the keys in the worktree's `output\cs_bach_practiceb_keys\`. Each file: subject, countersubject, upright, the
octave exchange. Carried from the first A/B: the builder can sit the upper line an octave higher in section 3 than
in section 1 (the same in both files of a pair, as the subject is shared).

*Ear verdict (operator, blind, 2026-09-16; unblinded after both modes, `ab_keys\results_unblinded.txt`):* relaxed 11,
before-relaxation 8. Major relaxed 6-4; minor relaxed 5-4, minor pair 9 unpicked. A near split: the relaxation is not
heard as worse, and not clearly heard as better.

*Promotion and the confirming composes (operator ruling 2026-09-16: "keep relaxed").* Confirming sweep 2 promoted as
`4-4_1bar_bar_2v_line`, and the invention switched to `invertible: false`. `compose --genre invention --seed 1000`:
C major 0 errors, 5 warnings (drew `subject_C_6_348`); D minor 1 error (drew `subject_Am_2_184`), an unwarranted
raised leading tone in the subject itself, which the leading-tone speller raises when it leaps away. That affects 71
of 255 listed minor subjects in the invertible frame and 75 of 230 in the line frame, filed as #0462. Blind Bob on C:
NOT FIT. His faults trace to open findings, not to the frame: the broken first answer at bar 2, and the countersubject
seated two octaves above it (#0436), the parallel octaves at every inversion entry (bars 9, 18, 21, 24, 27; #0368),
and the episodes' struck sevenths and ninths over a rocking bass (#0439). One observation is this frame's own: the
drawn countersubject spans a fourth, ends where it began and shakes on two notes in its middle ("an ornament playing
at being a counter-subject"). The listed order keeps each subject's first-drawn survivor, with nothing asking for
direction, which is the "motif of its own" gap above.

### 4.8 Subject quality first (2026-09-29)

**The design, its predictions and its as-built record are `docs/Tier3_Design/subject_quality_first.md`**; this
section states the rulings and what of each is built. The operator listened to the library's top prizes and heard
every one faulty: prize_C_10_20 (C E D E E E E, "the subject only has 2 notes"), prize_C_42_09 and prize_Am_42_57 (C
C G G A A E E E C, "4 hammers"), prize_C_82_00 (G A B | E F G | C D E E G, "a 3-note scale sequenced by thirds"),
"all the top prizes are faulty". E011 does not bind: these are listener-named faults. **Built** (2026-09-29):
the shared vocabulary (P1), the voice-faithful heads mine and the library
head source (P2, P3), the spin census (P4), R1 on the countersubjects (P7) and the quality-first order (P8).
*(Status 2026-09-30: the LIBRARY COMPOSER is built too -- P5 and P6 as the design's addendum A1-A11 amends them
(the metric grid, clean seams, the leading-note duty, Bach's close, the operation chain, the whole-line falsifiers,
per-unit streams, the provenance stamp; §4.2 steps 1, 2, 4, 5 and 6 carry its notes) -- and the sweep composes
with it (`counterpoint.subject_library_compose`); the canons keep `gesture_compose`, identical by structure. Its
confirming census passed every stop rule (`subject_quality_first.md`, Verification, item 2 result). The octave
invertibility mode gained a law the library subjects exposed: no parallel perfect fourths
(`counterpoint_solver_legal_set.md` §20.2). Nothing here is re-swept yet: the committed frames predate all of
it. The paragraphs below keep their 2026-09-29 status; where one says "not built", read this note.)*

**R1 -- at most one re-struck note in each library line.** *"No more than ONE repeated note (adjacent re-struck
identical MIDI pitch) in each of the subject, CS1 and CS2 -- in the LIBRARY SWEEP only"* (not the closed canons'
on-demand subject, not imported subjects, not the compose-time inversion counter-line). Built: the bound
`LIBRARY_LINE_RESTRIKE_MAX = 1`, recorded under D018 as an operator-ruled BOUND, never a draw; ONE counter,
`counterpoint.line_restrikes.restrikes` (equal level AND equal alteration: G then G-sharp moves); and the cap on
both countersubjects in the library sweep -- a CP-SAT law on the solved CS1 and CS2 (`law_restrike`,
`counterpoint_solver_legal_set.md` §20.1), the constructed walk's `LineState`, and both statement gates as
falsifiers -- threaded as a REQUIRED `restrike_max`, `None` on every exempt path. Measured on 24 committed 1-bar
subjects x 5 modes x 4 paired draws: infeasible draws 3.12% -> 3.33% (+0.21 points, below the +0.6-0.7 predicted
because 2 of 3 binding draws re-solved to a one-re-strike line), CS1 lines over the cap 3/465 -> 0/464, every
subject keeps a survivor, solve time flat. The SUBJECT's own cap belongs to the library composer, not yet built;
until it lands an over-cap subject is demoted by the ledger's `restruck` fault, not refused. *(2026-09-30: built;
it meets the cap by construction and refuses an over-cap draft as a falsifier, and the sweep stamp records the
countersubject cap it ran under, `restrike_max`, bound once for the stamp and the gates (addendum A10).)*

**R2 -- Bach's full head vocabulary, re-extracted so no note leaks in.** Built: `tools/research/mine_subject_openings.py`
reads each preferred BWV movement's opening ONE PART at a time, the subject part chosen by imitation, into
`data/mined/_corpus/subject_heads.yaml` (948 heads of 1,351 movements: 529 imitated, 369 melody, 50 one-part as
committed -- 531 / 367 in the first mine, before reading the subject part in the metre in force at the origin
moved two openings to melody; the joint distribution of shape and rhythm, no top-40 cut), loaded by
`counterpoint.subject_heads_library`. The
library may draw only heads with at most one repeat and no same-letter chromatic pair, on the rhythms the same part
played (`draw_library_head`) -- since the metre addendum of 2026-09-29, only the rhythms of heads Bach started ON
A BEAT (the table's `start` key), because the library seats every head on the downbeat and a pickup rhythm seated
there displaces the metre (distinct rhythms at n = 3..6: 102/138/179/199 drawable -> 71/87/113/124 lending, as
committed). The canons keep `subject_geometry.yaml`'s `head_source`, byte-identical. Since 2026-09-30 the library
composer draws the new heads (P6).

**R3 -- the head-class quota prior recomputed from that vocabulary.** Built, CORRECTED against the design's
decision 9: `library_prior` is Bach's class shares over EVERY imitative and one-part head counted BEFORE the repeat
cap (the cap chooses which shapes a class may draw, never its share) -- scale .1880, neighbour .1661, hammer .1721,
arpeggio .2534, resolved_leap .1497, octave_frame .0706 in the first mine (as committed, over 579 openings: .1887,
.1675, .1727, .2509, .1503, .0699); `library_schedule(12, 'mixed')` gives arpeggio 3, hammer
2, neighbour 2, resolved_leap 2, scale 2, octave_frame 1 on both, so leap and triadic heads fill half the slots.
Hammer is .1721 (.1727), not the "near .20" shown to the operator (.1998 is the canons' old `corpus_prior`; with the
melody rows it was .1688). The prior orders the library (R5), and since 2026-09-30 the composer's quota reads it. The canons'
`corpus_prior`, `class_weights` and `schedule` are unchanged, now one-liners over shared cores.

**R4 -- the spin widening, a drawn chain of spin operations.** Built: the DATA. The spin parser
(`analysis.device.spin_parse*`) reads Bach's continuations after the head as a minimum-cost chain of the operations
`common.constants.SPIN_OPERATIONS` names (run, neigh, arp, leap_fill, osc, seq, inv, retro, seq_mod, frag, seq_new),
hand-labelled on 21 fixtures; `data/mined/_corpus/subject_spin.yaml` holds one census per head length h = 3..6 --
position roles, distinct operations per duration band, entry intervals and per-operation parameter marginals, rhythm kept,
holds -- as distributions only, with no phrase and no transition table, loaded and checked by
`counterpoint.spin_table`. At h = 3 Bach's continuation is arp .193, run .187, neigh .184, seq .116 (as committed:
run .190, arp .190, neigh .184, seq .116); the head restated first or only in 12.4%. Not built: the operations that
author from it and the chain that draws them (P5, P6). *(2026-09-30: built -- `counterpoint.spin_line`, `spin_figure`, `spin_restate`,
`spin_chain*`, §4.2 step 2's note.)*

**R5 -- the library ranking is SUBJECT QUALITY FIRST; the counterpoint tricks are nice to have, not essential.**
Built: one row per subject (capability, the old rung-first key renamed `_capability_key`, now only chooses each
subject's countersubject in an invertible or 3-voice frame; a line frame keeps its first-drawn one), then
fault-free subjects before faulted ones, one boolean over the ledger below, then head class at `library_prior`,
then note count at the group's own shares, then sweep order (§4.5; `subject_dcp_quality_order`). An order, never a
screen: every grail stays in the always-full prize span. Each manifest row stores `faults`, the header stamps
`order: quality_first`, `fault_ledger`, `fault_free_subjects`, `fault_free_by_class`, `listed_by_class`,
`_readme.csv` gains a `faults` column, and `tools/dcp/dcp_rerank_manifest.py` reports stored-vs-live disagreements.
Read-only on the committed `4-4_1bar_bar_2v`: 156 of its 306 grails are faulted (restruck 110, one_pitch_half 45,
sequenced_thrice 42, within_a_third 4); re-ranked, the prize span's top 12 are fault-free and cover all six
classes, the first faulted grail sits at 147 of 290, and the named prizes fall -- prize_C_42_09 10 -> 217,
prize_Am_42_57 58 -> 228, prize_C_10_20 21 -> 155 -- while prize_C_82_00 is lost to the countersubject cap.

**Q1 -- the R2 population: imitative and one-part openings only (581).** Built as the library's population filter
(`LIBRARY_HEAD_SELECTIONS`; 579 openings as committed, the metre-map fix having moved two to melody): the 367
`melody` openings (369 as committed; dance, aria and chorale incipits) stay in the mined table as
labelled provenance and are never read. Of the WTC fugues 41 of 48 yield a head (37 imitated, 4 labelled melody
because the five-note imitation test misses their answers; 7 stile-antico fugues refused by the plodding gate);
the inventions and sinfonias 15 of 15 each, all imitated.

**Q2 -- the tie-break below quality, class and note count: SWEEP ORDER.** Built: capability never orders
subjects. A capability tie-break would refill the 500-row listing from the ~14% stretto-certified survivors, the
static, friction-free material the operator heard as faulty (#0496, #0503); sweep order is a uniform sample, the
invention line frame's ear-approved order.

**Q3 -- the three bounds, each an operator-ruled bound under D018.** (a) No cell -- the head's or a fresh one -- is
stated three times in sequence: `SEQUENCE_STATEMENTS_MAX = 2` over ONE definition, `theory.cell_sequence` (a cell
of 2-4 intervals, statements at one constant transposition, run continuation excluded so a plain scale is never
its own sequence). (b) One pitch on at least half the notes sends a subject to the back. (c) A subject that never
leaves a third goes to the back. The composer's construction bound (a) awaits P5/P6; all three are LEDGER faults
now. *(2026-09-30: (a) is built into the library composer -- SEQ states the head's cell once, SEQ_NEW its fresh
cell exactly twice, and a draft with a cell stated three times is refused.)* **The listener-fault ledger** (`subject_generator.subject_faults.FAULT_LEDGER`; booleans only, no weight, no
count):

| id | the sentence | source | bound |
|---|---|---|---|
| `restruck` | "4 hammers" | the operator, of prize_C_42_09 / prize_Am_42_57; Bob: "restruck unison", "stammered repeats" | more than `LIBRARY_LINE_RESTRIKE_MAX` (1) re-struck MIDI notes |
| `within_a_third` | "The subject is not a subject" | Bob, of subject_C_0_24 (a measured zero over 55 Bach true subjects, a small n) | an ambitus of 2 diatonic steps or less |
| `one_pitch_half` | "the subject only has 2 notes" | the operator, of prize_C_10_20 | one MIDI pitch on at least 1/2 of the notes |
| `sequenced_thrice` | "a 3-note scale sequenced by thirds" | the operator, of prize_C_82_00 | a cell stated more than `SEQUENCE_STATEMENTS_MAX` (2) times in sequence |

Each bound is operator-ruled and recorded under D018 as a BOUND, not a decision drawn from a number; the falsifiable
half is each predicate's must-reject fixtures. A changed predicate takes a NEW id, so a stored id never changes
meaning. Over the committed frames' distinct subjects the ledger flags 52-56% in the 1-bar 2-voice frames and 86% in
the 2-bar ones (`sequenced_thrice` carries 382-386 of the 500 there): until the re-sweep, a 2-bar listed span is
mostly faulted rows. **The calibration read** (24 bare subjects drawn from the committed frames with
`random.Random(20260929)`, 4 per fault plus 8 matched fault-free controls, written blind by
`tools/bob_subject_sheet.py`) was READ on 2026-09-29, non-blocking. Bob developed 3 of the 24 and refused 6 of the 8
ledger-clean controls, naming METRE first, then seventh-drop restarts, abandoned leading notes, orbiting and
near-twins. The addendum answered those. His verbatim, key and sheets are in the main checkout's
`output\subject_quality\calibration\` (deleted 2026-10-06).

**The gate (2026-10-01, `subject_quality_first.md` Verification 8).** Bob refused all five bare-subject sheets of
the re-swept library; he developed 16 of 45 distinct subjects. A same-prompt control on the old library refused
all five too, developing 7 of 47, on the ledger's own faults. The new sheets' faults were measured against Bach and
the old library, and the refusal was OVERRIDDEN under the operator's ruling of 2026-09-30, *"if bach does it and
that's the only problem, override bob. bob is not infallible"*:
- endings off the chord: ruling E1;
- tritone and seventh leaps: Bach's rate in 1-bar subjects; about double it in 2-bar ones, inherited and halved;
- melodic-minor mixtures, every one in the idiomatic direction;
- the bar frame: inherited;
- near-twins: cut five- to seven-fold.

He passed one piece of five. Every refused piece's pre-change twin failed on the same fault families: the episodes,
the key plan and the voice-leading. So the piece refusals are inherited, and the re-struck subject is gone from all
five. Everything is archived in the main checkout's `output\subject_quality\gate\` (deleted 2026-10-06).

**E1 -- the endings (operator ruling 2026-09-29, `subject_quality_first.md` addendum).** The final degree of a
LIBRARY subject is drawn from Bach's measured subject endings conditioned on its opening degree, over ALL seven
degrees, so a library subject may end OFF the final chord and run on into its countersubject, as his do. It
supersedes, for the library path only, the 2026-09-15 uniform chord-tone arrival and the `arrives` chord-tone
refusal (§2.5, §4.2 step 4, §4.4); the canons keep both. Built: the DATA and its loader -- the `endings` section
of `data/mined/_corpus/subject_spin.yaml` (`analysis.device.subject_endings_census`: each imitated subject's last
note before the answer, read uncapped; 509 subjects, 22 skipped, as committed 508 / 21) and
`counterpoint.subject_endings.ending_weights`. Of Bach's subjects opening on the tonic, 40.9% end off the tonic
triad (41.0% as committed on the WTC-II-keys corpus, 2026-09-30). Not built: the library close that draws it (addendum A5), so from the 2026-09-29
re-sweep, not before, a composed library subject may end off the final chord. *(2026-09-30: built,
`counterpoint.library_close`, reading a `close` section beside `endings` in the same table: Bach reaches his last
note by step 63.0% of the time.)*

---

## 5. What changes, what stays, what is deleted (after the ear)

| Keep as is | Change | Delete after ear approval |
|---|---|---|
| the legal set and its conformance suite (feasible = legal, untouched) | `subject_dcp_bridge.collect_pairs_via_solver`: compose subjects, then layer CS | `solve_drawn`'s free-tail subject solve |
| `solve_layered`, `law_freeze`, `certify`, `pair_export`, `answer` | `library.fill_library`: per subject, per mode, CS draws | `head_pool` enumerated path and the km-template head rhythms |
| the per-attack objective (for the CS) | `rhythm_draw`: CS only | `rhythm_draw` for the subject tail |
| stretto scoring, the grail query, the intricacy ladder | `head_gesture`: widen to the class quota | `select.kopfmotiv_interest` and its `subject_interest` plumbing (dropped from the rank 2026-09-15) |
| the exposition recipes and the weaver | `subject_source_dcp`: add `generate_subject`, `solo` | |
| canon engine solver (unchanged; it gets better subjects) | canon draw: product A | |

**The right column is deleted (2026-09-16, Session 4).** The ear gate it waited on passed on 2026-09-15: the blind
ranking put the complex 1-bar frame at 13 of 20 winners against the joint frame's 0. Gone with it: `solve_drawn`;
`head_pool`, `head_gesture` and `head_rhythms` with the `km_template_catalogue` accessor and the `kopfmotiv_min_pool`
tunable; the head-first contract (`SolveFrame.head`, `law_head`) and the opening-degree contract
(`SolveFrame.opening_degree`, `law_opening`), which only the joint solve set; `rhythm_draw`'s soprano default (a draw
names its mix, and only countersubjects draw); `select.kopfmotiv_interest`, with `subject_interest` in the sweep
result, the manifest row, the `_readme.csv` column and the corpus geometry tool's `head_interest_score`; and the
`SG_SUBJECT_PRODUCT` / `SG_HEAD_SOURCE` switches with `--product`, `--head-source` and `--per-mode-limit`. What the
deletion does not address: the four frames the joint solve built (`4-4_2bar_bar_2v`, `3-4_1bar_bar_2v` and both
3-voice frames) stay as committed data that nothing can rebuild as it was, which holds while the weaver anchors
stay frozen, canons stay closed and no genre draws 3/4. *(2026-09-16, operator: those four frames are REMOVED; the
sinfonia's 3-voice frame is re-layered onto the composed invertible frame, the weaver anchors are retired, and the
legacy `canon` genre has no frame. See the library `_readme.md`.)*

---

## 6. Build order (four sessions, each additive, each ear-gated)

Every session: worktree first, predict on paper, one confirming compose, Bob then Chaz, log, ask before
commit. Tests written as built, run only at the gate, targeted. Fixtures that must reject ship with every
predicate (E007). No golden compares (E008).

**Session 1: the subject composer (product A), invention frame.**
Modules (proposed, under M006/M008): `gesture_class.py` (class quota, largest-remainder schedule),
`gesture_head.py` (widened selector; today's `head_gesture` is its resolved-leap case), `gesture_spin.py`
(the operators), `gesture_figure.py` (figure draws from `figure_recipes.yaml` currencies and lengths),
`gesture_close.py` (Kadenz), `gesture_compose.py` (zones on the budget, links, harmony landing),
`gesture_legal.py` (the single-line check), `subject_capabilities.py` (self/mirror stretto, `canon_admits`).
Prediction: 50 constructed 1-bar and 2-bar subjects, rendered as bare `.mid` to `d:\downloads\serenda`,
100% carry a head cell restated at least once, every long note on the crotchet grid, none ends mid-run.
Falsifiers: a chain that produces a four-note oscillation is refused; ~~a bare scale head without a second
gesture is refused~~ (withdrawn, §4.2 step 1); a close ending on a non-chord tone is refused; the class schedule over 100 draws lands
each class within its quota ±1. Ear gate: the operator ranks 10 constructed subjects against 10 current prizes,
blind order. **This session stops at the subject; no CS.**

**Session 2: the complex (product B) and the library.**
Generalise `solve_layered` to a 2-voice frame with voice 0 frozen; `fill_library` takes a subject; the sweep
writes both manifests; `DcpSubjectSource.generate_subject` and the `solo` rung; the canon family draws product
A. Prediction: on a 20-unit 1-bar sweep the invertible yield per subject falls, the grail count per unit does
not fall below the gesture probe's 60 per 20 units, the answer-clean refusal stays near 29%. Falsifiers: a
frozen subject that the CS solve alters is a defect (assert the exported subject equals the composed one); a
`solo` row must be refused by an `ordinary` draw. Ear gate: `compose --genre invention --seed 1000` on three
complexes (the Stage D protocol) and `canon_contrary`/`canon_third` C/1000 on three subjects; the #0349
measurements (dissonant-dyad share, staggered-onset share, sixteenth fraction) as the floor, the ear as the gate.

**Session 3: frames, currency, close by genre.**
Invention length drawn over 1–2 bars; canon currency eighth-based with holds; the duetto's grail-directed
selection; opening degree 3 widened where the genre allows (fork 6). Prediction: canon staggered onsets rise
toward Bach's 75 to 79%; the duetto grail pool grows. Ear gate: the canon A/B the operator asked for in #0349
("then re-audition journey and breathing on a good subject").

*Status (2026-09-17, measured).*
- **Canon currency:** built, auditioned and reverted (2026-09-04). Canons have been closed by operator ruling since
  2026-09-14.
- **Duetto grail-directed selection:** DONE by construction. The duetto draws `intricacy: grail`, and the grail rung
  requires a viable self stretto and a mirror stretto (`subject_source_dcp_select`).
- **Opening degree 3: NOT WARRANTED for the imitative genres.** Over Bach's 54 imitative P1 expositions (inventions,
  sinfonias, WTC fugues; canonical.db; main checkout `output\pruned_worktrees\sg-2bar-invention\measure_opening_degree.py`) the subject opens on degree 1 in 36 (67%), 5 in 15 (28%), 3 in 2 (4%, both
  fugues), 2 in 1, and every measurable invention opens on 1. The 18% share of degree 3 in `subject_geometry.yaml`
  is the top line of every opening, homophonic ones included, not an imitative subject.
- **Invention length over 1-2 bars: LANDED (#0468).** Bach's measurable invention subjects round up to 4 one-bar
  and 2 two-bar (`data/mined/inventions/subject_length.yaml` — re-measured 2026-09-18 by
  `tools/research/mine_subject_length.py` on the 2026-09-17 corpus: the same six works, the same lengths,
  the same `bars: {1: 4, 2: 2}`), and the invention now draws its length per seed from
  that table (`subject_length_source`). The first 2-bar probe's bar-29 errors were a grid disagreement between the key
  alignment and the entry loop, now one grid (`entry_planner_grid`). Over 24 seeds, 2-bar pieces compose 22 (18
  error-clean) against the 1-bar 24 (15). Both refusals are one subject whose episodes cannot develop it (L030).
  Blind Bob preferred the 2-bar invention in both pairs.

**Session 4: the ruler floor and the deletions.**
Compose pieces from the new library and check they sit in Bach's gesture region (`gesture_ruler`, a floor
never a score, ruling 2026-07-11); delete the retired paths (§5) in their own commit; sweep the docs
(`counterpoint_solver_legal_set.md` §11, `subject_gesture_first.md`, the library `_readme.md`, the genre
`_readme.md`, D020's wording, CLAUDE.md's subjects row).

*Status (2026-09-16).* The deletions and the doc sweep LANDED (§5). The ruler floor was BUILT the same day, as its
own session (`docs/Tier3_Design/gesture_floor.md`), and it FAILS the composed inventions.

- **Ruler.** Re-validated on `canonical.db`: it separates composers and not Bach from himself. ORDER holds for its
  tonal half only, because the rhythm half is duration shares a contour scramble cannot move.
- **Rule.** Neither suggested rule was a floor alone. NEAREST passed Bach's notes re-ordered into runs 200 times in
  200, and random-half self-separation refused Bach's own inventions. The floor is NEAREST (Bach's region is the
  nearest composer region) AND INSIDE (the set's centre sits no farther from Bach's than his farthest catalogued
  genre does), with sampling scatter discounted and Bach's ornaments signed.
- **Fixtures.** Rejecting fixtures on both tiers, including a composed directory of scale exercises.
- **Composed set.** 18 inventions from the complex 1-bar frame (24 seeds, 6 refused, #0438). They FAIL on both
  conditions: Telemann 2.58, Handel 2.64 and Bach 2.67 are nearly equidistant, and the centre shift is 2.43 against
  Bach's farthest genre at 2.27. The deviation is systemic: a melody that leaps in nearly every four-note span, with
  few turns or sequences, over a bass that holds and re-strikes notes where Bach's runs. That was predicted before
  composing.
- **Ear.** The operator heard three of the pieces as "all very pleasant", so the verdict stands as a provenance
  note and nothing changes (#0437, wontfix). The subject library is not implicated by anything measured: a
  one-bar subject is one bar of a 37-bar piece, and the set sits nowhere near the noodle controls.

---

## 7. Measure first (one probe, no architecture)

Before session 1, a scratchpad probe (no source edits) that constructs 200 subjects on the 1-bar and 2-bar
invention frames with the §4.2 rules in their simplest form (one head class each, one operator each) and
reports, against the corpus band:

| Metric | Library today | Bach 4/4 | Target |
|---|---|---|---|
| 3-note cell restated | 0.27 | 0.63 | inside the corpus spread |
| repeated-note transitions | 0.002 | 0.10 | non-zero, inside spread |
| long note on beat | 0.45 | 0.57 | inside spread |
| max same-value run (mean) | 4.1 | 6.2 | inside spread |
| contour arch | 0.23 | 0.39 | inside spread |

and, for 30 of them, whether a CS certifies at any distance under the frozen-subject solve (the yield floor for
session 2). If the constructed subjects do not move these numbers, the design is wrong and session 1 does not
start; if they move but the frozen-subject CS yield is near zero, the hybrid fork (§8) is taken instead.

---

## 8. Forks needing a ruling

1. **Construct versus pin-and-solve.** Recommended: construct the whole subject (§4.2). Alternative: pin the cell
   skeleton and let the solver fill one-beat links under the objective. Taken only if §7's CS yield collapses.
2. **Head class quota weights.** Recommended: corpus shares as the prior, scaled by the genre's
   `archetype_bias`; the ear tunes. Alternative: equal quota.
3. **Chord-tone landing as a construction rule for the solo line.** Recommended yes (it re-enters only the
   composer, not the pair laws, which stay as ruled 2026-08-17).
4. **Invention frame length.** Recommended: draw 1 or 2 bars per seed. Alternative: keep 1 bar and add the 2-bar
   as a second genre preset.
5. **Opening degree 3.** Recommended: admit it in the composer now; the answer transform needs the fork-6 rule
   before an imitative genre draws it.
6. **Subject window.** ~~Recommended~~ **BUILT 2026-09-05** (`canon_breathing_solution.md` Stage A1):
   `longest` is drawn per subject — crotchet mostly, minim sometimes — from the canon rhythm mine's own
   2-bar-window minim share, so the canon's held heads exist. `counterpoint/gesture_rhythm.py` is the
   draw; `subject_rhythm_source` is the genre key that selects the table, and `inventions` (the default)
   draws exactly the constants the composer used to hold, so every non-canon genre is unchanged.
7. **Deletion of the enumerated head path and the joint subject solve.** After the session-2 ear gate, never
   before. **DONE 2026-09-16** (§5): the gate passed 2026-09-15, 13 of 20 blind winners against the joint frame's 0.

---

## 9. What this does not address (stated, not hidden)

- **Affect.** The class quota is per genre; keying it by affect (Klage walks, Freude leaps) is a later, cheap
  extension of the same schedule.
- ~~**Rests inside a subject.**~~ **BUILT 2026-09-05** (Stage A2). The grid still has no rest variable and
  did not need one: the rest is not a slot but a SOUNDING LENGTH beside the inter-onset interval
  (`Subject.sounding`, `WeaveLine.sounding`), so the composer's budget arithmetic is untouched and the note
  simply stops early. A subject breathes at its seam; a subject that OPENS after a rest is still out of
  scope, and so is a rest anywhere but the breath.
- **Chromatic subjects** (the chromatic fourth, secondary dominants) stay out of scope, as the legal-set design
  §7 rules.
- **Metres other than 4/4.** The operators are metre-agnostic and the 3/4 strong-beat model was fixed in Stage
  B, but every number above is 4/4; 3/4, 3/8 and 6/8 need their own probe.
- **The harmonic skeleton of a 1-bar subject** is one slot. A subject that implies I then V inside the bar
  (BWV 772 does) wants the `half_bar` harmonic rhythm; the library frames are `bar`. A half-bar 1-bar frame is
  a sweep, not a code change, but it is not in the sessions above.
- **The episode and weaver** develop whatever subject they are given; they are not touched. A subject with a
  real cell should make the exchange/dovetail machinery's job easier (the certified fragments become the
  subject's own restatements), but that is a prediction to check, not a promise.

---

## 10. Do not repeat (consolidated from the rejections)

- No objective weight, cost or knob to make a tail characterful (design §8, the way of working's hard stop).
- No frequency draw of heads (G2), no Markov walk of the gesture grammar to make notes (#0118, #0350).
- No hard ranking of the rare class first and starving the majority (#0157).
- No template copying of a corpus phrase (corpus-learning postmortem; verbatim reuse is pastiche).
- No surface lever on the canon to fix a subject defect (#0349: run cap, augmentation).
- No loosening of the legal set to admit a characterful line; a line that is illegal is refused and redrawn.
- No mean test as acceptance; a distribution test over seeds (D018), then the operator's ear ranks A against B.
- The rung never leads the library order (R5, 2026-09-29): intricacy first put static, re-struck material at the top,
  and every top prize was heard faulty. Capability chooses a subject's countersubject, never its place (§4.8).
- Fault predicates are booleans; a changed predicate takes a NEW id, so a stored id never changes meaning. No count
  of flags and no weight: no exchange rate exists between two listeners' faults (§4.8).
- The spin table stores no phrase and no transition: no interval, level or operation list, no bigram section; a fresh
  cell is its kind, length and step, never the cell Bach wrote (`counterpoint.spin_table` refuses them, §4.8).
