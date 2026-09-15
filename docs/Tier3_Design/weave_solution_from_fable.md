# The Weave Method — a solution to `weave_problem_for_fable.md`

**Verdict first.** The problem is solved by a factorization: *every sonority the piece emits is an
image of certified material under a small algebra of transport operators, re-verified by the gate as
one whole surface; every source of life — key, register, role, alignment, fragmentation, order — lives
in coordinates that algebra leaves free.* The tension of §2 dissolves because cleanliness and
direction never compete for the same degrees of freedom. The method is demonstrated end-to-end on
Example A: an **18-bar, 3-voice A-minor piece built from the given complex, with zero counterpoint
errors, a real modulation to III with its own cadence, two strettos, voice-exchanged episodes, an
authentic final cadence (double suspension, G♯ ficta), and measured weave statistics inside or
adjacent to every mined target band** — while the BLOCK and LOOP failure signatures are measurably
gone. Examples B and C are demonstrated with constructed complexes per §4's provision. Everything is
deterministic; every note carries provenance.

Audition: `weave_A_woven.mid` (with `weave_A_block.mid` / `weave_A_loop.mid` as the failure foils),
`weave_B.mid`, `weave_C.mid` — copies in `d:\downloads\serenda\`. Prototype + outputs + audit
scripts: `D:\Downloads\weave_prototype\` (regenerate with the serenda venv python:
`exa_build.py`, `exb_build.py`, `exc_build.py`; each asserts zero faults and prints its
measurements).

---

## 1 · The governing principle

State it once, precisely:

> **Certification is transported, never stretched — and life lives in the transport coordinates.**
>
> A certified complex is not one artifact; it generates a *family* of clean sonorities under maps
> that preserve (or cheaply repair) its cleanliness. The realizer may only emit notes that are
> images of the complex (or of gate-certified derived objects) under that family. Everything the
> perceptual gate demands — direction, rotation, register drama, call-and-response, fragmentation —
> is expressed by **choosing the coordinates of those images**: which key station, which register
> permutation, which octave seat, which temporal subset, which alignment, which cell. Those
> coordinates are exactly what the certificate does not constrain, so varying them can never
> break it; and the finitely many points where a map *can* leak (quality flips under diatonic
> transport, seams between images, de-aligned overlaps) are closed by **one full-surface run of the
> same gate that certified the complex**, with a bounded, deterministic, certified-candidates-only
> repair search. The gate is the sole authority; the family is only a candidate generator.

Consequences:

- **The block** is the degenerate plan "one image, constant coordinates." The grammar constraints
  (rest schedule, subsets, staggered entries) are mandatory plan inputs, so the constant plan is
  outside the plan space.
- **The loop** is the degenerate plan "cyclic coordinates." The itinerary is *acyclic by
  construction* — a tonal journey with stations and a cadence target — and sequences march by step
  (each copy is a transposition, so per-voice literal repetition cannot accumulate). Cyclic plans
  are outside the plan space too.
- **Tenure vs cleanliness** (the §2 lever-tension) resolves because tenure is a *plan* property
  (a voice keeps subject-bearing material across an entry plus its continuation) while
  non-repetition is a *coordinate* property (the continuation differs in key/seat/subset from the
  statement). A voice can lead for bars without ever stating the same pitches twice.
- **Direction** is a plan gradient: the tonal itinerary supplies the harmonic journey; the
  *register plan* (octave seats + the transposition levels themselves) supplies each line's arch —
  the apex is the subject's own top note at the itinerary's maximal transposition, approached by
  ascending sequence copies. Direction costs nothing in cleanliness because both levers are
  transport coordinates.

## 2 · The method (algorithm)

**Inputs** (per §3): complex `{L0..L(N-1)}` + key/mode/metre/cell-unit/compasses + certified
orderings; mined weave grammar; formal frame incl. cadence targets; the gate.

**Step 0 — admission (upstream contract).** Before realization, compute the certified tables
(Step 1). The complex is *admissible* only if: every deployed register ordering certifies; at least
two whole-complex transposition levels besides 0 certify (stations exist); at least one 2-voice
sequence model certifies (episodes exist); the answer level certifies with at most a one-note
repair; and — for genres that demand it — the stretto/displacement table is non-empty. An
inadmissible complex is refused *upstream* (this is a certifier criterion for the complex source,
not a realizer patch). This closes the "searched tables might be empty" hole honestly: table
non-emptiness is part of the input contract, exactly as invertibility already is.

**Step 1 — certified tables** (all computed by the gate, once per complex, deterministic):

| Table | Content | Example A result |
|---|---|---|
| Orbit | which register permutations of the aligned complex certify (2 looped statements, seams included) | **all 6 perms clean** |
| Transposition | which whole-complex diatonic levels certify (all lines moved together; vertical sizes are preserved by construction, quality flips and melodic-quality flips are what's being checked) | **{−2, 0, +2, +3} clean**; +4 fails at exactly one point |
| Tonal answer | the minimal one-note repair at the answer level | **+4 clean with one ficta: CS2@+4's F→F♯**, turning the B/F tritone into a legal B-minor 6/4 — the classic tonal-answer adjustment, *derived, not styled* |
| Displacement | single-voice time-shifts of the aligned complex that certify (dovetail candidates) | CS2+1/4 clean in the 4 perms where S is not the bass |
| Stretto | S-vs-S overlaps (delta × diatonic offset × seats) that certify | **S vs S at the octave, delta 1/4 and 3/4** (a one-beat stretto exists) |
| Sequence models | short cell-pairs from the lines, certified over k diatonic copies with coherent stepped seats | **M1 = S[3:8] over CS1[0:3]** clean descending; its voice-exchanged form clean ascending |
| Cadence | clausula assembly: bass 5̂→1̂ from the frame; suspension voices from complex fragments in augmentation | 4–3 = S[6:8] (1̂→7̂ = A→G♯); 9–8 = CS1[3:5] (F→E) — the complex's own tails *are* the cadence |

**Step 2 — the plan.** An acyclic itinerary of stations (Example A: i → III → iv → V → i), realized
as: staggered **bar-aligned** entry blocks at stations (coordinates: voice-permutation from the
orbit, seats from the register plan, transposition from the table, subsets/breaths from the rest
grammar, optional displacement from the table); **modulating episodes** between stations (a
certified sequence model marched by step — descending toward relaxations, ascending toward
arrivals — with cells **voice-exchanged per copy** and the remaining voice on a **dwell**);
**strettos** from the table at the dramatic stations; **cadences** from the cadence table at the
arrival points, elided into the next block. Length is reached by stations and episodes, never by
repetition; on any station revisit at least one coordinate (perm, seat, subset, displacement,
model) must differ — a deterministic novelty rule.

**Step 3 — compile and gate.** Realize the plan left to right; run the gate on the *entire
surface*; on any fault, move to the next candidate in the fixed order for the offending block
(different dwell tone → different seat → breath-rest at the grammar-legal entry position →
different table entry). Candidates are always certified objects; the search never edits a note
in place and never rests a note *because* a fault named it.

**Step 4 — grammar-rest pass.** Register-graded fragmentation: clip short rests (an eighth or a
sixteenth) off long note tails, bass first, in deterministic order, keeping only clips the gate
accepts, until per-voice cell-length medians meet the mined targets. The rests are scheduled by
the *cell-length grammar*; the gate filters, it does not propose. (This is the §6-compliant
inverse of the refused "rest notes to silence faults": the grammar proposes, cleanliness disposes.)

**Step 5 — acceptance.** Zero gate faults; then the measured weave statistics and the perceptual
correlates (below) are compared to the mined bands. Fail → change plan coordinates, never rules.

**Determinism.** No RNG anywhere. Every search is fixed-order first-fit; every choice in the
demonstrations is a literal in the plan or a deterministic table lookup.

## 3 · Two laws the build discovered (now part of the method)

These emerged from gate faults during Example A and generalize:

**The metre-anchoring law.** The certificate is anchored to the metre: the complex's internal
dissonance treatment sits on specific metric strengths, so re-anchoring the whole complex to a
different bar position re-metrizes its neighbors/passings onto strong beats and breaks it. *Each
certified object carries a metric portability class*: the full complex is portable only
bar-to-bar; a cell whose internal dissonances are all sub-beat is portable beat-to-beat (that is
why episodes may run at half-bar stride while full entries are bar-aligned — and why cells, not
whole lines, are the currency of episodes). Cells also dodge melodic hazards whole lines hit
under transposition (S@+1 contains an illegal d5 leap; S[3:8]@+1 does not).

**The dwell law.** A support voice's held tone must be a chord tone of the *sounding copy* that is
**not** the moving cell's root-in-octaves — doubling the root parallels the sequence's own step
motion (guaranteed consecutive octaves). Prefer the copy's fifth or third; connect dwell tones by
step or small leap; enter late after a short rest to dovetail; if the next copy makes the held
tone dissonant it must satisfy the full suspension discipline (prepared consonant, resolving down
by step, resolution not doubled at attack). Dwell tones are octave-reseated tones *of the complex*
(named in provenance) — support is material, not fill.

## 4 · The gate (implemented, calibrated, falsifiable)

The checker implements §1's categories: parallel/consecutive perfects (P5/P8 classes, successive
both-sounding attacks, both voices moving); a unified dissonance law (attacked dissonance legal
only as step-approached-and-left passing/neighbor at strengths below the bar start; sustained
dissonance legal only as prepared suspension resolving down by step; P4 dissonant against the
lowest sounding voice only, with a consonant-6/4 exemption up to half-bar strength; d5/A4
dissonant everywhere); masked resolution (resolution pitch-class attacked simultaneously by
another voice); exposed 2nds/7ths over sustains (the unexcused attack-vs-sustain case); illegal
leaps (steps, 3rds, P4, P5, m6/M6 ascending only, P8; all else refused); compass; literal
repetition (identical bar ×3, identical contour ×4, per voice, consecutive).

Calibration: the given complex certifies **clean in all 6 register orderings over looped
statements** — the doc's premise holds under this reading of §1. Falsifiability: 17 fixtures the
gate must reject (parallels by similar and contrary motion, unprepared/unresolved/masked
suspensions, exposed clashes, 7th/tritone leaps, compass, literal and contour repeats, a bare
fourth posing as a 6/4) all reject; 5 clean controls (5th→6th, passing tone, suspension,
transposed sequence copies, a complete 6/4) all pass.

Two refinements came out of the adversarial audits — the verification loop hardening the gate
itself: (1) the 6/4 exemption must require the sixth to actually sound (an independent auditor
caught a bare compound fourth slipping through a vacuous subset test when the bass ended exactly
at the attack); (2) the parallels chain resets only on a **real breath** (a rest of at least an
eighth in either voice) — a 16th-note lift does not erase consecutive fifths to the ear. Both
fixes shipped with fixtures; Example A re-ran **byte-identical** under the tightened gate, and
Example C was repaired where the tightened gate now objected.

## 5 · Example A — the demonstration (§4-A criteria, one by one)

The 18-bar plan (bar numbers 1-based):

| Bars | Block | Coordinates |
|---|---|---|
| 1 | v0 S@0 solo (E4-seat) | first call, alone |
| 2 | v1 answer S@+4 + v0 CS1@+4 | pair-certified at +4; seam G4→G4 |
| 3 | full trio @0, perm CS2/CS1/S (bass takes S) | orbit entry |
| 4 | full trio @+4, perm CS1/CS2/S + **F♯ tonal repair** | bass answer; F♯ resolves up to the dwell G4 |
| 5–6 | Episode 1: M1 ×4 descending, v0/v2 weave, v1 dwells (G4·D4·E4·D4, syncopated) | lands on G = V-of-III |
| 7 | entry in III: trio @+2 home perm | the modulation arrives |
| 8 | counter-statement: v1 S@+2, v2 breathes then enters | drop-head breath |
| 9 | tenor statement: v2 S@+2 in its high register | bass apex bar |
| 10 | cadence in C: bass 2̂–5̂–1̂, twin suspensions (F5 over G, F4–E4 = CS1[3:5]) — **resolution elides into Episode 2** | III confirmed by its own cadence |
| 10–11 | Episode 2: M1 ×3 ascending, **cells voice-exchanged per copy** (treble and bass trade the S-tail and CS1-head cells), v1 dwells G3–A3–G3 | walks C→D→E roots to the home dominant |
| 12–13 | **Stretto @+3 (iv)**: bass leads, treble answers one beat later two octaves up — **treble apex A5**; v1 holds F3; exhale bridge | the climax |
| 14–15 | **Stretto @0 (rounding)**: bass leads at home, inner sings CS1 high (its apex F5, a deliberate crossing), treble follows at delta 3/4, inner adds the S-head at +1/4 — a compressed 3-way head-stretto | home regained |
| 16–18 | iv → V with 4–3 + 9–8 double suspension (A→G♯ = S[6:8] with ficta; F→E = CS1[3:5]) → i, whole-bar close | the arrival |

**Zero gate faults over all 18 bars.** Measured signatures against the mined targets and the two
foils (BLOCK = fixed aligned trio ×16; LOOP = per-bar rotation, exactly as §4 describes — and as
in the problem doc, the LOOP passes the gate with 0 errors, which is why the checker is only a
floor):

| Statistic | mined target | BLOCK | LOOP | **WOVEN** |
|---|---|---|---|---|
| gate errors | 0 | 6 (literal repeat) | 0 | **0** |
| rest % (pooled / post-entry) | ≈10 | 0.0 | 0.0 | 16.1 / ≈11 |
| rest length median (beats) | ≈0.5 | — | — | **0.75** |
| cell medians v0/v1/v2 (beats) | register-graded, bass shortest | 64/64/64 | 64/64/64 | **8.0 / 4.75 / 1.5** |
| all-3-attack % of all-3-sounding (16th grid) | 10–14 | 18.8 | 18.8 | **13.8** |
| busiest-voice switch /bar | ≈0.5 | 0.0 | 1.0 (flicker) | **0.59** |
| subject-bearer | rotating spans, changes at entries | one voice ×16 | every bar, period-3 photocopy | **10 spans over all 3 voices, ≤2 bars, all at entries** |
| support (hold-share while all sound) | inner most (≈47%) | degenerate | degenerate | **v1 = 44%** (v2 38, v0 18) |
| register pair gaps top/bottom (median semis) | ≈7 / ≈12 | 8 / 16 | 12 / 12 | **9 / 15** (asymmetry reproduced) |
| crossings (% of pair slots) | rare (≈3) | 0 | 0 | **4.8** (one deliberate zone) |
| line apexes (midi @ bar/18) | placed, per line | all at bar 1 | none | **v0 A5@12, v1 F5@14, v2 G4@9 — distinct, late, unique** |
| modulation / cadence | ≥1 real / arrives | none / stops | none / stops | **III with own cadence / V–i with ficta** |

Every §4-A named failure is resolved by a specific mechanism: *0% rest* → entry breaths +
grammar-rest pass; *fixed roles* → orbit permutations per entry; *all-attack wall* → episodes
(2 cells + dwell) and staggered entries; *top pair a seventh* → register plan (close top pair,
octave-based bottom); *photocopied cell* → acyclic itinerary + sequence marching (no voice ever
states the same bar twice consecutively); *lead flicker* → bar-aligned entries with continuations;
*no travel* → i→III→iv→V→i with sequences as the vehicles; *stops mid-figure* → clausula cadence
with elision discipline; *no arch* → apexes are the subject's own top notes at the itinerary's
maximal transpositions, one per voice, at distinct late bars.

Honest gaps, stated: pooled rest 16% vs ≈10 (the exposition and breath rests are counted; the
post-entry figure sits at ≈11); pair gaps ≈2 semitones wider than Bach's; the bass is slightly
over-fragmented (1.5 vs 2.75 beats). All three are tuning of the same levers, not method gaps.

**Independent verification.** The surface was adversarially audited by five independent checkers
built from the §1 law alone (no access to the generator's gate, each self-tested against planted
faults before being trusted): parallels — 0 violations over all pairs and 18 bars; dissonance —
289 pairs at attack moments, 77 dissonant, **every one excused** (69 step-approached-and-left,
5 suspensions including both double suspensions with unmasked staggered resolutions, 3 consonant
6/4s), 0 unprepared, 0 masked; melodic — all 221 contiguous joints in the legal set, sixths
ascending only, compass respected; repetition — maximum identical-bar run 1, maximum contour run 3
(the bass's three closing whole-note bars, under the threshold and non-identical); measurements —
every number in the table above independently recomputed and confirmed. The audit scripts sit
beside the generator (`audit_*.py`).

## 6 · Example B — 4 voices, 3/4, major, fugue frame

Constructed complex (C major, one 3/4 bar per line), found by deterministic first-fit search with
the gate as certifier: S = `1 5 4 3 1` (quarter–eighth–sixteenths–quarter), CS1 = a six-eighths
scale descent, CS2 = a syncopated third-oscillation, CS3 = three quarters. The search stages:
64/432/128 candidates per CS line → 13/71/23 survivors of the pairwise filter → the third tuple
at the full-permutation stage certified.

**The instructive result: under the tightened gate, no tuple in the search space certifies all
24 register orderings.** Quadruple counterpoint is genuinely scarce — so Example B exercises §1's
own scoping clause: the certificate covers **the orderings the music deploys**. Certified and
deployed: 16/24 orderings at home; 12/24 at the answer level +4 *only with* the recorded tonal
repair (CS1's F→F♯ — 0/24 without it); 12/24 at +3 (S's B→B♭); 3/24 at −2 (CS2 must be the
bass). This turns the §0 admission contract from prudence into necessity: for growing N, the
deployable-orbit table *is* the certificate, and the planner draws only from it.

Tables: 8 transposition levels with two one-note ficta repairs; a **10-entry stretto table**
(every clean stretto needs the third-voice dwell that completes the 6/4s — the dwell is part of
the table entry, not an afterthought); a **melodic inversion** of S clean against CS1 (axis 4);
six sequence models, two of them voice-exchangeable.

The 24-bar piece: exposition of four bar-aligned entries alternating subject and tonal answer
through all four voices → descending episode (alto dwelling per the dwell law) → vi entries at
−2 → **two inversion statements** → ascending voice-exchanged episode → IV entries at +3
(soprano apex C6, bar 15) → **two strettos from the table** (delta 1/2, then the tighter delta
1/4) → a four-bar cadence with 4–3, 9–8 and 7–6 suspensions whose resolutions are deliberately
**staggered** (simultaneous resolutions make parallel fifths — the gate taught that too). **Zero
gate faults over all 24 bars** (re-verified by an independent run of the build). Measurements:
four separated register bands (medians 72/64/55/45), cells register-graded 6.0/3.75/3.0/2.5
beats — bass chopped shortest, reproducing the mined grading; all-four-attack 5.1% of
all-four-sounding slots (a four-voice texture attacks together even more rarely); busiest-switch
0.57/bar; subject-bearer rotates through **all four voices**, holding across adjacent bars at
several boundaries (bearer change-rate 0.8/bar against the foil's 1.00; bar-attributed spans
reach 3); apexes late (bars 15/18/19/19 of 24; soprano/alto/tenor unique, the bass's apex pitch
recurs once in the stretto).

**Independent verification.** Same adversarial protocol, fresh four-voice checkers: parallels —
0 violations across all six pairs (362 moments, 132 perfect-class sonorities examined; the
breath-reset rule shown load-bearing, not decorative: three successions are legal only through
it); dissonance — 71 dissonant pairs at attacks, all excused (65 passing/neighbor, the bar-22
4–3/9–8/7–6 triple-suspension complex verified prepared, staggered, and unmasked, three complete
6/4s); melodic — all 209 contiguous joints legal, exactly four sixths, **all ascending**;
texture — cell grading, band separation, and the 5.1% dovetail confirmed to the decimal.

**The rotation-wall foil**, demanded by §4-B: the same 24 bars filled by a fixed period-4
rotation of the aligned complex. It is not even checker-clean — **35 faults** (23 parallels, 6
leaps, 6 dissonances) from the uncertified rotation seams — and its dead signature is measured:
0% rest in every voice, bearer flicker 1.00 per bar, every tenure span exactly 1, zero
modulation, zero cadence. (Period-4 rotation stays under the consecutive-repeat radar, so the
literal-repetition rule alone would not catch it — the perceptual measurements do, which is the
problem statement's own point: the checker is a floor.) The woven piece shares none of these
signatures, and its length is reached through six certified transposition levels, inversion,
two strettos, and voice-exchanged episodes — material variation, not rotation.

## 7 · Example C — trio texture, 6/8, minor

Constructed complex (certified first-shot in the *deployed* orbit — the point of C is that the
deployment group is a genre parameter, exactly as §1 scopes the certificate to "the register
orderings the music deploys"): S = fast upper (leap-then-steps head, 3+3 grouping), CS1 = fast
upper with a neighbor figure and a held dotted quarter (the "one moves while one holds" trio
behaviour lives inside the pair), CS2 = continuo bass (dotted-quarter anchor + walking eighths).
Certified: {S/CS1/CS2}, {CS1/S/CS2} (the uppers swap; the bass never moves), the pairs S+CS2 and
CS1+CS2 for one-upper-resting moments. Transpositions {−2,−1,0,+2,+3} clean; **+4 needs the same
F→F♯ repair as Example A** (the diatonic B/F pair is this key's universal quality-flip point —
the method's tonal-answer mechanism reproduced across genres). The 3/8 petite-stretto table came
back **empty** — the honest table-driven answer: this complex answers at whole bars only, which
the deployed-swap orbit already certifies.

The 16-bar piece: i (call/response) → VI (call/response) → ascending voice-exchanged episode →
III **arriving through its own 4–3 cadence, the resolution eliding into the III statement** →
ascending episode to the dominant → V bars with uniform E-minor ficta (F♯ entering *with* the
dominant, per modal practice; the treble apex B5 sits in the first V bar, and its F♯5 resolves
up by step into the next bar's G5) → home rounding → iv → V(4–3, G♯) → i. Zero gate faults.

Three build findings worth recording: (1) CS1's held 5̂ over CS2's 5̂ resolving to the next bar's
tonic makes parallel octaves at *every* bar seam — and the repair the gate accepts is exactly
what the genre grammar prescribes anyway: **the answering upper breathes before re-entering**
(the counterpoint law and the trio idiom converge on the same rest schedule). (2) The certified
tables carry excuse-context: the VI-station B–F tritone is legal only through B's stepwise
continuation into its held tone, so a breath-clip *there* is gate-refused — the rest pass can
only rest what the certificate's own excuse structure permits. (3) The independent audit caught
one violation the original gate missed (a bare fourth exposed when the bass's half-open window
closed exactly at an inner-voice attack) — the gate was tightened (see the gate section), the
walking bass rerouted an octave lower through the cadence (whose 5̂-arrival then breaks the
would-be fifths chain by *class change*: exactly why Bach's basses walk), and a bass breath at
the rounding's answer broke a four-bar contour run the stricter gate flagged.

Measured asymmetry — the grammar-as-parameter evidence, inverted from Example A on every axis:

| Statistic | Example A (sinfonia grammar) | **Example C (trio grammar)** |
|---|---|---|
| rest % v0/v1/v2 | 11.5 / 18.8 / 18.1 | **12.5 / 15.6 / 3.1** (bass ≈ never rests) |
| cell medians (beats) | 8.0 / 4.75 / 1.5 (bass chopped) | **7.5 / 4.25 / 23.25** (bass longest by far) |
| subject bearer | rotates through all three | **upper ping-pong per bar within sections; bass never** |
| hold-share while all sound | inner most (44%) | **bass 80.6% — the continuo floor** |
| crossings | 4.8% (one deliberate zone) | **0.0%** (uppers band-separated) |
| apexes | A5@12, F5@14, G4@9 | **B5@11, B4@12, E3@11** |
| grouping | 4/4 beat grid | all 224 attacks on the 1/16 grid; 81 on the 3/8 compound-group starts |

Same method, same operators, same gate — a different mined grammar in, a different genre out.

**Independent verification (repaired surface).** The same adversarial audit protocol as Example A,
fresh checkers, self-tested against planted faults: parallels — 0 violations (non-vacuous: 14/27/28
perfect-class sonorities per pair, every repetition broken by class change or a stationary voice);
dissonance — 89 dissonant pairs at attacks, all excused (79 passing/neighbor, 10 suspensions
including the bass suspensions, none masked), and **zero dissonant pairs at any bar start**;
melodic — all 211 contiguous joints legal, largest leap a P5, 72% stepwise; texture — bearer
alternation, cell asymmetry, zero crossings, and both upper apexes confirmed exactly.

## 8 · Success criteria (§5), answered

1. **Zero errors at length** — demonstrated (A: 18 bars; B and C as reported above), by
   construction + one full-surface gate.
2. **Perceptual gate** — the five requirements are delivered by named mechanisms and verified by
   structural correlates (the measurement tables): register separation (bands + rare deliberate
   crossings), role stability (bar-aligned entries, bearer spans, changes only at entries),
   rotating recessive prominence (dwell/hold rotation, inner-most support), call-and-response
   (staggered entries, answer forms, episodes' cell-trading), direction (itinerary + register
   plan + cadences; per-line placed apexes).
3. **Grammar match** — the mined distributions are inputs (targets of the rest pass, the
   displacement choice, the register plan) and outputs (measured, tabulated).
4. **Deterministic and grounded** — no RNG; every note's provenance names its operator chain
   (statement / cell copy / dwell-of-named-tone / clausula-with-fragment-sourcing).
5. **No degradation at length** — variation comes from the transport coordinates (stations ×
   perms × seats × subsets × alignments × models), a product space that grows with the tables,
   with the novelty rule forbidding coordinate-identical revisits; the checker's literal-repetition
   rule is the backstop, and it never fires.

The §2 tension, resolved explicitly: *material variation* = new coordinates for certified images
(free by construction); *per-line direction* = gradients over those coordinates (itinerary,
register plan); *counterpoint* = the images themselves plus one full-surface gate over the finite
residue (quality flips, seams, de-alignments) with certified-candidate repair. The three demands
never touch the same degree of freedom, so none is traded against another.

## 9 · What this buys the Sérenda realizer (dep-b)

This document is self-contained per the problem statement, but the mapping is direct: the mined
`weave_grammar.yaml` numbers are the Step-4/Step-5 targets; the realizer-wall findings are
answered point-for-point — *literal_repeat* by the acyclic itinerary + sequence marching,
*masked_resolution at seams* by the seam discipline (steps / small leaps / breath-rests, with the
suspension law enforced at every joint), *unprepared_dissonance under de-alignment* by the
displacement/stretto tables (de-aligned combinations are searched and certified offline, never
improvised). The "chop into cells and weave" mechanism is Step 2's episode engine: certified cell
pairs, voice-exchanged per copy, over a material dwell — roles rotate continuously while two weave
and one supports. The triple certifier's admission contract gains the Step-0 criteria (table
non-emptiness, answer repairability, spacing reachability).

## Appendix — regeneration

```
D:\Downloads\weave_prototype\
  model.py gate.py ops.py mine.py smf.py     the framework
  gate_fixtures.py calibrate.py              falsifiability + premise calibration
  tables.py probe2.py                        the certified tables for Example A
  exa_data.py exa_baselines.py exa_build.py  Example A (+ BLOCK/LOOP foils)
  exb_data/tables/build.py                   Example B (+ the rotation foil)
  exc_data/tables/build.py                   Example C
  audit_*.py auditB_*.py auditC_*.py         the INDEPENDENT verification checkers
  out_woven_{A,B,C}.json out_baselines.json  machine-readable surfaces + measurements
  score_dump.py                              human-readable score of any surface JSON
```

The copy vendored at `tools/weave_prototype/` dropped the `audit_*` checkers and their
`fixture_*.json` on 2026-09-15 (nothing ran them); read them under
`git show 0d63d788:tools/weave_prototype/`.

Run any `*_build.py` with the serenda venv python; each asserts zero faults, prints the
measurements, and writes its JSON + MIDI. Every build is deterministic — reruns are
byte-identical.
