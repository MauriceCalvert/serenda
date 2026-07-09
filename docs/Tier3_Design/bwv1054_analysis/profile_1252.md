# Grammar Profile — BWV 1052/i (Harpsichord Concerto in D minor, Allegro)

Witness file: `D:\projects\Barok\barok\source\serenda\samples_full\bach\1252_Keyboard_Concerto_in_D_BWV1052_1_Allegro.note` (8235 notes, whole movement).
Method: bars computed from offset (4/4 → bar = floor(offset)+1, 1-based); the file's per-track bar/beat columns were ignored. Note names below follow context-correct enharmonics (the file spells internally with sharps: its `A#` is written B♭ here where the harmony is flat-side, `D#` as E♭, etc.).

**Comparative role**: one of seven witnesses for the BWV 1054/i genre study. This is the biggest and most dramatic of the set — the unison-ritornello, minor-mode drive and episode engines are the focus.

---

## 1. Frame: tracks, key, meter, size

| track | role | evidence |
|---|---|---|
| 4574 | Violin 1 | top string line (range E3–D6); carries theme in tuttis; upper voice of antiphonal pairs |
| 4575 | Violin 2 | same register slightly lower (E3–D6); exchanges theme heads antiphonally with V1 (bars 28–33, 122–127) |
| 4576 | Viola | inner voice (C3–E5); countersubject at bar 13; carries the *inner pedals* (repeated 8ths: D4 bars 7–11, G3 bars 83–90, D4 bars 148–151) |
| 4577 | Cello/violone (continuo) | lowest strings (D2–E4); quarter-note punctuation in episodes; doubles LH in tuttis |
| 4578 | Harpsichord RH | 2969 notes, only track with sustained 32nds; solo figuration D4–D6; doubles V1 in tuttis (col parte) |
| 4579 | Harpsichord LH | bass figuration down to G1; doubles cello in tuttis; solo bass engines (ostinato D2–D3 bars 148–161) |

- **Key: D minor** — verified from notes: opening line D–E–F–E–D over D3/D2, B♭ (file `A#`) as degree 6, C♯ as leading tone; final chord bar 190 = D–F–A–D (minor, **no Picardy**). The header `inferpitch F# minor` is wrong; the notes win.
- **Meter: 4/4** (header timenum/timeden 4/4, confirmed by rhythmic grouping). Header tempo 120 (MIDI render value).
- **Total: 190 notated bars** (last onset bar 190 = final chord). Standard editions count 185; this transcription's barring differs slightly — all bar numbers below are file bars from offsets.
- Tutti texture = 6 tracks but effectively 4 voices (harpsichord doubles V1 + bass); header polyphony 4.

---

## 2. Ritornello map (whole movement)

R = ritornello-derived tutti, E = episode. Keys named by letter; "→" = modulation inside the segment.

| seg | bars | key(s) | content / cadence at seam |
|---|---|---|---|
| **R1** | 1–6 | Dm | complete 6-limb ritornello, ALL VOICES IN OCTAVES (unison); sigh-cadence limb → tonic downbeat b7 |
| **E1** | 7–12 | Dm | solo launch over tonic pedal (viola D4 8ths, cello D2); b12 harpsichord alone, arpeggio cascade → seam |
| **R2** | 13–21 | Dm → Am | limbs 1–5 restated over walking bass + viola countersubject (13–17); 2-bar modulation insert over chromatic bass (18–19); limbs 5+6 **re-instantiated in A minor** (20–21) → cadence into Am b22 |
| **E2** | 22–27 | Am | exact class-repeat of E1 transposed to the minor dominant (pedal A, same launch cell, solo bar 27) |
| **E3** | 28–39 | Dm→Gm→C→F→B♭ → F | theme-head antiphony V2↔V1 through falling fifths, one bar per station (28–33); 7th-chord step-chain E7→D7→C7 (34–36); knitting (37–38); F-major scale flourish (39) → cadence to **F major** b40 |
| **R3** | 40–45 | F → Dm | "pedal-head" station: RH states the theme head IN F over F pedal, then a step lower over the same pedal (40–41); ascending 5–6 sequence F→G→A (42–44); Dm head-variant (45) |
| **E4** | 46–55 | Dm circle → Am | V1/V2 antiphonal broken-chord exchange vs RH figuration through applied-dominant circle (E→Am, A7→Dm, B7→Em, →Am, 46–53); descending-scale close (54); walking-bass approach A–B–C–D–E (55) → Am |
| **R4** | 56–61 | Am | **complete 6-limb ritornello, limb-for-limb transposition of bars 1–6 up a fifth**, over tonic pedal (56–58), harmonised (not unison); sigh-cadence limb (61) → Am b62 |
| **E5** | 62–90 | Am → Em → (G pedal) | longest episode (29 bars): repeated-note oscillation drum + triplet leap-cells on station A (62–68), same engine on station E (69–76); triplet arpeggio dialogues (77–82); **G organ point 8 bars** (viola repeated G3) with rotating diminished-7th colours (83–90) → resolves to C b91 |
| **R5** | 91–94 | C | pedal-head station in C major (91–92, mirrors 40–41 exactly); limb continuation pivoting A7→D7 (93–94) |
| **E6** | 95–103 | → Gm | sequential drive (95–98); V1/V2 dim7 exchange over creeping chromatic bass C–C♯–E♭–D (99–102); zigzag cadence flourish (103) → D (dominant of Gm) |
| **R6** | 104–109 | Gm | **complete 6-limb ritornello in G minor** (limb 5 doubled by RH measured trill in 32nds, b108); sigh-cadence limb (109) → D |
| **E7** | 110–111 | Dm | 2-bar solo cadenza-flash: RH alone in 32nds (110), scale-turn ascent (111) |
| **T** | 112–117 | Dm | climax tutti: measured-trill chain descending by step (B♭/C, A/B♭, G/A; 113–115) over sequenced bass; 2 cadential bars on D pedal with theme-tail bass D–E–F–E–D–A–B–C♯–B–A (116–117) |
| **E8** | 118–145 | Dm → Gm → B♭/E♭ → Cm → Gm → A | grand development-episode: lament tetrachord D–C–B♭–A with launch cell on each step (118–121); head-antiphony falling fifths D7→Gm→C7→F→B♭→E♭, six stations (122–127); 7th-chain A7→G7→F7 (128–130); knit + flourish (131–133); low-register measured-trill storm over B♭–E♭ bass (134–135); one-bar cadence chain G→Cm, A→D7 (136–139); Gm→F sequence and long stepwise descent to A, the home dominant (140–145) |
| **E9** | 146–161 | Dm, tonic pedal | written-out cadenza zone: pre-pedal oscillations (146–147); **14-bar tonic pedal** — LH ostinato D2–D3 16ths (148–161); strings exit by 154; RH cycles circling cells → ascending third-chain → chromatic wedge → dim7 wedge; LH alone in 32nd tritone pairs (161) |
| **DP** | 162–171 | A (dominant plateau) | one-bar harmonies G♯dim7 / A / B♭ / A with LH dim7-turn cells (162–165); RH sigh-cluster cells over A pedal with chromatic inner descent G→F♯ (166–171) |
| **R7** | 172–190 | Dm | final ritornello: unison limbs 1–2 (172–173); harmonised expansion through dim7 circle C♯dim7→Dm→F♯dim→Gm→G♯dim7→A7 absorbing episode vocabulary (174–182); cadential bass run D–E–F–G–A (183); **verbatim unison reprise of all six limbs = bars 1–6 note-for-note** (184–189); final D-minor chord (190) |

Aggregate: ritornello-derived tuttis ≈ 50 bars, episodes ≈ 140 bars. Episode material generates ~3/4 of the movement's length.

---

## 3. Opening-ritornello anatomy (bars 1–6 + downbeat 7)

Six one-bar limbs, all six voices in octaves (V1=V2=Va=RH, cello=LH an octave down). Zero harmony — the identity of the piece is a LINE.

| limb | bar | cell class (abstract) | harmonic skeleton |
|---|---|---|---|
| **L1 "head"** | 1 | turn around the tonic (up-step, up-step, back down: degrees 1-2-3-2-1) then triad leap to the upper octave (5–8–5); rhythm 16th-16th-8th-8th-8th-8th then a **quarter on the off-beat (beat 3.5)** — a syncope is built into the head — closing 8th | tonic prolongation |
| **L2 "circulatio"** | 2 | zigzag compound descent: falling thirds displaced by fourths (♭6–4–2–5–3–1–4–2–♯7–5), pure 8ths/16ths, ending with an upward leap to a held off-beat note | dominant-9th colour unfolded linearly (B♭ against C♯) |
| **L3 "leap alternation"** | 3 | low–high oscillation with widening compass (4–2–5 low, ♯7–♭6–4 high, cadential leap to high 5); off-beat held peak again | dominant prolongation around the A axis |
| **L4 "tierce chain"** | 4 | strict sequence cell [down a 3rd, up a 2nd] × 7 in even 16ths, descending two octaves' worth of register (♯7–5–♭6–4–5–3–4–2–3–1–2–♯7–1–6) | dominant → tonic 7–6 chain |
| **L5 "scale surge"** | 5 | one-directional ascending scale, 14 notes, with **chromatic tail** (…B♭–C–C♯?–D–D♯ in Dm: the last four notes sharpen); even 16ths after an 8th pickup | rising tension into the cadence; ends on the raised-4 complex of the dominant |
| **L6 "sigh-cadence"** | 6 | three rising-semitone pairs, each pair a 4th lower than the last (♯3–4, ♯7–1, ♯4–5 of the dominant); 8th+8th, 8th+8th, then **broadened**: last pair on beats 3 and 4 with an 8th rest between | triple leading-tone hammer onto the dominant → tonic downbeat next bar |

Grammar notes:
- Every limb is exactly one bar; each ends with a held/accented off-beat or downbeat hinge into the next.
- The limbs are individually quotable: the movement later uses L1 alone (head-antiphony, pedal-head stations), L5+L6 alone (modulating tail, R2), or all six (R4, R6, R7).
- The **cadence limb L6 is the universal closing tag**: it appears transposed at every full ritornello close (bars 21, 61, 109, 189).
- **R2 rule**: a ritornello can modulate by *re-instantiating its own tail in the new key* — L1–L5 in D minor (13–17), insert 2 bars of chromatic-bass transition (18–19), then L5+L6 again in A minor (20–21).

---

## 4. Episode grammar

### 4.1 Launch devices
1. **Pedal launch** (E1 b7, E2 b22): tonic pedal split across the band — cello holds the root in quarters, *viola* carries a repeated-8th inner pedal on the root — while the RH launches a 1-bar cell: **32nd-note four-note scale scoop into a 16th-run turn** (evidence b7: D–E–F–G 32nds → A, then E–F–D–E–C♯–D–A–B♭–G–A–D–E–C♯ 16ths). Strings punctuate with two-note chord pairs on beats 2/2.5 and 4/4.5.
2. **Head-quote launch** (E3 b28, E8 b122): the ripieno itself launches the episode by tossing the ritornello head into a sequence while the soloist figures.
3. **Ostinato launch** (E9 b146–148): LH locks an octave-leap ostinato (D2–D3 in 16ths) before the strings have finished cadencing; the episode *is* the pedal.
4. Episodes always launch **in the key just cadenced** — no gap bar, no re-preparation.

### 4.2 Keyboard figuration classes (abstract; instances are evidence, not templates)
| class | description | evidence |
|---|---|---|
| **Scoop-turn run** | 32nd scale scoop (4 notes) + 16th compound-line run circling degrees 1-2-♯7-1; 1-bar cell, restated varied with expanding register | b7–9 (on D), b22–24 (on A) |
| **Wedge leap** | alternation anchor/climber in 16ths: low anchor circles 5-4-3-2 while the peaks climb stepwise to the octave+ (F5→A5→B5→C♯6→D6) | b10–11 |
| **Arpeggio cascade** | both hands, parallel broken-chord descent through 2+ octaves on a single harmony; fills a whole bar; marks a seam | b12 (Dm), b27 (Am) |
| **Bariolage roll** | high pedal-note + chord tones rolled under it, 16ths, one harmony per bar | b28–33 (RH under the head-antiphony), b122–127 |
| **7th-chord unfold** | broken 7th chord in 16ths with 5-6 exchange, one chord per bar, stations stepping down | b34–36 (E7–D7–C7), b128–130 (A7–G7–F7) |
| **Oscillation drum** | repeated 16th single pitch with chromatic neighbour every 4th note (X-X-X-♯7 / X-X-X-♭2) | b62–63 (on A), b70–71 (on E) |
| **Triplet leap-cell** | 16th-triplets, compound melody leaping from below into a fixed pedal tone (pedal stays on top of each triplet) | b64–68 (A), b72–76 (E), dialogues b77–82 |
| **Dim7 rotor** | one diminished-7th/dominant colour per bar, figured as scale-fragment + broken dim7, over an unmoving pedal | b83–90 (8 bars over G3) |
| **Measured trill** | written 32nd two-note oscillation, whole bar, chained down by step at climaxes; also deployed in low register as a "storm" | b108 (D–E over Gm limb 5), b113–115 (B♭/C→A/B♭→G/A), b134–135 (B♭3–C4) |
| **Chromatic wedge** | two-voices-in-one-hand 16th oscillation, upper line and lower line creeping chromatically in contrary/parallel motion over a pedal | b154–155, dim7 wedge b160, LH-alone tritone pairs b161 |
| **Sigh-cluster cell** | 7-note turning cell rising to a dissonant apex and falling back (D–E–F–B–F–E–D class), repeated in pairs, chained down chromatically | b166–171 |

**Escalation law**: the figuration classes are deployed in rising rhythmic order across the movement — 16ths (E1–E4) → triplet 16ths (E5) → 32nds/measured trills (R6–T) → cadenza wedges (E9). Each return of the tutti resets the level; each episode outbids the last.

### 4.3 Sequence models
| model | cell length | step | legs | bass motion | where |
|---|---|---|---|---|---|
| head-antiphony circle | 1 bar | falling 5th | 5–6 | root/3rd walk with chromatic passing (F→F♯→G) | b28–33, b122–127 |
| 7th-chain | 1 bar | falling 2nd | 3 | 3rd-inversion pedal steps (each 7th over its own 7th) | b34–36, b128–130 |
| ascending 5–6 | 1 bar | rising 2nd | 3 | station root, then walk-up ♯6–♯7 into next root | b42–44 (F→G→A) |
| applied-dominant circle | 1 bar | falling 5th w/ applied dominants | 6–8 | leaping roots (E→A, A→D, B→E) | b46–53 |
| two-stage station block | 7–8 bars | rising 5th (A→E) | 2 | station pedal | b62–76 |
| trill chain | 1 bar | falling 2nd | 3 | bass walks a 4th up inside each bar (G→C, F→B♭, E→A) | b113–115 |
| lament tetrachord | 1 bar | falling 2nd | 4 | D–C–B♭–A carried by *viola* pedal steps | b118–121 |
| one-bar cadence chain | 1 bar | falling 5th pairs | 2×2 | G→C, A→D | b136–139 |

Length arithmetic: an episode = launch bar(s) + one or two sequence models (3–6 legs each) + close formula; the big episodes (E5 = 29 bars, E8 = 28 bars) chain three or more models end to end, changing figuration class at each model boundary.

### 4.4 Close formulas
- **Solo seam bar**: harpsichord alone for exactly one bar (arpeggio cascade b12/27; 32nd flash b110) — the tutti re-enters on the next downbeat.
- **Scale flourish**: one-bar unison/parallel scale ascent to a peak + drop, over a 2–5–1 bass walk (b39 into F, b133 into B♭).
- **Zigzag close**: descending chain of falling thirds alternating registers, over a stepwise cadential bass descent (b103, b54).
- **Walking-bass approach**: bass walks up 1–2–3–4–5 in 8ths into the dominant (b55, b183, b136).
- **Sigh-cadence limb L6**: the ritornello's own closing tag ends every full tutti.

---

## 5. Bass and harmonic-rhythm habits; pedal points

- **Harmonic rhythm**: one harmony per bar in all sequence models; two per bar in knitting bars (b37–38, 131–132); frozen for 2–14 bars in pedal zones; accelerating to beat-level walking only in the approach bar of a cadence. The movement breathes in whole-bar harmonic units.
- **Pedals are the movement's skeleton** — every structural region sits on one:
  - tonic launch pedals: D (b7–12), A (b22–27), F (b40–41), C (b91–92) — the two major-key stations exist *only* as pedal-heads;
  - dominant organ point: G3 for 8 bars (b83–90) under the dim7 rotor;
  - climax/frame pedals: D (b116–117, b148–161 — the 14-bar tonic pedal), A dominant plateau (b162–171).
- **The pedal lives inside the texture**: repeatedly it is the *viola* (repeated 8ths on one pitch: b7–11, 83–90, 118–121, 148–151) or the LH octave-leap ostinato (b148–161), not a held bass note. The bass instrument punctuates in quarters instead.
- **Bass motion between stations**: falling fifths in sequences; chromatic lines at modulating seams (descent C–B–B♭–A–G♯–G–F at b18, ascent G♯–A–B♭–C at b19); diatonic lament tetrachord D–C–B♭–A (b118–121); scale runs into cadences.
- **Flat-side gravity**: the tour visits Am (sharp side) once, then spends the second half sinking flat-ward (Gm, B♭, E♭, Cm) before the dominant plateau — the darkening is a bass-side program, saturated with diminished sevenths.
- Final chord is minor; the piece never softens.

---

## 6. VERDICT

### Shared Bach concerto-allegro grammar (candidate genre invariants)
1. **Ritornello = ordered chain of one-bar limbs** (head / spinning limbs / scale surge / cadence tag), each independently quotable; the head is the identity tag, the cadence limb the universal close (b1–6 vs b21/61/109/189).
2. **Key tour by ritornello stations**: tonic → dominant(-side) → relative-major-side → subdominant-side minor → tonic (here Dm–Am–F–C–Gm–Dm); every station is announced by a ritornello quote at some depth (full / tail-only / head-over-pedal).
3. **A ritornello modulates by re-instantiating its own tail limbs in the new key** (R2: L5+L6 restated in Am after a 2-bar chromatic insert).
4. **Episode length = launch device + sequence models chained end to end** (cell of 1 bar, 3–6 legs, falling-fifth or stepwise transposition) + a stereotyped close formula; nothing free-form.
5. **Solo/tutti seam conventions**: episodes launch in the key just cadenced with no gap; a one-bar solo flourish marks the seam back into a tutti.
6. **Dominant prolongation before every return**: organ point + rotating diminished sevenths, length proportional to the weight of the arrival (8 bars before C; 10-bar plateau before the final ritornello).
7. **Rhythmic escalation program across the movement**: 16ths → triplets → 32nds/trills → cadenza wedge; each episode outbids the last, tuttis reset the metre of activity.
8. **Ripieno participates in episodes as fragment-thrower**: antiphonal head-quotes and chord-pair punctuation over solo figuration, never full counterpoint.
9. **Final ritornello = literal reprise of the opening** (b184–189 note-identical to b1–6), optionally prefaced by a harmonised expansion of the same limbs.
10. **Continuo doubling law**: harpsichord plays col parte in tuttis (RH=V1, LH=bass) and owns the texture in episodes.

### This piece's own dialect
1. **The unison ritornello**: all six voices in bare octaves for six full bars — identity carried by a LINE, harmony withheld until the solo enters (b7). Internal ritornellos re-harmonise it; the frame (b1–6, 184–189) stays naked.
2. **Built-in syncopation in the head**: the melodic peak lands a quarter-note on beat 3.5 in nearly every limb — off-beat held peaks are a fingerprint of this theme, not of the genre.
3. **Minor-mode saturation**: every tutti station is minor except two fleeting major pedal-heads (F, C) which are given to the *soloist over a pedal*, never to the tutti; ♭6 (B♭) colour is constant.
4. **The inner pedal**: viola as pedal-carrier (repeated 8ths) is this movement's signature scoring for launch and organ-point zones.
5. **Oscillation-drum + triplet leap-cell engine** (b62–76): a repeated-single-pitch "drum" with chromatic neighbours, unique among the set.
6. **Measured-trill chains as climax device** (b108, 113–115), including the low-register trill "storm" (b134–135).
7. **The 14-bar tonic-pedal cadenza** (b148–161) with progressive string exit and chromatic/diminished wedges — a written-out cadenza inside the form, far beyond the genre's usual 2-bar solo seam.
8. **Head-over-pedal echo device**: new-key station = head stated over a pedal, then restated a step lower over the *unchanged* pedal (b40–41, b91–92).
9. **Lament tetrachord as sequence rail** (D–C–B♭–A, b118–121) with the episode launch-cell re-sown on each step.
10. **No Picardy**: the final sonority is a minor triad — the drama is never released.
