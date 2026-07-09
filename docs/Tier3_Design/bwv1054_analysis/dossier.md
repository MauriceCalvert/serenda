# BWV 1054 GENRE DOSSIER — Bach concerto-allegro for the serenda engine

**Target:** BWV 1054/i (Harpsichord Concerto in D, 4/4, 174 bars; Bach's own −2-semitone
transcription of BWV 1042/i in E). Evidence base: five verified lens reports on the target
(form, anatomy, episodes, harmony, two-voice reduction — every claim below reflects the
adversarial verification where it corrected a lens report) plus seven comparative witnesses:
BWV 1042/i (profile 1697, the violin original), 1052/i (1252, Dm), 1053/i (1257, E),
1055/i (1249, A), 1056/i (1260, Fm), 1058/i (1264, Gm, from BWV 1041), and the Italian
Concerto 971/i (1241, F, one keyboard).

Conventions: 1-based bars; PAC/arrival positions quoted as `bar.beat`; letter chords, no
roman numerals; sharp-default internal spelling, engraved output enharmonic per house rule.
Quoted pitch strings are **evidence of classes, never templates** — Part V governs reuse.

---

## Part I — INVARIANT GRAMMAR (shared across the witnesses)

### I.1 The form program (top level)

Every witness is a **ritornello alternation**: an opening ritornello R1 that closes PAC in
the tonic, then tutti returns (full, tail-only, head-only, or 1-bar pillar) alternating with
solo episodes, a solo-dominated middle that owns the minor keys, at least one **refused
homecoming**, and a closing tonic statement that restates opening material.

Two closing conventions exist in the corpus — a planner must choose one:

- **Da-capo family** (1054, 1042, 1053, 971): the whole opening block A returns
  near-verbatim. 1054: bars 123–174 ≈ bars 1–52 (verified: ~96–99% of events identical
  after grid rounding; residue = ornament-timing reflows, two single-pitch swaps, and a
  **recomposed final bar** — bar 174 truncates bar 52 at its beat-3 PAC and adds a
  written-out closing turn, omitting bar 52's walk-down link). 1053: 62-bar A repeated
  literally. 971: 30-bar R1 repeated byte-level.
- **Suffix-reprise family** (1052, 1055, 1056, 1058): only the final ritornello returns,
  and it may be a *suffix* of R1 (1056 recaps bars 13–20, not the head; 1058 recaps R1's
  second half; 1055 recaps R1 minus its epilog expansion; 1052 embeds a note-identical
  reprise of its 6 unison limbs inside an expanded final tutti).

Rule extracted: **use a da capo when A is a closed tonic block** (begins and ends PAC in
the home key with a complete interior key-excursion); use a suffix reprise when R1 itself
modulates (1058's R1 ends PAC in the dominant minor) or when the movement is
through-composed. The da capo needs no retransition: 1054 and 1042 butt the far-key minor
PAC directly against the tonic head (third-relation splice, §I.5); the *only*
precondition observed is that the returning material opens with a root-position tonic
hammer that re-asserts the key by force.

### I.2 Ritornello anatomy — limb types and functional contracts

The ritornello is a **phase-bank of separable limbs**, not a block. Across all eight
witnesses the same three macro-functions appear (Vordersatz / Fortspinnung / Epilog),
realised as 3–7 concrete limbs. Contracts:

| limb type | contract | witnesses |
|---|---|---|
| **HEAD (Vordersatz)** | plants the tonic; harmonically static (tonic prolongation over root pedal/octaves), rhythmically two-state (pillar strikes → running figuration); ends kinetically open, never with a cadence. It is the **key-arrival certificate**: a key counts as "reached" only when the head restates on the new tonic (1054 §harmony rule 1; 1055's 2-bar head-tags; 1056's motto; 1052's L1) | all 8 |
| **SPIN (Fortspinnung)** | drives away from the tonic through a sequence engine (default: falling fifths at half-bar harmonic rhythm); 1–3 waves; the bass is the motor (scale-octave sweeps or walking 8ths); ends OPEN on a dominant arrival | all 8 |
| **CLOSE/EPILOG** | the cadence machine: suspension/sigh material, a pre-cadence lift, a cadential climb, and a terminal close formula landing the tonic; the close formula is a **portable cadence object** restated transposed at every key station (1042 §3; 1052's L6 sigh-cadence tag; 1055's trill-cadence) — cadence *identity*, not cadence variety | all 8 |

Joint contract: each limb ends at a seam where later returns may cut. The open joints are
**dominant arrivals** (1054 has exactly two inside R1: post-walk-up at 3.3 and
post-cascade at 8.3); the one closed end is the Epilog's PAC. In 1054/1042 every
structural landing is **beat 3** of its bar, with beats 3.5–4.5 belonging to the next
unit's anacrusis (verified; the lens-form report's two "beat 1" PACs were corrected to
beat 3). In 1053 the equivalent is the notated half-bar. General rule: **the cadence
lands mid-metric-cycle and the remainder of the bar is already the next unit.**

### I.3 Return / surgery rules

1. **Returns quote limb subsets, never re-run the whole** (except the frame). Legal cuts:
   head-only (key signal), tail-only (Spin+Close, when the head just sounded), Epilog-only
   (1042 R4), 1-bar pillar (1058 re-anchors with its bar-3 "motion bar" three times;
   1055's 2-bar head-tags). The union of all returns covers the full ritornello.
2. **Never restate the same limb twice in a row in the same key.**
3. **Complementarity**: in 1054 head and tail reunite only at the frame — interior
   statements are head-only (R2) or tail-only (R3 in the dominant, R5 at home). A tonic
   head-interjection mid-part (1054 bars 35–39, hammer sequenced up through the triad
   with a flat-7 subdominant tilt) substitutes for a head in the final tail-only return.
4. **Returns re-elaborate, they do not photocopy** (verifier correction, load-bearing):
   1054's "verbatim" home return R5 (43–52) matches bars 4–11 in phase order and downbeat
   harmonies but ~30% of events differ **in all six tracks** — re-voiced inners, bass an
   octave displaced, inserted solo cascade, recomposed close. Rule: keep phase sequence +
   downbeat harmony + cell classes; re-instantiate the surface.
5. **Solo may overlap a return**: enter under the codetta (1054 bar 11.3 — the solo run
   starts ON the resolution beat), embroider the Close while strings carry it, or insert
   a 1–2-bar cascade *inside* the final Epilog between its cells, carrying the registral
   summit (1054: D6 at 49.1; the summit is rationed to this spot plus the far-point zone).
6. **Echo insertion**: a pre-cadence cell may be restated 1–2× piano (texture thinned,
   low bass out) between Epilog cells; echoes change scoring, never harmony.
7. **Minor keys never get the full ritornello** — head+consequent quotes or Epilog
   vocabulary only (1054 §4.2; consistent with 1052 where full minor statements exist
   but 1052 is a minor-mode movement).

### I.4 Episode grammar (launch / travel / close)

Fixed skeleton, every episode in every witness parses as:
**launch verb → motion module(s) → standing on the target dominant → cadence formula →
seam verb.**

Launch verbs (pick one):
- *elide* — solo enters on the tutti's cadence landing beat (default; all witnesses);
- *carrier swap* — solo takes over the running-16th stream mid-figure, no seam chord
  (1054 bar 17.3; 1042 bar 17);
- *lament link* — a bass link inside the cadence bar converts the tonic to the relative
  minor's entry (1054 52→53);
- *post-cadence run with flat-7 tilt* — the just-won tonic takes its minor 7th and slides
  subdominant-ward (1054 bar 34.3; 971's fingerprint, also 1055 bars 21/44);
- *hijack* — a fully prepared dominant is stolen: bass leaves degree 5 by chromatic step
  descent instead of resolving (1054 105.3→107; 1042 105–107; 971 bar 129 deceptive).
  Reserved for the structural climax, once per movement.

Motion modules = one figuration class × one sequence model (§I.7). Episodes contain **no
free-floating themes**: figuration derives from ritornello cells (1054, 1042, 1056, 1058)
or from neutral key-portable cells (1053); the 16th-note motor never breaks across a seam.

Standing: 2 bars of dominant pedal is normal; the climax standing is doubled (4 bars) and
its sequence inverted to *climb* (1054 110–113: the (upper, peak) pair rises one step per
BAR — verifier corrected the lens report's "per half-bar"). Dominant standings gate every
structural return in all eight witnesses; length is proportional to the arrival's weight
(1052: 8-bar organ point before C, 10-bar plateau before the final ritornello; 1056: 8+6
of its 116 bars).

Cadence formulas (portable): wave-crest approach (repeat a 1-beat arpeggio cell whose
*start* migrates while the crest holds, leading tone injected in the last cell — verifier
correction of "crest rises"); paired-note ladder (16th repeated-note pairs rising by
step over a 3–4–5→1 bass — corrected from the refuted "8th-pair over 1-2-3"); ascend-the-
melodic-minor; dim7 cascade onto the downbeat; dominant-ramp of falling fifths; trill
formula on degree 2/3 over the dominant (1053, 1055, 971, 1042).

Seam verbs (exhaustive in 1054, representative of the corpus): **elide** (shared cadence
beat), **dovetail** (one force fades while the other assembles, always across a dominant),
**butt-joint** (clean downbeat exchange — used only early), **subvert** (freeze/hijack —
B-section only). Seam intensity escalates through the movement.

### I.5 Tonal itinerary schema

**Major-mode schema (primary):**
`I … (half-close annexed) … V confirmed by transposed Epilog PAC … I re-entered
(subdominant-tilted) … ‖ relative-minor axis (vi) → subdominant-side stations (IV-side,
ii) → interior solo-key PAC at the far minor of the sequence chain → false home reprise
EVADED → far-point key → far-key PAC ‖ tonic frame.`

Far point: **the mediant minor** in 1054 (F♯m), 1042 (G♯m), 1053 (G♯m = its iii) — three
independent witnesses; 1055 instead tours ii→vi→iii in rising fifths with no single
far-point drama. Placement: 1054's evasion at bar 106/174 = 0.61, far-key PAC at 0.70 —
the far point sits in the 0.6–0.7 band with everything after it home-key restatement.

Modulation menu (one mechanism per journey, never stacked — 1054 harmony §6.5, corpus-
consistent): (a) annex a prolonged dominant as the new tonic, confirm with its own
dominant; (b) juxtapose the relative minor directly after a full close (shared notes, no
pivot); (c) pivot through a dim7 on a shared bass note; (d) chain the head-stamp down —
by step in 1054/1042 (Bm→A→G; C♯m→B→A), by falling fifths in 1052 — **witness
disagreement: step vs fifth; both legal, report as a seed choice**; (e) walk a dominant's
bass down to its root and lift a semitone into the next dominant's first inversion;
(f) divert a prepared cadence by chromatic bass descent from degree 5.

**Minor-mode schema (noted):** 1058: i → v (R1 itself modulates!) → III → v → iv → i.
1052: i → v-minor → III → VII → iv → i, flat-side gravity, no Picardy. 1056: i → III →
iv → i, **dominant minor never tonicised**. Common core: relative major gets one station
(in 1056 it is solo property, no ritornello material at all); subdominant-minor colour
marks the darkest panel; final chord may stay minor.

### I.6 Harmonic rhythm and bass behaviour

**The gearbox (invariant): freeze → walk → sprint.** Head bars 1 chord/bar; sequence bars
2/bar (half-bar); cadence bars 4–5 chords in one bar; solo plateaus 1 chord per 1–2 bars;
pre-cadential FREEZE — the slowest harmony in the neighbourhood (2+ bars of dominant or
dim7 pedal) immediately precedes every structural cadence. Tension is duration, not chord
count.

Bass classes (union of witnesses, each an abstract class):
- **tonic-pedal motor** (head marker): repeated root with neighbour oscillation 1-2-3-2;
- **rising-octave scale sweep** (sequence motor): one octave of 16ths filling the first
  half-bar from the station root, dominant-of-next arriving at beat 3 (verifier: eight
  **16ths**, not 8ths);
- **one-bar cadence walk**: 1–6–4–5–1 on successive half-beats (variants 1–3–4–5–1,
  6–3–4–5–1, 4–3–2–5–1);
- **lament descent** one step per bar (8̂–7̂–6̂–5̂ of the minor, each step tonicised);
  diminishable to one step per beat;
- **walking 8ths with chromatic lift**: descend the prevailing dominant-7th to its root,
  lift a semitone into the next dominant's first inversion;
- **dominant-pedal stations** (repeated 8ths) and **dim7 bass staircases** (1054 118–120:
  B→G♯→E♯→C♯ — verifier: the B pedal is bars 118–119 only, then a functional descent);
- **half-close descent** 1–7–6–5.

**Bass declares the texture**: doubled-octave motor/sweep/walk = tutti; single-line
sustained/arpeggiated/lament = solo. In the orchestral witnesses the low octave-doubler's
silence is the episode flag (1054 verified for the A-section episodes; the verifier
REFUTED it for bars 96–100, where the *inner strings* are the silent ones — treat the
flag as "low octave weight off", not "contrabass literally tacet"). In 971 the same flag
is pure register: notes below E♭2 occur only at structural arrivals; episodes float on
F3-or-higher.

### I.7 Sequence-model inventory (shared)

| model | cell | step | legs | bass |
|---|---|---|---|---|
| falling-fifths chain | half-bar or 1 bar | −5th per station | 3–7 | scale-octave sweep per bar, or roots/7ths |
| stepwise-descending ladder (fauxbourdon family) | half-bar/1 bar | −2nd | 3–6 | stepwise; 7–6/suspension chains in outer 10ths |
| stepwise-ascending ladder / 5–6 rise | half-bar/1 bar | +2nd | 3–5 | rising scale or tetrachord legs |
| lament tetrachord | 1 bar (or 1 beat) | −2nd | 4 | 8̂–7̂–6̂–5̂, steps tonicised |
| head-chain | 2-bar quote + 1-bar dominant link | −2nd (1054/1042) or −5th (1052) | 3 | station pedals; link = applied V7 of next rung |
| dominant standing | — | frozen | 2 bars (4 at climax) | pedal root; climax variant climbs the peak line +1 step/bar |
| chromatic-descent rail | half-bar | −semitone | 4–8 | chromatic bass under bariolage (1042 57–63) |

Motor-entry rule (1054/1042, observed 4× in 1054, verified): **the falling-fifths chain
enters on the chord a diatonic third BELOW the preceding dominant arrival**, keeping the
arrival pitch as the new chord's third and as the repeated motor note (arrival A → chain
starts F♯m, melody keeps A). This deceptive joint is the standard way INTO the Spin.

Flat-7 pivot rule: a tonic just cadenced converts to the dominant of the next unit by
adding its minor 7th in the anacrusis (1054 42.75 verified; 971 fractal version).

### I.8 Proportions (actual numbers, as ranges)

- Movement length: 106–192 notated bars (1055 = 106, 971 = 192, 1054/1042 = 174,
  1053 = 175 half-note units, 1052 = 190, 1058 = 171, 1056 = 116 in 2/4).
- **A : B : A′ where a da capo exists**: 52:70:52 ≈ 3:4:3 (1054/1042); 62:51:62 (1053);
  30:133:30 (971). **No consensus ratio — witnesses genuinely disagree**; only the frame
  symmetry (A′ = A) is invariant. 1054's own 3:4:3 is a dialect datum (Part II).
- Tutti : solo — 1054: strict tutti 69 bars (39.7%), hybrid 16 (9.2%), solo-led 89
  (51.1%): ≈ 1:1 counting hybrids with tutti. 1052: ≈ 50:140 (episodes ~3/4). 1055:
  ≈ 61:45 (tutti 58%). **Range 0.35–1.4; report per-dialect, don't average.**
- Episode lengths: inside a closed A block, short and cadence-directed (1054: 2–7 bars);
  in the development, stretched (1054: up to 15; 1052: up to 29).
- Far point at 0.61–0.70 of total length where the far-point drama exists (1054 verified;
  1058's flatward panel "past the midpoint"; 971's evasion ~bar 129/192 = 0.67).
- Registral summit: rationed to 1–2 sites (final-Epilog insert and/or the far-point/
  cadenza zone). 1054: D6 at bars 49, 120 (+ da capo copy). 1042: E6. 1055: E6 once,
  in R1's epilog only.

### I.9 The da-capo question (answer)

Use a full reprise **iff** part A is a closed tonic block whose final ritornello already
delivered a home PAC, and part B closed in a non-dominant key (mediant/relative minor).
Then: restate A with surface re-instantiation allowed (ornament timing, articulation, a
recomposed final bar that truncates at the PAC — 1054's own da capo does exactly this and
the verifiers confirm it is *near*-verbatim, not byte-identical), and **no retransition**:
the far-key→tonic juxtaposition is the effect, glued by common tones, answered by the
head's root-position hammer. Otherwise close with a suffix-reprise final ritornello,
optionally torn open by one last solo interpolation (1056 R4/E5/R5; 1052 R7).

---

## Part II — THE 1054 DIALECT

What identifies BWV 1054/i *within* the grammar. Everything here is stated as a class
with bar-referenced evidence; the pitch strings live in the lens reports and are not
repeated as material.

### II.1 Head-gesture class ("triadic hammer + turn consequent")

A two-bar contrast pair, not a melody:

1. **Hammer bar**: three detached strikes on quarters 1–2–3; melody unfolds the
   root-position tonic triad bottom-up, one degree per strike (1̂–3̂–5̂); *every* voice
   climbs the triad in close position — total rhythmic unison (the only homorhythmic
   texture in the movement); bass = root octaves; beat 4 = melodic gap punctured by a
   two-16th stepwise anacrusis (3̂–4̂) into degree 5. (Verifier nit: the bass/inner
   voices re-strike at 4.5, so the gap is melodic, not total silence.) Profile:
   strike–strike–strike–rest–ignite.
2. **Turn bar (consequent)**: one full bar of 16ths anchored on degree 5 — anchor,
   lower-third turn, spike to the upper octave, controlled stepwise fall to 1̂ — over a
   tonic pedal animated 1-2-3-2 in the bass, breaking to 1–7 in the last half-beat.

Invariance class (bars 1–2, 15–16, 35–37, 70–77, 107–109, da capo copies): survives
transposition (A, Bm, G), inversion staircasing (melody starting on 3̂ or 5̂: 35–37),
augmentation (halves/quarters over the deceptive swerve: 107–109), and omission of the
turn bar — but strike-rhythm + triad-unfold + unison texture must all hold or it stops
reading as the head. Contrast with siblings: 1052's head is a unison LINE, 1055's a
tumbling staggered arpeggio, 971's a repeated-note crown over rising parallel thirds,
1058's a static chordal hammer with plagal neighbour — the 1054 hammer's *triad-unfold
across the strikes* is its distinguishing member.

### II.2 Specific limb structure of R1 (bars 1–11.3)

`H T | F1 | M M M | C | E(Y P P K Z)` — five severable limbs, two open joints, one close:

- **H+T** — the head pair (II.1), tonic, kinetically open.
- **F1 walk-up** (bar 3): two returning-cells chained down a step + an unbroken scale
  sweep of ~1.5 octaves; bass first-inversion walk-up 4–5–1 then **dominant held from
  beat 3** = the universal branch joint (continuations: motor chain, or solo entry).
- **M×3 drum motor** (bars 4–6.2): one repeated pitch in even 16ths (~2.5 beats), the
  pitch = 3rd of the minor station / 7th of the next dominant, stepping DOWN one degree
  per bar; whole string band pulses its own chord tone; bass = rising scale-octave sweep
  then applied-dominant arpeggio; harmony = falling fifths at half-bar entered by the
  falling-third deceptive joint (§I.7). Keyboard idiom: the repetition is written as
  **octave alternation** (A5–A4–A5…) — see II.6.
- **C cascade** (6.3–8.3): returning-cell chained 2/bar, anchors descending by step,
  then a downward-4th register reset; converges melodically on the dominant at 8.3
  (verifier: over the dominant's third in the bass until beat 4 — not a bare unison).
- **Epilog** = fixed cell order **Y → P P → K → Z** over a walking/octave-hop bass:
  Y syncopated sigh chain (entries displaced one 16th past the beat); P paired-16th
  ascent 5-6-7→8 stated twice (second = echo); K widening zigzag climb to the upper
  octave; Z two overlapped 4-note step-descents from 4̂ then 3̂ landing 1̂ as a quarter
  **on beat 3**. Z is terminal-only; the Epilog never appears without at least a
  compressed Y before Z; the motor package never appears without its Epilog.
- Cadence-walk bass 1–6–4–5–1 in half-beats under Z; then the **tail-run** — a
  post-PAC descending solo scale from the cadence note into the solo register (the
  R→S dovetail device, bars 11.3, 34.3).

### II.3 Episode figuration classes (the 1054 vocabulary)

Thirteen classes (episodes lens §6, verified), currency = the 16th; 32nds are marked
events (cadence eruptions + cadenza only). Key members beyond the ritornello cells:

- **F7 chord-spin**: arpeggio oscillation through one (usually seventh) chord anchored on
  repeated tones, 1–3 bars per chord, over a pedal LH — the dominant-plateau workhorse.
- **F8 leap-and-cascade**: low anchor 16th, leap up a 6th–7th (verifier corrected from
  "7th–10th"), stepwise fall; 1-beat cell sequenced down by step.
- **F9 axis oscillation** (B-section motor): 8×16th cell [axis, LN, axis, leap, peak,
  leap, axis, LN]; axis quasi-pedal falling by step per 1–2 bars; harmony walks quarters
  beneath; chromatic-LN variant (B♯) and climbing-peak climax variant (peak +1 step/bar).
- **F10 pendulum turn**: 2-beat harmonic rhythm, circle-of-fifths carrier.
- **F11 fifths scale-chain** (retransition): 2-beat cell = 4-note falling scale +
  compensating rise, roots by falling fifths, progressive re-sharpening.
- **F12 dim7 cascade**: paired-16th descent through a diminished stack ≥2 octaves over a
  frozen bass — catastrophe/cadence function.
- **F13 anchored cadence-turn**: repeated-note + turn circling 5̂–1̂ over a sustained chord.

Episode skeletons observed: lament-tetrachord launch (M2) → axis-descent engine (M3,
three strata at three speeds: cell / quarter-note circle walk / violin suspension chain);
(leg-sequence → standing → resolution) modules descending the minor circle; the
falling-fifths retransition; the hijack → far-point pedal → dim7 plateau → cadenza chain.

### II.4 Dialogue habits (strings inside episodes)

Three interjection registers, escalating with structural weight (episodes lens §3,
verified): (1) *punctuation* — detached beat-chords, ≤1 bar, harmonic timekeeping;
(2) *quotation* — the head only, 1–2-bar root-position stamps, used to pin a key
(35–37 as a 1-bar stamp ×3; the **head-quote ladder** 70–77: 2-bar tutti quotes stepping
down one degree per rung Bm→A→G, hinged by 1-bar solo links that ARE the applied V7 of
the next rung); (3) *counterpoint* — suspension chains and the one-beat head-canon
(107–109), reserved for the emotional peaks. The head is the only ritornello material the
strings ever interject; tail phases belong to full tuttis. Interior solo cadence: the Em
PAC at 95.1 is taken by the solo **nearly** unaccompanied (verifier: the strings do
articulate the chord, one quarter each) and relaunches in the same bar.

### II.5 Tonal far point and the frame joint

- **False home reprise**: S2-chain + Close-limb material driven at tonic pitch (102–105,
  bar 104 = the movement's densest bar, 94 note-events) to a full held dominant (105.3),
  then **evaded**: bass A→G♯→F♯→E♯ chromatic descent (106) into C♯7/E♯.
- **Far point = F♯m (mediant minor)**: bar-long stations C♯7/E♯ → F♯m → Bm with the head
  augmented in canon over them; 4-bar C♯ dominant pedal (110–113, viola 8th-hammer,
  double suspension chain, RH two-stream oscillation with the peak pair climbing one
  step per bar to C♯6); 2-bar E♯dim7 plateau (114 strings frozen a whole bar, 115 a
  keyboard-only echo an octave down); tutti Epilog-vocabulary cadence in F♯m
  (116–117.3); B-pedal exchange (118–119) then dim7 bass staircase G♯→E♯→C♯; **cadenza
  gate** — half cadence on C♯, written silence, RH alone touching D6, ~2-octave sweep
  (verifier corrected "three-octave"), bare F♯m quarter chord at 122.3;
- **third-relation splice**: F♯m chord, quarter rest, D-major head at 123.1 — no dominant
  of D anywhere between.

### II.6 E-major-original violinisms — kept vs keyboard-ised (per profile 1697)

BWV 1042's violin-idiomatic layer and Bach's own treatment in 1054:

| 1042 violinism | 1054 treatment |
|---|---|
| repeated-note détaché motor (B5 ×8) | **octave alternation** (A5–A4–A5–A4) — the systematic keyboard tremolo-substitute, applied to every reiterated pitch/chord surface |
| bariolage / string-crossing pedal (57–69, 110–113) | kept as a two-stream compound line (fixed tone vs moving line) — playable as written; the class survives intact |
| double-stop climax (1042 bars 96–100, tritone-dyad chains + solo/V1 duet) | dissolved into a single-line fifths chain (F11) with violin-1 syncopated dialogue — **the one violinism Bach removed**; two-voice counterpoint replaces vertical dyads |
| open-string-flavoured repeated tops, measured two-note oscillations (83–91) | kept nearly at pitch as 16th oscillation cells |
| unaccompanied cadenza descent (121–122) | kept; LH given a real counter-line (chromatic ascent then descent) — the keyboard adds the second voice |
| register peak E6 | transposed to D6 — same scale degree (tonic, octave 6), same rationing (final-Epilog crown + pre-cadenza peak) |
| 32nd written trills at cadences | kept as marked events only; the 16th stays the currency |

Transcription grammar (anatomy §4.3.7 + 1058 §6, convergent): in tuttis the RH doubles
violin 1 and fills the triad; wherever the strings hold or rest the RH fills with the
applied-dominant arpeggio or a florid diminution; the LH takes the string-bass line
**contour-intact, registered into hand range**; invention is spent on the LH (obbligato
inner lines, imitations), never on new RH material.

---

## Part III — TWO-VOICE REALISATION STRATEGY

Foundation: Bach already solved this. The verified simultaneity census of his own
harpsichord part in 1054: **LH 1552 onsets, 100% monophonic; RH 2570 onsets, 95.2%
single notes**; the 103 dyads + 20 triples cluster only in hammer/turn tutti bars
(1–2, 15–16, 20–21, 35, 38–39, 70–71, 73–77, and da capo copies — verifier's completed
enumeration). The entire reduction problem is one texture state; everywhere else the
piece already IS two monophonic voices. The Italian Concerto (971) supplies the
one-keyboard projection rules where 1054's orchestra hides them.

### III.1 The texture-state machine

Eight states. Each = (RH contract, LH contract); inside a block both hands' verbs are
**frozen** — the freeze is what makes the flip audible on two voices.

| state | RH contract | LH contract | reads as |
|---|---|---|---|
| **HAMMER** | one top chord tone per attack; the tops themselves arpeggiate the triad upward across the strikes (the arpeggio-across-attacks substitutes for vertical mass); ≥2 octaves above LH | root, octave-alternated low (D3–D2–D3 class — never the same pitch+register twice in a hammer group) | tutti pillars |
| **TURN** | single line: reciting-axis turn figure on degree 5 with one octave leap | conjunct 1-2-3-2 walk in even 8ths, mid-low | tutti melody bar |
| **RECITE** | one chord tone hammered in 16ths, octave-alternating (or paired-16th ascent) | conjunct climbing bass filling an octave (or octave-leaped paired bass a 10th below) | tutti drive / cadence build |
| **SPIN** | continuous 16th figuration (any Part-II class), sequenced | root-per-harmony, sparse, off the RH attacks | solo over continuo |
| **PAD-SPIN** | as SPIN | octave-rocking one-pitch pedal on the accompaniment pulse | solo over string pad |
| **DIALOGUE** | cell | answering cell (LH takes the figure; RH holds or rests) | interjection / echo / head-canon evocation |
| **PEDAL-BARIOLAGE** | two-stream alternation: fixed tone vs a line climbing one degree per bar | pedal root + oscillating arpeggio (dominant-7 form vs tonic-6-4 form) | climax over dominant pedal |
| **CADENZA** | free flourish, chromatic runs | contrary-motion line or silence | written-out cadenza |

Mined micro-rules (reduction lens §8, with verifier corrections applied):
(i) every repeated pitch/chord surface → octave alternation; (ii) a string-bass line is
registered into C2–G3 with contour never simplified; (iii) at a harmonic hinge both hands
mark it by switching to contrary-motion arpeggiation of the new chord; (iv) when a
doubled-note ("ta-da") rhythm matters, keep the rhythm and pay with octave leaps;
(v) **statement → answer** (verifier's corrected P8 recipe): the paired-16th cadence
ascent is stated once bassless (RH holds a sustained anchor tone — NOT silence — or the
LH rests), then restated with the bass answering in parallel 10ths; (vi) keep the
structural tone grid; ornament is performance, not text.

### III.2 The LH policy (Bach's own LH in 1256 vs the contrabass)

- **The LH is the real bass everywhere** — it never rests a full bar in 174 bars. In
  tuttis it tracks the contrabass an octave up (contour intact); in episodes it alone
  carries bass classes 4–6 (lament, chromatic-lift walk, quarter-note arpeggio).
- The contrabass's job in the orchestra is *weight*, not line: octave doubling below,
  present = tutti, absent/1-note-per-bar = solo. In two voices that weight signal maps to
  **LH register + behaviour**: tutti states put the LH low (octave alternation, C2–D3
  floor) with ≥2-octave hand spread; solo states lift the floor (971's rule: deep bass
  only at structural downbeats; episodes float higher, hands ≤2 octaves apart).
- Where the orchestral score gives the bass one quarter per bar (lament pillars 53–56),
  Bach's LH fuses root + broken-chord walk: root low on beat 1, arpeggiate above it
  inside the bar. Adopt as the solo-minor accompaniment default.
- The viola's reciting 8th-pedal (the orchestra's dedicated pedal carrier) is evoked, not
  reproduced: the RH bariolage's fixed stream, or the LH pedal+arpeggio oscillation,
  already contains it.

### III.3 Seam rules (transition grammar)

1. A seam is heard when **≥3 of {attack density, register spread, bass behaviour,
   homorhythm} flip at a downbeat**. Never fade — cut on the beat (971: the switch is
   instantaneous and always coincides with a cadence or elision; texture change IS the
   form articulation).
2. Into a solo: one *reduced* cadence-echo bar first (drop the low octave, thin the grid
   — the "orchestra leaves" bar), or cut directly after a half-bar chord.
3. Into a tutti: no preparation; the solo line must land on a scale degree adjacent to
   the coming hammer top so the interruption connects linearly.
4. Alternation budget (from 1054): tutti blocks 2–4 bars and solo blocks 2–7 in part A;
   part B stretches solo blocks and shrinks tutti statements to 1–2 bars (travelling
   hammer).
5. Ritornello identity in 2 voices = the **HAMMER+TURN pair transposed intact** (low bass
   octave + attack rhythm + triad-unfold tops; change nothing else) — that is the
   key-arrival certificate the grammar requires; verified viable at Bm/A/G (P6).
6. The pre-da-capo link (1054 105.3–109) is **solo-with-punctuation, not solo-alone**
   (verifier refutation R13): in 2 voices render it as SPIN with LH punctuating the
   string chords' roots, not as CADENZA.

---

## Part IV — GENERATIVE SPEC SKETCH

### IV.1 Form program (segment sequence + decision rules)

Fixed grammar (the plan skeleton), keys relative to home key K (major):

```
A:  R1  = H T F1 M×n C Epilog          K, closes PAC (beat 3), 8–12 bars
    E1  = short solo link               K, 2–3 bars, derives from head diminution
    R2  = H (T) only                    K, 2–3 bars, halts OPEN at the dominant joint
    E2  = modulating episode            K → V(K), 6–8 bars, dominant-annexation; ends on
                                        V-of-V or V, deceived by falling-3rd into R3
    R3  = M×n C Epilog (tail only)      V(K), PAC in V; optional echo extension
    E3  = returning episode             V → K, 3–5 bars, flat-7 pivot at the end
    R4  = H staircase, solo-led, varied K with flat-7 tilt, 3–5 bars
    R5  = M×n C Epilog (tail only)      K, re-elaborated (NOT copied from R1/R3);
                                        1–2-bar solo cascade inserted, registral summit;
                                        PAC beat 3, elided into B
B:  B1  = lament-tetrachord launch      vi(K), 4 bars, 1 step/bar, half-close
    B2  = axis-descent engine           vi orbit, 7–13 bars, ends 2-bar dominant standing
    B3  = head-chain ladder             vi → down 2 rungs (step or fifth: seed choice),
                                        2-bar quotes + 1-bar V7 links
    B4  = motor package re-aimed        subdominant-side minors, 3–4 bars, stepwise
    B5  = long modulatory spin          subdominant circle, 8–15 bars, interior solo PAC
                                        at the chain's far minor (kept moving, IV.4)
    B6  = false home reprise            K material at pitch (S2/C classes), full tutti
                                        drive to held V(K) — EVADED (chromatic bass
                                        descent from degree 5)
    B7  = far point                     iii(K) minor: 1-bar stations w/ augmented head,
                                        4-bar dominant pedal (peak +1 step/bar),
                                        2-bar dim7 plateau, Epilog-vocabulary cadence,
                                        cadenza gate, far-key PAC
A': da capo of A                        surface re-instantiated (ornament/articulation
                                        freedom), final bar truncated at its PAC +
                                        closing turn; NO retransition (third-splice)
```

Length decision rules: total ≈ 3:4:3 (A:B:A′) for the 1054 dialect (see IV.5 for what is
seed-varied); episodes inside A ≤ ⅓ of A; far-point evasion lands at 0.6–0.65 of total;
tutti:solo ≈ 1:1 overall; B owns all minor keys, all standings, the register ceiling.

### IV.2 Vocabulary tables (cell classes as data)

Ritornello cells (metric slot = where the class is legal):

| cell | contour | intervals | rhythm | metric slot | function |
|---|---|---|---|---|---|
| H hammer | triad unfold up | 1̂-3̂-5̂ (or inversion start 3̂/5̂) | 3 quarters + beat-4 gap + 2-16th anacrusis (3̂-4̂) | bar start, unit-opening only | tonic assertion / key stamp |
| T turn | plateau-spike-descent | axis 5̂; turn 5-(3-4)-5; spike 8̂; fall 5-4-3-2-1 | 16ths, 1 bar | immediately after H | tonic prolongation |
| C returning cell | anchor+2 steps up+anchor | +2,+2,−3 (or LN variants) | 4×16th, 2 cells/bar | Spin / retransition | sequence carrier; register-reset drop of a 4th after 4–5 cells |
| S scale sweep | unbroken ascent | 1–2 octaves | 16ths | limb connector, motor bass | launch / bass motor |
| M drum motor | one pitch | = 3rd of station / 7th of next V | even 16ths ~2.5 beats; keyboard = octave alternation | Spin bars; steps −1/bar | fifths-chain trace |
| D dominant-arp answer | down-up arpeggio | applied V7 of next station | 16ths, beats 3–4 of motor bar | after M each bar | hands the chain forward |
| Y sigh chain | falling step-pairs re-attacked | −2 per pair | entries +1 16th past the beat | Epilog opening | post-half-close dissonance |
| P paired ascent | rising note-pairs | 5-6-7→8 | 16th pairs, stated 2× (2nd = echo) | pre-cadence | lift |
| K climb | widening zigzag | to upper octave | 16ths | last-bar-but-one | cadence approach |
| Z close | two overlapped 4-note descents | from 4̂ then 3̂ → 1̂ | 16ths → quarter ON beat 3 | terminal only | the PAC |

Episode classes: F5 rising triadic scaffold (entries), F6 turn-descent cascade (closes,
32nd variant at cadences only), F7 chord-spin (pedal plateaus), F8 leap-and-cascade
(travel), F9 axis oscillation (B-section motor; chromatic-LN and climbing-peak variants),
F10 pendulum turn (fifths carrier), F11 fifths scale-chain (retransition), F12 dim7
cascade (catastrophe), F13 anchored cadence-turn (local close). Bass classes per §I.6.

### IV.3 Sequence-model parameters

Per §I.7 table. Parameter ranges to expose: cell length {1 beat, 2 beats, 1 bar, 2 bars};
step {−2nd, +2nd, −5th}; legs 3–7 (falling fifths), 3–6 (steps), 4 (lament); harmonic
rhythm {half-bar (default), 1 bar (solo plateaus), per-beat (fast circle, cadence
sprints)}; standing length {2 bars normal, 4 at the single climax}; motor entry always by
falling third from the dominant arrival, keeping the common tone.

### IV.4 Cadence formulas under the house flow rule

The house rule (interior sections FLOW, only the final cadence closes hard) is **already
Bach's practice in this genre** — the harmony lens states it directly: interior cadential
grammar is present but the punctuation is covered. Implement as:

- Interior PACs land **beat 3** and are *always* elided: the next unit's first attack is
  on the landing beat (solo run starts ON the resolution: 11.3 class), or the landing
  bar's second half is the next unit's link (tail-run; lament link; flat-7 anacrusis
  pivot). Never a full-bar stop, never a fermata, never a texture gap after an interior
  PAC.
- Weaken further by menu: texture-thinned landing (strings-out equivalent = LH register
  lift); soprano on degree 5 or 3 at the landing (IAC — 1054's bar-21 "PAC" is in fact
  this, per the verifier); or contradict immediately (tonic → its own V7 in the pickup).
- The **evaded cadence** (bass leaves degree 5 stepwise instead of dropping) is the
  strongest flow device; budget exactly one, at the false reprise.
- Only bar-final Z + cadence-walk bass closes hard, once, at the end; even it is struck
  on beat 3 and held (1054 bar 174 model).

### IV.5 Seed-varied vs fixed

**Fixed grammar** (violating these breaks the genre): limb contracts and their legal
order; Z terminal-only; beat-3 landings + elision; motor-entry falling third; key-stamp =
head; gearbox freeze→walk→sprint; dominant standing before every structural arrival;
B owns the minors; one evasion; far point in the 0.6–0.7 band; da-capo frame with
third-splice; two-voice state machine + seam-flip rule; 16th currency with 32nds as
marked events; summit rationing.

**Seed-varied**: home key; all cell *instances* (fresh contours within each class's
interval/rhythm scheme); chain lengths and leg counts within IV.3 ranges; head-chain step
(−2nd vs −5th); which subdominant-side stations B5 visits and its interior-PAC key;
episode lengths within ranges; echo-insertion count (0–2); where the inserted solo
cascade sits inside the final Epilog; ornament surface of the da capo; head staircase
inversion order in R4.

### IV.6 Disagreements and silences (do NOT invent numbers)

1. **A:B:A′ ratio**: 3:4:3 (1054/1042) vs ≈1:0.8:1 (1053) vs 1:4.4:1 (971). The dossier
   fixes 3:4:3 for the 1054 dialect but the grammar itself gives no ratio.
2. **Return literalness**: lens reports said "verbatim"; verifiers measured ~30% event
   deviation in R5 and real (small) deviation in the da capo. The analyses give **no
   rule for how much re-elaboration** — only that phase order + downbeat harmonies +
   classes are preserved. An engine must choose a re-instantiation policy; nothing in
   the data quantifies it.
3. **Tempo**: every witness's header tempo is a MIDI artifact (74–190); no analysis
   derives a performance tempo. House default 120 bpm is an operator ruling, not a
   corpus datum; whether a 16th-currency allegro reads correctly at 120 is unverified.
4. **Head-chain step**: −2nd (1054, 1042) vs −5th (1052) — both attested; treat as seed
   choice, no majority.
5. **Interior arrival strength taxonomy**: the verifiers demoted two of the lens
   reports' PACs (bar 21 = IAC, bar 8.3 = melodic convergence over V's third). The
   grammar needs an explicit arrival-strength enum; the analyses only imply it.
6. **Tutti:solo ratio**: 0.35–1.4 across witnesses; 1054's ≈1:1 is dialect, not grammar.
7. **Silence on inner-voice loss**: no analysis measures whether the 2-voice reduction
   of the *inner-string suspension chains* (the B-section's dissonance clock) preserves
   enough tension; the reduction lens marks them "evocable" via LH arpeggio tops but
   this is untested by ear.
8. **1053's half-bar grid** (cadences mid-notated-bar) vs 1054's beat-3 rule: possibly
   the same phenomenon at different notation levels; unresolved.

---

## Part V — PLAGIARISM BOUNDARY

### V.1 Generic baroque property — safe as classes, no attribution concern

Falling-fifths sequences (any parametrisation); lament tetrachord basses; dominant
pedals and dim7 plateaus; suspension/7–6 chains; the 1–6–4–5–1 cadence-walk bass and its
variants; scale sweeps, turn cells, returning cells, written cadential trills;
Vordersatz–Fortspinnung–Epilog limb architecture; ritornello alternation itself; the
gearbox; octave-alternation keyboard tremolo; elided cadences. These are the lingua
franca — every one of them appears in ≥4 of the 8 witnesses.

### V.2 1054-identity elements — the genre SHOULD evoke these, as classes only

- The **triadic-hammer + turn-consequent head class** (strike–strike–strike–rest–ignite;
  triad-unfold across strikes; unison texture) — re-instantiated with fresh turn-suffix,
  fresh consequent contour, fresh keys.
- The **drum-motor Spin** entered by the falling-third deceptive joint, keyboard-ised as
  octave alternation.
- The **Y-P-P-K-Z Epilog order** with beat-3 terminal Z.
- The form proportions of the dialect: A:B:A′ ≈ 3:4:3, tutti:solo ≈ 1:1, far point at
  0.6–0.7, **mediant-minor far point + third-relation splice into the da capo**.
- The head-quote ladder (2-bar quotes down a step, applied-V7 solo links) and the
  head-in-canon-at-one-beat climax device.
- The cadenza gate (half cadence, written silence, ~2-octave solo sweep, bare minor
  quarter-chord) before the reprise.

Evoking = same class parameters, different instances. If a listener who knows BWV 1054
says "this is that *kind* of piece" — success. If they can hum along — failure.

### V.3 Never reproduce

- Any multi-bar literal pitch string from BWV 1054/1042 (or any witness), **at any
  transposition**, with matching rhythm — including the bar-1–2 head pitches, the bar-2
  turn figure, bar 13's solo cell, the 110–113 bariolage pitches, the bar-52/174 close
  string, and 1042's E-major equivalents.
- The actual theme: the specific hammer-pitch + turn-suffix + consequent-bar melodic
  identity as a connected 2-bar utterance, even ornamented, even re-metred.
- The specific tonal-plus-thematic conjunction that is the piece's signature *event
  chain* at pitch: do not place a D-major hammer head, an A5 drum chain, and an F♯m
  far point in one artefact — pick a different home key at minimum, and re-derive all
  instances.

### V.4 Concrete reviewer test

Run on every generated piece, against `samples_full/bach/1256_*.note` and
`samples_full/bach/1697_*.note` (plus the other five witnesses for hygiene):

1. Extract each generated voice as a sequence of (pitch-interval-to-next,
   duration-ratio-to-next) pairs — transposition- and tempo-invariant.
2. Slide every window of **8 consecutive intervals (= 9 notes)** over the same encoding
   of every witness voice. Exact match of interval sequence AND rhythm-ratio sequence =
   FAIL (a 9-note run of 16ths is half a bar — below the shortest quoted evidence cell
   but above any generic scale/arpeggio coincidence; plain scale/full-triad-arpeggio
   windows may be whitelisted).
3. Additionally encode the generated head (first hammer bar + consequent bar) and
   compute its interval-string distance to the 1054/1042 head: any window of ≥6
   intervals identical = FAIL even if under the 9-note bar.
4. Structural check (allowed side): confirm the piece SHOULD share limb order, beat-3
   landings, gearbox profile — matching *those* is compliance, not plagiarism.
5. Human ear check: play the generated opening next to 1054 bar 1–3. "Same species" =
   pass; "same tune" = fail.

The line, in one sentence: **verbs, contracts, proportions and joints are grammar and
must be reused; pitch strings are evidence and must never be.**
