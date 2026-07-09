# BWV 1054/i (D major, 4/4) — Episode Grammar

Lens: **solo episodes** — launch, figuration classes, sequence models, closes, dialogue, seams, virtuosity.
Source: `samples_full/bach/1256_Keyboard_Concerto_in_D_BWV1054_based_on_Vln_Concerto_BWV1042.note` (8393 notes, 6 tracks, 174 bars).
All bars computed from `offset` (bar = floor(offset)+1); the file's per-track bar/beat columns were ignored. Everything below the "OBSERVATION" flags is pitch/rhythm fact read from the file; "INTERPRETATION" is inference.

## 0. Track-role table

| track | notes | range | mean dur | role (inferred from register, density, doubling) |
|---|---|---|---|---|
| 4597 | 1267 | G3–B5 | ≈ 16th | **Violin 1** (doubles the RH top line in tuttis; holds suspensions in episodes) |
| 4598 | 931 | G3–F♯5 | ≈ 8th | **Violin 2** |
| 4599 | 968 | D3–B4 | ≈ 8th | **Viola** |
| 4600 | 962 | C1–D3 | ≈ 8th | **Contrabass / violone** (16′ doubling of the continuo line an octave down) |
| 4601 | 2713 | E3–D6 | ≈ 16th, densest | **Harpsichord right hand** — the solo (former violin part); plays full chords doubling violin 1 in tuttis, a single florid line in episodes |
| 4602 | 1552 | C2–G4 | ≈ 16th | **Harpsichord left hand** — continuo line, elaborated with 16th passing tones |

Evidence: at offset 0 track 4601 sounds the full D-F♯-A chord while 4597 has the single D4; in bar 13 (a solo bar) 4601 is the only 16th line and strings are silent. Density matrix (notes/bar per track) in scratch file `analysis/density.txt`.

## 1. Form map (tutti vs episode)

OBSERVATION (from per-bar string density + material):

| span | force | key | content |
|---|---|---|---|
| 1–11 | TUTTI **R1** | D | full ritornello: head (1–3), bariolage legs (4–6), turning-cell descent (7–8), suspension song (9–11), PAC into 12.1 |
| 12–14 | **S1a** | D | first solo (strings tail out through bar 12, silent 13–14) |
| 15–17.2 | TUTTI (head only) | D | bars 1–2 restated + bar-3 figure begun |
| 17.3–24 | **S1b** | D → A (arr. on E, dominant of A) | solo takes the 16th stream over mid-bar |
| 25–34.3 | TUTTI **R2** | C♯m→Bm→**A** | ritornello phases 2–4 transposed; solo co-leads 30.3–32 |
| 34.3–42 | **S2** | A → D (via D7→G) | head-chord interjections 35–37 |
| 43–52.3 | TUTTI **R3** | D | ritornello phases 2–4; solo elaborates the tail, peak D6 (bar 49) |
| 53–69 | **S3** | Bm (→ Em → back) | great minor episode; standing on F♯ 68–69 |
| 70–77 | TUTTI/solo dialogue | Bm → A → G | head-quote ladder (2-bar quotes, 1-bar solo links) |
| 78–95.1 | **S4** | G → Am → Em (PAC 95.1) | ritornello phase 2/3 material as episode substance |
| 95.2–101 | **S5** (retransition) | Em → … → A7 | falling-fifths chain |
| 102–105.3 | TUTTI **R4** | D, halts on A (dominant) | ritornello tail only; densest bar of the piece (bar 104) |
| 106–115 | **S6** (climax) | plunge to F♯m; C♯ pedal | lament bass, pedal climb to C♯6, dim7 cascade |
| 116–120.3 | TUTTI | F♯m, HC on C♯ | ritornello cadence phases in the mediant minor |
| 120.3–122.3 | **S7** (cadenza-link) | C♯ → F♯m | solo alone, peak D6, three-octave cascade |
| 123–174 | TUTTI+all | D | **literal da capo of bars 1–52** (verified programmatically: onset/pitch/track identical modulo float truncation) |

INTERPRETATION: da-capo concerto form A–B–A′ with A itself a complete ritornello cycle (R1 S1 R2 S2 R3). The B section is the development: it owns all minor keys, all standings-on-the-dominant, and the virtuosity climax, and it ends in the **mediant minor (F♯m)**, spliced to the D-major da capo without any dominant of D — the movement's boldest joint.

---

## 2. The episodes, one by one

### S1a — bars 12–14, D major

**Launch.** OBSERVATION: R1's cadence lands on the downbeat of bar 12 (A4/F♯4/D4 over D3); the solo's first 16th D4 sounds at that same instant. Violins 1+2 play one further accompanimental bar (bar 12) and stop; viola and bass stop at once. RH bar 12: `D4 A3 D4 E4 F♯4 D4 F♯4 G4 A4 B4 A4 … A4`.
INTERPRETATION: launch class = **elided entry on the ritornello's cadence bar**, with a figure *derived from the head*: the head's rising triad D–F♯–A is diminuted into a 16th ascent with returning notes (degree 1 → 5–6 scaffold). Not a quotation — a diminution of the head's contour.

**Figuration.** F5 (rising triadic scaffold, bars 12–13), then F6 (turn-descent cascade, bar 14: `G5 F♯5 E5 G5 | F♯5 E5 D5 F♯5 | E5 D5 C♯5 B4 | A4 G4 F♯4 E4` — 4×16th cells falling by step, then a plain scale). LH accompanies in 6ths/10ths (bar 13: G3, F♯3–E3–D3 …).

**Sequence model.** Bar 14 = cell length 1 beat, transposed down one step per beat, 2 legs + scale tail; bass descends by third-related steps (E3–C♯3–D3–D2–A2).

**Close.** The scale descent parks on E4 (bar 14 beat 4.75), a 16th below the tutti's D-chord downbeat — **butt-joint**: tutti head re-enters bar 15.1 with no overlap.

### S1b — bars 17.3–24, D major → cadence on E (as dominant of A)

**Launch.** OBSERVATION: bar 17 begins as the tutti's bar-3 figure (v1 `G4 A4 B4 G4 | F♯4 G4 A4 F♯4 | E4…`), but at 17.3 the running 16ths continue in RH alone (`E4 G4 A4 C♯5 E5 C♯5 B4 A4`), strings reduced to detached quarter chords.
INTERPRETATION: launch class = **carrier swap mid-bar** — the solo hijacks the tutti's own running-16th role in the middle of the phrase (no seam chord, no new figure at the joint).

**Figuration.** F7 — *dominant-chord spin*: arpeggio oscillation through A7 anchored on repeated tones, e.g. bar 18 `G4 A4 C♯5 E5 G5 F♯5 E5 D5 | C♯5 D5 E5 C♯5 | A4 C♯5 B4 A4` over LH A3/A2 alternation (evidence; A7 prolonged bars 18–20). Bars 22 introduces F8 — *leap-up-and-cascade*: `A4 G5 E5 D5 | C♯5 E5 C♯5 B4 | A4 F♯5 D5 C♯5 | B4 D5 B4 A4` — a low anchor 16th, a leap of a 7th–10th up, stepwise fall (cell = 1 beat, sequence falls by step, 2 legs/bar).

**Key path & bass.** A7 pedal (18–20) → A-major arrival 21.3 → bass walks down A–G♯–F♯ (bar 22, now in A: G♯ = degree 7) → E–F♯–G♯–A–B (23–24) rising to the **E-major** chord at 24.3 via its own dominant B (D♯ in RH, 24.2).

**Sequence model.** Chord-spin legs of 1 bar each on a static seventh chord; then the cascade cell (1 beat) falling by step; approach waves (below) of 2 beats each.

**Close (approach-to-cadence formula).** OBSERVATION bars 23.3–24.3: three arpeggio waves `C♯5 E5 G♯5 A5 | B4 E5 G♯5 A5 | A4 A5 G♯5 A5 | B4 D♯5 F♯5 A5 | G♯5…`, each wave's crest a step higher, the last carrying the local leading tone (D♯), landing on E (strings enter on the chord).
INTERPRETATION: formula = **wave-crest approach**: repeat a 1-beat arpeggio cell, raise its peak by step, inject the leading tone in the final cell, land on the downbeat-of-beat-3 chord which the tutti then picks up (R2 starts bar 25). Strings fade IN across 23–24 (detached chords from 23.5), so the seam is a dovetail, not a cut.

### S2 — bars 34.3–42, A major → D major

**Launch.** OBSERVATION: R2's A-major cadence lands 34.3 (A chords in all strings); at 34.5 the RH erupts in a two-octave **32nd-note run** `A4 G4 F♯4 E4 F♯4 G4 F♯4 E4 D4 C♯4 B3 A3 G3 F♯3 E3` — with **G♮**, i.e. the seventh added to the just-reached A chord.
INTERPRETATION: launch class = **post-cadence run with subdominant tilt** — the solo flips the fresh tonic A into A7-of-D and slides home. The one figure that reaches 32nds outside the cadenza.

**Dialogue inside the episode.** OBSERVATION bars 35–37: strings punch **three quarter-note D chords per bar** (35.1/.2/.3 = D4/A3/F♯3/D3/D2 etc.), i.e. the ritornello head's chord-rhythm, while RH runs D7-coloured 16ths with C♮ (`A3 B3 C4 F♯4 A4 F♯4 E4 D4`, bar 35).
INTERPRETATION: the head is used as a **punctuation stamp inside the episode** — 1-bar quotes, three consecutive bars, harmonically re-lit (tonic with added seventh, tilting to G).

**Figuration.** F7 chord-spin on D7 (35–37, the C♮ class); then F13 anchored-turn cadence figures over a **standing-on-D** (38–39: strings sustain D chord whole notes at 39.3 while RH circles `A4 D5 A4 G4 F♯4 A4 F♯4 E4`); then F8 cascade legs walking D→G→A7 (40–42; bar 41 `C♯4 E4 G4 B4 A4 …` = rising arpeggio through A7 over bass A2–B2–C♯3).

**Close.** OBSERVATION 41.3–42.3: strings re-enter with 8th-chords in falling fifths D → A/C♯ → Bm → E → **A held** (42.3, A4/E4/A3 + A2/A1), RH climbs `E5 F♯5 G5` on the last beat → bar 43.1 = A5, first bariolage leg of R3.
INTERPRETATION: formula = **dominant-ramp dovetail**: the tutti assembles itself around the soloist by fifth-steps, freezes on the dominant, and the solo's 3-note pickup scale hands the downbeat to the ritornello. (R3 = bars 4–11 material verbatim in D; the solo remains co-carrier and crowns it with D6 in bar 49 — see §5.)

### S3 — bars 53–69, B minor (touching Em), the great minor episode

**Launch.** OBSERVATION: the A section's final PAC on D is 52.3; within the same bar the LH walks down `F♯3 E3 D3 | E3 D3 C♯3 D3 C♯3` in 16ths, and bar 53.1 is B1/B3 with RH `F♯5 B4 A♯4 B4 …`.
INTERPRETATION: launch class = **modulating elision** — a bass link inside the cadence bar converts D's tonic into the relative minor's entry; the B section starts with **new material** (not head-derived).

**The launch model (bars 53–56).** OBSERVATION: contrabass plays exactly **one quarter note per bar**: B1 (53), A1 (54), G1 (55), F♯1 (56) — a descending tetrachord, harmonic rhythm one chord/bar; each step carries an applied leading tone in the figuration (A♯ in 53 → Bm; E♯ [spelled F5] in 54; D♯ in 55; A♯/G♯ in 56 → F♯ major).
INTERPRETATION: model M2 = **lament-tetrachord launch**: bass 8̂–7̂–6̂–5̂ of the minor, one step per bar, every step tonicised; lands on the dominant.

**The core sequence (bars 57–63).** OBSERVATION:
- Bass diminishes the same tetrachord to one step per **beat**: bar 57 = B2 A2 G♯2 F♯2 quarters, then quarter-note circle walking (58: E♯–C♯–F♯; 59: F♯–G–F♯–E; 60: D♯–B–E; 61: E–F♯–E–D; 62: C♯–D–C♯–B; 63: A♯–C♯–A♯–F♯).
- RH runs one cell, 8×16ths, twice per bar: `[axis, lower-neighbour, axis, leap, peak, leap-back, axis, LN]` — bar 60: `B4 A4 B4 F♯5 A5 F♯5 B4 A4` (evidence). The **axis descends by step every 1–2 bars**: D5 (57) → C♯5 (58–59) → B4 (60–61) → A♯4 (62) → resolution figures (63); the peak note descends in parallel B5 → A5 → G5 → F♯5.
- Violin 1 hangs a **suspension chain** above: F♯5(half)–E♯5–F♯5 | G♯5(half)… | F♯5 rising 8ths | E5(whole) … (bars 57–62, evidence from track 4597).
INTERPRETATION: model M3 = **axis-descent sequence**: a one-bar oscillation cell whose axis is a quasi-pedal; harmony walks a minor circle (Bm → C♯7/E♯ → F♯m → B7/D♯ → Em → A♯dim7 → Bm) in quarters under it; the violins carry the dissonance clock (7–6 chains). Three simultaneous strata at three speeds — the episode's engine.

**Continuation (64–67).** Cell changes to F10 *pendulum turn* (`F♯4 C♯5 D5 E5 D5 C♯5 F♯4 C♯5`, bar 64), harmonic rhythm 2 beats, roots in falling fifths F♯m→Bm→Em→A→D→G (bass 64–66: B–C♯–D–E | F♯–B–E–G | A–A–D–F♯), with B7/D♯ re-sharpening at 65.2.

**Close.** OBSERVATION bars 68–69: bass hammers **F♯ only** (F♯2/F♯1 quarters, both bars); RH oscillates through C♯7/A♯dim7 cells (`E4 D4 E4 A♯4 C♯5 A♯4 E4 C♯4`); viola walks chord tones; then bar 70.1 = Bm head chords.
INTERPRETATION: formula = **standing on the dominant** (2 bars), resolving cleanly onto the tutti's downbeat. The tutti does not overlap the episode's cadence — the episode *ends on the dominant* and the tutti supplies the tonic: the resolution IS the seam.

### The head-quote ladder — bars 70–77 (dialogue, not pure episode)

OBSERVATION:
- Bars 70–71: full head quote in **B minor** — quarter chords B4/F♯4/D4 → D5/B4/F♯4 → F♯5/D5/B4 (the head's three rising root-position stamps) + the head's bar-2 figure (`F♯5 D5 E5 F♯5 B5 F♯5 …`). RH doubles in full chords (= tutti scoring).
- Bar 72: solo alone with light string dabs: `G♯5 D5 C♯5 B4 | B4 C♯5 D5 | G♯5 …` over E pedal = **E7** (G♯ against D).
- Bars 73–74: head quote in **A major** (A chords, v1 rises A4–C♯5–E5).
- Bar 75: solo link over D pedal, strings holding C♮4: **D7**; cell is the mirror-turn `F♯5 C5 B4 A4 | A4 B4 C5 F♯5`.
- Bars 76–77: head quote in **G major** (G chords, v1 rises G4–B4–D5).
INTERPRETATION: model M7 = **head-quote ladder**: 2-bar tutti quotes stepping DOWN one degree per rung (Bm → A → G), each pair of rungs hinged by a 1-bar solo link that is precisely the applied dominant-seventh of the next rung (E7 → A; D7 → G). The solo's links are the modulation; the tutti's quotes are the pillars. This is the movement's clearest tutti/solo negotiation cell.

### S4 — bars 78–95.1, G major → A minor → E minor (PAC)

**Launch.** OBSERVATION bar 78: after the G quote, RH+v1 walk in 16ths (`C5 D5 C5 A4 | B4 C5 B4 G4 | A4 D4 E4 F♯4 | G4 A4 B4 C5`) over rising bass E–F♯–G–…–D7.
INTERPRETATION: launch class = **scale-walk link**; the episode then builds itself entirely from **ritornello material** — phase 2 and phase 3 classes redeployed as episode substance (the development's signature move).

**Figuration & sequence.**
- Bars 79–81: F2 bariolage-pedal legs — repeated-note pedal over a rising scale bass, one leg per bar, pedal descending by step: D5 over B–C–D–E–F♯–G–A–B (79), C5 over A–B–C–D–E–F♯–G (80), B4 over G–A–B–C–D–E–F♯–G (81); each leg's beat 3 carries the dominant of the next (79.3 = E major w/ G♯ → Am). Same model as ritornello bars 4–6, shifted into the minor circle.
- Bars 82–84: F3 turning-cell walk down (`D5 E5 F♯5 D5 | C5 D5 E5 C5 …`) over a bass that climbs to G (84.3).
- Bars 84.3–86: F7 variant, **seventh-hammer**: figure leans on F♮ (the 7th of G7) — `G4 F4 G4 D4 F4…` over G–B–D bass; strings answer with quarter chords.
- Bars 86.3–88.2: **standing on E7** (dominant of Am): axis cell on D5 (the seventh): `D5 E5 D5 B4 D5 …` over E–G♯–B walk.
- Bars 88.3–90.2: Am prolongation, arpeggio-oscillation `A4 E5 A5 G♯5 A5 E5 C5 E5` over A–C–E walk; strings punctuate every beat.
- Bars 90.3–92.2: **standing on B7** (dominant of Em): `B4 F♯5 A5 G5 A5 F♯5 D♯5 F♯5` over B–D♯–F♯; strings hold B3/D♯4.
INTERPRETATION: the episode is a chain of *(leg-sequence → standing → resolution)* modules descending the minor circle G → Am → Em; each "standing" uses the same abstract cell (axis on the chordal seventh, leaps to the third/fifth).

**Close (Em PAC, bar 95.1).** OBSERVATION: strings thin to near silence from bar 93 (v1 holds E5 whole; bass G–G♯–E chromatic dab 93.1–.2); bar 94: `F♯5` v1, B7 chord at 94.25, a deceptive C-natural chord dab at 94.35, then bar 95.1 = E minor chord (E4/B3/G3/E2/E1, quarter). RH approach: rising melodic-minor scale `B4 C♯5 D♯5 E5` (95.1–.2).
INTERPRETATION: formula = **solo-alone cadence**: the tutti does NOT take this cadence — the solo closes its own key nearly unaccompanied and relaunches instantly (no rest, 95.2). A cadence *interior to the solo span*, marking the development's farthest point (the minor dominant region).

### S5 — bars 95.2–101, retransition Em → A7 (→ D)

**Launch.** Instant relaunch out of the Em PAC — rising scale, no seam.

**Figuration & model.** OBSERVATION bars 96–98: cell = 2 beats: a 4-note descending scale + a compensating ascent (`G♯5 D5 C5 B4 | C5 E5 A5 G5 || F♯5 C5 B4 A4 | B4 D5 G5 F♯5 …`), roots falling by fifths (bass quarter/half roots: B→E→A→D→G♯(E/G♯)→A…), with C♮/G♮ progressively sharpened to C♯/G♯ as A major approaches.
OBSERVATION bars 98–101: violin 1 enters in dialogue with syncopated held notes (`B4 … C5 … A4`, off-beat entries), RH continues the chain; bar 101: RH `B4 D5 G5 F♯5 E5 D5 G5 C♯5 B4 A4` then descent `A4 F♯4 G4 E4 A3` over C♯3/C♯2 = **A7/C♯**; strings converge at 101.45 (G5/C♯5/E4 over A2/A1).
INTERPRETATION: model M6 = **falling-fifths retransition** with progressive re-sharpening; the tutti assembles onto the dominant seventh and R4 enters on the resolution (bar 102.1 = D). Formula = **prepared dovetail** — the opposite of the butt-joint at bar 15.

### R4's subverted close → S6 — bars 106–115, plunge to F♯ minor (THE CLIMAX)

**Context.** OBSERVATION bars 102–105: R4 = ritornello turning-cell and suspension phases in D (bar 102 `F♯5 G5 A5 F♯5 | E5 F♯5 G5 E5 | D5…`); **bar 104 is the densest bar of the movement (94 note-events; all six tracks in 16ths)**; at 105.3 all strings freeze on a held A chord (whole notes C♯5/A4/E4/A2) — a dominant arrival, not a PAC.

**Launch.** OBSERVATION: over the frozen A chord the solo continues alone (`C♯5 D5 E5 C♯5 D5 B4 C♯5 A4 | G4 A4 B4 F♯4 G4 D4 E4 C♯4 A3` bars 105.3–106.3); then the bass slides **A → G♯ → F♯ → E♯** (106.35–107.1, E♯ spelled F), landing on **C♯7/E♯**.
INTERPRETATION: launch class = **hijacked resolution**: the ritornello's dominant never resolves to D; the solo steals the resolution and drags the music by chromatic lament-steps into F♯ minor (the mediant). The most dramatic launch in the movement.

**Figuration & models.**
- Bar 107: F9 chromatic variant: axis C♯5 with **chromatic lower neighbour B♯** (`G♯5 C♯5 B♯4 C♯5 E♯4 …`) over E♯ pedal.
- Bars 108–109: F10 pendulum cells in F♯m then Bm (`A4 B4 C♯5 F♯5 C♯5 B4 A4 G♯4` / `D4 E4 F♯4 B4 F♯4 E4 D4 C♯4`).
- **Dialogue** (see §3): violins 1 and 2 interject the head's rising-arpeggio gesture **in canon at one beat** under these cells: v1 `G♯4(h) B4(h) D5(h)` (107), `F♯4 A4 C♯5` quarters (108), `B4 D5 F♯5` (109); v2 identical one beat later (evidence, tracks 4597/4598).
- Bars 110–113: model M5 extended — **standing on C♯ (dominant of F♯m), 4 bars**: viola hammers C♯4 in 8ths throughout; contrabass+LH alternate C♯/E♯/G♯ roots; violin 2 hangs the suspension chain G♯4–A4–E♯4–F♯4 (whole notes); RH cell `[upper, axis, peak, axis…]` with the **peak climbing by step each half-bar: E♯5 → F♯5 → G♯5 → A5 → B5 → C♯6** (evidence bar 112: `G♯5 C♯5 B5 C♯5 …`; bar 113: `A5 C♯5 C♯6 C♯5 …`).
- Bars 114–115: F12 **dim7 cascade**: bass holds E♯ a whole bar (114, spelled F1); RH descends through C♯7♭9 (E♯–G♯–B–D) from B5 in paired 16ths (`D5 C♯5 D5 B5 | B5 A5 B5 G♯5 | G♯5 F♯5 G♯5 E♯5 …`), bar 115 continuing down two octaves then re-spiking to G♯5.

**Close.** OBSERVATION: the cascade lands on the downbeat of bar 116 = F♯m chord (C♯5/A4/A3/F♯3/F♯2) with the full tutti entering **on that same downbeat**.
INTERPRETATION: formula = **elided PAC into tutti** — the solo's cadential run *is* the tutti's upbeat; the tutti (116–120) then restates the ritornello's cadence phases in F♯ minor to ratify the key.

### S7 — bars 120.3–122.3, the accompanied-cadenza link

**Launch.** OBSERVATION: the F♯m tutti halts at 120.3 on a **C♯-major half cadence** (E♯ in v1, half-note chord, then silence in strings; approach bass B pedal 118–119 → G♯ → E♯).
INTERPRETATION: launch class = **cadenza gate**: half cadence + written-out silence.

**Content.** OBSERVATION: RH alone: `A5 G♯5 A5 **D6**` (120.3–120.75, D6 = the movement's top note, quarter length); LH answers with a rising chromatic scale `C♯3 D♯3 E♯3 F♯3 G♯3 A3 B3` (16ths, 120.8–121.1); then a three-octave cascade `C♯6 B5 A5 G♯5 F♯5 E♯5 F♯5 D5 C♯5 B♯4 C♯5 E♯4 F♯4 …` (121), closing trill-figure `G♯4 … F♯4 E♯4 F♯4` (122) onto a bare quarter **F♯m chord at 122.3** (F♯4/C♯4/A3/F♯2), solo alone.

**Close/seam.** Bar 123.1 = the D-major head, full tutti (da capo). OBSERVATION: no dominant of D intervenes — F♯m quarter chord, quarter rest, D major.
INTERPRETATION: **third-relation splice**: F♯m (mediant of D, sharing F♯/A) is treated as directly conjunct with the tonic; the da capo's own head re-asserts D by force. A machine reinstantiating this grammar needs the rule: *the B section may end on the mediant minor if and only if the returning material opens with a root-position tonic hammer.*

---

## 3. Dialogue mechanics (strings inside episodes)

| bars | fragment | length | over what solo activity |
|---|---|---|---|
| 12 | accompaniment tail (v1+v2 only, cadence-bar echo) | 1 bar | solo entry scaffold (F5) |
| 18–19, 23–24 | detached quarter chords on beats 1–4 (A/E chords) | 1 beat each | A7/E chord-spin (F7) |
| 35, 36, 37 | **ritornello head chord-stamp**: 3 quarter root chords/bar | 1 bar ×3 | D7-coloured 16th spin (F7 w/ C♮) |
| 39.3–40 | frozen whole-note D chord | 1 bar | anchored turn figures (F13) |
| 57–63 | **suspension chain** v1 (F♯5–E♯5–F♯5 / G♯5 … E5) | half/whole notes | axis-descent cells (F9) |
| 70–71, 73–74, 76–77 | **full 2-bar head quote** (chord stamps + bar-2 figure) in Bm/A/G | 2 bars | solo silent except doubling; solo owns the 1-bar links between |
| 88.3–90 | quarter-chord punctuation every beat | 1 beat | Am arpeggio-oscillation |
| 107–109 | **head arpeggio in canon**: v1 rising triad in halves→quarters, v2 imitates at 1 beat | 3 attacks each | pendulum cells (F10) |
| 110–113 | viola 8th-note C♯ hammer + v2 suspension chain | 4 bars | pedal-climb cells (F9 climax variant) |
| 118–119 (inside tutti) | antiphonal exchange: strings answer RH 2-beat cells over B pedal | 2 beats | trade of the same turn cell |

INTERPRETATION: three distinct interjection registers — (1) *punctuation* (chords, ≤1 bar, harmonic timekeeping), (2) *quotation* (the head, 1–2 bars, always root-position stamps, used to pin a key), (3) *counterpoint* (suspension chains and one-beat canon, ≥2 bars, used at the emotional peaks). The head fragment is the only ritornello material the strings ever interject; the tail phases belong to full tuttis.

## 4. The solo/tutti seams (exhaustive)

| seam | bar | mechanism | who cadences | overlap? |
|---|---|---|---|---|
| R1→S1a | 12.1 | tutti PAC in D; solo starts on the cadence downbeat | tutti | **elided**; v1+v2 tail 1 bar |
| S1a→head | 15.1 | solo scale parks a step below the chord | nobody (open) | none — **butt-joint** |
| head→S1b | 17.3 | solo takes the running-16th role mid-figure | nobody | **carrier swap** |
| S1b→R2 | 24.3–25.1 | solo wave-crest onto E; tutti legs from 25.1 | solo (onto dominant-of-A chord) | strings fade in from 23.5 |
| R2→S2 | 34.3 | tutti PAC in A; solo 32nd run erupts inside the chord | tutti | **elided + subverted** (G♮ added) |
| S2→R3 | 42.3–43.1 | strings ramp in by falling fifths, hold A; solo 3-note pickup | nobody (dominant hand-off) | **dovetail** |
| R3→S3 | 52.3–53.1 | tutti PAC in D; LH walks down to B within the bar | tutti | **modulating elision** |
| S3→head-ladder | 70.1 | 2-bar dominant standing resolves onto tutti downbeat | resolution = seam | none |
| ladder→S4 | 78.1 | scale-walk link after the G quote | nobody | none |
| S4 (interior) | 95.1 | **solo cadences alone** (Em PAC), strings near-silent | solo | relaunch same bar |
| S5→R4 | 101.45–102.1 | strings converge on A7, tutti enters on the D resolution | tutti enters ON resolution | **prepared dovetail** |
| R4→S6 | 105.3–106 | tutti freezes on dominant (whole-note A chord); solo steals the resolution | nobody — **hijack** | strings hold through 106.3 |
| S6→tutti | 116.1 | solo dim7 cascade lands on F♯m downbeat = tutti entry | solo+tutti together | **elided PAC** |
| tutti→S7 | 120.3 | half cadence on C♯, half-note chord, silence | tutti (half) | none — **cadenza gate** |
| S7→da capo | 122.3–123.1 | solo closes on bare F♯m; head restarts in D | solo | none — **third-relation splice** |

INTERPRETATION (grammar): Bach uses exactly four seam verbs — *elide* (cadence downbeat shared), *dovetail* (one force fades while the other assembles, always across a dominant), *butt-joint* (clean downbeat exchange, used only early), and *subvert* (freeze/hijack, reserved for the B section). Seam intensity escalates through the movement: A section = elisions and dovetails; B section = solo-alone cadence, hijack, cadenza gate, third-splice.

## 5. Virtuosity curve

OBSERVATION (notes/bar, RH track 4601): baseline 13–17 throughout — the solo essentially never rests (in tuttis it doubles/realises). Local RH peaks (32nd-note content): bar 11 (17, run-down), bar 31 (20, ornamented cadence), **bar 34 (23 — the two-octave 32nd run)**, bar 49 (20, D6 line), bars 120–121 (cadenza; 15+7 but containing quarter-D6 + the only 3-octave sweep). Whole-texture peak: **bar 104 = 94 note-events** (every voice in 16ths). Register of the solo line: A section lives D4–B5, touches C♯6/D6 once (bars 48–49, the R3 crown); the B section climbs systematically — B5 (57–58), C♯6 (bar 113), D6 (bar 120.75).

INTERPRETATION: there is a **climactic episode, and it is S6 (bars 106–115)**, crowned by S7. What makes it climactic is not raw speed (16ths are the constant currency) but the stacking of every intensifier at once: (1) the only hijacked resolution; (2) the only chromatic lament bass (A–G♯–F♯–E♯) and the only B♯/E♯ spellings; (3) the longest dominant standing (4 bars of C♯ pedal vs the normal 2) with a *rising* peak-line E♯5→C♯6 — the sequence that elsewhere descends is inverted to climb; (4) the thickest dissonance clock (viola hammer + double suspension chain + one-beat canon); (5) the registral ceiling C♯6/D6; (6) the only fully-diminished cascade over a frozen bass. The da capo then relaxes everything by literal restatement — the curve is: plateau (A) → staged ascent (B: S3 < S4 < S6) → peak (S6/S7) → formal release (A′).

## 6. Figuration-class inventory (abstract classes; instances are evidence, not templates)

Durations: the movement's currency is the 16th; 32nds mark cadential eruptions only. "Hand": RH = solo line; LH = continuo-derived.

| id | class (contour / intervals / function / metric position / length) | all occurrences (bars) |
|---|---|---|
| **F1** | **Head chord-stamp**: 3 root-position triad quarters rising 1̂–3̂–5̂ + 16th turn-tail; tonic assertion; downbeat-aligned; 1–2 bars. Tutti property. | 1–2, 15–16, 35–37 (1-bar stamps), 70–71 (Bm), 73–74 (A), 76–77 (G), 107–109 (canon-stretched), 123–124, 137–139, 145–146?, — da capo copies of 1–2/15–16 at 123–124/137–138 |
| **F2** | **Bariolage pedal-leg**: soprano hammers one pitch in 16ths (keyboard: octave alternation), bass ascends a stepwise octave per bar; 1 leg/bar, pedal falls by step each leg, dominant-of-next at beat 3; 3-leg groups. | 4–6, 25–27, 43–45, 79–81, 126–128, 147–149, 165–167 |
| **F3** | **Turning cell**: 4×16th `[X, X+1, X+2, X]` (or with LN), chained falling by step, 1 cell/beat, over stepwise bass; ritornello continuation function. | 7–8, 28–29, 46–47, 82–84, 102–103, 116–117 (F♯m), 129–130, 149–150, 168–169 (+ da capo copies 124.3, 139.3 of bar-3/17 uses) |
| **F4** | **Suspension song**: syncopated stepwise descents (appoggiatura pairs) over a walking quarter bass; cadence-preparation phase; on-beat dissonances. | 9–11, 30–33, 48–51, 104–105, 131–133, 152–155, 170–173 |
| **F5** | **Rising triadic scaffold** (solo entry): 16th ascent through the tonic triad with returning notes, from a downbeat unison; head-derived diminution; 1–2 bars. RH. | 12–13, 134–135 |
| **F6** | **Turn-descent cascade**: 1-beat cells `[top, −1, −2, top]` falling by step, released into a straight scale; closes a phrase into a downbeat. RH; 32nd variant at cadences. | 11 (run), 14, 34 (32nds), 49–50, 106, 121 (cadenza form), 133, 136, 156, 171–172 |
| **F7** | **Chord-spin**: arpeggio oscillation through one (usually seventh) chord, anchored on repeated tones; static-harmony prolongation, esp. dominant pedals; 1–3 bars/chord. RH over pedal LH. | 17.3–20 (A7), 23–24 (E/B7), 35–37 (D7), 84.3–86 (G7, seventh-hammer variant), 86.3–88 (E7), 88.3–90 (Am), 90.3–92 (B7), 93 (Em + descending counterline), 139.3–142, 145–146, 157–159 (copies) |
| **F8** | **Leap-and-cascade**: low anchor 16th, leap up 7th–10th, stepwise fall; 1-beat cell sequenced down by step; post-cadence dispersal / episode motion. RH. | 22, 40–42, 96–97 (retransition form), 144, 162–164 |
| **F9** | **Axis oscillation** (B-section motor): `[axis, LN, axis, leap, peak, leap, axis, LN]` 8×16ths; axis = quasi-pedal falling by step per 1–2 bars; harmony walks in quarters beneath; chromatic-LN variant (B♯) and climbing-peak climax variant. RH. | 53–56 (proto, w/ applied chromatics), 57–63 (canonical), 107 (chromatic), 110–113 (climb) |
| **F10** | **Pendulum turn**: `[anchor, 2 steps up, peak, 2 steps down, anchor, chord tone]`; 2-beat harmonic rhythm; circle-of-fifths carrier. RH. | 64–69, 108–109 |
| **F11** | **Fifths scale-chain**: 2-beat cell = 4-note falling scale + compensating rise; one chord per cell, roots by falling fifths; retransition function; progressive re-sharpening. RH, v1 joins in syncopes. | 95.3–101 |
| **F12** | **Dim7 cascade**: paired-16th descent through a diminished-seventh stack across ≥2 octaves over a frozen bass; catastrophe/cadence function. RH. | 62–63 (cells), 114–115, 121–122 (cadenza) |
| **F13** | **Anchored cadence-turn**: repeated-note + turn figure circling 5̂–1̂ over sustained chord; local closing punctuation, incl. final trill-figure. RH. | 38–39, 50, 122, 160–161, 172 |

(Bars 123–174 = literal copies of 1–52; copy ranges listed where the class recurs there.)

## 7. Sequence-model summary (machine-reinstantiable)

- **M1 Bariolage legs** (F2): 3 legs × 1 bar; melodic pedal −1 step/leg; bass = rising octave scale filling the bar; insert dominant-of-next at beat 3 of each leg. Used in majors (ritornello) and re-aimed down the minor circle in development (79–81).
- **M2 Lament-tetrachord launch**: bass 8̂–7̂–6̂–5̂, 1 step/bar, each step tonicised by an applied leading tone in the figure; lands on the dominant. (53–56; diminished to 1 step/beat at 57.)
- **M3 Axis-descent**: F9 cell ×2/bar; axis −1 step per 1–2 bars; bass quarter-note circle walk (falling fifths with applied dim7s); string suspension chain above. 7 bars (57–63).
- **M4 Fifths pendulum**: F10 cell; 2-beat harmonic rhythm; 4–6 legs. (64–67, 96–101 with F11 cell.)
- **M5 Dominant standing**: bass = dominant root only (quarters/8th-hammer); figure = F7/F9 on the dominant seventh or its dim7; normal length 2 bars, climax length 4 bars with rising peak-line. (38–39 tonic variant, 68–69, 86.3–88, 90.3–92, 110–113.)
- **M7 Head-quote ladder**: tutti 2-bar head quotes stepping down one degree per rung; 1-bar solo applied-dominant links between rungs; 3 rungs. (70–77.)
- Cadence formulas: **wave-crest** (peak +1 step per cell, leading tone in last cell → 24.3), **8th-pair ladder** (rising 3rds pairs over 1̂–2̂–3̂ bass → 33.1), **ascend-the-melodic-minor** (→ 95.1), **dim7 cascade onto the downbeat** (→ 116.1), **dominant-ramp of falling fifths** (→ 43.1, 102.1).

## 8. What the grammar says (for a new genre — no material copied)

1. One rhythmic currency (the 16th) is shared by everyone; solo/tutti identity is carried by **texture role** (chord-stamp vs single line vs suspension chain), never by rhythm changes. 32nds are a marked event: cadence eruptions and the cadenza only.
2. Episodes have a fixed skeleton: *launch verb* (elide / carrier-swap / hijack / lament-link) → *motion module(s)* (a sequence model from §7 carrying a key path) → *standing on the target dominant* → *cadence formula* → *seam verb*. Every episode in this movement parses into exactly that chain.
3. The ritornello is a phase-bank, not a block: head (F1), legs (F2/M1), turn-descent (F3), suspension song (F4). Full statements use phases in order; the development re-uses individual phases as episode substance (S4) and the head alone as a dialogue stamp (35–37, 70–77, 107–109).
4. Interjection grammar: strings inside an episode may (a) punctuate with beat-chords, (b) stamp the head to pin a key, (c) hang suspension chains / canonic head-entries at climaxes — three registers, escalating with structural weight.
5. Tension is spent on the **dominant-standing budget**: 2 bars normal, 4 bars at the climax with the sequence inverted to climb; and on **seam subversion**: the only unresolved dominant (105.3) and the only tonic-free splice (F♯m → D) frame the climax pair S6/S7.
6. The B section owns: all minor keys, all standings, the solo-alone cadence, the register ceiling, the chromatic spellings (E♯/B♯), and ends on the mediant minor — resolved not by harmony but by the da capo's tonic hammer.
