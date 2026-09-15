# Engaging subjects for the imitative genres: the way out of the rut

Written as a study; nothing in the repository was changed by it. *(Corrected 2026-09-15: this line read "Study only";
its §6 build order has since landed in part — Session 1 (product A) @`a20aab6d` and Session 2 (product B, the `solo`
rung) @`b3e7b86d`, 2026-09-03; the subject shape verbs (§4.2 step 2, `gesture_shape`) @`2a243665`, 2026-09-04,
whose commit records Session 3's per-genre eighth-base canon currency as built, auditioned and reverted. Session 4's
§5 deletions are not done: `counterpoint/head_pool.py` and `solve_pref.solve_drawn` still exist.)* Sources read: `docs/Tier3_Design/subject_gesture_first.md`,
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
refused otherwise by `gesture_legal.arrives`.)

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

**Spin operators (the verbs), each with a corpus figure behind it.**

| Operator | What it does to the head cell | Corpus figure and currency |
|---|---|---|
| sequence(step, reps) | restate the cell at ±1 (or ±2) diatonic steps, 1 to 3 times | the descending-step sequence engine; canon corpus: ~1-beat motif at −2 semitones, several reps; BWV 784 within a bar |
| invert | mirror the cell's contour | `cell_images` sign-flip; mirror stretto |
| leap-fill | a leap resolved by a run in the opposite direction | BWV 775's cell; `F.scale` (16ths 84%, 3–5 notes, 60% descending) |
| decorate: neighbour / turn / oscillation | 3 to 6 notes around an axis | `V.neighbour` (342 cells, 16ths 82%), `F.osc_axis` (203, 16ths 67%, axis a 3rd/4th/5th), `V.turn` |
| decorate: arpeggio | broken chord, 3 to 4 notes | `F.arpeggio` (216 cells, **eighths 67%**, chord tones 100%) |
| hold (breath) | one long note at a seam | `F.hold` (150 cells, crotchet 84%); canon corpus threads halves between eighths |
| close | broaden and land on a chord tone of the final slot | Kadenz (spec: durations increase toward the end) |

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
  Legality: at least six notes with at least two note values before the close (operator ruling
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
   opening slot's chord tones (the leaps *are* the harmony); a scale head takes a leap or a turn as its second
   gesture so it is never a bare run. The head's cell is the head's own interval list (fork 4 as ruled).
2. **Spin.** Draw an operator chain from a per-genre distribution (a sequence at a step for the invention's
   `sequence` archetype; leap-fill and arpeggio for `triadic`; neighbour/turn decoration for `scalar`), each
   with its parameters drawn (step, reps, direction, figure length, currency). Apply the chain to the head cell,
   filling the frame's whole-note budget minus the close. Links between figures are at most one beat and by
   step (the canon engine's own rule), seated on the current slot's scale.
3. **Harmony under the line.** Each figure lands its accented notes on chord tones of the slot it falls in
   (the tonic slot for a one-bar frame, tonic then dominant for two bars). This is a construction rule, not a
   solver law: the operator ruled chord coverage out of the *pair* solver because two voices imply harmony;
   a solo line must imply its own, and BWV 784 is the demonstration that harmony is the engine.
4. **Close.** The last figure broadens (durations non-decreasing, the final note at least a crotchet on the
   frame's final strong position) and lands on a chord tone of the final slot, reached by step or by the
   head's own leap-back. The kadenz is a zone with a truthful boundary, so `zones` stops being a proportional
   heuristic.
5. **Breath.** A hold is placed where the operator chain has a seam and the currency distribution asks for one
   (the canon draws eighth-based currency with holds; the invention runs). The subject's duration window is
   drawn per D018 (`longest` mostly a crotchet, sometimes a minim, as the design's §3 allows), so the canon's
   dotted-half heads become possible.
6. **Legality.** Realise the line (degrees, pitch levels, spelled by the leading-tone rule) and check: at least
   six notes, at least two note values before the held close (both operator ruling 2026-09-15, on a
   four-crotchet 1-bar subject: "unacceptable, shouldn't even be generated"), compass,
   the leap ceiling, no augmented second, D006 (no four-note oscillation, no palindrome across the spin). A
   line that fails is refused and the composer draws again; nothing is patched (D008, L021).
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
verbs polymorphic under transposition, inversion and re-rhythmisation; only distributions are read from the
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
| invention | 4/4, 1 bar today; draw 1 or 2 bars per D018 (Bach's inventions are 1–2 bars) | ordinary+ | sixteenth base, few holds | scale+leap, arpeggio, resolved leap | arrives on a chord tone of the final slot, drawn uniformly (the tonic triad on the 1-bar frame; built 2026-09-15) |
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
  stem.
- `GeneratedSubjectPair` is untouched for consumers; a small frozen `Subject` DTO is added, and
  `DcpSubjectSource.generate_subject(brief)` returns it. The canon model and engine take it through a
  `subject_line(subject)` overload (they read only subject fields today).
- The intricacy constants gain `solo` below `ordinary`; `_meets_intricacy` is unchanged above it.
- The sweep tool gains `--product {joint,complex}` (built; the manifest header stamps the product as
  `subject_source`, 2026-09-15); `--head-source` and the enumerated pool stay as the byte-identical
  default until the ear approves, then both retire in their own commit.
- `zones` become truthful for every row; the episode planner and exordium already read them.
- **The listed order is density-neutral** (operator ruling 2026-09-15, measured the same day). A compose draws
  `seed % n` over the listed `subjects:` span, so which survivors get listed IS the library. Rebuilding the
  promoted complex 1-bar sweep's composed population exactly (every logged survivor found in it) showed that
  certification passes 98% of composed subjects without thinning them (7.85 notes), while the rank listed
  6.79 notes from a 7.91-note survivor pool and doubled the five-notes-or-fewer share to 18.8%. Two keys did
  it: the stretto rungs favour sparse lines (6.9 notes), and the rich rung listed only its top tenth by CS
  rhythmic life, a score that rises against a sparse subject (dovetail 8.4 at five or six notes, 7.2 at
  eight). Inside each head class the rank now alternates note counts at the class's own survivor shares
  (`subject_dcp_result_rank`). The grail and tour rungs are listed whole, so they stay as thin as the
  composer makes their members. A Bach density target was considered and dropped: no two-part invention has
  a 1-bar subject, and the composer's own distribution is already corpus-grounded.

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
Falsifiers: a chain that produces a four-note oscillation is refused; a bare scale head without a second
gesture is refused; a close ending on a non-chord tone is refused; the class schedule over 100 draws lands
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

**Session 4: the ruler floor and the deletions.**
Compose pieces from the new library and check they sit in Bach's gesture region (`gesture_ruler`, a floor
never a score, ruling 2026-07-11); delete the retired paths (§5) in their own commit; sweep the docs
(`counterpoint_solver_legal_set.md` §11, `subject_gesture_first.md`, the library `_readme.md`, the genre
`_readme.md`, D020's wording, CLAUDE.md's subjects row).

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
   before.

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
