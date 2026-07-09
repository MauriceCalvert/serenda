# Grammar Profile — BWV 1055/i, Harpsichord Concerto in A, 1st movement (Allegro)

Witness file: `D:\projects\Barok\barok\source\serenda\samples_full\bach\1249_Keyboard_Concerto_in_A_BWV1055_1_Allegro.note` (4509 notes, 6 tracks).
Purpose: one of seven comparative witnesses for the BWV 1054/i genre study. All vocabulary items below are stated as ABSTRACT CLASSES; quoted pitches are evidence, not templates.

## 0. Data caveats (verified in the file, must be known before reuse)

- **The MIDI sounds a semitone low.** The notes spell G♯ (A♭) major throughout (bar 1 triad G♯–C–D♯ in file pitches); header `inferpitch G#` is *correct for the file*, but the work is nominally in A. **All pitch names in this report are transposed up one semitone to nominal A major.** (OBSERVATION: file bar 1 = G♯-major arpeggio; INTERPRETATION: a415-style or transposed source.)
- **The cello track (4561) is shifted exactly one bar late.** 89 % of its 362 notes match a harpsichord-LH note one bar earlier at the same in-bar offset (e.g. LH bar 3 = VC bar 4 note-for-note; VC's bar-2 A-octave clashes with the E7 chord every other track spells). The real part is continuo *col basso*, doubling LH in tuttis. VC was **excluded** from all vertical/harmonic readings below.
- The final tonic chord (bar 106) survives only as two thin quarter notes (RH A4 + VA E4 at offset 105.016) — end-of-file truncation, not a musical fact.

## 1. Track roles, key, meter, size

| track | role | range (nominal) | notes | behaviour used to identify it |
|---|---|---|---|---|
| 4556 | Harpsichord right hand | E3–D6 | 1541 | densest track, continuous 16ths, mean dur = 16th; plays in *every* bar |
| 4557 | Harpsichord left hand | A1–A4 | 802 | bass register, starts at offset 0, walking 8ths / octave strokes |
| 4558 | Violin 1 | B3–E6 | 710 | highest strings line, carries the head figure |
| 4559 | Violin 2 | A3–G♯5 | 591 | parallel/inner line a 3rd–6th under V1 |
| 4560 | Viola | E3–E5 | 503 | inner filler, arpeggio doublings |
| 4561 | Cello (continuo) | C♯2–E4 | 362 | duplicates LH **+1 bar** (file defect, excluded) |

- **Key**: A major, verified from the notes (bar 1 = A–C♯–E arpeggio in all upper parts over bass A octave; final cadence bars 105–106 on A). Header mode `major` correct.
- **Meter**: 2/2 (header `timenum 2 / timeden 2`); bar length = 1 whole note. Bars computed as `floor(offset)+1`; beats below are quoted in quarter units 1–4. Header tempo 95.
- **Total: 106 bars.** Final PAC lands at bar 105 beat 1 (bass octave A1+A2); bar 106 holds the closing tonic.

## 2. Ritornello map (R = tutti ritornello material, E = episode)

Scoring judged from per-bar note counts per track (activity table) plus material identity. All cadences verified from bass + verticals.

| seg | bars | scoring | key path | cadence at the seam |
|---|---|---|---|---|
| R1 | 1–21 | full tutti | A; leans on E (bars 7–9); back to A | first wave: A at 17.1 (4–3 suspension bundle over tonic pedal); **PAC A at 21.1**, elided |
| E1 | 21–22 | solo (strings out by 22) | A, ladder D–C♯m–Bm → dominant | none — hands straight into R2 |
| R2 | 23–24 | tutti head-pair | E, then E with 7th in bass | resolves inward, no PAC |
| E2 | 25–32 | dialogue → solo (strings tacet 29–32) | A-side dialogue → E; arrival on E at 28.1 | **PAC E at 33.1** (A♯ = dominant-of-B chromaticism in bar 32 approach) |
| R3 | 33–34 | tutti head-tail pair | E, E7 | none |
| R4 | 35–43 | full tutti (= bars 3–9 limbs, no head) | dominant-of-dominant → E → A | **PAC A at 42.2–43.1**, elided |
| E3 | 43–48 | solo + string echo entries | A → G♮ tilt → ladder down → dim-7 of B | **PAC Bm at 49.1** |
| R5 | 49–50 | tutti head-pair | Bm; B7 with 7th (A) in bass | none — pair itself pivots |
| E4 | 51–56 | solo; LH takes the 16ths 54–56 | falling fifths B7–E7–A–D–G♯–C♯7 → F♯m | **PAC F♯m at 57.1** (E♯ leading tones bars 54–56) |
| R6 | 57–58 | tutti head-pair | F♯m; F♯7 with 7th (E) in bass | none |
| E5 | 59–64 | solo; strings punctuate then tacet | falling fifths B7–E–A–D♯ø–G♯7; G♯ dominant plateau 62–64 (B♯s) | **PAC C♯m at 65.1** |
| R7 | 65–68 | tutti pair + suspension limb | C♯m, G♯7; then C♯m–F♯7–Bm–E7 | arrival **A at 69.1**, elided |
| E6 | 69–78 | solo; strings re-enter in dialogue 73–76 | A (rising octave ladder 69–72); B7→E preparation 75–78 | **PAC A at 79.1** |
| R8 | 79–80 | tutti head-pair | A, E7 first inversion | none |
| E7 | 81–88 | solo-dialogue | A with subdominant (D) tilts; full E7 bar 88 | **PAC A at 89.1** |
| R9 | 89–105/106 | full tutti = bars 1–16 verbatim + cadence bar | A | **final PAC A at 105.1** (4–3 bundle over A1 octave) |

- Tutti budget ≈ 61 bars (58 %), episodes ≈ 45. Two pillars (R1 = 21, R9 = 17) carry 36 % of the movement; every other return except R4 is a **2-bar head-tag**.
- Key stations announced by head-tags: A (1) — E (23, 33) — A (35) — Bm (49) — F♯m (57) — C♯m (65) — A (79, 89). INTERPRETATION: after the dominant, the three related minors are visited **in rising-fifth order** (B→F♯→C♯), then home; each station earns exactly one tag + one episode.
- R9 = R1 bars 1–16 plus a compressed cadence bar; **R1's epilog expansion (17–21) never returns.**

## 3. Opening-ritornello anatomy (bars 1–21)

Limbs, each with a seam that later returns can cut at:

**Limb 1 — Vordersatz head-pair, bars 1–2.** One harmony per bar: tonic (bar 1), dominant-7th in first inversion (bar 2, bass G♯).
- *Entry stagger* (OBS, raw offsets): LH strikes the bass octave on the downbeat (A2 8th + A3 16th, then silent); RH enters a 16th later (beat 1.25); V1/V2/VA an 8th later (beat 1.5). INTERPRETATION: a composed "tumbling" launch — bass punctuation, cascade, then string mass.
- **Cell class HEAD (strings)**: after an 8th rest, eight 16ths — stepwise 3-note ascent from degree 3, leap up a 4th to degree 8, then zigzag descent through the triad (down 6th, up 3rd, down 5th, up 3rd). Evidence: bar 1 V1 C♯5–D5–E5–A5–C♯5–E5–A4–C♯5. Fills beats 1.5–3.5 only.
- **Cell class HEAD-V7 (answer form)**: same rhythmic mold arpeggiating the dominant-7th; degree content flexes (5–6–7 of the chord, or 1–2–3 leap to 5, or a rootless dim-7 arpeggio). Evidence: bar 2 V1 B4–C♯5–D5–B5–D5–G♯5–B4–D5 (E7/G♯).
- **Cell class RH-CASCADE**: 16th rest, upper-neighbour turn on the high tonic, then a two-octave zigzag arpeggio descent, 12–13 16ths. Evidence: bar 1 RH E5–A5–G♯5–A5–E5–A4–E5–C♯5–E4–C♯5–A4–C♯4.

**Limb 2 — Fortspinnung A ("appoggiatura-turn" exchange), bars 3–5.** Half-bar harmonic rhythm; harmony: dominant-of-the-dominant (B7, bar 3, bass descending A–G♯–F♯–D♯–B) → E (bar 4) → toward the supertonic-side chain (bar 5).
- **Cell class APPOGGIATURA-TURN**: drop a 3rd, leap up a 6th to an accented appoggiatura decorated with a 32nd turn, hold a quarter, resolve down by step; tail = 3-note stepwise ascent. Traded between RH and V1 at one-bar offset (RH bar 3: C♯5–A4, F♯5 with 32nd turn, quarter, → D5; V1 bar 4 same shape). A counter-line ladder ascends stepwise beneath (V2 bar 3: A4–C♯5–B4–C♯5–D♯5–E5–F♯5).

**Limb 3 — neighbour-oscillation drive, bars 5–8.** Bass descends by step F♯–E–D♯–C♯ (8ths, octave-doubled), chords chain supertonic-of-E → B7 over its 3rd → E.
- **Cell class NEIGHBOUR-OSC**: 8th-level figure X–(X−1)–X duplicated across two octaves and chained (V2 bar 5: F♯5–E5–F♯5 / F♯4–E4–F♯4).
- **Cell class TRILL-CADENCE**: leap to a quarter-length written oscillation on the leading tone / degree 7 resolving up (V1 bars 7–8: B4, D♯5-quarter–E5–D♯5–E5, A4, D♯5-quarter–E5–F♯5). Appears before *every* arrival in the movement.

**Limb 4 — dominant plateau with head echoes, bars 9–12.** Arrival on E at 9.1 (bass ascent E–F♯–G♯–A–B in bar 8). Then the head is chained over a bass that walks the dominant down through its 7th: E (bar 10) → E7 with D in the bass (10, verticals: bass D2 under E–G♯–B) → A in first inversion (11) → A turned into A7 by G♮ (bar 12, V1 G5 at beats 1.5/2 — verified raw). Also **cell class SUSPENSION-CHAIN-UP**: ascending 2–3 ladder of 16th pairs in V1 (bar 9: G♯4–[A4/G♯4]–[B4/A4]–[C♯5/B4]–[F♯5/E5]).

**Limb 5 — stepwise chord ladder, bars 13–14.** Half-bar harmonic rhythm, chords descending by step: D (13.1) – C♯m (13.2) – Bm (14.1) – A (14.2); RH answers with dotted appoggiatura pairs, V1 takes over the 16ths. INTERPRETATION: a fauxbourdon-descent engine launched by the G♮ tilt of bar 12.

**Limb 6 — cadence drive, bars 15–17.** Bass rises chromatically D♯–E–F♯ (15–16, octave-hammer 8ths: raised degree 4 half-diminished → dominant prep), 16th parallel-3rd/6th chains above (RH bar 15: [C♯5/A4]–[D5/B4]–[E5/C♯5]…), then quarter-walk C♯–B–C♯–D–E into the cadence; **PAC at 17.1 with a 4–3 suspension bundle on the downbeat** (verticals 17.1: bass A2 under C♯–D–E–G♯–A sounding together).

**Limb 7 — Epilog (R1-only expansion), bars 17–21.** Tonic pedal (bar 17 LH: A2–A2–A1–A2–A1); RH plays a continuo-register written-trill figure; V1 mounts a scale ascent peaking at E6 (bar 20: A5–B5–C♯6–D6–E6 — registral climax of the whole movement) → second, harder **PAC at 21.1**, elided with the solo entry. Never restated.

## 4. Episode grammar

**Launch devices** (all elide with the preceding PAC — the solo enters ON the cadence downbeat):
1. **Running take-off**: RH launches continuous 16ths on the cadence beat, immediately tilting the tonic toward the subdominant with ♭degree-7 (bar 21: C♯5–D5–E5–F♯5–G♮5…; bar 44 same G♮ move). 
2. **Trill-dialogue refrain**: RH states a 32nd double-appoggiatura + held quarter + neighbour-16ths cell, sequenced down by step per half-bar; the strings answer with 3-note stepwise pickup echoes (the head's ascent-cell, detached), tossed down the octave. Evidence: bars 25, 43, 81 — the *same* material family at all three tonic PACs. INTERPRETATION: a recurring solo refrain, quasi-second-theme, part of this movement's identity.

**Figuration classes (abstract, galant-leaning):**
- **F1 zigzag compound line**: continuous 16ths implying two voices (upper pedal tone vs walking lower voice), 1–2 bars per harmony (bars 21–22, 28–32).
- **F2 scale-wave**: concatenated 4-note scale fragments, sequenced by step, rising over several bars to a cadential peak (RH bars 28–31, climbing an octave and a half).
- **F3 written-out long trill + turn tail**: RH sustains quarter-or-longer trills (with chromatic lower auxiliaries, e.g. E♯ against F♯m) **while the LH takes over the 16th figuration** — a hand-role swap (bars 54–56; also 45–46). 
- **F4 32nd turn-snaps**: ornamental 32nd pairs embedded inside 16th lines — the RH's later restatements of ritornello material are re-ornamented this way (bars 91–92 vs 3–4).
- **String accompaniment states**: (a) full tacet (29–32, 56, 64, 78); (b) short punctuation chords/quarters on half-bars (60–63: sustained E4+G♯4 pads); (c) pickup-echo dialogue (25, 44–46, 73–76, 81–87). The re-entry dialogue thickens bar by bar before each big return (73–76).

**Sequence models:**
- **S1 falling fifths, 7th chords, half-bar legs.** One chord per half bar, 6–7 legs, covering the whole diatonic cycle. Evidence: bars 51–54 B7–E7–A–D–G♯–C♯7–F♯m; bars 59–62 B7–E–A–D♯ø–G♯7–C♯m. Figures repeat exactly per leg; bass sounds root or 7th.
- **S2 stepwise-descending ladder** (fauxbourdon family): 3–6 legs, half-bar or full-bar, chords in root/first inversion stepping down; carried either by parallel 16th chains (13–14) or by the 3-note pickup echo cell, one leg per transposition (44–46: legs on G–F♯–E–D over a descending scale bass, reaching the dim-7 of B).
- **S3 stepwise-ascending octave ladder**: bass climbs a full octave scale A→A, one chord per half bar (69–72), figuration held constant. 
- Transposition steps observed: down a step (most common), down a fifth; cell lengths half-bar or one bar; leg counts 3–7.

**Close formulas:**
- Dim-7 of the target + scale run sweep into the PAC (47–48 into Bm: A♯°7 then a B-melodic-minor run to the dominant; 64 into C♯m with B♯s).
- Dominant pedal/prep + cadential trill + 4–3 suspension on the downbeat (77–78 into A: B7 two bars, then bass walks down to E and RH trills G♯5–A5; 87–88 same job, bass E–F♯–G♯–A–F♯–D–E).
- Every close is elided: the next segment's first chord IS the cadence chord.

## 5. Bass and harmonic-rhythm habits; pedals

- **Octave hammer under head bars**: the bass plays a single downbeat stroke (8th + octave-up 16th) and is then silent for the bar (bars 1–2, 10–12, 49–50, 89–90). Head bars = 1 harmony/bar.
- **Walking 8ths with octave dips**: pattern low-8th then upper-neighbour 16ths (bar 7 LH: G♯2/8–G♯3–F♯3–G♯3–E3…), the default Fortspinnung bass.
- **Quarter-walk cadence approach**: harmonic rhythm accelerates 1/bar → 2/bar → 4/bar into every cadence (16.2–17.1, 104–105).
- **16ths migrate into the LH** when the RH holds trills (54–56, 62–64) — the carrier swaps hands, never stops.
- **Pedals are short (1–2 bars) and functional**: tonic pedal only post-cadence (bar 17); dominant plateau expressed as a bass *descent through the dominant's 7th* (E → E7/D → A6/3, bars 9–11 and 97–99) rather than a held note; G♯ oscillating dominant prep 62–64; B7 prep 75–77. No long static pedal anywhere.
- Chromatic bass licence: raised degree 4 (D♯) before dominants (15, 30); leading-tone dim-7s of minor targets (A♯°7 bar 47, B♯ bars 62–64); ♭degree-7 (G♮) only as instant subdominant tilt (12, 21, 44, 82).

## 6. VERDICT

**Shared Bach concerto-allegro GRAMMAR (candidate genre invariants):**
- Ritornello built as detachable limbs — head-pair (Vordersatz), sequence limbs (Fortspinnung), cadence/epilog — each ending at a seam where later returns may cut.
- The head-pair is a self-contained two-bar modulation machine: bar 1 states the station's chord, bar 2 the same mold on a dominant-7th (first inversion or with the 7th in the bass), so a bare pair can both mark a key and push off it. Reused at *every* station.
- Return budgeting: full pillar at the start and end (end = opening minus its epilog expansion), one limbs-only restatement mid-movement, and otherwise **2-bar head-tags** marking each new key — the tag IS the ritornello in compressed form.
- Every seam is an elided PAC; the incoming voice enters on the cadence downbeat. No dead bars between segments.
- Tonal itinerary: tonic — dominant — tonic-centred middle return — related minors — tonic; each station gets exactly one tag + one episode; final quarter of the movement is all tonic-side.
- Episode engine no. 1 = falling-fifths sequence in 7th chords at half-bar harmonic rhythm running the full diatonic cycle; engine no. 2 = stepwise ladders (down = fauxbourdon chains, up = octave scale climb).
- Harmonic-rhythm acceleration into cadences; 4–3 suspension bundle on final-cadence downbeats; cadential trill figure before every arrival.
- The harpsichord never rests: col-parts in tuttis, solo in episodes — the R/E contrast is a *string-density* contrast, not soloist on/off.
- Suspension chains as a marked "learned" limb (ascending 2–3 in 16ths; descending 7–6 in halves) placed at arrivals and at the relative-minor return.
- Registral climax (highest note) reserved for one place only — here R1's epilog (E6, bar 20).

**This piece's own dialect:**
- Compactness discipline: 106 bars; pillars 21+17 bars; ALL other returns ≤ 4 bars; episodes 6–10 bars, each doing exactly one job (one sequence engine + one close formula).
- The staggered "tumbling" launch (bass downbeat, RH +16th, strings +8th) and the head's 8th-rest upbeat feel — galant elegance rather than motoric unison.
- A recurring solo "trill-dialogue" refrain at every tonic PAC (25, 43, 81) — ritornello-external recurring material, unusual and identity-defining.
- Mid-movement TONIC ritornello (35–43) restating only the Fortspinnung limbs, head omitted.
- Minor stations visited in rising-fifth order (Bm→F♯m→C♯m), each reached by the *same* falling-fifths episode engine — a systematic tour.
- Galant surface density: 32nd turn-snaps, written-out trills as thematic substance, parallel-3rd chains, melody-plus-accompaniment textures inside tuttis (strings pad, RH sings).
- Hand-role swap with RH long trills over LH 16ths (54–56) — soloistic idiom beyond simple figuration.
- Sustained string pads under solo figuration (60–63) — an accompaniment state rarer in the sterner concertos.
- The head-tag's second bar re-uses the station's own triad converted to a dominant-7th of the next station (Bm→B7, F♯m→F♯7): pivot-on-the-pair, so even the tags travel.
- Subdominant (G♮) tilt as the standard episode-launch coloration right after tonic cadences (12, 21, 44, 82).
