# Grammar profile — BWV 1042/i, Violin Concerto in E, 1st movement (Allegro)

Witness for the BWV 1054/i study (this movement is the original that Bach transcribed to D for
harpsichord). Source: `samples_full/bach/1697_Violin_Concerto_in_E_BWV1042_1_Allegro.note`
(6922 notes, 10 MIDI tracks). Bars computed from offsets (4/4: bar = floor(offset)+1); the
file's per-track bar/beat columns were ignored.

Enharmonic note: the file spells sharp-default MIDI names. In context, `F5` = E♯5, `F4` = E♯4,
`C5` = B♯4, and the `G`-naturals of bars 107–121 are F♯♯ (leading tone of G♯m). Prose below
uses the contextual spelling with the MIDI name in parentheses where it matters.

## 1. Track roles, key, meter, size

The 10 tracks are 5 logical parts, each split into two consecutive MIDI tracks at the
source-file's mid-point (first track of each pair ends bars 94–101, second begins there):

| Part | Tracks | Range (observed) | Role evidence |
|---|---|---|---|
| SOLO | 6604, 6605 | A3–E6 | Densest line (2478 notes); sole player in bars 13–14, 22, 40, 96, 121–122; doubles V1 note-for-note in every tutti (bars 1–11 identical to V1) |
| V1 (ripieno violin 1) | 6606, 6607 | G♯3–E6 | Second-densest; leads tuttis; drops to 2–3 chord notes/bar in episodes |
| V2 (ripieno violin 2) | 6608, 6609 | G♯3–G♯5 | Inner harmony, parallel thirds/sixths below V1 |
| VA (viola) | 6610, 6611 | E3–C♯5 | Inner harmony; repeated-eighth drum pedals in episodes (e.g. C♯4 ×8, bar 53) |
| BC (continuo) | 6612, 6613 | C♯2–E4 | Bass; walking eighths, 16th scale-runs, pedals |

- **Key: E major** (OBSERVATION: bar 1 = E3/G♯3/B3/E4 vertical; final arrival bar 174 beat 3 = E
  chord). The header `inferpitch B` is wrong; the notes win.
- **Meter: 4/4** (header, consistent with note grid). Header tempo 74.
- **Total: 174 bars** (last onset 173.5 = bar 174 beat 3; the movement ends on beat 3 of bar 174).

## 2. Ritornello map (whole movement)

Large-scale form (OBSERVATION, machine-verified): **A (1–52) — B (53–122) — A da capo (123–174)**.
Bars 123–174 equal bars 1–52 note-for-note (per-bar pitch-set match 0.986 on the 16th grid;
residual differences are 32nd-ornament timing jitter and the absent bar-53 lead-in eighths at
the very end). The commonly stated "concerto-allegro with full da capo" is confirmed. B ends
with a 2-bar unaccompanied solo half-close (121–122) as the da capo hinge.

Segment table (R = ritornello material/tutti, E = episode/solo-led). All cadence arrivals land
on **beat 3** of the stated bar.

| Seg | Bars | Key | Content | Seam |
|---|---|---|---|---|
| R1 | 1–11 | E | Full ritornello, 4 limbs (see §3) | PAC E, 11 |
| E1 | 12–14 | E | Solo enters with the head (bar 12) against V1's answer-bar; turn-cell figuration over walking bass | PAC elided into 15 |
| R2 | 15–17 | E | Limbs 1–2 only (15–16 = 1–2 verbatim); dissolves mid-bar 17 | none (dissolution) |
| E2 | 17.3–24 | E→B | Scale/arpeggio cells over B pedal (18–19); F♯7 arpeggios 23–24 | half-close on F♯ (dominant of B), 24 |
| R3 | 25–28 | B | Limb 3 (hammer-sequence) + limb-4 approach, transposed to B; solo elaborates the second half of each bar | into 29 |
| E3 | 29–32 | B | Cadential drive: 2-octave scale rocket (29), close formula (32) | PAC B (solo), 32 |
| R4 | 33–34 | B | Epilog only: drive bar + close formula in B | PAC B (tutti), 34 |
| R5 | 35–39 | E | Head-ladder over tonic pedal: V1 states E4-G♯4-B4 / G♯4-B4-E5 / B4-E5-G♯5 in quarters (35/36/37) while solo spins 16ths with D♮ (subdominant colour); drum-pairs 38, answer-close 39 | arrival E, 39 |
| E4 | 40–42 | E→B | Low-register compound cells (40), dominant arpeggios B7/F♯7 (41–42) | on B (dominant), 42 |
| R6 | 43–52 | E | Limbs 3+4 restated: 43–46 = 4–7 verbatim; epilog expanded, solo fills the tutti rests with written-out links (47) and octave-up trill cells (49, peak E6); solo PAC 50, tutti drive 51, final PAC 52 | PAC E, 52 |
| E5 | 53–56 | C♯m | Solo turn-cells; accompaniment = the head rhythm as quarter-note chords (V1 C♯4-E4-G♯4) + VA eighth-drone | on G♯7, 56 |
| E6 | 57–69 | C♯m → F♯m/G♯ region | **Bariolage span**: two-string 16th oscillation with quasi-pedal top note migrating down (C♯6 → B5 → A5 …) over chromatically descending bass, half-bar harmonies | into 70 |
| R7 | 70–77 | C♯m→B→A | **Head-chain**: head+answer (bars 1–2 figure) in C♯m (70–71), solo F♯7 link (72), in B (73–74), solo E7 link (75), in A (76–77) | arrival A, 77 |
| E7 | 78–82 | A/F♯m | Link bar (78), limb-3 hammer-sequence transposed (79–81: tops E5→D5→C♯5 over rising scale-basses), approach (82) | into 83 |
| E8 | 83–94 | E→A→B(m)→C♯m/F♯ | **Oscillation span**: measured two-note 16th trills (E5-D5, E5-C♯5, D5-B5 …) over a pedal ladder rising by step (E, A, A♯, B, C♯), then F♯-top bariolage (93) and descent (94) | into 95 |
| E9 | 95–101 | F♯m→B→E | Climax: F♯m arpeggio ascent, **double stops** (96–97: A♯5+E5 tritone dyads resolving; 98–100 solo/V1 duet in real two-part counterpoint over falling-fifth sevenths) | PAC E elided into 102 |
| R8 | 102–105 | E | Home-key fortspinnung statement: bar-7 cell chain (102), rising version (103), full-tutti drum bar (104, all 5 parts in eighth-pairs) | **evaded**: 105→106 turns to B then chromatic bass B–A♯–G♯ |
| E10 | 106–117 | G♯m | Minore peak: dim7 over F♯♯ pedal (107, MIDI G2 ×8), G♯m (108), C♯m (109); then 4 bars of dominant pedal D♯ with rising bariolage peaks G5→G♯5→A♯5→B5→C♯6→D♯6 (110–113); collapse (114–115) | PAC G♯m, 116–117 |
| E11 | 118–120 | C♯m→dim7 ladder | Antiphonal 4-note cells tossed solo↔V1/V2 over C♯ pedal, climbing by dim7 rungs to E6 (120) | — |
| Cad. | 121–122 | on B | Unaccompanied solo: chromatic compound descent D♯6→D♯4 (121), held B4 + circling close (122) | half-close → DC |
| A′ | 123–174 | E … E | = bars 1–52 verbatim | final PAC E, 174 |

INTERPRETATION: the A section is itself a complete miniature ritornello form (R–E–R–E–R in
E→B→E); the B section is a development that touches the relative-minor axis (C♯m), the
subdominant side (A), and peaks on G♯m, quoting ritornello limbs (head-chain 70–77, hammer 79–81,
fortspinnung 102–105) between figuration episodes, and never states the full ritornello — the
da capo supplies the missing full restatement.

## 3. Opening-ritornello anatomy (bars 1–11)

Limbs, with abstract cell classes. Quoted pitches are evidence, not templates.

**Limb 1 — head (Vordersatz), bars 1–2.**
- Class: homorhythmic chordal "three knocks": three rising root-position triad tones in quarter
  notes (degrees 1–3–5), 4th beat = a 16th lower/upper-neighbour turn pickup into the next bar;
  answer bar = dome contour on the dominant-degree top note with neighbour cells and a stepwise
  eighth descent to the tonic degree. All five parts homorhythmic; harmonic content: tonic
  throughout, leading-tone bass at the last eighth.
- Evidence: bar 1 SOLO/V1 `E4 G♯4 B4 | G♯4-A4`; bar 2 `B4 G♯4-A4 B4 E5 B4 | B4-A4 G♯4 F♯4 E4`,
  BC bar 2 tonic pedal with G♯3–F♯3 neighbours, ending D♯3.

**Limb 2 — fortspinnung, bar 3.**
- Class: 4-note 16th step-cell (up-step, up-step, down-third: e.g. A-B-C♯-A), chain-transposed
  down one step per beat, twice, then an ascending 16th scale rocket spanning a tenth into the
  next limb's first note. Bass: rising quarters degree 6→7→1 then dominant (C♯3 D♯3 E3 E2 B2) =
  subdominant-sixth → dominant-sixth → tonic → dominant.
- Evidence: bar 3 SOLO `A4-B4-C♯5-A4 G♯4-A4-B4-G♯4 F♯4 | B4-C♯5-D♯5-E5-F♯5-G♯5-A5` (rocket
  F♯4→A5).

**Limb 3 — hammer-sequence, bars 4–7.**
- Class (the piece's signature): upper three parts freeze on a chord hammered in repeated 16ths
  for two beats while the **continuo runs an ascending 16th scale through an octave**; beats 3–4
  the solo/V1 flips into a falling-then-rising broken-seventh arpeggio. The 1-bar cell is
  sequenced **down a whole step per bar, 3 legs**; harmony moves in falling fifths at the
  half-bar, starting from the mediant minor: G♯m → C♯7 → F♯m → B7 → E → A. Fourth bar =
  cadential approach: descending 4-note cells (F♯5… E5… D♯5… A4-cells) over a descending bass
  to the dominant.
- Evidence: bar 4 SOLO `B5 ×8 | B5-G♯5-E♯5(F5)-C♯5 B4-C♯5-E♯5-G♯5` over BC
  `G♯2-A2-B2-C♯3-D♯3-E3-F♯3-G♯3 | C♯3`; bar 5 the same shape on A5/F♯; bar 6 on G♯5/E;
  bar 7 `F♯5-G♯5-A5-F♯5 E5-F♯5-G♯5-E5 D♯5-E5-F♯5-D♯5 A4-B4-C♯5-A4` over `A3…G♯2 F♯2`.

**Limb 4 — epilog, bars 8–11.**
- Class: (a) half-cadence bar: the limb-3 cadential cell dropped an octave, landing on the
  dominant degree low (bar 8 → B3), then a 32nd pickup run (F♯5-G♯5-A5) launches (b) the
  trill-drive: written-out 32nd trill on degree 6-over-5 (A5/G♯5 alternation) resolving down
  a fourth, followed by rising repeated-eighth pairs ("drum drive": B4-B4-C♯5-C♯5-D♯5-D♯5) over
  a walking bass; (c) close formula: the trill again, then a stepwise descending run to the
  **tonic on beat 3** — bass quarters degree 4 → 5 → 1 (A3 B3 E3).
- Evidence: bar 9 trill `G♯5/A5 ×4 (32nds) G♯5-F♯5-E5-D♯5-E5`, bar 10 drive
  `E5-E5-B4-B4-C♯5-C♯5-D♯5-D♯5 E5-F♯5-G♯5-E5-A5-F♯5-B5`, bar 11 close
  `A5/G♯5-trill G♯5-F♯5-E5-D♯5 E5` over BC `E4 C♯4 A3 B3 E3`.

The close formula is a portable cadence object: it recurs transposed to B at bar 34
(`E5-D♯5-C♯5-B4 D♯5-C♯5-B4-A♯4 B4`) and doubled at the final close, bar 52
(`A5-G♯5-F♯5-E5 G♯5-F♯5-E5-D♯5 E5`).

## 4. Episode grammar

**Launch devices (OBSERVATION → class):**
1. Solo's very first entry (bar 12) is the ritornello head verbatim, dovetailed against V1
   still playing the answer-bar — thematic integration, not new material.
2. Carrier swap mid-bar: at bar 17 beat 3 the solo takes over the 16th stream from the tutti's
   fortspinnung without a rest; the tutti thins to chords in the same bar.
3. After a tutti arrival, the solo drops register and immediately restarts the 16th motor
   (bars 40, 53) — the pulse never stops at a seam.
4. Each B-section episode is launched by introducing **one new figuration class** which is then
   explored exhaustively (turn-cells 53, bariolage 57, oscillation 83, double stops 96).

**Solo figuration classes (abstract; instances are evidence only):**
- **F1 Step-turn cell**: 4 16ths, two steps one way + a third back (bar 3, 13, 14, 28, 102);
  chained by step-transposition, 1 cell per beat.
- **F2 Repeated-note hammer**: one pitch ×8 in 16ths, then a broken-seventh flip
  (bars 4–6, 25–27, 43–45, 79–81) — violin détaché texture.
- **F3 Scale rocket**: 16th/32nd scalar ascent through a tenth to two octaves (bar 3 F♯4→A5;
  bar 29 A♯3→F♯5; bar 47 link) — always a limb-connector or cadence approach.
- **F4 Written trill/turn**: 32nd two-note alternation on the 6-5 (or 4-3) scale-degree pair at
  cadences (bars 9, 11, 13, 48–49).
- **F5 Bariolage / string-crossing oscillation**: 16th alternation between a quasi-fixed tone on
  one string and a moving line on another; the fixed tone itself migrates down by step every
  1–2 bars. Evidence: bars 57–69 (`E5-C♯6 ×8` → `D♯5-C♯6` → `D♯5-B5` → `C♯5-B5` → `C♯5-A5` …);
  rising variant at 110–113 (`F♯♯5(G5)-C♯5-A♯5-C♯5` → … → `B5-D♯5-D♯6-D♯5`); F♯5-top at 93.
  Implies two voices (compound melody) from one instrument.
- **F6 Measured two-note oscillation** ("trill-tremolo"): 16th alternation of a second/third
  (E5-D5, E5-C♯5, D5-B5) sustained for whole bars over pedal harmonies (bars 83–91).
- **F7 Broken dominant/diminished-seventh spin**: arpeggio across 2+ octaves with string-crossing
  register leaps, outlining a seventh chord per half-bar (bars 23–24, 41–42, 72, 75, 95–97).
- **F8 Double stops**: dyad chains (tritone→sixth resolutions), climax-only (bars 96–100).
- **F9 Unaccompanied cadenza descent**: chromatic compound descent through two octaves ending on
  the dominant (bars 121–122) — the da capo hinge.

**Sequence models:**
- *Falling-fifths half-bar model* (limb 3 and derivatives): 1-bar cell, transposed down a whole
  step per leg, 3 legs; two harmonies per bar in falling fifths; bass = ascending 16th scale per
  bar (bars 4–6, 25–27, 43–45, 79–81).
- *Head-chain model* (bars 70–77): 2-bar head statement + 1-bar solo dominant-seventh link;
  statements descend by whole step (C♯m → B → A); the link bar's chord is the dominant seventh
  of the next station (F♯7 before B, E7 before A).
- *Pedal-ladder model* (bars 83–91, 107–113, 118–120): 1–2 bars per rung over a bass pedal;
  rungs ascend by step or by minor third (A → A♯ → B → C♯; F♯♯ → G♯ → C♯; then dominant pedal
  D♯ for 4 bars while the top line climbs a diminished-seventh ladder to the peak).
- *Chromatic-descent model* (bars 57–63 bass: C♯4 B3 A♯3 G♯3 F♯♯3 F♯3 E♯3 …): half-bar harmonic
  rhythm under the bariolage.

**Close formulas:**
- Trill close (F4) → stepwise run → tonic beat 3, bass degree 4–5–1 in quarters (bars 11, 34, 52).
- Low-register solo close: tonic-triad alternation cell descending to land the tonic low on
  beat 3 (bar 32 `F♯4-B4-A♯4-B4-F♯4 D♯4-F♯4-E♯4-F♯4-D♯4 B3`; bar 50 the same shape in E).
- Evasion device: an expected home PAC diverted to the dominant + chromatic bass slide into the
  minore zone (bars 105–107, B → A♯ → G♯ → F♯♯ pedal).
- Every PAC is elided: beat 3 arrival, beat 4 already carries the next segment's pickup.

## 5. Bass and harmonic-rhythm habits

- Default harmonic rhythm: **half-bar** (2 harmonies/bar); accelerates to quarter-bar in
  cadence bars; slows to 1 harmony/bar (or per 2 bars) over pedals.
- Bass characters, by function: walking eighths with octave drops (E3↔E2) in tuttis; **ascending
  16th scale-octave as the motor under frozen upper parts** (limb 3 — role inversion); quarters
  degree 4–5–1 at cadences; repeated-eighth drones in episode accompaniment.
- Pedal points (all verified): tonic pedal E bars 35–39 (eighth octave-oscillation) under the
  head-ladder with D♮ subdominant colour; dominant-of-B pedal bars 18–19; episode drones one
  per harmony bars 53–56 and 85–92 (A, A♯, B, C♯ climbing by step); leading-tone pedal F♯♯2
  (MIDI G2, ×8 eighths) bar 107; dominant pedal D♯ bars 110–113 (VA drums D♯4 eighths, BC
  arpeggiates D♯–F♯♯–A♯–C♯ rungs); C♯ pedal bars 118–119.
- Tonal stations of the whole movement: E (1–17) → B (18–34) → E with subdominant tinge (35–52)
  ‖ C♯m (53–72) → B → A/F♯m (73–82) → Bm/C♯m/F♯m drift (83–94) → E touched and evaded
  (102–106) → G♯m peak (107–117) → dominant half-close (122) ‖ E (da capo). INTERPRETATION:
  sharp-side first half, relative-minor axis and subdominant side in the development, one
  interior home-key touch deliberately evaded so the da capo owns the true return.

## 6. Verdict

**Shared Bach concerto-allegro grammar (candidate genre invariants):**
- Ritornello built from separable limbs (head / fortspinnung / sequence-limb / epilog) that
  recombine independently: interior statements quote subsets (head only at 15–17 and 70–77,
  epilog only at 33–34, sequence+epilog at 43–52); the full form frames the movement.
- Tonal program: tonic → dominant confirmed by a transposed epilog PAC; middle explores the
  relative-minor axis and subdominant side; a home return near the end is prepared (here evaded
  into the minore, resolved by the da capo).
- The epilog close-formula is a portable cadence object, restated transposed at every key
  station — cadence identity, not cadence variety.
- Episodes = one figuration class × one sequence model (falling fifths, pedal ladder, or
  chromatic descent); the 16th-note motor is continuous, and seams are carrier swaps — the
  stream changes hands mid-bar, arrivals elide on beat 3 with immediate pickups.
- Solo's first entry quotes the ritornello head — solo material derives from tutti material.
- Falling-fifths at half-bar harmonic rhythm is the default sequence engine; scale-wise bass is
  its carrier.
- Pedal semantics: tonic pedal = post-dominant homecoming zone; dominant pedal = pre-cadence
  climax; leading-tone/dim7 pedal = darkest development point.
- Register peak (E6) is rationed: cadence drives and the single pre-cadenza climax only.
- Development quotes ritornello limbs in sequence (head-chain, hammer-chain) rather than
  inventing new tutti material.

**This piece's own dialect (not to be generalized):**
- Full literal da capo (123–174 = 1–52): most Bach concerto allegros are through-composed
  ritornello forms; the 2-bar unaccompanied half-close hinge (121–122) belongs to this design.
- Solo doubles ripieno V1 in every tutti (col-solo); tutti/solo contrast is textural density
  around one line, never the soloist's silence.
- The chordal quarter-note "three knocks" head with 16th turn-pickup — homorhythmic hammer
  head, not a linear/fugato subject.
- Limb 3's role inversion (upper parts hammer a frozen chord in 16ths, continuo runs the
  ascending scale) is this movement's signature tutti texture.
- Violin-idiomatic figuration: bariolage/string-crossing pedals (57–69, 110–113), measured
  oscillations (83–91), double-stop climax (96–100), open-string-flavoured repeated tops.
  For BWV 1054 Bach had to re-idiomatize exactly these — the synthesis must treat them as
  instrument bindings, not concerto grammar.
- Head-chain development (70–77) sequencing the head itself down by step with dominant-arpeggio
  links.
- Minore peak on G♯m approached by an evaded home cadence and a chromatic bass slide, sustained
  by dim7/pedal ladders (106–117).
- All cadential arrivals on beat 3 (the notated 4/4 behaves like a two-pulse bar).
- Episode accompaniment quotes the head rhythm (rising quarter-chord triads under solo
  figuration, bars 53–56) — the tutti shadows the head even while accompanying.
