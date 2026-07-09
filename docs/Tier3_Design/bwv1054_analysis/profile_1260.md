# Grammar profile — BWV 1056/i, Harpsichord Concerto in F minor, 1st movement (Allegro)

Witness file: `D:\projects\Barok\barok\source\serenda\samples_full\bach\1260_Keyboard_Concerto_in_F_BWV1056_1_Allegro.note` (2,245 notes, complete movement).
Method: bars computed from `offset` only (2/4 → bar = floor(offset × 2) + 1; beat = 4 × (offset mod 0.5) + 1). The file's own bar/beat columns contain stray per-track garbage (e.g. rows tagged "bar 167", "bar 228") and were ignored. The file stores sharp spellings (A♯, C♯, D♯, G♯); this report re-spells to the flat-side reading the F-minor context demands (B♭, D♭, E♭, A♭). E♮ and B♮ below are genuine naturals (leading tones).

---

## 1. Track-role table, key, meter, size

**One MIDI track only** (`track 4618`): this source is a solo-harpsichord **reduction** of the whole concerto — solo part and string ripieno flattened onto one instrument. Roles are therefore inferred from register + rhythm layers, not from track ids:

| Inferred layer | Register | Behaviour | Concerto role |
|---|---|---|---|
| Bass octaves | C1–C3 (often 2–3 octaves doubled, e.g. F1+F2+F3) | 8th-note downbeat strikes, walking lines, long pedals (durations up to 1.0 whole = 2 bars) | violone/continuo + harpsichord left hand; octave weight = tutti marker |
| Chordal filler | G3–F4 | repeated 8th-note chords on the beats, held dyads | ripieno violin 2 / viola |
| Melody / figuration | F4–D♭6 | 2-bar motto, 16th cells, 32nd turn-chains | violin 1 + solo harpsichord right hand |

- **Key: F minor** (header says `inferpitch D / minor` — **wrong**; bar 1 spells F2–A♭3–C4–F4, the final sonority at bar 116 is bare F octaves F1–F2–F3–F4, and A♭/B♭/D♭/E♭ saturate the whole file). Trust the notes.
- **Meter: 2/4** (`timenum 2 / timeden 4`, bar = 0.5 whole notes; verified: last onset offset 57.75 → bar 116 beat 2).
- **Tempo header: 79** (quarter ≈ 79; plausible for an Allegro in 2/4 whose motor is 32nd notes).
- **Total: 116 bars** (final onset 57.75 + 0.25 duration = 58.0 whole notes exactly = 116 × 0.5).
- Max simultaneity (header `polyphony`): 5.

---

## 2. Ritornello map (whole movement)

Tutti vs solo is read from texture weight (octave-doubled bass + chord punctuation = tutti; thin bass + continuous treble figuration = solo). All bar numbers computed from offsets.

| # | Bars | Label | Key | Content / seam |
|---|---|---|---|---|
| R1 | 1–20 | Opening ritornello | Fm | Full statement, six limbs (§3). Cadence: walking bass F–G–A♭–B♭ (b17) → C7 with trill figures (b18–19) → **F arrival b20 beat 1, bare octave, elided** into a solo scale-run link occupying the rest of b20. |
| E1 | 21–33 | Episode 1 | Fm → A♭ | Launch: tonic-anchored figuration spin over bass F–G–C–F (21–24), F turned into F7; diminished-seventh pivot on A♮ bass (25) → B♭m (26); then 1-bar-cell walking sequence with °7 injections (27–33). Cadence: E♭ in bass (b33 second half) → **A♭ arrival b34**. |
| E1′ | 34–41 | A♭ plateau (still solo) | A♭ major (relative) | Arrival arpeggio flourish (34), "rocking-third" accompaniment texture (35–37), A♭ confirmed over C bass (38) and A♭ half-note chord (39). **No ritornello material at all in the relative major.** Pivot out: E♭m7 (b39 second half: E♭–G♭–B♭–D♭) → F7 with A♮ (40) → °7 on A bass (41). |
| E2 | 42–54 | Episode 2 | B♭m | B♭m reached b42; roving through G♭, E♭, D♭ (43–46); then **8-bar dominant pedal on F (47–54)**: F1 half-notes, held inner tones, °7 neighbours (G♭/A♮ colours) above. |
| R2 | 55–58 (dissolving to 62) | Mid ritornello, frame only | B♭m | Three-octave B♭ strike b55; the R1 harmonic skeleton transposed exactly — bass B♭ (55), G♭ (56), D♭ (57), E♭ (58) = root, lowered degree 6, lowered degree 3, degree 4 — but with a solo oscillation figure (D♭5–E♭5) grafted on instead of the motto. |
| E3 | 59–70 | Episode 3 | B♭m orbit | F7 feint (59), bass ascent B♭–C–D♭–E♭ twice (60–61), **circle of fifths at one chord per beat: B♭–E♭–A♭–D♭–G♭–F (64–65)**, climax run to B♭5 over chromatic bass slither B♭–A♮–G♮–A♭ (68), cadential bass D♭–C–B♭–E♭–F (69), B♭m broken-chord motor bar (70). |
| R3 | 71–74 | Mid ritornello, face | B♭m | **Literal transposition of bars 1–4**: motto B♭4–D♭5–C5–B♭4 / F5–D♭5–A♮4 over bass B♭ (71), G♭ (72), D♭ (73), E♭ (74). |
| E4 | 75–83 | Episode 4 | D♭ region → back | A♭7 → D♭/F (75–78, rocking texture recalled from 35–37), chromatic bass F–G♭ (80–81), °7 on E♭ with A♮+G♭ (82), bass walk C–D–E♮ spelling C7 (83). |
| R4 | 84–87 | Ritornello return, front half | Fm | **Verbatim recap of bars 10–13** (turn figure on A♭ over F; G7; C–C7; Fm over A♭ bass, melody an octave up at 87). |
| E5 | 88–105 | Solo interpolation inside the final ritornello | Fm dominant expansion | Diverges at b88 (B♭ bass, C7 colour); rising 1-bar sequence over F–G–A♭–B♭ with a 2-bar held F4 (92–95); D half-diminished 7th then °7 slide D♮–D♭ (95); **6-bar dominant pedal on C (96–101)**, C3 sustained in 2-bar breves, C7 with lowered-9 colours (A♭, B♮, D♭6 peak); post-pedal cadential ascent A♭–B♭–C–D♭ in the bass (102–103); vii-type °7 (E–G–B♭–D♭) over G bass (104) → C7 (105). |
| R5 | 106–116 | Final ritornello | Fm | Cadence lands **b106** (F bass, A♭5 appoggiatura held a full bar); subdominant afterwave B♭m + °7 over B♭ (107–108); then **verbatim recap of bars 13–20** (109–116). Final bar: full chord beat 1, **bare F octaves (F1–F4) on beat 2 — no third**. |

Key plan: **Fm → A♭ (relative) → B♭m (subdominant) → Fm.** The dominant minor (Cm) is *never* established as a key; C exists only as a dominant seventh. Entirely subdominant-side.

---

## 3. Opening-ritornello anatomy (bars 1–20)

Six limbs, all in Fm, one harmony per bar unless noted. Bass degrees named in words.

| Limb | Bars | Bass skeleton | Melodic cell class | Harmony |
|---|---|---|---|---|
| L1 motto | 1–4 | F, D♭, A♭, B♭ = root, lowered degree 6, lowered degree 3 (tonic 6-3), degree 4 | Motto cell ×2 (see class M below); second pair varied with chromatic double-neighbour turn | Fm → D♭-side tonic prolongation → B♭m |
| L2 subdominant swell | 5–7 | B♭, D♭, G♮ | Oscillation cell (B♭4–D♭5–C5 neighbours) with F5 peaks | B♭m, B♭m over D♭, G half-diminished 7th (G–B♭–D♭–F) |
| L3 dominant swing | 8–9 | C, then walking C–D–E♮ | 32nd turn-chains descending (E5–F5–E5–D5–C5…) | C7 throughout |
| L4 tonic re-launch | 10–12 | F, G, C→B♭ | Turn figure circling A♭4 (A♭–B♭–A♭–G) | Fm; feint to the dominant via G7 (B♮ present b11); C then C7 with the seventh in the bass (b12) |
| L5 inverted restatement | 13–16 | A♭, D♭, B♭–C, D♭–E♮ | L1/L2 cells over first-inversion bass; descending 32nd chains (F5–E♭5–D♭5–C5 b16) | Fm over A♭ → intensification, °7 on E♮ at b16 end |
| L6 cadence | 17–20 | walking F–G–A♭–B♭ (8ths), C (pedal bar), F–A♭–B♭–C, F | descending 32nd chains, then trill-figure on the dominant | subdominant walk → C7 → **F arrival b20, bare octave, elided with bass link-run** |

### Vocabulary classes (abstract; instances are evidence, not templates)

- **M — Motto cell.** Length 2 bars. Contour: state the root on the downbeat, decorate it from the upper third, then leap to degree 5 and hook down through the *raised* degree 7 back to the root. Interval scheme: unison anchor; stepwise turn touching lowered degree 3; ascending leap of a 5th/6th; falling third; semitone resolution. Rhythm: 8th + 16th pairs, feminine 8th ending. Metric: begins ON beat 1, tutti chord punch beneath. Harmonic: root, then lowered degree 6 in the bass (5-6 tonic prolongation). Evidence: b1–2 melody F4–A♭4–G4–F4 | C5–A♭4–E♮4 over bass F then D♭; b71–72 the same shape exactly on B♭ (B♭4–D♭5–C5–B♭4 | F5–D♭5–A♮4 over B♭ then G♭).
- **T — Turn-chain.** Even 32nds; 3–4-note turn (note, upper neighbour, note, step down) chained so the chain descends through the chord of the bar; one harmony per half-bar. Function: dominant-area energy and cadential drive; also the seed of all episode figuration. Evidence: b8–9 (E5–F5–E5–D5–C5…), b15–16 (D♭5–C5–B♭4–A♭4; F5–E♭5–D♭5–C5).
- **N — Chromatic double-neighbour / mordent grace.** 32nd chromatic lower neighbour inside a turn (F–F♯[=G♭]–E♮–F at b3; B♮ under C at b7). Ornamental class, always metrically weak.
- **O — Oscillation (rocking) cell.** Two pitches a 2nd or 3rd apart alternating in 16ths, either as an inner accompaniment under held melody notes (A♭3–B♭3 rocking, b35–37) or as the surface itself (D♭5–E♭5, b55–56).
- **B — Broken-chord motor bar.** One harmony rotated as an arpeggio in even 16ths cycling registers within one bar. Used at seams as a runway, not as continuous texture. Evidence: b70 (B♭4–D♭5–B♭4–F4–B♭4–F4–D♭4… descending rotation), b34 (rising A♭ arpeggio A♭4–C5–E♭5–G5–A♭5).
- **P — Chord punctuation.** Ripieno strikes: identical mid-register chords repeated in 8ths on the beats, bass doubled in octaves underneath. Defines "tutti" in this reduction.

---

## 4. Episode grammar

**Launch devices** (all three observed):
1. Tonic-anchored spin: keep the tonic in the bass, spin turn-chain figuration derived from limb L3/L4 above it, walk the bass through degree 2 to the dominant and back (b21–24: F–G–C7–F, the F then converted to F7 to point at B♭m).
2. Arrival flourish: convert the cadence chord into a rising broken-chord sweep (b34, A♭).
3. Motor-bar runway: a single broken-chord bar on the local tonic launches the next tutti (b70 → motto b71).

**Figuration classes:** episodes contain *no new themes* — only classes T, O, B above, recombined; the treble stays in continuous 16th/32nd motion while the bass thins to single 8ths.

**Sequence models:**
- *Walking-°7 modulation:* 1-bar cells, stepwise bass, a fully-diminished seventh injected each time the target key needs tipping; 7–9 bars from launch to cadence (b25–33: A♮°7 → B♭m → …→ E♭ → A♭; b27–29 chain descending with 7-6 flavoured suspensions).
- *Circle of fifths, fast:* one chord **per beat**, six legs (B♭–E♭–A♭–D♭–G♭–F, b64–65); melody = a 1-beat descending 3-note 32nd group re-instantiated on each chord.
- *Rising 5-6 ascent:* 1-bar cells over bass rising by step degree 1→2→3→4 with a treble tone held across 2 bars (b92–95, F–G–A♭–B♭ under held F4).

**Close formulas:**
- Approach: bass reaches the new dominant by step (E♭ at b33 → A♭; F pedal 47–54 → B♭m) or by leading-tone °7 (A♮ bass b41 → B♭m b42; °7 over G b104 → C7 → Fm).
- Weight: before *structural* returns, the dominant is frozen as a **pedal paragraph** (8 bars on F, 6 on C) with °7 neighbours boiling above.
- Arrival: root-position strike with multi-octave bass; melodic arrival often a held appoggiatura from lowered degree 3 or 6 (A♭5 held a full bar over the F arrival, b106).
- Elision: the arrival bar is immediately re-purposed — a solo bass run (b20), a flourish (b34), a motor bar (b70). No dead air at any seam.

**Climax device:** chromatic bass slither directly under the registral peak (B♭–A♮–G♮–A♭ under the run to B♭5, b68; D♮–D♭–C into the great pedal, b95–96). Registral frame of the whole movement: C1 to D♭6 (peak touched only at b96 and b107).

---

## 5. Bass and harmonic-rhythm habits; pedals

- **Baseline: one harmony per bar**, bass articulating every downbeat with an octave-doubled 8th. (2/4 makes this a quick pulse — the "bar" here is the harmonic quantum.)
- **Acceleration** toward cadences: half-bar (b17–19), then one chord per beat at the fastest sequence (b64–65) and in the final walking bars (b115: F–G–A♭–B♭–C in 8ths).
- **Freeze** on dominants: 8-bar F pedal (47–54) and 6-bar C pedal (96–101, written as sustained 2-bar breves in the bass — the only durations ≥ 1.0 whole in the file). Over both pedals: held inner suspensions + °7 neighbour chords + unbroken 32nd figuration.
- **Bass idioms:** octave doubling as tutti weight (up to 3 octaves, F1+F2+F3); stepwise walking approaches (degree 1–2–♭3–4 → 5 at b17 and b113, identically); chromatic slither at climaxes; leading-tone-in-bass °7 before minor-key arrivals (A♮ before B♭m, b41).
- **Tonic pedals** open episodes (F under b21–24) — a launch device, never a closing one.
- Harmony vocabulary is narrow and dark: minor triads, dominant sevenths, half-diminished 7th (G–B♭–D♭–F, b7; D–F–A♭–C, b95), and the fully-diminished seventh as the universal joint. The lowered degree 6 (D♭ over F; G♭ over B♭) is the movement's emblematic colour, present in the motto's own bass.

---

## 6. VERDICT

### Shared Bach concerto-allegro GRAMMAR (candidate genre invariants)

1. **Ritornello = a fund of detachable limbs** (motto / prolongation / dominant swing / cadence), any subset of which can certify a key station; the movement is closed by recapping a *suffix* of R1, not necessarily its head.
2. **Motto as tonal seal:** a ≤2-bar downbeat-anchored head with a leading-tone hook, restated *verbatim transposed* at each minor key station; melodic identity is the key-arrival certificate.
3. **One-harmony-per-bar baseline; accelerate into cadences; freeze on dominant pedals.** Harmonic rhythm is the form's throttle.
4. **The fully-diminished seventh is the universal pivot**, favourite voicing = target leading tone in the bass, or °7 boiling over a pedal.
5. **Episodes spin ritornello micro-cells** (here the turn-chain) rather than introduce themes; solo/tutti is a *texture-weight* opposition (octave bass + chord punches vs thin bass + continuous figuration).
6. **Sequence discipline:** short cell (1 beat or 1 bar) × 3–6 legs, over circle-of-fifths or stepwise bass; sequences end by handing the bass to a dominant.
7. **Dominant-pedal paragraph before every structural return**, proportionally large (here 8 + 6 bars of 116).
8. **Every seam is elided** — arrival bars double as launches (link run, flourish, motor bar); the music never halts between segments (matches the project's no-interior-cadence ruling: interior arrivals exist but are instantly re-purposed).
9. **Final ritornello is interpolated:** it starts (b84), is torn open for the longest solo paragraph (b88–105), then completes verbatim (b109–116).
10. **Cadence formula:** walking bass degree 1–2–♭3–4 → dominant with trill figuration → root-position arrival with octave weight.

### This piece's own dialect

1. **Minimal-economy extreme:** four vocabulary classes (motto, turn-chain, oscillation, broken-chord) sustain all 116 bars; no new material enters after bar 35.
2. **The opening face is rare:** the motto sounds verbatim exactly twice (b1 Fm, b71 B♭m) — and the movement *ends without it* (final recap = bars 13–20, the inverted restatement + cadence, not bars 1–8).
3. **Frame-before-face return:** at B♭m the ritornello's harmonic skeleton arrives first with solo surface (b55–58), the motto only 16 bars later (b71) — identity split into frame and face.
4. **Subdominant-side key plan** (Fm–A♭–B♭m–Fm); the dominant minor is never tonicised — unusual against the common dominant-station default.
5. **The relative major is solo property:** the A♭ station (34–39) gets no ritornello material at all.
6. **Skeleton bass signature root → lowered 6 → lowered 3 → 4** under the motto pair — the D♭-leaning "sob" baked into the theme itself, echoed by A♭-over-F held appoggiaturas at arrivals (b106).
7. **32nds are the motor** (in 2/4 at quarter ≈ 79): figuration currency one level faster than the usual 16th-note allegro grid.
8. **Pedal density unusually high** for so small a frame (14 of 116 bars are literal dominant pedal).
9. **Bare-octave arrivals:** both the R1 close (b20) and the final chord (b116) land on thirdless F octaves.
10. **Chamber scale throughout:** 2-bar motto with feminine endings, 2/4 bar as harmonic quantum, peak D♭6 touched twice only — a small, tight frame in which the seam machinery (elision, runway bars, pedal paragraphs) does all the formal work.
