# BWV 1054/i (D major, 4/4) — Lens: Harmony, Bass and Cadence Plan

Source: `D:\projects\Barok\barok\source\serenda\samples_full\bach\1256_Keyboard_Concerto_in_D_BWV1054_based_on_Vln_Concerto_BWV1042.note`
(8393 notes, 174 bars). All bar/beat positions are **computed from `offset`** (bar = floor(offset)+1,
beat = 4·frac+1); the file's per-track bar/beat columns were ignored. Analysis method: a per-bar
digest (bass events, per-half-bar pitch-class sets, per-track note counts, lowest-sounding pitch
per beat) was computed from every row of the file, then every structural juncture was verified
against the raw note rows. Enharmonics are spelled by context (the file stores `F` where the music
means E♯, `C` where it means B♯; both occur only inside the F♯-minor region and are spelled E♯/B♯
below).

## Track-role table

| track | range | notes | avg dur | role (established from register, density, doubling) |
|---|---|---|---|---|
| 4597 | G3–B5 | 1267 | 16th-ish | **Violin 1** (top string line; ~16 notes/bar in tuttis) |
| 4598 | G3–F♯5 | 931 | 8th-ish | **Violin 2** |
| 4599 | D3–B4 | 968 | 8th-ish | **Viola** |
| 4600 | C1–D3 | 962 | 8th-ish | **Contrabass/violone** — doubles the continuo an octave below in tuttis; thins to 1 note/bar or silence in solos |
| 4601 | E3–D6 | 2713 | 16th | **Harpsichord right hand** — doubles Violin 1 (same pitches, same offsets, e.g. bar 1, offsets 0.25–0.5) and fills continuo chords in tuttis; is the **soloist** in episodes |
| 4602 | C2–G4 | 1552 | 8th/16th | **Harpsichord left hand / continuo bass** — the real bass everywhere; cb shadows it at the lower octave only in tuttis |

Texture switch (used throughout this report): **tutti** = all six tracks dense (v1 ≥ ~9 notes/bar,
cb active); **solo** = strings sparse or silent, RH carries a single 16th line (e.g. b13–14 are RH+LH
only; b53–56 have cb reduced to one quarter note per bar).

## 0. Form map (observation)

- **A: bars 1–52**, D major, closes with a full cadence in D at b52 beat 3.
- **B: bars 53–122**, minor-mode excursion Bm → Em → circle-of-fifths chain → F♯m; closes quietly in F♯m at b122 beat 3.
- **A′ (da capo): bars 123–174 = bars 1–52 verbatim** (verified bar-by-bar in the digest: b123↔b1 … b174↔b52; identical bass lines and pitch-class sets, with a written-out ritardando in the final bar — the last contrabass notes fall at offsets x.4375/x.9375, i.e. dragged).
- Final sonority: D major, b174 beat 3 (D5/A4/F♯4 over D2–D1).

Interpretation: a da-capo concerto Allegro. The B section ends **open** — on the mediant minor
(F♯m), not on a dominant of D — and the reprise enters cold. That cold juxtaposition is itself the
form's biggest event.

## 1. Tonal itinerary

Keys visited, with the mechanism of entry. (Bar spans; arrival = where the new tonic is first
stamped, usually by the ritornello head restated on the new key's pedal.)

| span | key | mechanism of entry |
|---|---|---|
| 1–17 | **D** | home; opening 3-bar phrase ends in a half close (b3 beats 3–4, bass D→A) |
| 18–34 | **A** | **dominant-plateau annexation**: the half close of b17 (bass B–C♯–D–D–A) is not resolved but *prolonged* — 4 bars of A pedal (b18–21, the head-motor restated on A) — then the solo introduces G♯ (b22) and confirms A with its own dominant: E7→A at b23 beat 3, B7→E (b24, dominant-of-dominant), full closes in A at b30, b31, and the tutti ritornello cadence in A at b34 |
| 35–52 | **D** | **subdominant re-entry**: after the A close, the head returns on a D pedal already carrying C♮ (b35–37, D7 colour leaning to G); pure D by b38; interior solo swerve touches A again (b42, bass D–C♯–B–E–A) before the ritornello (b43–52 = b4–11 material) re-closes in D |
| 53–58 | **Bm** | **direct juxtaposition** with the relative minor: D closes at b52 beat 3; the solo begins over a held B bass at b53 with A♯ in the figuration. No pivot chord — the two keys share their notes |
| 59–61 | **Em** | **diminished-7th pivot**: the F♯ bass of the Bm half close is re-heard under D♯–F♯–A–C (b59 beat 3: bass F♯2 with A4, C5, D♯5 = D♯dim7, i.e. B7♭9 rootless) resolving B7/D♯ → Em (b60, bass D♯–B–E) |
| 62–77 | **Bm, then chain** | chromatic 5-6 sequence F♯7/C♯ (b62) → F♯7/A♯ (b63) → Bm (b64); wandering (b65–67); **2-bar dominant pedal F♯** (b68–69) → **Bm arrival with the ritornello head on a B pedal (b70–71)**; then the **head-chain in descending fifths**: Bm (70–71) → E7 (72, E pedal with G♯) → A (73–74) → D7 (75, with C♮) → G (76–77) — each station is the head restated on that key's pedal, 1–2 bars each |
| 78–95 | **G → Am → Em** | two engines: (i) the rising-octave-scale bass bar re-used as sequence: b79 sweep from B arrives E7 (with F♮ = ♭9 over it) → Am; b80 sweep from A arrives D7 → G; (ii) the **chromatic-lift chain**: a dominant 7th is prolonged 2 bars over a walking bass that descends to its root and then *lifts a semitone* into the next dominant's first inversion — G7 (b84–86, bass walks D–C–B–A–G then **G→G♯**) → E7/G♯ → Am (b88, bass A→C) → Am walk (b89) → bass descends E–D–C–B–A then **lifts to D♯** (b90) → B7/D♯ → B7 arpeggios (b91) → Em (b92); the loop runs once more (b93 G→G♯, b94 B7 with C♮ = ♭9) → **Em confirmed b95** (quarter-note bass arpeggio E–G–B) |
| 95–106 | **transit back through D** | quarter-note fifths bass E–A–D / A–D–G♯ (b96–97); then one-bar V-in-first-inversion→tonic steps: E7/G♯→A (b98), D7/F♯→G (b99), A7/C♯→D (b100); A7 with its 7th in the bass (b101, bass G under A7); half-close descent D–C♯–B–A (b102); tutti build (b103–105, = b9–11 material) assembling a **home-key cadence: b105 bass D–F♯–B–G–A (1–3–6–4–5 in D)** |
| 107–122 | **F♯m** | **diverted cadence**: the dominant A of b105 never resolves — the bass walks down chromatically **A→G♯→F♯ (b106, cb A1–G♯1–F♯1) → E♯ (b107, F1)** turning into C♯7/E♯; F♯m is then worked (see cadences) and closes the section |
| 123–174 | **D** | da capo, cold entry from F♯m |

Interpretation: only **D, A, Bm, F♯m** get real estate (stamped by the head and/or a tutti
cadence); Em, G, Am are sequence stations. The itinerary is the textbook major-mode concerto
tour — tonic, dominant, relative minor, mediant minor — but the *mechanisms* are unusually
economical: one plateau-annexation, one relative-mode juxtaposition, one dim7 pivot, one chain of
head-stamps, one chromatic-lift loop, one diverted cadence.

## 2. Harmonic rhythm

Pattern (observation, chords counted from bass stations + pc-sets): **freeze → walk → sprint**.

- **Head bars freeze**: 1 chord/bar (b1–2, b15–16, b20–21, b38–39, b70–77 and da capo copies).
- **Sequence bars walk**: effectively 2 harmonies/bar — a launch station and a half-bar arrival
  (b4–6: scale sweep then B7 / A7 arrival at beat 3; b25–26; b61–67 change harmony every 2 beats).
- **Cadence bars sprint**: 4–5 chords in one bar (b11, b30, b31, b34, b52, b105, b116, b174 — the
  bass moves every beat or half-beat: D–B–G–A–D).
- **Solo episodes idle**: 1–2 chords/bar over sustained or walking bass (b53–56 one chord/bar;
  b84–95 one dominant prolonged for 2 bars at a time).
- **Pre-cadential freeze**: the biggest cadences are preceded by the *slowest* harmony — 2 bars of
  F♯ pedal before the Bm arrival (b68–69); 2 bars of a single diminished-7th over an E♯ pedal
  before the F♯m cadence (b114–115); 4 bars of A pedal before A is confirmed (b18–21).

### Pedal-point inventory (every pedal, bar spans; "motor" = repeated 8ths/16ths with a
lower-neighbour oscillation, e.g. D–E–F♯–E per beat)

| bars | pitch | type | above it |
|---|---|---|---|
| 1–2 (=15–16, 38–39, 123–124, 137–138, 160–161) | D2/D1 | tonic motor (bass touches E each off-beat) | tonic triad hammer + neighbour figure |
| 18–19 (=140–141) | A3/A2 | dominant-being-annexed, solo | RH 16th figuration |
| 20–21 (=142–143) | A1/A2 | same, tutti motor | head-motor on A |
| 35–37 (=157–159) | D3/D2 | tonic with C♮ tilt (D7→subdominant colour) | solo figuration |
| 68–69 | F♯2/F♯1 | dominant pedal of Bm, repeated 8ths, 2 bars | solo 16ths with A♯ |
| 70–71 | B | tonic motor (Bm head) | head on B, minor |
| 72 | E2/E3 | dominant pedal (E7, G♯ present) | head-echo |
| 73–74 | A | tonic motor (head on A) | head |
| 75 | D | dominant-of-G pedal (C♮ present) | head-echo |
| 76–77 | G2/G1 | tonic motor (head on G) | head |
| 107 | E♯ (file: F1) | bar-long station: C♯7/E♯ | solo arpeggio |
| 108 | F♯1 | bar-long station: F♯m | solo arpeggio |
| 109 | B1 | bar-long station: Bm (subdominant of F♯m) | solo arpeggio |
| 114–115 | E♯ (F1) | **2 full bars of E♯dim7 (= C♯7♭9 rootless): strings hold D5/G♯4/B3 for a whole bar** | keyboard descending sigh-pairs B5–A5–B5–G♯5 … |
| 118–120.5 | B1 ×12 8ths → G♯1 → E♯ (F1) → C♯1 held | **descending dim7 stations** — the bass arpeggiates B–G♯–E♯–C♯ in repeated-8th pedals, composing out C♯7♭9 | solo diminished figuration, peak D6 at b120 beat 4 (♭9 over the C♯ arrival) |
| 8, 29, 47 (=130, 151, 169) | C♯2 / G♯2 held half-bar | mid-ritornello breath: dominant in first inversion frozen (A7/C♯, E7/G♯) | running line continues |

## 3. Bass grammar

Behaviour classes (with spans; each is an abstract class, instances quoted as evidence):

1. **Tonic-pedal motor** (tutti/head marker): repeated 8ths–16ths on the tonic, off-beats touching
   the neighbour (D2 D1 D2 D1 in b1; D–E–F♯–E per beat in b2). Every key arrival is stamped with it
   (b1, b20 on A, b70 on B, b76 on G). LH and cb in octaves.
2. **Rising-octave scale sweep** (tutti sequence marker): one octave in eight 8ths filling the
   first half of a bar, launching from the station note; the arrival at beat 3 is a dominant 7th.
   Evidence: b4 bass F♯1→F♯2 arriving B7 (with D♯); b5 E→E arriving A7 (with G♮); b79 B→B arriving
   E7 (F♮ = ♭9 above); b80 A→A arriving D7.
3. **One-bar cadence walk** (the cadential object): tonic–submediant–subdominant–dominant–tonic on
   successive (half-)beats. Evidence: b11 D3–B2–G2–A2–D2; b34 A–F♯–D–E–A (in A); b116
   F♯–D–B–C♯–F♯ (in F♯m, with cadential 6-4); b174 D–B–G–A–D (with written ritardando). Variants:
   1–3–4–5–1 (b30 A–C♯–D–E–A), 6–3–4–5–1 (b31), 4–3–2–5–1 (b42 D–C♯–B–E–A).
4. **Lament descent, one note per bar** (solo-episode opener): B–A–G–F♯ under Bm (b53–56),
   harmonised Bm → F♯m/A → Em/G → F♯ major — first inversions in the middle, half close at the end;
   cb reduced to a single quarter per bar. Chromatic variant inside one bar: B–A–G♯–F♯ (b57).
5. **Walking 8ths with chromatic lift** (solo sequence engine): walk down the prevailing
   dominant-7th's tones to its root, then lift a semitone into the next dominant's first inversion.
   Evidence: b85–86 D–B–C–D … D–C–B–A–G→**G♯** (G7 → E7/G♯); b89–90 E–C–D–E … E–D–C–B–A→**D♯**
   (Am → B7/D♯).
6. **Quarter-note chord arpeggio** (solo accompaniment): b95–97 E–G–B | E–A–D | A–D–G♯; b110–113
   C♯–E♯–G♯ | C♯–F♯–A alternating dominant and tonic of F♯m over a C♯ anchor.
7. **Repeated-8th dominant pedal stations** (retransition device): b68–69 (F♯ ×2 bars), b118–120
   (B→G♯→E♯→C♯, the dim7 staircase).
8. **Descending quarter half-close descent**: D–C♯–B–A (b28, b102) — 1–7–6–5 into a dominant.

**Tutti vs solo in the bass**: tutti = LH+cb in octaves, classes 1–3; solo = cb silent or one note
per bar, LH alone carrying classes 4–6. The contrabass's presence/absence *is* the tutti/solo
signal (observation: cb note-count per bar collapses from 9–16 to 0–1 at every episode boundary,
e.g. b12–14, b53–56, b121–122).

## 4. Cadence inventory

Every perceptible cadence, first statement only (da capo copies in parentheses). Bass/treble
formulas 2–3 chords deep. **FORM** = articulates the form; **int** = interior traffic.

| bar (beat 3 unless noted) | key | strength | formula (bass ⇒ chords; treble) | follows it | role |
|---|---|---|---|---|---|
| 3 (beats 3–4) | D | half close | B–C♯–D ⇒ G/B–A/C♯–D, then **A held** | scale-sweep sequence launches | int |
| 11 | D | **full close** | D–B–G–A–D ⇒ D–Bm–G–A–D; treble F♯5–G5–F♯5–E5…E5–D5 with C♯5→D5 close | **solo enters on the resolution beat** (elision: RH run starts at b11 beat 3) | **FORM** (end R1) |
| 14→15 | D | half-close seam | E–C♯–D–D2–**A2 held** ⇒ …A; solo line descends A4…E4 | head restated (b15) | int |
| 17 | D→A | half close, then annexed | B–C♯–D–D–A ⇒ …–A held | 4-bar A plateau (b18–21) | int (pivot) |
| 23 | A | arrival, light | E–F♯–G♯–E ⇒ E7 …; strings punctuate **on beat 3** (A3+A2) | solo continues | int |
| 24 | A | tonicized half close | F♯–B–E ⇒ F♯m–B7 (D♯5 in RH)–E | scale-sweep sequence in A (b25 arrives F♯7, b26 E7) | int |
| 30 | A | full close, elided | A–C♯–D–E–A ⇒ A–A/C♯–D–E–A | second drive immediately | int |
| 31 (+32) | A | **full close** + solo confirmation bar | F♯–C♯–D–E–A ⇒ F♯m–A/C♯–D–E7–A; b32 = post-cadential A arpeggio with trill figure | tutti build (b33) | int (solo close) |
| 34 | A | **full close, tutti** | A–F♯–D–E–A ⇒ A–F♯m–D–E7–A | head on D pedal **with C♮** (b35) | **FORM** (dominant-key ritornello close) |
| 42 | A | full close, solo, light | D–C♯–B–E–A ⇒ D–A/C♯–Bm–E7–A | instantly contradicted: b43 = B7 sweep back toward D | int |
| 52 | D | **full close, tutti** | = b11 formula; solo pickup F♯–E–D–C♯ on beats 3.5–4 | **Bm solo begins (b53)** | **FORM** (end of A section) |
| 56 / 58 | Bm | half close ×2 | tetrachord lands **F♯ major** (A♯ in figuration, b56); chromatic pass C♯7/E♯–C♯–F♯ (b58) | dim7 pivot to Em | int |
| 60 | Em | arrival in-sequence | D♯–B–E ⇒ B7/D♯–B7–Em (C♮ appoggiatura above) | sequence continues | int |
| 69→70 | Bm | **dominant-pedal cadence of arrival** | F♯ pedal ×2 bars ⇒ F♯7, then B pedal + head | head-chain in fifths (b70–77) | **FORM** (relative minor established) |
| 78 | G | half-close punctuation | E–F♯–G–G–D ⇒ …–G–D | scale-sweep sequence (b79) | int |
| 88 | Am | arrival | G♯ ⇒ E7/G♯ → A–C ⇒ Am, Am/C | walking prolongation | int |
| 92 / 95 | Em | arrival, then confirmation | B7 arpeggio ⇒ Em (b92); bass E–G–B quarters (b95) | fifths transit E–A–D | int |
| 100 | D | passing arrival | C♯ ⇒ A7/C♯ → D | sequence continues down | int |
| 105→107 | D | **prepared and DIVERTED** | b105: D–F♯–B–G–A (1–3–6–4–5 in D) ⇒ dominant reached; b106: bass slides **A→G♯→F♯→E♯** under a falling solo run ⇒ C♯7/E♯ instead of D | F♯m region | **FORM** (the deception that creates the last key) |
| 116 | F♯m | **full close, tutti, cadential 6-4** | F♯–D–B–C♯–F♯ ⇒ F♯m–D–Bm–F♯m/C♯–C♯7 (E♯4 in v2 at beat 2.75)–F♯m; RH then holds F♯4 a whole note | chromatic bass rise F♯–G♯–A♯ (b117) into the retransition | **FORM** (B-section climax) |
| 122 | F♯m | quiet solo close | B♯dim7 run (B♯–D♯–F♯) ⇒ C♯ ⇒ F♯m at beat 3 | **cold da capo: D major tutti at b123** | **FORM** (open end of B) |
| 174 | D | **final full close** | D–B–G–A–D (cb offsets dragged = written ritardando) ⇒ D–Bm–G–A–D; treble G5–F♯5–E5–D5…C♯5–D5 | end | **FORM** |

Two readings (interpretation):

- **Form-articulating cadences**: b11, b34, b52, b69→70, b116, b122, b174 — plus the *diverted*
  one at b105–107, which articulates by refusing. Seven-and-one pillars for a 174-bar movement.
- **Interior traffic is deliberately weakened**: interior cadences are elided (solo enters on the
  landing beat, b11→12 model repeated at b23, b30), thinned (strings drop out at the landing,
  b42), or immediately contradicted (b42→43). This is how the movement *flows through* frequent
  cadential grammar — the grammar is present, the punctuation is covered. (House rule alignment:
  a generated genre that keeps only the final cadence should still keep these *covered* dominant
  seams — they are the steering, not the stopping.)

## 5. Dissonance treatment worth imitating (classes, with evidence)

1. **Suspension chain over a descending bass** (class: upper voice held across the bar-line or
   half-bar, becoming a 7th, resolving down by step; chained 2–4 times). Evidence: b57–58, v1 F♯5
   held beats 1–2 over bass B→A, still held as the bass reaches G♯ (7th) and resolving to E♯5 at
   b58 beat 1 area; v2 C♯5 held half a bar across the C♯7 change (b58 beat 2); v2 A4 held across
   b59 beats 2–3 over G then F♯ bass.
2. **♭9 appoggiatura over a dominant** (class: minor ninth sounded *above* a dominant-function
   chord at a strong beat, resolving into the chord or held as colour). Evidence: D5/D4 against
   C♯7/G♯ at b57 beat 3; **D5 held a full bar in v1 over the E♯–G♯–B–D diminished 7th, b114–115**;
   C♮ over B7 at b59–60 and b94; F♮ over E7 at b79 beat 3; D6 as RH peak over the C♯ arrival at
   b120 beat 4.
3. **Chromatic lower neighbour tonicizing inside a prolongation** (class: figuration circles a
   chord tone with its semitone-below, giving local leading-tone colour without changing the
   harmony). Evidence: A♯4 under B4 (b53, RH over the Bm bar); D♯5 under E5 and A♯4 under B4
   inside Em/G (b55).
4. **Dominant 7th with the 7th prolonged in the figuration or the bass** (class: the 7th is not
   a passing tone but the sustained sonority of a whole sequence station). Evidence: F4 (7th of
   G7) reiterated on every off-8th through b85–86; D5 circled over E7 through b87; bass G *under*
   A7 at b101 beat 1 resolving down.
5. **Diminished 7th as both pivot and plateau** (class: vii°7 used (a) instantly, to bend one key
   to the next — D♯dim7 over F♯ bass pivoting Bm→Em at b59–60; (b) frozen, as a two-bar dominant
   plateau before a structural cadence — E♯–G♯–B–D over the E♯ pedal, b114–115; (c) linearized,
   as a bass staircase B–G♯–E♯–C♯, b118–120).
6. **Cadential 6-4 with the raised third arriving late** (class: 6-4 over degree 5, the dominant's
   leading tone appearing only on the last off-beat before resolution). Evidence: b116 —
   F♯m/C♯ at beat 2.5, E♯ (v2 F4→spelled E♯4) only at beat 2.75, F♯m at beat 3.

## 6. Grammar for a generative genre (decision rules, abstracted)

Stated as re-instantiable rules; the quoted bars above are evidence, not templates.

1. **Key = head-stamp.** A key has been *reached* only when the ritornello's tonic-pedal motor
   restates on the new tonic. Sequence stations never get the stamp; structural keys always do.
2. **Three cadence strengths, one object.** Keep a single one-bar cadence walk
   (1–6–4–5–1 bass, soprano descending 3–2–1 with a leading-tone turn) and derive strength from
   context: tutti + post-cadential head = pillar; solo entry on the landing beat = elided
   interior; texture-thinned landing = light interior.
3. **Freeze before pillars.** Precede every structural cadence with the slowest harmony in its
   neighbourhood — a dominant or dim7 pedal of 2+ bars. Tension is duration, not chord count.
4. **Accelerate into the bar of resolution.** Harmonic rhythm inside the cadence bar is 4–5×
   the surrounding rate.
5. **Modulation menu** (one mechanism per journey, don't stack): (a) annex a prolonged dominant
   as the new tonic, confirming with its own dominant; (b) juxtapose the relative minor directly
   after a full close; (c) pivot through a diminished 7th on a shared bass note; (d) chain the
   head-stamp down the circle of fifths; (e) walk a dominant's bass down to its root and lift a
   semitone into the next dominant; (f) divert a fully prepared cadence by chromatic bass descent
   from degree 5.
6. **The B-space ends open.** Close the middle on a minor key that is *not* the home dominant and
   re-enter the home tonic cold.
7. **Bass declares the texture.** Doubled-octave motor/sweep/walk basses = tutti; single-line
   sustained/arpeggiated/lament basses = solo. The low octave-doubler's silence is the episode
   signal.
