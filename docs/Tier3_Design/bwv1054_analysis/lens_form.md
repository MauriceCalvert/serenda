# BWV 1054/i (D major, 4/4) — Ritornello Form Map

**Lens:** ritornello form. **Source:** `D:\projects\Barok\barok\source\serenda\samples_full\bach\1256_Keyboard_Concerto_in_D_BWV1054_based_on_Vln_Concerto_BWV1042.note` (8393 notes, all parsed; per-track note counts sum exactly to 8393). Bars computed from offset: bar = floor(offset)+1, beat = 4·frac+1. **Total: 174 bars of 4/4, no metric anomalies** (last sounding event ends at offset 173.8125 = bar 174, beat ~4.3 — a held final chord).

Method note: the whole movement was covered by a note-exact digest (per-bar per-track note counts, per-bar pitch strings for every track, downbeat sonorities, and Jaccard bar-similarity maps both untransposed and under transposition ±12 semitones), plus raw-row verification at every claimed boundary. No span was skipped.

Spelling note: the file names pitches sharp-default from MIDI; in the F♯-minor region "F♮" is E♯ and "C♮" (bar 122) is B♯. Prose below uses the contextual spelling.

---

## 1. Track-role table

| track | notes | range | mean pitch | mean dur (whole notes) | role | evidence |
|---|---|---|---|---|---|---|
| 4597 | 1267 | G3–B5 | 71.4 | 0.072 | **Violin 1** | carries the ritornello melody (bars 1–3); top string register |
| 4598 | 931 | G3–F♯5 | 67.7 | 0.104 | **Violin 2** | parallel thirds/sixths below 4597 throughout tuttis (bar 1: D4/A3, F♯4/D4…) |
| 4599 | 968 | D3–B4 | 62.1 | 0.098 | **Viola** | inner harmony a third–octave below Violin 2 |
| 4600 | 962 | C1–D3 | 37.9 | 0.099 | **Contrabass / violone** | doubles the continuo bass an octave down (bar 1: D1 under D2); rests in solo bars |
| 4601 | 2713 | E3–D6 | 71.2 | 0.055 | **Harpsichord right hand (solo + tutti-doubling)** | busiest track, shortest notes; doubles Violin 1 exactly in tuttis (bar 3 identical), plays free figuration in episodes; owns the movement's registral summit D6 (bar 49) |
| 4602 | 1552 | C2–G4 | 50.8 | 0.068 | **Harpsichord left hand (continuo + solo bass)** | tracks 4600 an octave up in tuttis; is the *only* bass when 4600 rests (bars 83, 87, 91…) |

INTERPRETATION: this is the BWV 1054 disposition — the harpsichord is simultaneously soloist and continuo; "tutti" below = 4597–4600 all active and dense, "solo" = strings resting or sustaining pads while 4601 runs.

---

## 2. The ritornello's three limbs (abstract classes, for the return-map)

These are stated as abstract classes; quoted pitches are **evidence, not templates**.

**Limb H — Head (Vordersatz), 3 bars.** Class: (a) one bar of three even quarter-note strokes climbing the tonic triad degree 1→3→5, each harmonised as a root-position tonic block chord in all voices, with a two-16th turn suffix; (b) one bar of consequent — a neighbour-turn figure descending stepwise from degree 5 to 1 over a tonic pedal oscillating 1–2–3–2 in the bass; (c) one bar of ramp — turn-figure pairs then a straight scale ascent of an octave-plus to degree 5's upper octave, bass rising 6–7–1 then falling to 5. Ends ON the dominant (half-close into the next limb).
EVIDENCE: bars 1–3, Violin 1: `D4 F♯4 A4 F♯4 G4 | A4 F♯4 G4 A4 D5 A4 A4 G4 F♯4 E4 D4 | G4 A4 B4 G4 F♯4 G4 A4 F♯4 E4 A4 B4 C♯5 D5 E5 F♯5 G5`; bass bar 2 `D–E–F♯–E…D–C♯`, bar 3 `B1 C♯2 D2 D1 A1`.

**Limb S — Spin (Fortspinnung), 5 bars, two cells.**
*S1, drum-note descent (3 bars):* one repeated pitch in even 16ths for a whole bar (8–9 strikes), stepping down one scale degree per bar (degrees 5→4→3), over a bass that ascends a full octave scale each bar; harmony = descending-fifths chain entered **deceptively from the dominant onto the mediant chord**: mediant → dominant-7-of-supertonic → supertonic → dominant-7 → tonic. The keyboard realisation alternates the drum note between octaves (bariolage) and arpeggiates the applied dominant in the bar's second half.
EVIDENCE: bars 4–6 (A5 drums over bass `F♯1 G1 A1 B1 C♯2 D2 E2 F♯2`; downbeats F♯m→Em→D; RH bar 4 second half `F♯5 D♯5 B4 B4 D♯5 F♯5 A5` = B-dominant arpeggio). Returns: bars 25–27 in A (E5/D5/C♯5 drums, C♯m entry), bars 79–81 in the minor sphere (D5/C5/B4 drums, Bm→Am→G stepwise instead of fifths).
*S2, turn-chain descent (2 bars):* a half-bar turn cell (up-a-step, up-another, back, leap down) repeated sequentially one step lower each half-bar over a stepwise-descending bass, driving to the dominant.
EVIDENCE: bars 6 (2nd half)–8 `G5 A5 B5 G5 | F♯5… E5 F♯5 G5 E5 | D5 E5 F♯5 D5 | C♯5…`, bass `G2…F♯1 E1…C♯2…A1`; returns at bars 27b–29 (in A) and bar 102 (at pitch).

**Limb C — Close (epilog), 3 bars.** Class: paired repeated notes climbing degree 5-5-6-6-7-7-8 over a bass rising 1–3–4–5–6, stated twice with the second statement escalating into a scale-leap flourish, then one bar of cadential descent from a high degree 4 landing PAC on the downbeat/mid-bar. A three-16th upbeat (5-6-7 pickup, e.g. `E5 F♯5 G5` at bar 8 beat 4) launches it.
EVIDENCE: bars 9–11 Violin 1 `F♯5 E5 D5 E5 D5 C♯5 D5 A4 A4 B4 B4 C♯5 | D5 D5 A4 A4 B4 B4 C♯5 C♯5 D5 E5 F♯5 D5 G5 E5 A5 | F♯5 G5 F♯5 E5 D5 F♯5 E5 D5 C♯5 D5`; returns at bars 31–34 (in A, extended), 48–52 (at pitch), 103–105 (evaded), 116–117 (F♯m variant).

---

## 3. Segment table (whole movement)

Labels: R = ritornello/tutti, E = episode/solo. "t" = transposition in semitones vs the bar-1–12 original (from the transposed similarity map; 1.00 = exact).

### Grand part A — bars 1–52 (a complete ritornello form in itself)

| bars | label | texture | key start→end | boundary cadence | material returned |
|---|---|---|---|---|---|
| 1–12 | **R1** | tutti | D→D | **PAC in D, bar 12 beat 1** | Full statement: H (1–3), S1 (4–6a), S2 (6b–8), C (9–11); bar 12 = codetta echo of bar 2 in the violins while viola/contrabass drop and the solo enters — an elided seam |
| 12–14 | **E1** | solo (harpsichord alone 13–14) | D→D | none (sequence lands on the bar-15 downbeat) | free spin over subdominant-side harmonies (downbeats: G at 13, Em at 14), descending-sequence tail |
| 15–17 | **R2** | tutti | D | none — dissolves | **H only**, literal: bar 15 = bar 1 (1.00), bar 16 = bar 2 (0.99); bar 17 restates bar 3's first 9 notes then the RH bends the ramp toward A |
| 18–24 | **E2** | solo over sustained string pads (A7 chords bars 18–19), solo alone bar 22 | D→A | local PAC in A bar 21 beat 1; then E-of-A bars 23–24, resolving **deceptively** (E→C♯m) into R3 | figuration derived from the ramp cell |
| 25–34 | **R3** | tutti; solo overlays 30–33 | A→A | PAC in A bar 30 beat 1; **PAC in A bar 34 beat 1** | **S+C complete at t=−5** (dominant key): S1 = 25–27a (25≡4 at −5, 1.00), S2 = 27b–29 (27≡6, 28≡7 at −5, 1.00), C = 30–34 (33≡10 at −5, 1.00) *extended by one repetition bar (32) with free solo cascades over it (RH bar 31)* |
| 35–39 | **R4** | solo-led + tutti tail (38–39) | A→D→D | tonic close bar 39 (bass `D2…D1`) | **H varied, tonic interjection**: the hammer sequenced upward through the triad — 35: `D4 F♯4 A4`, 36: `F♯4 A4 D5`, 37: `A4 D5 F♯5` — RH colours it with C♮ (flat-7, subdominant lean); 38–39 = bars 1b–2 figures at pitch |
| 40–42 | **E3** | solo (strings punctuate 41–42) | D→A | ends on A with the 5-6-7 pickup, again **deceptive A→F♯m** into R5 | A- and E-dominant arpeggio spin |
| 43–52 | **R5** | tutti; solo window 48–50 | D | **PAC in D, bar 52 beat 3** (bass `…G1 A1 D1`, Violin 1 `G5 F♯5 E5 D5…C♯5 D5`) | **S+C complete at pitch, H omitted** (it just sounded at 35–39): 43≡4, 44≡5, 45≡6, 46≡7 (all 1.00), 47≡8; C = 48–52 with a 2-bar solo cascade inserted (RH descends from **D6, the movement's summit**, bar 49), 51≡10 (1.00), 52≡11 |

OBSERVATION: bar 52 beats 3.5–4.5 the bass walks F♯–E–D–C♯ down to B — the A-section PAC is elided directly into part B.

### Grand part B — bars 53–122 (solo-dominated middle, the "development")

| bars | label | texture | key path | boundary cadence | material |
|---|---|---|---|---|---|
| 53–56 | **B1** | solo + one-chord-per-bar string pillars | Bm | half-close on F♯, bar 56 | **descending tetrachord bass B–A–G–F♯** (one step per bar), solo arpeggiation over each pillar (bar 53 RH: `F♯5 B4 A♯4 B4…`) |
| 57–69 | **B2** | solo (strings sparse) | Bm orbit: Bm→C♯7/E♯→F♯m→B/D♯→Em→F♯7→Bm (57–64), slide sequence (64–67), **F♯ dominant pedal 68–69** | PAC into Bm at bar 70 | bariolage rocking cell: 16th oscillation between a repeated pivot pitch and a moving line (bar 57 RH `D5 C♯5 D5 F♯5 B5 F♯5 D5…`) |
| 70–78 | **B3** | alternating 2-bar **tutti head-quotes** + 1-bar solo dominant links | Bm→A→G | each head lands its key's downbeat | **H-chain by descending fifths**: head in Bm 70–71 (minor-mode variant: `B4 D5 F♯5` hammer, bar-2-figure consequent), link on E7 (72), head in A 73–74 (74≡2 at t=+7, 1.00), link on D7 (75), head in G 76–77 (77≡2 at t=−7, 1.00), rising link 78 |
| 79–82 | **B4** | quasi-tutti (all strings ~9 notes/bar) | Bm→Am→G→(C bass) | resolves onto D (as dominant of G) at 83 | **S1 drum limb re-composed as a stepwise-descending sequence**: 79≡4 at t=−7 (D5 drums, Bm), 80≡4 at t=−9 (C5 drums, Am), 81 (B4 drums, G); bass rises a full scale-octave per bar as in the original, now with C♮ (flatward drift) |
| 83–97 | **B5** | solo; **contrabass silent bars 83, 87, 91** (LH alone carries the bass) | D(as dominant)→G (85)→E7 (87–88)→Am (89–90)→B7 (91–92)→**PAC Em bar 95 beat 1** | Em cadence bar 95 | long modulatory Fortspinnung; violins quote bar-2 fragments at 83–84 (tutti-memory); one-bar rocking modules that change harmony on the contrabass-silent downbeats |
| 98–106 | **B6** | solo 98–101, **tutti drive 102–105** | chain of dominants E7/G♯ (98) → D7/F♯ (99) → A7/C♯ (100) → G (101) → **D at 102** | **EVADED cadence bar 106**: at the would-be home PAC the bass leaves the dominant stepwise (A–G♯–F♯, bar 106) instead of falling to D | **false home reprise**: bar 102 = S2 turn-chain **at pitch**; 103–105 = C-limb climb re-harmonised as a rising-thirds drive G→Bm→D (near-full tutti, bar 104: 16/15/15/16 string notes) |
| 107–115 | **B7 — tonal far point** | solo + pads | **F♯ minor**: C♯7/E♯ (107) → F♯m (108) → Bm (109) → **C♯ dominant pedal 110–113** (LH alternates C♯–E♯–G♯ vs C♯–F♯–A over the pedal) → E♯ dim-7 (114–115: E♯–G♯–B–D) | — | dominant-pedal oscillation with registral climb: RH tops rise E♯5→F♯5→G♯5→A5→C♯6 across 110–113; Violin 1 reduced to a lone held D5 (114–115) = the diminished chord's seventh |
| 116–122 | **B8** | tutti-led 116–120 (violins 14/14 notes at 116), solo cadenza 121 | F♯m | **PAC in F♯ minor, bar 122 beat 3** (B♯°→C♯→F♯m; final chord A♮3–C♯4–F♯4 over F♯2) | **C-limb climb as F♯m variant** in the violins (116–117: `C♯5 C♯5 D5 D5 B4 B4 / C♯5 C♯5 A4 A4 B4 B4 G♯4 G♯4 A4` — the paired-note ascent shape); chromatic intensification over a B pedal 118–119 (with B♯/E♯ colour); C♯7 bar 120; unaccompanied RH sweep bar 121 (`C♯6 B5 A5 G♯5 F♯5 E♯5…` down three octaves) |

### Grand part A′ — bars 123–174 (da capo)

| bars | label | content |
|---|---|---|
| 123–173 | **A′ = literal da capo of bars 1–51** | see §4 |
| 174 | final bar | = bar 52's beats 1–3 (same cadential descent, same bass `D2 B1 G1 A1 D1`), **halting on the PAC**: final D chord struck bar 174 beat 3 and held; bar 52's post-cadential walkdown into B is omitted |

---

## 4. The da-capo question — CONFIRMED from the notes

BWV 1042/i is traditionally described as a da-capo (A–B–A) concerto movement; **the transcription confirms it literally**:

- OBSERVATION: a lag-122 similarity scan across all 174 bars finds exactly one long identity stretch: **bars 123–173 match bars 1–51 bar-for-bar** (pitch+onset Jaccard ≥ 0.82 for every bar, = 1.00 for 41 of the 51 bars). No other lag produces more than a few matching bars.
- OBSERVATION: the sub-1.00 bars differ only in (a) sustain lengths (e.g. bar 1 string chords 0.125 vs bar 123's 0.25 — articulation in the source MIDI), (b) ornament micro-timing at the 1/32 level (bar 131's trill run sits ~1/32 later than bar 9's), (c) one dropped inner held note (bar 124 vs bar 2). Zero substantive pitch differences.
- OBSERVATION: bar 174 reproduces bar 52 up to the PAC arrival at beat 3 and stops there (verified row-by-row: bass B1–G1–A1–D1 identical, then silence instead of the F♯–E–D–C♯ walkdown).
- INTERPRETATION: **A′ = a written-out, note-literal da capo of the entire 52-bar A section, with only the final bar truncated at its cadence** so the movement can end. This is a *hard* da capo: no re-composition, no re-transition, direct juxtaposition of the B-section's F♯-minor cadence (bar 122) against the D-major head (bar 123).

---

## 5. Proportions

- **Grand form: A 52 : B 70 : A′ 52 = 26 : 35 : 26 ≈ 3 : 4 : 3.** Total 174 bars.
- **Tutti : solo.** Classifying every bar (hybrid = ritornello limb carried by strings with solo figuration overlaid):
  - strict tutti: A/A′ each 26 bars (1–12, 15–16, 25–29, 43–47, 51–52) + B 17 bars (70–71, 73–74, 76–77, 79–81, 103–105, 116–120) → **69 bars (39.7%)**
  - hybrid: A/A′ each 8 bars (30–34 solo-overlaid Close, 38–39 tutti tail, 48–50 solo window inside R5) → **16 bars (9.2%)**
  - solo-led: **89 bars (51.1%)**
  - ratio strict-tutti : solo-led ≈ **0.78 : 1**; counting hybrids with the tutti ≈ **0.96 : 1** — an almost even split.
- **Ritornello economy inside A:** R bars 40 vs E bars 12 — the "episodes" of part A are short links (2, 7, 3 bars); the expansion engine is the *ritornello returning limb-wise*, not long solo spans. Part B inverts this: ~51 solo bars vs ~19 tutti bars.
- **Tonal far point:** the F♯-minor zone runs bars 107–122. Onset of the evaded home cadence: bar 106/174 = **0.61**; centre of the C♯-pedal peak (bars 110–115): ≈ **0.64**; the B-section's closing F♯m PAC: bar 122/174 = **0.70**. The far point therefore sits in the 0.61–0.70 band — golden-section placement of maximum tonal distance, with everything after it (30% of the movement) literal home-key restatement.
- Key plan by span: D (1–17) → A (18–34) → D (35–52) → Bm orbit (53–78) → G/Am/Em subdominant excursion (79–97) → false D (102–106, evaded) → F♯m (107–122) → D (123–174).

---

## 6. Grammar — the form program as decision rules (for a generative genre)

Stated so a machine could re-instantiate it with fresh material; the vocabulary items of §2 are classes, never note-strings to copy.

1. **Build R as three separable limbs** (Head / Spin / Close), each with its own cadence behaviour: H ends half-open, S drives dominant-ward through a fifths-chain, C delivers the PAC. The limbs must be individually detachable and transposable.
2. **The deceptive joint is the standard way INTO the Spin limb**: dominant harmony resolves to the mediant chord (not the tonic) to launch S1. It happens at every S entry (bars 3→4, 24→25, 42→43). A three-16th 5-6-7 pickup launches the Close limb (bars 8→9, 42→43 reuse the same joint gesture).
3. **Returns quote limbs, not the whole ritornello**, on a fixed program: first return = H only, tonic, immediately after a very short first episode (bars 15–17); second return = S+C complete in the **dominant** (25–34); a **tonic H-interjection mid-part**, solo-led and varied (35–39); final return of the part = **S+C at home pitch with H omitted** because H just sounded (43–52). Rule: never restate a limb twice in a row in the same key; the union of returns must cover the full ritornello.
4. **Episodes are short and cadence-directed** (2–7 bars in part A), derive their figuration from ritornello cells, and each ends with an audible dominant that the next R-entry answers (or deceives, rule 2).
5. **Solo/tutti may overlap**: the solo enters *under* the ritornello's codetta echo (bar 12); the soloist embroiders the Close limb while strings carry it (30–33); a 2-bar solo cascade may be inserted *inside* the final ritornello between C's first and second cells (48–50) and should carry the movement's registral climax.
6. **Part B = the development**, solo-owned, with three tutti anchors: (a) open with block-chord pillars over a stepwise-descending bass from the new (relative-minor-region) tonic to its dominant (53–56); (b) chain the Head through descending fifths with 1-bar dominant links (70–78); (c) re-compose S1 as a stepwise-descending minor sequence (79–82). Include one long senza-ripieno modulatory spin through the subdominant side (83–97).
7. **The false reprise / evaded cadence is the dramatic hinge**: drive home material (S2+C at tonic pitch, 102–105) to a full dominant, then evade by stepwise bass descent from the dominant (A–G♯–F♯, bar 106) into the far-point key.
8. **Far point = mediant minor** (F♯m for D), articulated by a dominant-pedal oscillation (tonic 6-4 vs dominant-7 over the pedal) with a multi-bar registral climb, a bare diminished-seventh suspension (114–115), a tutti Close-limb variant in the far key (116–117), one bar of unaccompanied solo sweep (121), and a PAC in the far key (122).
9. **Da capo literally**: after the far-key PAC, restate the entire part A note-for-note; truncate only the final bar at its PAC so the movement ends on the tonic arrival (52 → 174). No retransition is composed — the F♯m→D juxtaposition *is* the effect.
10. **Proportions to respect**: A:B:A ≈ 3:4:3; tutti:solo ≈ 1:1 overall; far point at 0.61–0.70 of total length; episodes inside A stay under ⅓ of A.

---

## 7. Data quirks (for anyone re-reading the file)

- Offsets in the later half of the file are rounded to 3 decimals (`0.938` vs `0.9375` earlier) — cosmetic, breaks naive exact-match comparison but not 2-decimal matching.
- Sporadic string entries are delayed ~1/32 (e.g. bar 53 Violin 1 enters at beat 2.12) and trill suffixes appear as 1/64 pairs (bar 52 LH) — source-MIDI performance timing, not notation.
- The header's `bar`/`beat` columns are per-track and inconsistent (as warned); every bar number above was computed from offsets.
- Track sums: 1267+931+968+962+2713+1552 = 8393 = header count; full coverage verified.
