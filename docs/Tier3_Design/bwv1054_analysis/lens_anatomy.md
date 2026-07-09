# BWV 1054/i — Ritornello Anatomy

**Piece:** Harpsichord Concerto in D, BWV 1054, movement 1 (Bach's own transcription of the
E-major Violin Concerto BWV 1042/i, down a tone). D major, 4/4, **174 bars**, 8393 notes.
**Source:** `samples_full/bach/1256_Keyboard_Concerto_in_D_BWV1054_based_on_Vln_Concerto_BWV1042.note`.
All bar/beat positions computed from `offset` (bar = floor(offset)+1; beat = 4·frac+1); the
file's per-track bar/beat columns were ignored. MIDI durations are performance-shortened;
rhythm was read from inter-onset spacing (0.25 beat = 16th, 0.125 beat = 32nd).

Every claim below is tagged **OBS** (pitch/rhythm fact in the file) or **INT** (reading).
Quoted pitches are *evidence of a class*, never a template to copy.

---

## 0. Track-role table

| track | range | notes | notes/onset | role (from register, density, doubling) |
|---|---|---|---|---|
| 4597 | G3–B5 | 1267 | 1.00 | **Violin 1** (principal ripieno line; doubled by 4601 in tuttis) |
| 4598 | G3–F♯5 | 931 | 1.00 | **Violin 2** (inner; parallel 3rds/6ths below 4597, repeated-note pulses) |
| 4599 | D3–B4 | 968 | 1.00 | **Viola** (inner; triad completion, dedicated pedal-motor voice) |
| 4600 | C1–D3 | 962 | 1.00 | **Contrabass / violone** (octave doubling of 4602, one octave down; tacet in light episodes) |
| 4601 | E3–D6 | 2713 | 1.06 | **Harpsichord right hand** — the SOLO part (chords in tuttis, florid 16ths in episodes) |
| 4602 | C2–G4 | 1552 | 1.00 | **Harpsichord left hand / continuo bass** (the real bass line throughout) |

OBS: in bars 1–2 track 4601 plays 3-note chords (D4+A3+F♯3 …) while 4597/4598/4599 each play
one triad tone; 4600 doubles 4602 an octave lower (D3/D2 vs D2/D1). OBS: in bars 13–14 only
4601+4602 sound. INT: 4601/4602 = the concertato harpsichord (RH = the old solo-violin line),
4597–4600 = the ripieno; contrabass presence is a tutti marker.

## 0.1 Form overview

| span | unit | key path | close |
|---|---|---|---|
| 1–11.3 | **R1** — full ritornello | D | PAC D, bar 11 beat 3 |
| 11.4–14 | S1 solo spin-out | D → half-close on A | open (A, 14.3) |
| 15–17.3 | **R2a** — head only | D | halts OPEN at the dominant joint |
| 17.4–24 | S2 episode | D→A (PAC A 21.3), second phrase to E arrival 24.3 | open |
| 25–34.3 | **R2b** — tail package | A | PAC A 30.3/31.3 + echo extension to 34.3 |
| 34.4–42.3 | S3 episode | D pedal staircase → PAC A 42.3 (re-read as A7) | pivot |
| 43–52.3 | **R3** — tail package, expanded | D | PAC D 52.3, elided |
| 53–122.3 | **B section** (solo-dominant) | Bm → F♯m/C♯ region → chain B–A–G → G/Em/C → Em → retransition to A7 → deceptive swerve → **PAC F♯m 122.3** | closed in the mediant minor |
| 123–174 | **Da capo** = bars 1–52 verbatim | D | final PAC D, bar 174 beat 3 |

OBS: bars 123–174 replicate bars 1–52 in all six tracks line-for-line (only engraving-level
deviations: e.g. bar 174 RH adds a written-out turn G5–A5–G5–F♯5 before the final D5 quarter,
where bar 52 has G5–F♯5 directly). INT: a literal da-capo concerto allegro; the recap costs the
generator nothing — the form program is A (with internal key excursion to the dominant), B
(modulating solo development closing in the mediant minor), A again.

---

# 1. The opening ritornello R1 (bars 1–11.3), limb by limb

## 1.1 Limb map

| limb | bars | function | ends |
|---|---|---|---|
| **V — Vordersatz (head)** | 1–2 | plant the tonic; hammer + turn | into F1's anacrusis; tonic, kinetically open |
| **F1 — walk-up link** | 3 | tonic → dominant in one bar | **OPEN: dominant arrival on beat 3 = the universal branch joint** |
| **F2 — pedal-motor sequence** | 4–6.2 | falling-fifths chain, melody = descending repeated-note 7th-chain | runs on into F3 |
| **F3 — returning-cell cascade** | 6.3–8.3 | two-octave stepwise descent by 4-note cells | **OPEN: unison half-close on A (dominant), bar 8 beat 3** |
| **E — Epilog** | 8.4–11.3 | cadence machine: sigh chain, paired ascent, climb, trill descent | **CLOSED: PAC in D, bar 11 beat 3** |

INT: classic Vordersatz–Fortspinnung–Epilog, with the Fortspinnung in three waves (F1 walk-up,
F2 motor, F3 cascade). The two OPEN joints (3.3 and 8.3, both dominant arrivals on beat 3) are
where all later surgery cuts.

## 1.2 V — the head (bars 1–2)

**Cell H, "triadic hammer"** (abstract class): three detached chord strikes on quarter beats
1–2–3; melody arpeggiates the *root-position tonic triad upward, one chord tone per strike*
(degrees 1–3–5); every voice sounds in rhythmic unison, each stacking the same triad in close
position; bass strikes root octaves; **beat 4 = silence** except a two-16th anacrusis on beats
4.5/4.75 rising by step (degrees 3–4) into the next bar's degree 5.
Evidence (OBS): bar 1 — vln1 D4 F♯4 A4; vln2 A3 D4 F♯4; viola F♯3 A3 D4; RH chords
(D4+A3+F♯3 → F♯4+D4+A3 → A4+F♯4+D4); bass D3/D2 octaves; anacrusis F♯4–G4.

**Cell T, "turn-figure bar"** (abstract class): one full bar of 16ths anchored on degree 5:
anchor — lower-third turn (5, 3–4, 5) — leap to the upper octave (8) — re-anchor — descending
turn (5, 5–4) — stepwise fall to degree 1 (3, 2–1). Contour: plateau, spike, controlled
descent to the tonic. Under it the bass holds a **tonic pedal animated as a 1–2–3–2 neighbour
oscillation in 16ths**, breaking to 1–7 (D–C♯) in the last half-beat to tip into the next bar.
Evidence (OBS): bar 2 vln1 A4 | F♯4 G4 A4 | D5 | A4 | A4 G4 F♯4 | E4 D4; bass D3 E3 F♯3 E3
(×3) D3 C♯3. Inner voices: vln2 shadows the skeleton a 3rd/6th below without the 16th turns;
viola rocks D4–A3 in 8ths (tonic–dominant seesaw).

Harmony (OBS→INT): bar 1 = tonic ×3; bar 2 = tonic prolonged over pedal, last 8th = dominant
over its 3rd (A/C♯). The head is **harmonically static and rhythmically igniting**: one chord,
two contrasted rhythmic states (still pillars → running 16ths).

## 1.3 F1 — the walk-up link (bar 3)

OBS: vln1 G4 A4 B4 G4 | F♯4 G4 A4 F♯4 | E4 A4 B4 C♯5 | D5 E5 F♯5 G5, bass B2 C♯3 D3 D2 A2
(A2 held beats 3–4), landing A5 at bar 4 beat 1.
INT, two cells:
- **Cell C, "returning cell"**: 4×16th, anchor–up-step–up-step–re-anchor (G4 A4 B4 G4). Here
  chained twice, descending by step (on G4, then F♯4) — the germ of F3.
- **Cell S, "scale sweep"**: an unbroken 16th ascent (E4→G5, ~octave and a half) that launches
  off the cadence-approach and lands on the motor note of F2.
Harmonic skeleton: first-inversion walk-up — G-over-B, A-over-C♯, D root — then **dominant A
on beat 3, held**. Bass = walking quarters-as-8ths rising 4–5–1 then sitting on 5.
**Ends OPEN** on the dominant at beat 3: this precise joint (arrival-on-A, beat 3, melody
sweeping up) is the movement's branch point (see §4).

## 1.4 F2 — the pedal-motor sequence (bars 4–6.2)

**Cell M, "repeated-note motor"**: one high pitch repeated in even 16ths for ~2.5 beats; the
pitch is the 3rd or 7th of the current chord and **descends by step each bar** (a chain of
7th resolutions). String texture: ALL upper strings pulse repeated 16ths on their own chord
tone (the whole band becomes one throbbing chord). Keyboard idiom (OBS, RH): the repetition is
rewritten as octave alternation (A5–A4–A5–A4 …).
**Cell D, "dominant-arpeggio answer"**: beats 3–4 of each motor bar, a down-then-up (strings
rest, RH plays) 16th arpeggio of the *applied dominant of the next station*
(OBS bar 4: A5 F♯5 D♯5 B4 | B4 D♯5 F♯5 A5 = B-major seventh outline).
**Bass**: first half-bar = **cell S in the bass** — a full octave 16th scale ascent from the
new root (OBS bar 4: F♯2→F♯3); second half-bar = up-down arpeggio of the applied dominant
(OBS bar 4: B2 D♯3 F♯3 B3 B3 F♯3 D♯3 B2).

Harmonic skeleton, half-bar rhythm (OBS chord spellings → INT labels):
| bar | beats 1–2 | beats 3–4 |
|---|---|---|
| 4 | F♯m (vln1 A5, vln2 C♯5, viola F♯4 over F♯-scale bass) | B7 (with D♯) |
| 5 | Em (G5/B4/E4 over E-scale bass) | A (dominant of D) |
| 6 | D (F♯5/D5/A4 over D-scale bass) | Bm → (A) tipping into F3 |

INT: a **falling-fifths chain F♯ → B → E → A → D → B(m)** at half-bar harmonic rhythm; the
motor melody A5 → G5 → F♯5 is the audible trace of the chain (each note = 3rd of the minor
station and 7th of the following dominant). Note the entry rule: the chain starts on **F♯m, a
diatonic third below the A just reached at bar 3 beat 3** — the melody keeps the arrival pitch
(A5) while the harmony re-roots under it. This elision is load-bearing grammar (§4.3).

## 1.5 F3 — the returning-cell cascade (bars 6.3–8.3)

OBS: vln1 from bar 6 beat 3: G5 A5 B5 G5 | F♯5 G5 A5 F♯5 | E5 F♯5 G5 E5 | D5 E5 F♯5 D5 |
C♯5 D5 E5 C♯5 | **G4** A4 B4 G4 | E4 F♯4 G4 E4 | C♯4 D4 E4 C♯4 | A3 (8th, bar 8 beat 3).
INT: **cell C chained**, two cells per bar, each anchor one step below the last (G5, F♯5, E5,
D5, C♯5), then a **register drop of a 4th+ (C♯5-cell → G4-cell)** that resets the descent an
octave lower (G4, E4, C♯4 — now falling by 3rds, an arpeggiated dominant outline), converging
on a **unison A** (vln1 A3, bass A2, RH A3) at bar 8 beat 3.
Harmonic skeleton: bar 6.3 G-over-B → bar 7: G | D-over-F♯ | Em | (E-in-bass passing) →
bar 8: A7-over-C♯ rising to root-position A. Bass behaviour: stepwise descent in broken
octaves G→E, then the A-chord arpeggio ascent C♯3–E3–A3 into the unison.
**Ends OPEN**: a half-close on the dominant, all voices collapsing to bare octaves — maximal
"inhale" before the Epilog. Beat 4.5 of bar 8 carries the Epilog's anacrusis.

## 1.6 E — the Epilog (bars 8.4–11.3)

Four cells in fixed final order (Y → P (×2) → K → Z), over a walking bass:

- **Cell Y, "syncopated sigh chain"**: anacrusis of three rising 16ths (E5 F♯5 G5), then a
  descending appoggiatura chain whose entries are displaced one 16th after the beat:
  F♯5(8th) | E5–D5, E5 | D5–C♯5, D5 — each pair falls by step and is re-attacked (7–6/4–3
  suspension feel against the bass). OBS bar 9, offsets 8.875–9.34.
- **Cell P, "paired-step ascent"**: 16th note-pairs climbing degrees 5–6–7 into 8:
  A4 A4 | B4 B4 | C♯5 C♯5 | → D5. Stated twice in a row (OBS bar 9 beat 3.9 and bar 10
  beats 1.5–3). The repetition-with-echo is part of the class.
- **Cell K, "cadential climb"**: zigzag 16ths widening upward: D5 E5 F♯5 D5 G5 E5 A5
  (OBS bar 10 beats 3–4.5) — reaches the upper octave to set up the fall.
- **Cell Z, "trill-descent close"**: two overlapped 4-note stepwise descents from degree 4
  and degree 3 — G5 F♯5 E5 D5 | F♯5 E5 D5 C♯5 — landing degree 1 as a quarter **on beat 3**
  (OBS bar 11). Every full close in the movement ends with Z on a beat-3 tonic.

Bass behaviour (OBS): bar 9 walking ascent D3 F♯3 G3 A3 B3, then **"octave-hop walk"** — each
walking quarter struck as two 8ths in low and high octave (F♯2/F♯3, G2/G3, A2/A3 …, bar 10
B–A–B–C♯); bar 11 the cadence formula **D–B–G–A–D** in half-beat steps (tonic, submediant,
subdominant, dominant, tonic), PAC on beat 3.
Harmonic skeleton: bar 9 D → D-over-F♯ → G → A → Bm (tonic to subdominant zone); bar 10
subdominant–dominant oscillation climbing to A-over-C♯; bar 11 the D–Bm–G–A–D close.
**Ends CLOSED** — and immediately (OBS bar 11 beats 3.25–4) the RH runs a descending scale
C♯5→D4 from the cadence note down into its solo register: the **"tail-run" link** that
dovetails tutti close and solo entry (same device at 34.3 and 105–106).

---

# 2. The head gesture — what makes bar 1 instantly recognisable (the class)

INT, defined as a class a machine could re-instantiate:

1. **Rhythmic profile**: three isolated strikes on quarters 1–2–3, then *silence* on beat 4,
   punctured by a two-16th anacrusis at 4.5. The gasp before the pickup is constitutive: the
   profile is strike–strike–strike–rest–ignite.
2. **Pitch profile**: the melody unfolds the root-position tonic triad bottom-up, one degree
   per strike (1–3–5); nothing but triad tones sound anywhere in the texture; the bass is the
   root in octaves.
3. **Texture profile**: total rhythmic unison across all voices (the only place in the
   movement where everything is homorhythmic), close-position triad stacking so that every
   voice individually climbs the triad.
4. **Consequent**: the very next bar answers stasis with maximum kinesis — cell T's 16ths on
   degree 5 over a pedal — so the head is a two-bar *contrast pair* (pillars → motor), not a
   melody. The anacrusis is the hinge.
5. **Invariance class**: the head survives transposition (A, Bm, G …), inversion staircasing
   (melody starting on 3 or 5: bars 35–37), augmentation (halves: bars 107–109), and
   omission of bar 2 — but the strike-rhythm + triad-unfold + unison texture must all hold,
   or it stops reading as the head.

---

# 3. Vocabulary inventory (abstract classes, with quoted evidence)

| cell | class definition (contour / intervals / rhythm / metric slot / harmonic role / length) | evidence (OBS) |
|---|---|---|
| **H** triadic hammer | 3 detached strikes, quarters on beats 1–3, melody = triad unfold 1-3-5 (or an inversion), unison texture, beat-4 rest; tonic statement | b1 D4–F♯4–A4; b18 C♯4–E4–A4 (on A); b70 B4–D5–F♯5 (Bm) |
| **T** turn-figure | 16ths; anchor deg 5, turn 5-(3-4)-5, spike to 8, fall 5-4-3-2-1; over pedal bass 1-2-3-2; 1 bar; tonic prolongation | b2 (D); b71 (Bm, F♯5…B5); b38 (at A4→D5) |
| **C** returning cell | 4×16th anchor+step+step+anchor; chained at descending steps, 2 cells/bar; after 4–5 cells a downward 4th reset; sequences dominant-to-tonic descents | b3 G4 A4 B4 G4; b7 chain E5→C♯5→G4; b102 (retransition) |
| **S** scale sweep | unbroken 16th ascent, 1–2 octaves, from cadence approach to motor note; also the motor's bass form (root-to-root octave) | b3 beats 3–4 E4→G5; bass b4 F♯2→F♯3; b29 B3→E5 (2 octaves) |
| **M** repeated-note motor | one pitch, even 16ths, ~2.5 beats; pitch = 3rd/7th of chord, steps DOWN each bar; whole string band pulses its chord tone; keyboard form = octave alternation | b4–6 A5, G5, F♯5; b25–27 E5, D5, C♯5 (A version); b79–81 D5, C5, B4 (G/Em version) |
| **D** dominant-arp answer | beats 3–4 of a motor bar; down-up (or up-down) 16th arpeggio of the NEXT station's dominant; hands the chain one link forward | b4 A5 F♯5 D♯5 B4 / B4 D♯5 F♯5 A5; b25 E5 C♯5 A♯4 F♯4 … (F♯7) |
| **Y** syncopated sigh chain | entries displaced one 16th past the beat; falling step-pairs re-attacked (appoggiatura/suspension chain); 1–2 bars; post-half-close | b9; compressed b48; b30 (A: C♯5-B4-A4…); b114 (over dim.7); b116 (F♯m) |
| **P** paired-step ascent | 16th pairs climbing 5-6-7→8; stated twice (2nd time = piano echo); pre-cadence lift | b9.9–10 A4A4 B4B4 C♯5C♯5→D5; b49–50 echo; b31–33 (A: E4E4 F♯4F♯4 G♯4G♯4→A4) |
| **K** cadential climb | zigzag 16ths with widening leaps to the upper octave; last-bar-but-one | b10.5 D5 E5 F♯5 D5 G5 E5 A5; b51; b33.3 (A version) |
| **Z** trill-descent close | two overlapped 4-note step descents from deg 4 then deg 3; tonic quarter ON BEAT 3; terminal — never internal | b11, b52, b174 (with written-out turn); b34 (A: D5-C♯5-B4-A4 / C♯5-B4-A4-G♯4 / A4) |
| **B** bariolage axis | 16ths pivoting a repeated axis tone against changing chord tones; violinistic; prolongs one harmony; solo-only | b57 D5-C♯5-D5-F♯5-B5-F♯5-D5-C♯5; b110–113 see-saw F5/B4/G♯5 vs F♯5/A4/A5 |
| **A** arpeggio-climb | tonic arpeggio ascent with stepwise on-ramp, answered by a dominant-7th rotation figure on a pedal | b85 G3-A3-B3-D4-G4…B4-D5 vs RH G-B-D-F rotation; b89 (Am); b95 (Em, RH) |
| tail-run | post-PAC descending scale in the solo voice from the cadence note to its entry register; dovetail link | b11.25 C♯5→D4; b34.5 G4→E3; b156 |

Bass classes: root-octave hammer (b1); animated tonic pedal 1-2-3-2 (b2); walking
quarters-as-8ths (b3, b11 D–B–G–A–D); octave scale ascent (b4–6); octave-hop walk (b9–10);
**lament step-descent, one step per bar** (b53–56 B–A–G–F♯); **drum bass** — low/high 8th
pairs on one pitch per half-bar (b57–69, b72 E3-E2-E4-E3); quarter-note fifths-ladder
(b95–97 E-A-D / A-D-G♯).

---

# 4. Reuse ledger — every tutti, and the surgery performed

## 4.1 Ledger

| # | bars | key | limbs, in order | surgery vs R1 |
|---|---|---|---|---|
| R1 | 1–11.3 | D | H T F1 M M M C E(Y P P K Z) | — (the reference) |
| R2a | 15–17.3 | D | H T F1′ | **tail truncation**: F1 keeps only 2 C-cells, halts on the beat-3 dominant arrival; solo takes the joint (RH picks up at 17.75) |
| R2b | 25–31.3 | **A** | M M M C E′ | **head amputation** (no H/T/F1); motor chain entered at the exact transposed link (C♯m→F♯7 \| Bm→E7 \| A); Epilog re-ordered: S-sweep (b29, expanded to a 2-octave bar) → Y closing straight to tonic (30.3) → then P P K Z as an **echo extension** (31.4–34.3) shared with the solo |
| R3 | 43–52.3 | D | M M M C E″ | motor package verbatim at home pitch (43–47 ≅ 4–8); Epilog **expanded**: Y compressed into one bar (48) + RH florid descant doubles/diminutes it (48–49), P stated piano as echo insertion (49–50), then bars 51–52 = bars 10–11 verbatim (P K Z). Elides into B section |
| B-quotes | 53–56 | Bm→F♯ | H-surface on lament bass | hammer rhythm laid over a descending 6-3 staircase (B–A–G–F♯, viola pulsing the bass note in 16ths) — head texture, new harmonic engine |
| | 70–77 | Bm→G | (H T)×3 with links | **head-chain**: full H+T pair stated in Bm, then A, then G; single link bars between stations arpeggiate the connecting dominant (b72 = E7, b75 = D7) → falling fifths B–E–A–D–G; T's pedal-oscillation bass quoted too (b71, b77); in G the T melody drops an octave |
| | 79–84.3 | Em/G→G | M M M + cadence | motor package in the subdominant region: Bm→E7 \| Am→D7 \| G→C (deepest flat point, bass C2 at 82.1), walking cadence → arrival G at 84.3 via T-figure bars 83–84 |
| | 102–105 | D | C-cascade + climb | retransition: F3's cell-C chain at home pitch (b102 F♯5–E5–D5–C♯5 cells) + new interlocked 3rds-climb (103–105) to a held dominant seventh (A7, 105.3) |
| | 107–109 | — | H augmented | hammer in halves/quarters on E♯dim7 \| F♯m \| Bm — the deceptive swerve itself is spoken in head rhythm |
| | 116–117 | F♯m | Y + P fragments | the Epilog vocabulary performs the far-key cadence (C♯5-B4-A4 sighs; C♯5C♯5 D5D5 B4B4 pairs), close 117.3 |
| DC | 123–174 | D | all of bars 1–52 | verbatim da capo; final bar Z with written-out turn |

## 4.2 What never happens (negative rules, INT)

- The motor package (M M M C) never appears without its Epilog; the Epilog never appears
  without at least a compressed Y before its Z; **Z is terminal only**.
- H never appears mid-limb; it opens a unit (R1, R2a, B-stations) or interjects between solo
  phrases (staircase form), always over a root pedal or root octaves.
- No tutti except R1/da-capo carries the full five-limb chain: every restatement is either
  head-only (R2a) or tail-only (R2b, R3). **The head and the tail are complementary halves
  that reunite only at the frame.**
- The ritornello never returns in a minor key as a whole; minor keys get only H+T quotes
  (70–71 Bm) or Epilog vocabulary (116–117 F♯m).

## 4.3 Joint grammar (the rules a generator needs)

1. **The beat-3 dominant joint.** F1 (and its analogues) always lands the local dominant on
   beat 3 and holds it. This joint has two legal continuations: (a) the motor chain (R1), or
   (b) a solo episode entry (R2a, S1's model at 14.3). The choice is the tutti/solo switch.
2. **Motor entry = falling third.** The motor chain enters on the chord a diatonic third
   BELOW the preceding arrival, keeping the arrival pitch as the new chord's third and as the
   repeated motor note. Observed three times: arrival A → chain starts F♯m (b3→4, melody
   keeps A5); arrival E → C♯m (b24→25, keeps E5); arrival A → F♯m (b42→43, keeps A5). Also
   the B-section: arrival D (78.3) → Bm (79, keeps D5).
3. **Chain mechanics.** The chain is a falling-fifths sequence at half-bar harmonic rhythm:
   [minor station | its dominant-of-next] per bar, minor stations carrying the motor note
   (its 3rd), dominants spelled by cell D and the bass arpeggio. Truncation is legal only
   from the chain's head (enter a link late), never mid-chain.
4. **Cadence elision + flat-7 pivot.** Every PAC lands on beat 3; beats 3.5–4.5 belong to the
   next unit's anacrusis. A tonic just cadenced is converted to the dominant of the next unit
   by adding its flat-7 in the anacrusis (OBS: G♮ in the pickup at 42.75 turns the A-major
   cadence chord into A7 → motor in D at 43).
5. **Echo insertion.** Between P and K (or after a compressed Y-close), the P cell may be
   restated 1–2 times piano (reduced texture, contrabass out) as a solo/tutti echo (49–50,
   31–33). Echoes never change the harmony, only the scoring.
6. **Deceptive hijack (once per movement).** At the last retransition the home dominant
   seventh (A7, b105) refuses resolution: bass slides to E♯ and the diminished seventh
   E♯–G♯–B–D (= the dominant-of-F♯m with flattened 9th, rootless) swings the music into the
   mediant minor; a long see-saw dominant pedal on C♯ (110–115: C♯7 alternating with F♯m
   over C♯) and an Epilog-vocabulary cadence close B in F♯m (122.3). The da capo then butts
   the D-major head directly against the F♯m close — no re-dominant; the shared tones F♯/A
   are the glue.
7. **Keyboard idiomisation (transcription grammar).** In tuttis the RH doubles violin 1 and
   fills the triad; repeated-note 16ths become octave alternations; wherever the strings hold
   or rest (motor beats 3–4, joints, cadence bars) the RH fills with the applied-dominant
   arpeggio or a florid diminution of the string line (48–50); after every full close the RH
   runs the tail-run scale down to its next register.

---

# 5. Inner voices — what violin 2 and viola contribute

Classified accompaniment textures (all OBS-backed):

1. **Chordal pillars** (H bars): rhythmic unison, close-position triad stacking; each inner
   voice also climbs the triad, producing parallel 3rds/4ths between adjacent voices
   (b1: vln2 A3-D4-F♯4, viola F♯3-A3-D4).
2. **Skeleton shadowing** (T bars): vln2 tracks the melody a 3rd/6th below but strips the
   16th turns to the 8th-note skeleton (b2 F♯4…A4…F♯4-D4); viola rocks a two-note
   tonic–dominant seesaw in 8ths (D4–A3).
3. **Pulsing chord-motor** (M bars): both inner voices repeat their own chord tone in 16ths,
   stepping with the harmony once per bar and adding one melodic 8th at beat 3
   (b4–6: vln2 C♯5→B4→D5, viola F♯4→E4→A4). The repeated-note motor is a full-band texture,
   not a melody device.
4. **Half-speed counter-descent** (F3/E bars): stepwise quarter/8th lines paralleling the
   cascade a 3rd/6th below at half speed (vln2 b7 B4-A4-G4-E4-F♯4), plus imitative dabs of
   the turn figure (vln2 b8 G4, E4-F♯4, G4).
5. **Suspension chains** (Epilog): held notes re-struck against the walking bass forming
   4–3/7–6 sighs (vln2 b9–10 A4:q held over into G4–F♯4).
6. **Staircase punctuation** (episodes): quarter-note triad tones on beats 1-2-3 under the
   solo (b18–19 on A; b35–37 on D; b70/73/76 stations) — the H-cell as accompaniment.
7. **Sustained pads** (solo development, 57–69): whole/half-note descents (vln2 61→ B4 A4 G4
   F♯4 …) while the viola drums 8th-note chord tones.
8. **One-pitch pedal motor** (the viola's specialty): even 16ths on a single pitch for bars
   at a stretch — the lament staircase (53–56: B3, A3, G3, F♯3, 8 strikes per bar), the
   arpeggio-climb chain (83–92: D4, G3, G♯3, A3, B3 per 2-bar unit), the C♯ dominant pedal
   (110–113). INT: the viola is the movement's dedicated pedal carrier.
9. **Cadence doubling**: at episode cadences the ripieno violins double the solo line or
   answer it in 3rds/6ths for the final bars only (20–21, 30–34, 103–105, 116–117).
10. **Registration rule**: the contrabass (octave doubler) drops out in light episode bars
    (OBS activity: 0 notes in 13–14, 18–19, 22, 36–37, 40, 96–100 …) — bass octave weight is
    itself a tutti/solo marker.

---

# 6. Generator-facing grammar summary (the program, restated compactly)

- **Form program**: `A B A` with `A = R1 · S1 · R2a(head, home) · S2(mod→dominant key) ·
  R2b(tail, dominant key) · S3(mod back) · R3(tail, home, expanded)`;
  `B = solo development` visiting relative minor and its neighbours via (i) head-chain over
  falling fifths, (ii) motor package in the subdominant region, (iii) applied-dominant
  arpeggio-climb chain, closing in the **mediant minor** with Epilog vocabulary, then da capo.
- **Ritornello = 5 severable limbs** (H T | F1 | M×3 | C | Y P P K Z) with exactly two open
  joints (post-F1 dominant, post-cascade half-close) and one closed end (Z on beat 3).
- **All melodic surface is built from ~13 cells** (§3), each defined by contour + interval
  scheme + metric slot + harmonic function; the cells are transposable, re-orderable only
  within their legal slots, and register-resettable (the cascade's octave drop).
- **Harmonic engines**: falling-fifths chain (half-bar rhythm, motor on top), 6-3 walk-up
  (F1), lament 6-3 walk-down (B section), walking-bass cadence D–B–G–A–D, deceptive
  dim-7 swerve to the mediant minor (once).
- **Texture switches are part of the grammar**: unison pillars ↔ pulsing chord ↔ pad ↔
  pedal-motor ↔ solo figuration; contrabass on/off = tutti/solo flag; RH florid overlay
  marks the *expanded* (final) Epilog.
- **Every structural landing is on beat 3**; every unit exchange happens in the beat-4
  anacrusis window; flat-7 in the anacrusis is the standard key pivot.

*The quoted pitch strings above are evidence anchoring each class to the file; a new piece in
this genre must re-instantiate the classes and the joint rules with fresh cell instances,
fresh chain lengths, and fresh key itineraries — never these pitch strings.*
