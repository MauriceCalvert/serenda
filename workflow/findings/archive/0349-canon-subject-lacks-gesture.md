---
id: 349
slug: canon-subject-lacks-gesture
severity: medium
disposition: implemented
scope: canon.canon_engine
rules: [D020]
blocked_by: []
---

## Problem

The canon engine's surface **is** its subject, and the drawn subjects have no *gesture* — they are
legal 16th-note runs that satisfy the invertibility checker but carry none of the shape a real canon
subject has. Every complaint the operator's ear raised on the engine's canons traces to this one
place:

- **Too dissonant.** Measured on `canon_third`/`canon_contrary` C/1000 (16-bar body): **38–45 % of
  vertical dyads are dissonant**, with 25–27 harsh (semitone/tritone) per piece and runs of up to 5
  consecutive dissonances. Bach's own 2-voice canons are **12–27 %** (AoF: octave 20, third 27,
  fifth 12, contrary 19). Roughly double the rate.
- **Never breathes.** The two voices attack apart only **50–53 %** of the time versus Bach's
  **75–79 %** — the engine is near-lockstep, so every dissonance is an exposed fresh dyad instead of
  a passing tone against a held note. Bob (isolated) independently: *"the motion never breathes —
  wall to wall, motoric."*
- **Noodles.** Bob on the same file: *"the opening subject genuinely wriggles — an aimless,
  unmemorable subject."*

Because the cell solver's continuation is nothing but re-tiled contiguous slices of the drawn
subject (`canon_vocab.cell_vocabulary` → `canon_generator.append_cell`), the surface's rhythm and
contour ARE the subject's. A surface-side lever cannot fix it:

- A **run-cap** (break every fast run > 4 with a longer note — built, `SolverWeights.max_fast_run`)
  trims the worst runs but leaves the base a 16th: dissonance moved 45 %→41 %, staggering 53 %→53 %,
  16th-fraction 51 %→51 %. Measured, not guessed.
- **Augmentation** (mint the base at 2× so 16ths become 8ths) would slow the noodling without making
  it music — papering over the higher-level problem (operator, 2026-09-03).

D020 is satisfied (the canon does draw from the subject generator) — this is not a provenance
breach; it is that the generator's output for a canon has the *counterpoint* of a subject and none
of the *gesture*.

## What a real canon subject IS (corpus)

Mined slice `data/mined/canon2v/` — 11 two-voice canons (AoF alla Ottava/Decima/Duodecima/
Augmentation mvts 176–179, BWV 1075/1086 mvts 202/206, the BWV 1087 ground-canons 529–532, BWV 988
mvt 600). Genre-bound (a lower bound). The engine failed at phase-10 grammar mining *correctly*: a
canon is not a ground-plus-episodes texture — its pervasive devices are **modulate + trade**, not a
single ground. Faithfulness was checked (the notes were read right); musical value is the operator's
ear.

**Vocabulary — the atomic figures** (from the six substantial openings, leader before the follower
enters):

- **A head LEAP** that sets the tonal + register frame: down a 5th (176 octave, 177 third), up a 6th
  (179 contrary), up a 4th then an 8ve (202), or a filled 5th (206). This is the mined `leap` marginal
  (300, dominant) — a frame-setting attack, not noodling.
- **Stepwise spin (Fortspinnung)** immediately after, usually filling or continuing the leap
  (`A→D`, then `D-C#-D-E-D-E-F-G`, 176).
- **Neighbour turn** — a 3–4 note oscillation round a scale tone (`D-C#-D-E-D`).
- **Arpeggio** outlining the harmony (`D-F-A`, 177).
- **Arch** — descent-then-ascent (206) or ascent-then-descent (202).

**Grammar — how they combine:**

- **HEAD → SPIN → cadence.** A *weighted* head (the leap on a longer note: dotted-8th to dotted-half),
  then stepwise spinning-out decorated with neighbour turns and arpeggios, arching to a landmark
  (177's climax is bar 18, then a long descent to the nadir at the final bar).
- **8th-based, and it breathes.** Bach's non-octave canon subjects are 8th/quarter music with longer
  notes interspersed — 177 opens on dotted-*halves*, 179 threads *halves* between its 8ths/16ths, 202
  is steady quarters, 206 dotted-half + quarters. Only the octave canon (176) is 16th-dense — and
  that is the one texture the engine imitates for *all* of them. Mined currency, 177: **684 eighths to
  453 sixteenths**.
- **Dovetail.** Imitation degree 0.64; the conversation table shows one voice running while the other
  holds ("other"). The staggering is *built into the subject's rhythm* so the offset copy interlocks
  (177 dovetails 1752 times).

Caveat (dial, not law): the AoF canons are deliberately disjunct contrapuntal studies (leap-heavy
aggregate), while BWV 1086 is purely scalar — how singable vs how disjunct is set by ear.

## The fix (own session)

Compose the canon's subject **gesture-first**, then check it for canon-legality — the reverse of the
current enumerate-then-rank. In order: **a frame-setting head leap → a stepwise spin that fills it →
neighbour/arpeggio decoration → over an 8th base with longer notes breathing at the gesture seams.**
This connects to the operator's gesture-first subject-generator rethink (MEMORY `LIVE DIRECTION`,
"RETHINK SUBJECTS GESTURE-FIRST") and to the harmonic-journey spine already built for the canon
(`canon_schedule`, parked). It is a subject-generation problem, not a canon-surface one, so it earns
its own session.

## Evidence / repro

- Mined analysis: `data/mined/canon2v/` (`gesture_grammar.yaml`, `piece/*.txt`, `provenance.json` —
  stamp it against the corpus in front of you; ids do not survive a rebuild).
- Surface measurement: `compose --genre canon_third --home-key C --seed 1000`, then measure vertical
  dyads and staggered onsets on the `.note` (script in the 2026-09-03 session) — 45 % dissonant / 53 %
  staggered, versus Bach's 27 % / 79 %.

## Related

- The run-cap (`SolverWeights.max_fast_run`, breathing presets — LIVE) and the harmonic journey
  (`canon_schedule` / `canon_image._region_tables` / `key_plan: journey` — built, PARKED off, seam-killed)
  are LANDED on master as parked infrastructure (canon_engine.md §11.3, §11.5); both ride ON a good
  subject and are re-auditioned once this subject work lands.

## Update 2026-09-03 — the good subject now exists; a static-canon `literal_repeat` surfaced

SG Session 2 Phase 1 landed the on-demand gesture-first product-A subject the canon draws
(`--intricacy solo` → `DcpSubjectSource.generate_subject`, worktree `s/sg-complex`). The gesture
subject IS the shape this finding asked for (a crotchet head + arpeggio/leap → tonic close, not a
16th run). Auditioning them (`compose --genre canon_contrary/canon_third --home-key C --intricacy
solo`, seeds 1000/42/7) surfaced a SECOND, related defect: **the static single-key canon collapses
into a `literal_repeat` loop on self-similar subjects** — 3/6 solo pieces (contrary 42/7, third 7:
a 2-event cell walked ×38), and **the library baseline hits it too (`third_42`)**, so it is a
PRE-EXISTING canon-engine defect the static canon has always carried, merely triggered more often
by the (correctly) more cell-self-similar gesture subjects. This is the same root this finding
names — the static canon has no variety mechanism — and its fix is the parked harmonic journey
(each repetition in a new key is not a literal repeat). Operator ruling 2026-09-03: **leave the
`literal_repeat` to the journey re-audition** (this finding's own next step), and proceed with the
Session-2 complex (product B) first. So the journey re-audition now has both its blockers resolved
in principle: a gesture subject exists, and the `literal_repeat` it exposes is exactly what the
journey breaks.

## Update 2026-09-04 — shape landed; the journey ruled out for a strict pair; accompany it instead

Session `s/subject-shape`, all operator-approved by ear:

1. **Shape (the subject's gesture) — LANDED.** The composer's spin was a fixed `sequence + neighbour`
   chain that flattened every head into a tonic wiggle (design §4.2 step 2 was only half-built). Added
   the two SHAPE verbs the design names — `gesture_shape.leap_fill` (a leap answered by a run, an arch)
   and `gesture_shape.arpeggio` (a broken tonic triad) — keyed to the head's gesture (scale/hammer →
   leap-fill, leap/triadic → arpeggio, neighbour stays a gentle turn), register-aware so they stay in
   compass whatever the head's register. Bare subjects now go somewhere (ambitus ~a 7th, cell restated,
   arrive on the tonic); operator: "shape is right".
2. **The journey does NOT rescue the strict canon (re-auditioned, RULED OUT).** A shaped clean-cell
   subject makes the static canon's repetition an exact `literal_repeat` error — the checker now agrees
   with the ear. Re-enabling `key_plan: journey` on the shaped subjects split into two failure modes,
   neither clean: an F-using subject modulates but the lagging follower clashes (`unwarranted_chromatic`);
   a chord-tone subject that dodges the clash also dodges the modulation (C and G identical) and still
   `literal_repeat`s. A strict pair is either static or clashing — structural (canon_engine.md §11.3).
3. **The fix: accompany the strict pair with a free bass (R-5) — LANDED (operator's call).** New
   `contrary_accompanied` preset / `canon_contrary_accompanied` genre = the `contrary` pair + a
   `kind: free` walking bass (the `octave_accompanied` model over the contrary pair), on the distinct-body
   `sinfonia_trio`. Error-clean, no `literal_repeat`; the free bass carries the variety the strict pair
   cannot. Operator-approved by ear 2026-09-04.

RESIDUAL (finding kept OPEN): `canon_third` / `canon_fifth` are still bare strict pairs — a shaped solo
subject there will `literal_repeat` too; they want the same accompaniment (`third_accompanied` /
`fifth_accompanied` presets, the same one-line free-bass voice). The finding's "8th base with holds"
sub-goal was tried as a per-genre currency slice and REVERTED (it regressed dissonance without the holds
and did not move the ear); the shape verbs supersede it as the subject-quality fix.

## Update 2026-09-04b — accompanied third/fifth built (on harpsichord) + the free-bass register FLOAT
fixed; the JOURNEY is confirmed still open

Session `s/canon-accompany`. The RESIDUAL above is now built, and the ear surfaced the deeper problem.

1. **`third_accompanied` / `fifth_accompanied` built — scored for HARPSICHORD, not a distinct-body
   trio.** Operator ruling 2026-09-04: *"compose solely for harpsichord… a harpsichord is allowed to play
   up to 4 voices."* A canon at the third/fifth is a structural crossing, so a shared keyboard body is
   refused (L004) unless the preset declares the crossing PLANNED — `crossing_exempt: true` (honest for a
   canon: its images are invertible by construction). Both genres are `voice_count 3` on `harpsichord3`
   (the Goldberg accompanied-canon texture — two hands, one keyboard), error-clean, no `literal_repeat`.
   The two-staff engraving (PianoStaff, treble+bass, voices by stem direction) already handles the three
   voices — compose voices, engrave staves.
2. **The free-bass FLOAT is fixed at the root — as an ATTRACTOR, not a band (operator steer).** On a
   keyboard every voice's hard compass is the whole keyboard (a hand reaches anywhere), so register
   separation is a SOFT concern: the solver's spacing cost (ideal 7–14 DIATONIC STEPS — one to two
   octaves, not semitones — `solver_config.yaml`) is the attractor-to-ideal / repellor-from-clash.
   *(Since 2026-09-05 that attractor is the ADJACENT neighbour only, so the free bass has ONE well
   rather than two summed: `canon_engine.md` §11.10. It did not widen the bass; see Update
   2026-09-05 below.)* The float was a mis-seeded anchor: `_bass_anchor`
   seeded the free bass an octave below the PAIR CENTRE, which a non-octave follower (a tenth/twelfth
   ABOVE the leader) skews upward, planting the bass in the leader's register where its motivic statement
   climbs over the leader (blind-Bob: *"the bass keeps abandoning its register… no low anchor"*, 21
   leader/bass warnings on the third). Fix (`canon.canon_bass._bass_anchor`): seed an octave below the
   LOWER STRICT VOICE, and let the spacing repellor keep the wandering bass clear — no fixed bands, no
   clamping. Result: third 21→3 warnings, fifth 8→3, octave (`canon_engine`) 4→1 with its strict PAIR
   **byte-identical**; `contrary_accompanied` **byte-identical**. Additive across every accompanied canon.
3. **The JOURNEY is the remaining core — confirmed by ear.** Operator on all three (2026-09-04): *"they
   are all rather repetitive… there's no journey."* The register fix is texture; it does not make the
   music travel. The strict pair cannot modulate (the seam, §11.3), and the free bass is held to
   FUNCTIONAL-IN-KEY harmony (canon_engine.md §11.1) to avoid clashing with the home-key pair — harmonic
   rhythm, no harmonic travel. NEXT SESSION (this finding's own): give the free bass a real tonicizing /
   modulating itinerary (secondary dominants leaning to V/vi, real accidentals), composed against the
   fixed pair so the solver gates out the clash — travel without a full key change (the seam still blocks
   that). Reopens the §11.1 functional-in-key decision, ear-gated. Related: the third's longer body
   (`body_cycles 8`, carried from `third_above`) noodles up top (blind-Bob: *"patrols a flat ceiling"*) —
   a candidate `body_cycles 8→4` when the journey is taken up.

## Update 2026-09-04c — ROOT CAUSE: the dux is a limit cycle, because the span schedule was never
built. The journey is downstream of this.

Session `s/canon-repeat`. Operator, on `canon_third_accompanied` C/1000: *"bars 5 onwards soprano
melody is repeated verbatim several times (validator should have caught this) … i think we're not
respecting the specs, due to whack a mole? … fiddling with the bass won't fix these problems."*
All three readings are confirmed. Full diagnosis with every citation: canon_engine.md **§11.7**.
No code changed this session — the change reopens ruled decisions and needs the operator.

**Measured** (`.note` track 1, the dux, 202 notes / 18 bars): 85 % of its notes lie inside a
repeated 8-note (pitch,duration) figure; a 31-note block repeats verbatim mid-phrase (bar 3 b1 →
bar 6 b4.75); the most-common 8-gram recurs **13 times**, and all 23 of its repeated grams sit at
**one** pitch level; 10 distinct pitches, 7 pitch classes, **zero notes outside C major**. Real
Bach canon leaders, first statement, sectional repeat stripped: **0–6 %** coverage (AoF 176–179),
25 % (Goldberg 27); longest verbatim self-repeat 1–12 notes; recurrences at 2–3 pitch levels
(Bach *sequences* the shape); 11–12 pitch classes. The free bass reads **0 %** — inside Bach's
band. **The rut is entirely in the strict pair.**

**Root — one cause.** The continuation is a memoryless greedy walk over a periodic constraint
field, so it is a finite-state machine and must cycle:

1. **Tier4 §7's `span_schedule` was never built.** The spec's `SpanSlot` carries
   `family: "head"|"tail"|"cs"` and `span_schedule(…, rng)` is *"the ONE RNG use of the engine
   (A005)"*. The built `SpanSlot` has `start/end/key` only; `span_schedule` exists nowhere in
   `src/`. Deferred in Stage-2 commit `2adebc8c` and never returned to. `canon_solver._extend` has
   no spans at all. **The engine's only designed source of span-to-span contrast does not exist.**
2. `ordered_candidates` reads exactly one piece of state — `gen.pitch_levels[-1]`. Nothing records
   what has already been played.
3. The images are the generator delayed by the canon distance, so the field is periodic by
   construction (`canon_spans`: *"the chord at bar b equals the chord at bar b − distance"*).
   `_within_arch` and `_breathes` add only bounded state, so the machine is small and cycles fast:
   it enters the cycle at note 21 — the first note after the subject — and never leaves.
   `sol.nodes = 87` for ~30 appends: the DFS takes the first candidate almost every time.
4. **The only force opposing the cycle is the checker, inside the solver's own gate.**
   `literal_repeat` ∈ `PAIR_GATE_HARD_KINDS` fires at 3 consecutive strict-period copies, so the
   walk converges on the most repetitive line that stays legal: **every periodic run in the dux is
   exactly 2 copies** (the period-8 run is 23 events where 24 would fault). The piece is
   checker-clean because the generator optimises the checker — the failure mode
   `way_of_working.md` names.

**Three more spec items unbuilt**, each sharpening the cycle: `soft_clashes`/`unisons` are
hardcoded `0` at the sole call site, so `w_clash` (1.0, the largest weight) multiplies zero — the
`canon_gate._clashes` the spec names is reachable only from the retiring v1 stack; the
countersubject slices never reach the vocabulary (`extras` never passed); and there are **no link
notes** (Tier4 §10: *"opening + cells + links"*), so nothing perturbs a repeated cell choice.

**Whack-a-mole, named.** Each ear complaint was answered with a constraint on the walk rather than
the missing plan, and every constraint **shrank the state space and tightened the loop**:
`CANON_SIMILAR_RUN_LIMIT` (the bars 7–9 weakness), `_breathes` (§11.5), `_within_arch` (§11.2, the
shrill Am follower — a register clamp, the "knob" the hard stops forbid). Fixing register made
repetition worse.

**§11.1's decisive measurement was invalid.** *"A register-target cost on the dux walk changed the
output BYTE-for-byte nothing … steering the pair is a dead lever"* — it changed nothing because the
cost's dominant term is a hardcoded zero. It measured a stub. R-5 as a *conclusion*, the free bass
as the journey's only home, §11.1's functional-in-key holding, and this finding's own briefed next
step all rest on that void inference. The `third_accompanied.yaml` comment already conceded it in
writing: *"a self-similar gesture subject loops (literal_repeat, #0349). The free bass carries the
harmonic VARIETY."*

**§11.3 is narrower than stated.** Our own §2.1 corpus table: Bach's imperfect-interval locks are
tonal and **give at cadences** (Goldberg 6 f 0.86, 15 f 0.69, 21 f 0.72, with the break bars
listed). Goldberg 27 is a strict 2-voice canon with **no free bass** that modulates G→D→G→D→A→D,
PAC in D at bar 16, its leader sounding C♯ eleven times. The engine holds f = **1.00** and asserts
it. True: an f = 1.00 lock cannot modulate. Not established: that a canon cannot.

**The checker is not defective — it has a blind spot the corpus can close.** No shipped rule was
violated: `literal_repeat` missed by one note; `bar_shape_repeat` picks the lead by mean pitch
(here v0, the *image*, not the dux) and compares only adjacent bars, while the repeating cell is
⅝ of a bar and so out of phase with the bar grid by construction; `monotone_pitch_field` needs 32
bars, the piece is 18. What separates cleanly is **non-periodic quasi-repeat coverage** plus a
per-voice distinct-pitch floor: 0.851 for this dux against median 0.080 / max 0.356 over 76 real
two-part invention streams and ≤ 0.064 over the AoF canon lines (the only high real-Bach values are
written-out `|: :|` repeats — performance, not composition, A004). Scope: the **dux only** — the
image is a derived verbatim copy and must be exempt wholesale. No canon-scoped repetition check
exists today.

**Consequence: the previously-briefed next step is superseded.** Giving the free bass a tonicizing
itinerary would put travel underneath a line that is a loop. The pair is the voice the ear follows,
and it is the pair that is stuck. The journey is downstream of the walk.

**Proposed order (operator's ruling):** (1) build the unbuilt spec — `span_schedule` with its
`family` draw, the real `soft_clashes`, `extras`, the links; (2) add the canon-scoped dux
repetition measure with its Bach-calibrated floors as a fixture-backed checker; (3) *then* reopen
the journey, deciding separately whether the lock may give at a cadence as Bach's does.
`body_cycles 8→4` on the third stays a candidate but is now cosmetic against the above.

## Update 2026-09-04d — the span schedule BUILT; the rut is gone, the JOURNEY is what remains

Operator ruling on the 11.7 diagnosis: **build the unbuilt spec only; the journey is downstream and
stays parked.** Done, same session — `canon_engine.md` **section 11.8**. Built: Tier4 section 7's
`span_schedule` (each span drawing a cell FAMILY — the engine's one RNG use, A005), the real
`soft_clashes` from `canon_gate.soft_counts` (hardcoded 0 since Stage 2, so `w_clash` at 1.0 ordered
nothing), the countersubject slices in the vocabulary (`extras` never passed), and the link notes
(design 4.1/4.2, never built). The fidelity term reads against the span's drawn family, which is the
same term made position-dependent.

One design correction, forced by measurement and recorded in `canon_span_plan.span_at`: a span is a
REGION filled by one or more cells, not a slot holding exactly one. The literal one-cell tiling
terminates only when the vocabulary's durations are dense (the real audition subject solves a 16-bar
body in 21 nodes with no backtracking; an 8-note all-quarter line thrashes). The node budget is
re-scaled 50000 -> 2000: a span node does ~100x a Stage-2 node's work, and the budget bounds an
honest refusal.

**Measured, `canon_third_accompanied` C/1000 dux** — repeated-8-note-figure coverage **85.1% ->
11.7%** (real Bach 0-6% AoF, 25% Goldberg 27), longest verbatim self-repeat **31 -> 10** notes
(Bach 1-12), most-repeated figure **13x -> 2x** (Bach 2-3), repeated figures 23 -> 3. On the bare
`canon_third` the composed BODY alone goes **52.0% -> 0.0%**. Scores: smoothness 0.575 -> 0.729,
stepwise 0.48 -> 0.70, harmonic quality 0.516 -> 0.679, key correlation 0.795 -> 0.900. **Zero
errors on every engine canon** (octave, third, fifth, contrary + all three accompanied); none
refuses; solve effort unchanged (84 nodes vs 87). No canon is byte-identical -- every body is
re-composed, which is the point.

**WHAT REMAINS OPEN, and it is this finding's core.** Two things did not move, both correctly:

1. **No journey.** The dux still sounds 10 distinct pitches, 7 pitch classes, **not one note outside
   C major** -- unchanged. A `single` key plan has no accidental to reach for, so material variety
   cannot make a line travel. Bach's leaders reach 11-12 pitch classes in the same window.
2. **No SEQUENCE.** 11.7 predicted the link would let a repeated figure re-enter a step higher
   (Bach's shapes recur at 2-3 pitch levels; ours at 1). Measured after: shapes recurring at more
   than one level, still **0**. The cycle broke so completely that almost nothing recurs to sequence
   (3 repeated figures, each twice). Neither rut nor sequence is not sequence -- a deliberate
   Fortspinnung operator on the span schedule is the remaining design section 8 work.

So the next session on this finding is the JOURNEY plus Fortspinnung, on a dux that is no longer a
loop. The 11.7 question of whether the tonal lock may GIVE at a cadence as Bach's does (f 0.69-0.93,
Goldberg 27 modulating as a bare 2-voice pair) is still the operator's to rule.

Surfaced and filed separately, neither caused nor cured here: **#0352** (the 2-voice appended close
hammers the final tonic as 28 32nd-note attacks, byte-identical before and after) and **#0351** (the
repetition gate flags 10 of 1221 real Bach openings, all ground-bass or ostinato).

### Bob (blind, on the rebuilt piece) — and the arithmetic that blocks the briefed journey plan

Bob was fed only `canon_third_accompanied_C_1000.note` and his rubric. He does **not** report the
verbatim repetition — the complaint that opened this session is gone from his hearing. What he
reports instead, and what measurement confirms:

**The decisive one, and it is NEW.** *"Ten of the fourteen body bars contain all seven scale degrees
within the canonic pair alone. When every note of the key sounds in every bar, no chord is implied,
no dominant can be prepared, no key can be tonicised. The free bass could not modulate even if it
wanted to."* **Measured, and true — and PRE-EXISTING**: bars in which the strict pair alone sounds
all seven pitch classes are **13 of 16 before, 9 of 16 after** (the span walk improved it; it did not
cause it). This is an arithmetic obstacle to the plan this finding carried into the session — *give
the FREE BASS a tonicizing itinerary against the fixed pair*. A bass cannot tonicise under a pair
that is already sounding every degree of the key in most bars. So the journey work must FIRST thin
the pair's per-bar degree content (a chord-tone preference per span is the obvious lever, and the
span schedule is now the place to put one), or find the travel somewhere other than the bass.

The rest of his verdict, each traced (Chaz):

- *"Fourteen bars without a rest, without a long note"* — the vocabulary is slices of a 16th/8th
  subject and carries no rest and no long value; `max_fast_run` breaks a fast RUN with a longer note
  but cannot introduce silence. `canon_vocab.cell_vocabulary`, `canon_rhythm`. Section 11.5 already
  measured this insufficient. Unchanged by this session.
- *"The top line bumps the same ceiling; three parallel corridors of three semitones"* — the comes IS
  the dux plus nine diatonic steps, so its tessitura is the dux's translated; the dux is held by
  `within_arch` (`_DUX_ARCH_SPAN` 7) around `target_pl` 0, a restoring spring. Loosening the arch
  re-opens the shrill-follower drift it was built to stop (section 11.2). Unchanged.
- *"The bass is a pump — 81 of 101 notes inside a minor third"* — `canon_bass_plan.progression` holds
  one goal degree per journey phase and `mixed_grid` alternates a motivic statement with drawn
  walking cells; nothing gives it a line. This is the journey work. Unchanged.
- *"Three sour ninths"* — struck compound seconds between the dux and the free bass, none flagged
  (`unprepared_dissonance` is cadence-scoped). Measured **30 before, 9 after**: improved, not caused.
- *"The idea disappears after bar 7; bars 8-16 are undifferentiated spinning"* — the flip side of the
  fix, and the honest cost of it. The schedule draws a FAMILY per span; nothing RESTATES a placed
  cell transposed. That is the Fortspinnung operator the previous update named as remaining.
- *"The ending falls over — the top voice drops an octave onto a unison with the middle voice"* — the
  appended close is composed outside the canon with no register continuity from the body's last bar
  (`close_append`), the 3-voice sibling of #0352.

**Nothing Bob names is a regression from this session, and nothing he names is the defect it fixed.**
Everything on his list is either parked by ruling (the journey), already-recorded remaining work
(Fortspinnung, breathing), or pre-existing and separately filed (the close). The two things he
measured that DID move both moved the right way.


## Update 2026-09-04e — the blocker this finding carried is REFUTED by the corpus

**The premise Update 04d closed on is wrong, and the corpus is what says so.** That update recorded
Bob's blind verdict — *"ten of the fourteen body bars contain all seven scale degrees within the
canonic pair alone ... a free bass cannot tonicise under a pair sounding the whole key"* — and
concluded the journey was **arithmetically blocked** behind thinning the pair. Measured over
`canonical.db`'s nine Goldberg and four Art of Fugue canons (897 bars; pair identified by lag+shift
alignment, every free bass aligning at <= 0.27, section 2.1's own test):

| pair alone, per BAR | Bach accompanied (8 mvts) | Bach unaccompanied (5) | ours |
|---|---|---|---|
| distinct pitch classes | 5.77 | 6.97 | 6.38 |
| share of bars sounding all seven | **0.397** (0.194 - **0.929**) | 0.718 | **0.562** |

Goldberg 3 reads **0.929**, Goldberg 21 0.875, Goldberg 12 0.767, Goldberg 9 0.714 -- all over our
0.562, all with a free bass that tonicises freely. Removing the bass makes his pair DENSER (0.718).
The statistic is a proxy for note density: above ~12 pair notes per bar Bach sounds all seven degrees
in two bars of three. **The bar is not where Bach thins and the journey was never blocked.** Where he
does thin is the BEAT -- on-beat non-chord-tone fraction 0.177 against 0.379 at the bar.

**Where the engine IS out of band is the FREE BASS**, on four axes at 3.2-4.7 sd: on-beat chord
agreement 0.372 against his 0.692 (0.567-0.858); chromatic pitch classes per bar **0.000** against
0.466 (his floor is 0.156 and none of his eight reads zero); 6 distinct pitches against 12-25; a
9-semitone span against 20-36. Detail and method: `canon_engine.md` section 11.9.

**Also recorded there:** the engine has no harmonic plan at all -- three degenerate surrogates, one
of which (`canon_bass_plan.progression`) holds ONE goal degree per journey phase, literally
`[1]x7 + [5]x3 + [1]x6` for C/1000, and discards `plan_journey`'s own `tonicises` flag.

**And a correction to this finding's own numbers.** Updates 04c/04d reported *"shapes recurring at
more than one pitch level, still 0"* and concluded the engine never sequences. That was measured at
the eight-note FIGURE width; a sequence re-states one CELL a step on, and a cell is four or five
notes, so an eight-note window straddles the seam and cannot match a sequenced cell whatever the line
does. At cell width the same piece reads **7**. The claim was a property of the window.

**The harness now exists.** Every figure this finding has been judged by came from a scratch script
and none was reproducible. `canon/canon_metrics.py` (pure, fixture-backed) and
`tools/canon_measure.py` print each statistic beside its `canonical.db` band.

**An attempt to build the plan was made in the same session and THROWN AWAY.** It measured better on
paper (the bass from 6 distinct pitches to 12, its span 9 to 18 semitones, the first F sharp the
engine has sounded, zero false relations) and never cleared Bob, whose verdict is unchanged and whose
root cause this finding has not addressed: the drawn subject is unbroken figuration, so under a
strict canon no voice can rest, hold, or punctuate. The attempt is written up as an OPEN PROBLEM in
`docs/Tier3_Design/canon_breathing_brief.md`, including every approach that was tried and measured to
fail, so none of them is re-proposed. **That brief, not this finding, is where the work resumes.**

## Update 2026-09-05 — the free bass's register: the spacing cost is measured against the ADJACENT neighbour now, and it was not the cause

The episode solver folded every pairwise term over every frozen neighbour. For the accompanied
canon's free bass — two neighbours, both above it — that priced its register on the gap to a voice it
does not stand next to, and applied the 21-diatonic-step spacing ceiling across that voice, so the
bass could never sink more than `21 −` the pair's own span under the leader. Ruled and built
2026-09-05: the spacing cost, the HC2 ceiling and the voice-crossing cost are measured against the
ADJACENT neighbour on each side, per grid position (`episode.solver_path._adjacent_neighbours`,
`episode_solver.md` §5.10a). Pitch-class facts keep the full fold. No configured value changed.
Two-voice and middle-between-outers solves are byte-identical, and so is every strict PAIR.

**It did not widen the bass.** Body window, `tools/canon_measure.py`, against the same tree with the
fold restored: `canon_engine` 5 → 6 distinct pitches and 6 → 8 semitones; `canon_fifth_accompanied`
7 → 7 and 11 → 11; `canon_contrary_accompanied` 8 → **7** and 12 → **10**. Bach is 12–25 distinct and
20–36 semitones. All three compose 0 errors.

**The measurement that matters for this finding.** Recomputing the spacing cost each path pays, per
canonic voice, in the solver's own diatonic-step frame: the far voice was charging 28–53 % of it, not
the 95 % the ruling assumed — and **16 of 43 bass notes (22/43, 42/97 on the other two) sit 4–6
diatonic steps under the ADJACENT voice, inside the tight or critical band, paying 10–45 apiece.**
The bass is not held at a fixed offset by a distant well; it is held ABOVE its own free zone, paying
its neighbour's own cost to stay there. What puts it there is `canon_bass_plan`: half its notes carry
a `figure_target` at `figure_target_cost` = 5.0 per diatonic step — stronger than any spacing band —
seated by `_root_pos` in the octave nearest the lower strict voice less an octave, which is the TOP
EDGE of the free band, and the subject's own rising contour then carries the statement above it.

**So the register axis of this finding is still open, and the term to address is the seat, not a
cost.** Three probes have now named three different terms (the pitch-level bound, the spacing cost,
the figure target) and only the third survives a remove-the-term test. Full record:
`canon_breathing_solution.md` Stop 4 and `canon_engine.md` §11.10.

## Resolution (2026-09-05)

**The subject axis — the finding's title — is resolved and landed.** The seven engine canon genres draw
a COMPOSED product-A subject by default (`intricacy: solo`), with its duration window, seam breath,
breath-rest and close arrival drawn per subject from the mined canon rhythm table
(`data/mined/_corpus/canon_rhythm.yaml`, `subject_rhythm_source: canon`) — so a canon subject has a
head gesture, can hold a minim and can rest, which is what every one of Bach's thirteen canonic voices
does (`canon_breathing_solution.md` §2, Stop 1: six of seven genres hold a minim and five of seven rest
inside the 0.04–0.20 band at C/1000, all 0-error). The "8th base" this finding named was corrected by
the corpus: the base IS a sixteenth in 8 of 13 canons; what Bach adds is the hold and the rest.

**The journey axis this finding accreted is CLOSED BY RULING, not built.** Operator, 2026-09-05: the
canon journey was too ambitious. Harmonic travel for the accompanied canon (a key journey on the strict
pair; applied dominants declared on the inferred grid — built, measured to declare nothing on a pair
that sounds the whole key, deleted) and a free-bass register trajectory are dropped, not parked; every
preset runs the default four lag-cycles (an 8-bar body, the corpus length of a short single-key
canon); the audition set is the octave and the three `_accompanied` genres. Record:
`canon_breathing_solution.md` "Scope ruling", `canon_engine.md` §11.11.

The register axis (the free bass's span against Bach's 20–36 semitones) is stated as a known residual
in §11.11 and is not this finding's to carry further.

### Two findings that cite this one did NOT close with it

Recorded here so the canon close-out is not read as closing them (verified 2026-09-05):

- **#0352** (2-voice close hammers the final tonic) — its "2-voice canons only" scope claim is
  **refuted**: `invention C/1000` (a 2-voice, non-canon genre, 0 errors) shows the identical
  28-attack `C3` run of 32nds in bars 36–37. The root is the shared `cadence.close_append` 2-voice
  path. Open.
- **#0351** (repetition gate flags ground-bass canons) — `scope: checker.repetition`; the evidence
  is 10 real Bach corpus openings, not engine output. Only its proposed CURE was canon-shaped (an
  exemption pinned to `canon_spec`'s `cantus` voices) and must be re-sited on what survives. Open.
