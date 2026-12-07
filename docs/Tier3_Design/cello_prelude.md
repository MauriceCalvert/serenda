# Solo cello prelude: what Bach does, and the design that follows

> **SUPERSEDED 2026-09-25 by `docs/Tier3_Design/cello_prelude_passage.md`.** The cello prelude composes on
> the violin's passage engine (C1), and the design this document builds -- the model plans, the bass and top
> anchors, the woven surface, the S4d cell path -- was deleted with the weave (that design's §5.5). Two parts
> stay live: **S8.11-S8.12 remain the design record of the harmonic walk both preludes run** (the walk chain,
> its anchors and bar-line rules, the applied dominants; the free grammar is
> `data/grammars/bowed_prelude/walk_free.yaml`), and sections 1-5 remain the corpus MEASUREMENT record the
> rewrite cites. Everything else here describes code that no longer exists. R10 still binds:
> composing never reads a named Bach piece.

## 0. Status

- **2026-09-17.** Operator ruling: the first solo-strings engine target is a prelude for solo cello in the manner of
  BWV 1007-1012/1. The partita/suite assembly stays parked until one movement type passes his ear.
- **Sections 1-5 are MEASUREMENTS** (three rounds, each independently verified); **section 6 holds the operator's
  rulings**, section 7 the state of the measurement tools, **section 8 the design** and section 9 the rulings the
  design still owes. Built so far: S0-S3b, S3d, S3e, S3f, S3g, S4a and S4d (§8.9's ledger).
- **2026-09-18, the direction reset.** The operator heard S4a as *"very close to plagiarism of bwv1007"*
  and ruled twice: **R8**, the line is drawn from a shape grammar and never from one model's tiles
  (BUILT, sections 10-12.1); **R9**, the FORM is drawn from the family's bands, which retires R4 (NOT
  built). Sections 10-12 supersede §8.14's third move and the `figure.templates` half of the model
  files; everything else in section 8 stands.
- **Corpus:** `canonical.db` built 2026-09-17 (#0461: the six suites split per movement, catalogued, certify GREEN).
- **Data:** `data/mined/cello_preludes/`. It has one `provenance.json` and five files, each written by a tool in
  `tools/`:
  - `implied_harmony.yaml` (`mine_cello_prelude_harmony.py`)
  - `figures.yaml` (`mine_cello_prelude_figures.py`)
  - `register.yaml` (`mine_cello_prelude_register.py`)
  - `arc.yaml` (`mine_cello_prelude_arc.py`)
  - `strands.yaml` (`mine_cello_prelude_strands.py`)
  - `succession.yaml` (`mine_cello_prelude_succession.py`) — the figure's next move given the harmony, and scale runs
  - `chains.yaml` (`mine_cello_prelude_chains.py`) — **the hand-read root grid**, the chains, the two-chord bars, the
    chord-to-chord grammar
  - `plan.yaml` (`mine_cello_prelude_plan.py`) — the bass as a plan, the climb and retreat, the openings
  - `texture.yaml` (`mine_cello_prelude_texture.py`) — texture changes against form events, and every chord

  Every tool re-runs as `.venv\Scripts\python.exe tools\<tool>.py --db corpus\canonical.db`. `arc` and `strands`
  read `implied_harmony.yaml`, and `arc` also reads `figures.yaml`; each tool asserts the corpus stamp.
  > **Note (2026-12-07):** the miners now live in `tools/research/` (re-run as
  > `tools\research\<tool>.py`); `succession.yaml`, `texture.yaml` and their miners were deleted with the
  > weave (commit 6444376cb, 2026-09-25). The folder now holds `arc`, `census`, `chains`, `figures`,
  > `implied_harmony`, `plan`, `register` and `strands`, with `provenance.json`.
- **Method:** five measurers, then an independent verifier that re-derived 12 design-critical claims with its own
  code and about 220 hand-read bars (4 confirmed, 8 partly, 0 refuted), and a completeness critic.
- **Why not the banalyser engine:** it fixes `voice_roles` at `keyboard_2hand`. That reads a one-instrument,
  two-track cello line as two hands, a misreading rather than a refusal.

- **Round 2 (2026-09-17, 9 agents).** Repairs: the figure tool's echo/return classes and the register tool's
  open-string summary and gate claim were fixed; the strands sentence was fixed; `arc.yaml` and `strands.yaml` were
  regenerated. **The chord reader was NOT repaired: the attempt hit the way-of-working hard stop and was reverted**
  (§7). New measurements: figure succession (`succession.yaml`), harmonic chains and the chord grammar
  (`chains.yaml`), the bass/climb/opening plan (`plan.yaml`), texture against form and the chords (`texture.yaml`).
  A verifier re-derived 10 claims independently and hand-read the roots of **all 193 core bars**; a design-readiness
  critic assessed what a design can and cannot predict.

**Confidence tags** used below:
- **[HAND]** confirmed by independent hand reading of the notes. **The roots of every core bar are now hand-read**
  (twice, by two agents, agreeing bar for bar on chains and two-chord bars except 1009 bar 81);
- **[MEAS]** reproduced by independent code;
- **[READER]** rests on the chord reader. **Round 2 measured it on a fresh 72-bar core hold-out: 0.63 strict, 0.67
  on roots** — not the 0.82/0.88 round 1 reported from easier bars. Its main error is a spurious seventh, and it has
  no sus4 or cadential 6-4. **Chord quality, inversion and seventh counts are therefore NOT design-grade**; roots are,
  because they are hand-read;
- **[WEAK]** small n or threshold-dependent.

All bar numbers are 1-based. Positions are (bar − 1) / bars.

## 1. The slice and the family

| BWV | Key, metre, bars | Note value | Verdict |
|---|---|---|---|
| 1007 | G major 4/4, 42 | 16ths | **core** |
| 1008 | D minor 3/4, 63 | 16ths | **core** for the arc and the harmony; it has no figure unit (a free melodic line), so do not take figure vocabulary from it |
| 1009 | C major 3/4, 88 | 16ths | **core** |
| 1012 | D major 12/8, 104 | 8ths | its **key plan** matches the core arc. Its texture does not: written for a five-string cello (reaches G5), with echo bar pairs throughout |
| 1010 | E♭ major 4/4, 91 | 8ths | **a second type**: a rounded arc whose bars 1-6 return at bar 82, no dominant-pedal block, and a highest note that is no climax |
| 1011 | C minor 4/4 (1-26), then 3/8 (27-223) | mixed | **out**: a French-overture introduction plus a fugue |

**The core is n = 3 (1007, 1008, 1009).** Design from the three pieces one by one, not from averages. The violin
Preludio (BWV 1006/1) was measured as a comparator and resembles the cello family on most measures.

## 2. Facts that hold across the core

### 2.1 Texture: one line
- **Each prelude is ONE merged line [MEAS].** The source's second MIDI track is not a voice. It carries, depending on
  the passage:
  - unison doublings (1007 5 notes, 1012 58 notes, which are real unison double stops),
  - the moving line against a repeated open-string note (1007 bars 33-36),
  - whole stretches of the line (1009 bars 82-88),
  - lower notes of chords.
- **One note value throughout [MEAS].** Sixteenths make up 0.95-0.99 of the core's notes. Disruptions come late:
  chords, silences, 32nd-note trills.
- **Silences [MEAS].** Silence occurs only around late chords: 1008 bar 48 (0.76), 1009 bars 78/80/81 (0.88-0.91).
  1007 has no silence anywhere; its bar 22 is a dotted-eighth D4, not a rest. The MIDI gate times follow the written
  values (gate ≈ 0.95 of the value), so gate-based silence readings are notation-faithful.

### 2.2 Harmonic clock: one chord per bar
- **One chord per bar [HAND].**

  | Prelude | Share of one-chord bars (hand) | Bars hand-read |
  |---|---|---|
  | 1007 | 0.91 | 32 |
  | 1008 | 0.89-0.91 | 35 |
  | 1009 | 0.98-1.00 | 52 |
  | 1010 | 1.00 | 30 |
  | 1012 | 0.75-0.78 | 72 |

  In 1012, when the chord changes inside the bar, it changes at the half bar.
- **The keyboard preludes the engine was mined from change much faster.** Their one-chord share is 0.13-0.23 in 4/4
  and 0.48 in 3/4. **The engine's half-bar clock (prelude B3) is wrong for this target.**
- **The two-chord bars, hand-read in full [HAND].** 1007: bars 25, 26, 30 (the interior V7-I region, 0.57-0.69).
  1008: bars 10, 22, 26-29 (in bars 26-29 beat 3 is the applied dominant of the next bar's chord, with downbeats
  rising by thirds). 1009: **bar 81 only** (I then V4-3, inside the closing tonic pedal). They sit in restated
  material (6 of 9) and at tonicisations, and — outside 1009 bar 81 — never in the pedal block or the close.
- **Chords rarely carry over the bar line in the core [READER]:** 0.07-0.18 of bar lines, against 0.39 in 1010 and
  0.32 in 1012, where echo bars hold a chord for two bars.
- **Root motion: the falling fifth leads** [HAND]: 1007 18-19 of ~30 links, 1009 bars 4-42 0.47.
- **Chains of four or more chords, hand-read [HAND] — they are a feature of 1008 and 1009, NOT of 1007:**

  | Prelude | Bars in chains | The chains |
  |---|---|---|
  | 1007 | 0 of 42 | falling fifths never run more than 2 links; they come in cells of rising step + fifth down + fifth down (bars 9-14, 16-21) |
  | 1008 | 13 of 63 | 5-9, 10-13, 23-26, all falling fifths |
  | 1009 | 29 of 88 | 9-13, 47-56, 62-65, 66-69 (falling fifths) and 71-76 (rising step) |

  **Three chain types, told apart by the bass:** over a held pedal with the figure re-fitted (1009 47-56); with the
  bass on the root (1008 5-9, 1009 71-76); with the bass moving by step in two-chord legs (1009 62-65, 66-69). Half
  of the chains end on a graded cadence.
- **The core's one fully verified passage is 1009 bars 47-56** [HAND, independently reproduced to the unit]: a
  10-chord falling-fifth chain over the re-struck G2, a seventh on every other chord, each prepared and resolving
  down by step; the figure re-fitted (19 re-fits, 7 new shapes, 1 exact against the next chord; 23 of 24 re-fits
  against the chord two on). **Caveat:** in bars 47, 49, 51 and 53 the chord's third is never sounded. The chain is
  real as a *two-bar sequence over a pedal*; the seventh-chord labels are inference.
- **Chord-to-chord grammar on hand roots, family pooled [HAND]:**
  - major regions (98 transitions): V→I 24/27, II→V 14/18, VI→II 6/8, III→VI 5/8, VII→III 3/3; I goes to II 10, V 8, IV 6;
  - minor regions (70): V→I 20/25, IV→V 6/7, II→V 5/7; I goes to V 10, IV 6, II 3.
- **Degree share of chord time by phase** [HAND roots, READER phases]: opening I .52 V .32; excursion V .34 I .30;
  home stretch V .37 I .28 II .19; pedal block V .48 I .23 II .15; close I .65 V .21.
- **Chord vocabulary is NOT design-grade.** Sevenths, inversions and applied-dominant counts come from the reader,
  whose main error class is exactly a spurious seventh (§0). Quality must be re-measured on the hand roots (§5, M-A).

### 2.3 Key plan: leave early, come home early, no remote goal [READER; boundaries ±1-3 bars]
- **Key paths:**
  - 1007: I-V-ii-I
  - 1008: i-III-iv-v-iv-i
  - 1009: I-V-vi-I
  - 1012: I-V-ii-vi-IV-I
- **First departure** at 0.05-0.10. In major the first region is V (three of four majors; 1010 goes to IV).
- **Only close keys.** Every established region is within one accidental of home. There is **no late, remote far
  point**; the most remote region comes at 0.08-0.29.
- **Final return home** at 0.29 (1007), 0.41 (1008), 0.32 (1009), 0.59 (1012). The rest of the piece stays at home
  and on its dominant. In 1007, 16 of the 30 chord spans in bars 19-41 are V, V7 or V/V: after the return, "home"
  means a long stretch of dominant harmony.
  - **Correction (round 2, [HAND]):** 1008 is not home from 0.41 onwards. Bars 49-54 (0.76-0.84) are a G minor (iv)
    region — bar 49 has F♯ and E♭, bar 52 is D7♭9, bar 53 G minor, bar 54 C♯°7 resolving to i at bar 55. The key
    reader and the round-1 text both missed it. So a late excursion to iv, just before the close, is in the family.
- **Cadences are sparse.** Graded home cadences before the close: 1007 one, 1008 three, 1009 two. An interior tonic
  cadence at 0.43-0.62 is **not** a family rule (2 of 6).

### 2.4 The dominant-pedal block and the highest note [MEAS, HAND]
- **Every core prelude, and 1012, builds a block on the home dominant.** Its bass is **re-struck** (never held) for
  4-17 bars while the harmony changes above it (3-13 chords):

  | Prelude | Block | Start | Notes |
  |---|---|---|---|
  | 1007 | D3, bars 37-41 | 0.86 | a chromatic climb E3→G4 over bars 37-39, 16 notes, lands on the highest note |
  | 1008 | A3, bars 43-46 | 0.67 | the bass is struck on beat 2, not the downbeat |
  | 1009 | G2, bars 45-61 | 0.50 | a 10-chord falling-fifth chain runs above it, bars 47-56 |
  | 1012 | A3, bars 68-74 | 0.64 | |
  | 1010 | none | — | |

- **The piece's highest note sits inside that block in all four:** 1007 G4 bar 39 (on a cadential 6-4, G4 B3 D3 over
  the D3 pedal [HAND]), 1008 G4 bar 44, 1009 G4 bar 48, 1012 G5 bar 73.
- The start of the block ranges from 0.50 to 0.86. **Place the high point by the block, not by a fraction of the
  piece.**
- It is a clear, isolated high point only in 1007 and 1012 [MEAS]: outside the climb, the next highest bar is 4-5
  semitones below the apex there, but only 2 in 1008 and 1009.
- **A sequence can run on top of a pedal** (1009 bars 47-56). A plan that makes "pedal" and "sequence" separate
  devices cannot express this.
- **1008 separates two jobs the others merge [HAND].** Its high-note block is A3 bars 43-46 (0.67); its pre-close
  dominant is A2 bars 59-62 (0.92), four whole-bar three-note chords. 1007 merges both into D3 bars 37-41; 1009
  closes over a tonic pedal instead.
- **The climb to the high note is built three different ways** — one instance each, so these are examples, not a
  distribution [HAND]:
  - **1007:** a chromatic line of 16 step links (15 semitones) from D3/E3 up to G4 over bars 37-39, alternating with
    the D3 pedal, starting at the pedal's first strike. The piece then ends on the apex: no retreat.
  - **1008:** the bass leaps G♯2→A3 into the block, then 6 step links over A3 reach G4; the retreat is a stepwise
    one-bar sequence, G4 F4 E4 D4 over bars 44-47, the same contour each bar.
  - **1009:** a rising two-bar-leg sequence over bars 37-44 (per-leg highs C4 D4 E4 F4) lifts the line 12 semitones;
    the apex G4 at bar 48 is then leapt to from B3; the retreat descends the falling-fifth chain (bar highs G4 F4 E4
    D4 at bars 48, 50, 52, 54).
- **High bars cluster, and the descent is gradual:** after a bar in the top decile the next bar is lower in 16 of 23
  cases (baseline 0.40 across all bar pairs, 0.92 under random bar order) [MEAS].

### 2.5 Openings and closes
- **Openings [HAND]. Each is built differently, and each departs at bar 6-8 (0.08-0.12):**
  - **1007:** 5 bars over the G2 pedal (I, IV, a rootless V7, I, vi), one figure shape re-fitted per bar; departs
    through an applied V6/5 of V at bar 6 (C♯3), cadence in D at bar 7.
  - **1008:** 4 bars, no pedal, a new figure every bar (i, then a rootless V7♭9 in diminished-seventh form across
    bars 2-3, then i); departs by pivot (VI at bar 5, C7 at bar 6); no chord outside the key before bar 14; first
    cadence in F at bar 13.
  - **1009:** 7 bars of scales (I I V7 I V7 I I), bar 5 restating bar 3 an octave higher; departs through an applied
    V4/2 of V at bar 8 into a descending two-bar-leg sequence whose bass steps C3 B2 A2 G2 over bars 7-13; cadence in
    G at bar 13.
  - So the opening pedal is optional; the departure by applied dominant at bar 6-8 is not.
- **Closes [HAND].**

  | Prelude | Close |
  |---|---|
  | 1007 | the dominant block runs to bar 41, then a final chord G2+B3+G4 held for the whole bar |
  | 1008 | block chords over an A2 dominant bass, bars 59-62, then D2+A2+F3+D4 |
  | 1009 | chords and silences at bars 77-81; a new C2 tonic pedal with chords, bars 81-85; a 32nd-note B3-C4 trill in bar 86; a scale down in bar 87; then C2+G2+E3+C4 |
  | 1010 | bars 1-6 return |
  | 1012 | bars 1-6 return |

- **The last sound is a 3- or 4-note tonic chord in all core preludes** (and in 1010). The engine's cello allows 2
  simultaneous notes.
- **The final chord is the root-position tonic with its root doubled two octaves above the bass** [MEAS]: 1007
  G2 B3 G4 (16, 24 semitones above the bass; no fifth), 1008 D2 A2 F3 D4 (7, 15, 24), 1009 C2 G2 E3 C4 (7, 16, 24),
  1010 E♭2 B♭2 G3 E♭4 (7, 16, 24). 1007 and 1008 hold it a whole bar. 1012 has no final chord: it plays the same
  spacing as a broken arpeggio and ends on a single held D4.
- **Chords are placed by position, not by form event** [MEAS]: the family has 18 real chords, 17 of them on beat 1,
  and 13 of the 18 sit in the last 8 bars. The first chord of each piece comes at 0.746 (1008 bar 48), 0.864 (1009
  bar 77) and 0.976 (1007 bar 42). So the texture break runs from 0.75 rather than 0.87.
- **The MIDI cannot tell a rolled chord from a block chord** [MEAS]: every co-onset group sits on one tick, no onset
  comes within a 32nd of a chord, and every velocity is 127. How a chord is realised is a rendering decision, not a
  corpus fact.

### 2.6 The bass and the upper line inside the single line [MEAS; function shares READER]
These are statistics per chord window (the lowest and highest note of a window), never per-note voice labels.
CLAUDE.md refuses corpus voice separation.

- **The bass is struck, never held.**
  - Struck 1.2-2.2 times a bar in the core.
  - Usually on **slot 0 of the figure window**:
    - 1007: slot 0 of the first half bar in 25 of 42 bars, of the second in 19;
    - 1009: slot 0 of beat 1 in 44 of 88 bars; beat 3 splits between slot 0 (30) and slot 3 (29);
    - 1008: slot 0 of beat 1 in 38 of 63 bars.
- **The bass is the chord root** about 0.4 of the time: 1007 0.39-0.42 by hand, 1009 0.62 in bars 4-42 but lower over
  the pedal. It is the fifth about 0.2 of the time.
- **The bass falls more often than it rises** in 1007 and 1009, and a falling step is its most common move. In 1008
  up and down are balanced.
- **At PLAN level the bass does not walk** [MEAS]: taking one lowest note per bar, a move keeps the previous move's
  direction at chance (1007 0.41 of 17, 1008 0.49 of 41, 1009 0.56 of 45), and repeats are the largest class. It is a
  series of re-struck pedals joined by leaps. The exceptions are real but local: stepwise runs lead INTO a closing
  pedal (1008 bars 54-59 C♯2 up to A2; 1009 bars 76-81 G2 down to C2), and 1009's last quarter genuinely walks.
- **Pedals are entered by step and left by leap** [MEAS; the exits are definition-sensitive]. Three exits are the
  same device [HAND]: a tritone to the third of an applied dominant in first inversion — 1007 G2→C♯3 (A7, bar 6),
  1008 D3→G♯2 (E7, bar 23), 1009 G2→C♯3 (A7, bar 62).
- **Cadence basses are not one formula** [READER cadences]: of 18 graded cadences, 5→1 occurs 3 times and those are
  the three strong ones; 7→1 occurs 6 times (5 of them in 1008).
- **Slot 0 of the figure window is a chord tone** in 0.89-0.94 of windows.
  - Non-chord tones sit on weak subdivisions and are passing (0.48-0.69) or neighbour notes.
  - In 1007's 8-note cell the weakest slots are 3 (0.49 chord tones) and 6 (0.65).
- **The line carries real voice-leading.**
  - An implied seventh resolves down by step **in the same register** in the next window: 0.84 (1007), 0.94 (1008),
    0.90 (1009). The same step an octave away scores 0.26-0.39.
  - Leading tones rise to the tonic in register: 1007 0.91 against 0.45, 1009 0.94 against 0.39.
  - Parallel perfect intervals between the window's bass and top occur at chance: neither avoided nor sought.

### 2.7 Figures: re-fitted to each chord, not repeated [MEAS]
- **The figure unit.**
  - 1007: 8 sixteenths per half bar; the exact period covers 0.38 of bars.
  - 1009: 4 sixteenths per beat; covers 0.24.
  - 1008: none (0.03).
  - No run of one exact figure is longer than 2-3 tiles.
- **Adjacent tiles** (exact repeat / same shape re-fitted / new shape):

  | Prelude | Repeat | Re-fitted | New shape | Pairs |
  |---|---|---|---|---|
  | 1007 | 16 | 17 | 50 | 83 |
  | 1008 | 0 | 6 | 53 | 62 |
  | 1009 | 46 | 52 | 165 | 263 |

- **A re-fit keeps the rhythm and the profile and moves some slots, mostly by step.**
- **Round 2 split "re-fit" into two different operations** [MEAS]:
  - **Voice-leading re-fit, when the root changes** (mostly over a held bass): the moved notes go by step (1007
    39/43, 1009 30/34, 1008 10/12) and land on a chord tone of the new chord (33/43, 34/34, 9/12), usually the
    nearest; the bass slot holds (1007 5/7, 1009 12/16). Whole-figure transposition is almost absent (1/7, 0/16, 0/3).
  - **Revoicing under the same root:** the notes move by step in only 12/33 (1007) and 23/58 (1009). This is
    re-spelling the same chord, not voice-leading.
- **The rule the design can rest on** [MEAS]: **an exact repeat never crosses a root change** — 0 of 35 (1007), 0 of
  63 (1008), 1 of 78 (1009, and that one is a transposed restatement). Under one chord the preludes differ: 1007
  repeats its half bar literally (16 repeats, all untransposed, never across a bar line); 1009 repeats its beat
  (40 of 41 same-chord repeats untransposed); 1008 barely repeats at all.
- **When the root changes and the bass does NOT hold, the next tile is a new shape** (1007 23/25, 1008 59/62, 1009
  56/61). The figure is kept and re-fitted mainly when the root changes over a held bass — which in the core happens
  in about three passages (1007 bars 1-4 and their return at 16-18, 1007 37-38, 1009 45-61).
- **Scale runs are joins** [MEAS]: a falling run that crosses into the next figure window ends on that window's
  lowest note (1007 8/8, 1008 33/35, 1009 13/25, against a 0.17-0.27 baseline), and a run reaching the next chord
  lands on its first note (7/8, 14/24, 10/11). In 1009 rising runs end on the window's top note (23/23).
- **No prelude keeps one figure class.** The engine's arpeggio/alternation boundary splits the same broken-chord
  figure, so treat arpeggio and alternation as one "leaping" family. Its share of bars: 1007 0.48, 1008 0.32,
  1009 0.43; scales fill most of the rest.
- **Strict melodic sequences are short and few:** 1007 bars 29-30, three legs; 1009 several legs of 2-4.
- **Returns.** 1007 bar 18 = bar 3 (its only identical pair). 1009 bar 87 = bar 1. 1008 has none.

### 2.8 Register and instrument [MEAS]
- **Compass:** C2 (C♯2 in 1008) to G4. The median pitch is F3-F♯3 and does not drift. The shape lives in the
  extremes.
- **Span inside a half bar (4/4) or a bar (3/4):** median 12-15 semitones.
- **Open-string pitches** (C2, G2, D3, A3) are 0.22-0.33 of notes.
  - Pedals of 4 or more bars mostly fall on open strings.
  - That follows from the scale degree: tonic and dominant are open strings in G, C and D. The key picks the pedal and
    the open string follows (1008's A2 and 1010's D2 pedals are not open).
- **Bariolage** (a repeated open string against the line) is short: 1007 A3 bars 31-37, an upper pedal on II.
- **Multi-stops are rare before the close:** 0.2-2% of onsets (1009 bars 77-88 are the exception).
- **Against the engine's cello** (`data/instruments/cello.yaml`: MIDI 36-74, 2 simultaneous notes):
  - The core compass fits.
  - Every final chord (3-4 notes) does not.
  - 1012 needs a fifth string (20 notes above 74).
- **The MIDI records sounding pitch,** including 1011's scordatura.
- **`data/instruments/cello.yaml` carries a string-reach model** (`reach.method: strings`, the four strings,
  `max_position`, `finger_reach`, `combinable` pairs, `max_simultaneous: 2`). Its vetoes are inert today (nothing
  outside `src/playability` calls them). Under R2 it stays inert: the idiom is copied as style, not enforced as
  geometry. *(Note 2026-12-07: the geometry is now live engine-wide -- `ActuatorReach.can_hold` judges a
  `strings` actuator by `playability_string_geometry.multistop_reachable`, reached through
  `playability_body_reach.body_can_hold`, and `mix/mix_string_ring.py` reads it for the ring.)*

### 2.9 Texture against form [MEAS, WEAK]
- **Texture changes do NOT reliably mark form events.** Pooled over the three preludes, 32 of 121 texture changes
  fall exactly on a major event against 24.9 expected (p 0.006), but the effect comes mostly from the close: with the
  last 8 bars removed it is 27 of 101 against 21.5 (p 0.097), and against the full event set (one event every two
  bars) there is nothing. 1008 shows no alignment at all.
- **What does move at an event is the FIGURE, on the event's bar line:** figure-family changes against the full event
  set, 40 of 77 exact against 34.7 expected (p 0.023). A design may change the figure at a key change, a cadence or a
  pedal-block bar line; it may not treat every texture change as an event.
- **Chords, silences, rhythm breaks and octave leaps are placed by position in the piece** (the last eighth), not by
  form event (p 0.63-0.98).
- **The dominant-pedal block is leaping in 23 of 26 bars** (1007 5/5, 1009 16/17, 1008 2/4), against an even mix in
  spin phases. Openings differ per piece (1007 leaping, 1009 stepwise, 1008 mixed).

### 2.10 What the chord is made of, and what the figure does with it (round 3)

Measured on the hand roots, independently reproduced to the unit.

- **The chord is rarely complete, and the missing member is the fifth** [MEAS]. 79 of 176 spans (0.449) are incomplete:
  the fifth never sounds in 50, the root in 24, the third in 13. A complete triad reaches the span's first figure
  window in only 54 of 136 (0.397). **Requiring the triad inside the opening figure would not reproduce Bach.**
- **A seventh sounds in 146 of 176 spans (0.83) but carries weight in 87 (0.494)** [MEAS]. A line that arpeggiates
  its degrees touches the seventh nearly everywhere, which is exactly why a presence-based reader hears sevenths
  everywhere (§7). **A chord member must be gated on weight, never on presence.**
- **The figure opens on the THIRD, not the root** [MEAS]. Across spans, the third is struck first at slot 0 in 84 of
  169 (0.497) against the root's 49 of 167 (0.293). At tile resolution, after a root change with a moving bass the
  arriving tile opens on the third in 67 of 134 (0.50).
- **The lowest note is the root only 0.46 of the time** (third 0.18, fifth 0.19, **seventh 0.10**, non-chord 0.07).
- **Over a pedal the root may be one weak note in the bar** [HAND]: 1009 bars 50, 52, 54 strike their root once, at
  slot 6 of 12, at 0.077 of the bar's weight; bars 47, 49, 51, 53 sound no third at all. This independently refutes
  the "the root must be supported" rule whose attempt the hard stop reverted (§7).
- **In-bar chord changes happen on beat 3** [HAND]: 9 of 193 core bars (0.047) — 1007 bars 25, 26, 30 and 1008 bars
  10, 26-29 — plus 1008 bar 22 (beats 2 and 3) and 1009 bar 81 (beat 2). In 4/4 beat 3 is the half bar; in 3/4 it is
  the last beat, an upbeat applied dominant, not a half-bar split.
- **Sevenths: 54 of 87 prepared, 76 of 87 resolve down in register** [MEAS].

**How a figure moves from tile to tile** [MEAS, verified on a stricter independent definition]:

- **The slot-to-chord-member map is never kept across a re-fit: 0 of 81** (0 of 89 under the verifier's stricter
  definition), against 66 of 69 exact repeats. **The figure keeps its shape in PITCH space while the harmony turns
  over underneath it.** A design must not model a re-fit as transposing the figure onto the new chord's members.
- **The change is drawable as a graded distance**, not a three-way class: exact repeat 0.03, re-fit 0.36, new shape
  0.79 of the maximum, on both tile sizes (1007's 8-slot half bar, 1009's 4-slot beat).
- **Neither the bar line nor the harmony makes the change bigger** [MEAS, negative]: the distance is the same at a bar
  line as inside the bar, and the same under a root change as under one chord. The bar line decides *where* a change
  is placed, not *how big* it is.
- **The tile seam falls while the interior is balanced** [MEAS]: interior intervals 851 down / 901 up (0.486 down,
  the sum of the three preludes' leaves); seams **312 down / 184 up / 9 repeat** of the 505 seams read (0.63 down).
  The verifier counts 315 / 188 because its tiling also reads the 8 seams that span a silent tile; the mined file's
  figures are the ones promoted to `data/grammars/cello_prelude/line_seam.yaml` (deleted with the weave,
  2026-09-25).
- **The seam's SIZE is set by the bass** [MEAS]: median absolute seam interval 3 semitones under the same root, 2
  when the root changes and the bass moves with it, **9 when the bass holds a pedal** (landing on the tile's lowest
  note 23 of 34). When a pedal holds, the tile leaps back to its anchor.
- **Over a pedal the tile resets to the anchor, and which end of the tile the pedal occupies decides the direction**
  [HAND]: 1009 bars 45-61, **51 seams, 50 down**, median 11, 49 landing on the tile's lowest note (the G2 opens each
  tile); 1007 bars 37-41, **10 seams, 9 up**, median 8, 6 landing on the highest (the D3 ends each tile). The same
  device, mirrored. (These are `shape.yaml`'s counts, as promoted into the model files; earlier drafts of this
  paragraph were one seam short in each. `shape.yaml` and the model files were deleted with the weave,
  2026-09-25.)
- **1009's pedal chain has an exactly periodic two-bar figure grammar** [HAND]: bars 47/49/51/53 are ABB' and bars
  48/50/52/54-58/60 are AA'A. A bar line inside a bass pedal makes one shape hold for the whole bar in all three
  preludes.

### 2.11 What a single-line checker must allow (round 3)

- **Accented dissonance is Bach's, not an error** [MEAS]: 92 of 2318 notes (0.040) are non-chord tones on a downbeat,
  half bar or beat; 16 of 193 bars carry one on the downbeat; the ceiling is **4 in one bar**. In 1009 the accented
  dissonance IS the re-struck pedal under a changing chord (19 of 35); in 1007 it is the chromatic climb and the 4-3
  suspension alternating with the D3 pedal.
- **The textbook leaning note never occurs**: 0 of 2318 notes are approached by leap and left by step. The same shape
  unaccented occurs 63 times, almost always on the last sixteenth of a beat. Anticipations: 0.
- **"Every non-chord tone has a stepwise neighbour" is false** — the reader forces it to 1.00; the truth is
  0.881-0.961, and **17.4% of dissonances are left by leap** (escape 33, leapt both sides 64).
- **No figure slot always carries a chord tone**: slot 0 of the figure window is a chord tone 0.833-0.882. A rule
  "the figure opens on a chord tone" would refuse 71 of 553 windows. At span level it is 165 of 176 (0.938), and 9 of
  the 11 misses are the re-struck pedal.
- **Implied sevenths and leading tones do resolve**: 76 of 87 sevenths resolve down in register, and only **1 of 87**
  is genuinely unresolved; 59 of 63 leading tones rise in register, 1 genuinely unresolved. **The doc's earlier "9
  unresolved sevenths" was a reader artefact** — 4 were root errors, 2 resolve inside the next hand span, 1 is
  retained as a chord tone, 1 has the same root next, 1 waits a span.

### 2.12 The style laws R2 asks for (round 3)

- **The open-string OCTAVE is NOT preferred once pitch class and register are fixed** [MEAS, refuted]. Pooled, 607 of
  1280 notes of class C/D/G/A sound at the open octave against 568.8 expected from the octaves available in the bar's
  own band (ratio 1.07); BWV 1008 is 0.97, below chance. The semitone control settles it: G♯3 (0.844) beats A3
  (0.774), D♯3 (0.742) beats D3 (0.654). Only G2 beats both its neighbours.
- **What is real is a ROLE law** [MEAS]: the share of open-class notes at the open octave is 0.85/0.52/0.67 in the
  bass role against 0.45/0.36/0.20 in the top. Of C notes in the top role, **0 of 86 are C2**; of G notes in the top,
  2 of 62 are G2; A3 takes 64 of 67 A notes in the top. **Seat a window's bass on D3, then G2/A3; never put C2 or G2
  on top; A3 is free anywhere.**
- **Pedal tones sit on open strings**, and that is where the whole G2 effect lives: every pedal D is D3 (27/27), 66 of
  70 pedal A are A3, 66 of 96 pedal G are G2 — and 66 of the family's 116 G2 notes are pedal notes.
- **The leap leaves slot 0 of the tile** [MEAS]: the share of intervals above a fifth is 0.333 at tile slot 0 against
  0.085-0.171 for the other slots (1007 and 1009; 1008, which has no unit, shows no peak). Anchor the leap to the
  tile start, not to every beat.
- **Step sizes to draw from, per figure family** [MEAS]: leaping (n 1173) median 5, p75 8, p90 10, max 17, 0.254 above
  a fifth; stepwise (n 725) median 2, p90 4, 0.061; mixed (n 366) median 2, p75 4, p90 8.
- **The jump off the bass is family-graded**: leaping median +7, mixed +4, stepwise +2 — but stepwise keeps a long
  tail (p90 +10, max +22: scales that open with a leap off the floor). The leap off the bass is independent of the
  family of the rest of the tile.

### 2.13 The engine's checker refuses all three Bach preludes (round 3)

> **Note (2026-12-07):** this is the 2026-09-17 checker. The committed calibration is now
> `tests/analysis/checker_bowed_preludes_test.py` (`cello_prelude_passage.md` S7.8), on today's corpus:
> BWV 1007/1 raises nothing, 1008/1 one `bar_shape_repeat` warning, and 1009/1 six `literal_repeat` errors
> (bars 21, 62, 64, 66, 68, 70) and one `unseated_repeat` warning.

- **`check_piece` returns 16 / 16 / 49 faults on BWV 1007 / 1008 / 1009, nearly all ERRORS** [MEAS on a constructed
  plan]. E010 would call every one of them unfit for audition. Only three kinds fire: `unwarranted_chromatic` (72),
  `literal_repeat` (8), `bar_shape_repeat` (1).
- **Ten of the sixteen fault kinds cannot fire on one voice** [HAND, from the source]: eight walk voice PAIRS, so
  `_all_voice_pairs([0])` is empty (parallels, unprepared dissonance, exposed seconds, masked resolution, crossing,
  unison, cross relation); two run but are scoped out by the monophonic exemptions (`chord_not_stated`,
  `unrooted_arrival`). **A single line is unfalsifiable on harmony and counterpoint today.**
- **`literal_repeat` is an error and Bach trips it 8 times** [MEAS, verified]: 1007 bars 31-33 (the bariolage cell,
  3 copies) and 1009 bars 21-23, 45-47, 62, 64, 66, 68, 70 (a beat repeated three times inside a 3/4 bar). What
  spares the rest is the two-pitch oscillation exemption.
- **Most of `unwarranted_chromatic` is the missing chord quality**, not a style conflict: 111 faults on a root-only
  grid fall to 27 when a root whose next root lies a fifth below is read as a dominant seventh. Two residual classes
  are real and cello-specific: the alternation hides the resolution (the chromatic check reads only the adjacent
  note, and 1007's climb alternates with the D3 pedal), and a chromatic held longer than the figural cap.
- **Re-enabling the two exempted harmony rules would also refuse Bach**: 9 of 176 spans never sound their root (all
  rootless dominants), and 12 of 18 graded cadence onsets do not sound the root either.

## 3. Earlier claims this measurement refutes

These were 2026-09-16 readings from raw MIDI with crude methods; do not design on them.

- "One figure class per prelude": **refuted** (§2.7).
- "A dominant pedal starting at 0.51-0.74": **refuted as a window.** The block starts at 0.50/0.67/0.86/0.64 and is
  absent in 1010; anchor to the block (§2.4).
- "A tonic-pedal close from about 0.9 in five of six": **refuted.** Only 1009 writes a new closing tonic pedal. In
  1010 and 1012 it is the opening coming back, and 1007/1008 close from the dominant block.
- "An interior tonic arrival at 0.43-0.62": **refuted** as a family rule (2 of 6).
- "1007's only rest at bar 22": **refuted** (a held D4; 1007 never falls silent).
- "1007 bars 1-4 read I IV vii°7 I": **partly.** Bar 3 is F♯-C with a B neighbour over the G pedal, a rootless V7;
  no diminished seventh sounds.
- "1007 chromatic climb G3-F♯4 in bars 37-38": **corrected** to E3→G4 over bars 37-39.

**Round 2 also moved these round-1 statements** (the doc above now carries the corrected form):
- Chains "1009 0.28, 1007 0.10, 1008 0" [READER] → hand: 1007 **none**, 1008 13/63, 1009 29/88 (§2.2).
- "1008 stays home after 0.41" → it has a late iv region at bars 49-54 (§2.3).
- "One dominant block per prelude" → 1008 separates the high-note block (0.67) from the pre-close dominant (0.92) (§2.4).
- "1009 has no two-chord bar" → bar 81 is one, inside the closing tonic pedal (§2.2).
- The chord reader's accuracy: 0.82/0.88 → **0.63 strict / 0.67 roots** on a fresh core hold-out (§0, §7).
- "A late texture break at 0.87-0.95" → from 0.746 (§2.5).

## 4. Against the engine today

From the 2026-09-17 inventory. Each fact above that the engine cannot express. (S1, 2026-09-18, closed four of
them: `voice_count: 1` is admitted, the `cello` consort exists, a solo staff reads its clef from its register,
and `cello.yaml` carries `gm_program`. The rest stand until their stage, §8.9.) *(Note 2026-12-07: this is
the engine of 2026-09-17. The cello prelude now composes on the `solo_line` Form's passage engine
(`data/genres/cello_prelude.yaml`, `line_engine: passage`); `cello_prelude_passage.md` holds its current state.)*

- **One line.** A one-voice piece is refused at resolve (`voice_count` 2-4). Every prelude realiser is a two-voice
  keyboard texture. The `D.solo` block and the retired rondo `tacet` companion drop a voice after planning, which is
  the bolted-on route the operator rejects ("N-voice native, not bolted on").
- **The bar clock.** `prelude.yaml` runs the half-bar clock (B3). The break events (swell, migration, seam) are defined
  on two streams, and the register frame is a keyboard pair.
- **The dominant-pedal block carrying the high point, and sequences over a pedal.** The device walk's `D.pedal` has a
  median of 2 bars and never carries the apex.
- **Implied voice-leading in one line.** The checker's harmony checks (`chord_not_stated`, `unrooted_arrival`) skip a
  single voice, so the harmonic plan would be unfalsifiable.
- **3-4-note final chords.** `cello.yaml` allows 2 simultaneous notes. There is no `cello` consort,
  `engrave_solo` is treble-only, and `cello.yaml` has no `gm_program`.

## 5. Where the design stands, and what is still missing

**After round 3 the table below is closed**, except where it names a ruling. M-A closed (b), (d) and the harmony half
of (g) (§2.10); M-B/C/D closed (c) (§2.10); M-E/F closed the checker bounds (§2.11); M-G/H closed (e)'s style law
(§2.12); M-I calibrated the checker and found it refuses Bach (§2.13); R4 settles (a). **The design in §8 is written
from these.** The round-2 table is kept below for the record.

**The design-readiness verdict after round 2** (critic, with the verifier's checks):

| Design decision | Predictable on paper? | Blocked by |
|---|---|---|
| (a) The plan: length, key plan, phases, pedal block, high note, close | **Per piece only.** Every device has n = 1 per prelude, and the block lengths (5/42, 4/63, 17/88 bars) do not scale with length | Not a measurement. **A ruling:** copy one named prelude's plan per composition, or recombine devices on no evidence |
| (b) The harmonic walk per bar | **Roots yes** (hand-read grid, the grammar in §2.2); **quality, inversion and which chord notes sound, no** | M-A |
| (c) The line realiser: which figure next | **No.** Two rules hold (§2.7), but the majority outcome "new shape" is not something a generator can draw | M-B, M-C, M-D |
| (d) The implied bass and upper line | **Partly** (§2.6 resolutions are robust) | M-A (bass degree against hand roots), M-E |
| (e) Register | **Envelope per piece yes; a style law no** | M-G, M-H (R2's own requirement) |
| (f) Chords and the close | **Yes** (§2.5) | Nothing from the corpus; rendering of a rolled chord is a render decision |
| (g) What a checker verifies on one line | **No.** No single-line harmony test has been calibrated on Bach, and §2.6's slot figures are partly built into the reader | M-A, M-E, M-F, M-I |

**The measurements still owed**, each reusing the data already mined:

- **M-A: a chord census on the HAND roots.** For every hand-read chord: which members sound (root, third, fifth,
  seventh) and in which slot each is first struck; the lowest note's degree against the hand root; flags for sus4,
  cadential 6-4 and rootless chords; the beat of any in-bar change. Unblocks (b), (d) and (g), and replaces every
  [READER] quality number.
- **M-B: how new a "new shape" is** — the share that keeps the contour, the family, or the slot-to-chord-member map.
- **M-C: tile patterns inside the bar** (1007 half-bar pairs AA / AA' / AB; 1009 beat triples), split by whether the
  bar line carries a chord change or a pedal.
- **M-D: tile seam intervals** — last note of a tile to first note of the next, by context; every tile id excludes
  the seam today.
- **M-E: the unresolved cases** — hand-class the 9 unresolved sevenths and 3 unresolved leading tones.
- **M-F: a non-chord-tone census free of the reader's legality filter** (accented dissonance, notes left by leap,
  escape tones, per slot).
- **M-G: open-string octave choice** — for pitch classes C, G, D and A, the share at the open-string octave against
  the other octaves available in the same register.
- **M-H: leap and span per figure slot and family** — R2 names this as the style model, and no report gives it.
- **M-I: checker calibration** — run the engine's single-voice checker kinds over the three Bach lines and count what
  fires. Needs the engine, not composing.

**Not testable from this corpus:** tempo, bowing and slurs, dynamics, which string played a note.

## 6. Rulings (operator, 2026-09-17)

- **R1, the family: BWV 1007, 1008, 1009.** 1012's arc counts as a fourth example of the shape only; its 12/8
  echo texture and five-string range are not copied. 1010 (the rounded type) and 1011 are out.
- **R2, the instrument idiom is modelled as STYLE.** Measure and reproduce Bach's habits (leap and span per figure
  slot, open-string use, chord placement). No string, position or stretch model; this keeps the 2026-08-31 excision of
  physical leap limits.
- **R3, Bach's rolled chords are allowed.** The cello may sound a rolled 3-4-note chord where Bach puts one (the
  close, a few cadences), and stays at 2 simultaneous notes everywhere else.
- **R4, one prelude per piece.** Each composition follows ONE named prelude's plan — its proportions, its climb, its
  close — in a new key with new figures. What varies between pieces is the key, the figure material and the harmony,
  never the architecture. The devices are not recombined: with n = 3 and one instance of each device per piece, there
  is no evidence that a mixed architecture works.

## 7. The measurement tools: state after round 2

**Fixed (round 2):**
- **`figures`:** echoes and returns are now classed LITERAL / OCTAVE / NEAR instead of all being called "literal".
- **`register`:** the open-string pedal summary is computed from its own table, and the false "gates are uniform"
  warning is replaced by the measured gate ratios (about 0.95 of the written value — the gates are notation-faithful,
  so gate-based silence readings stand).
- **`strands`:** the closing-tonic-run sentence now states the rule it uses.

**NOT fixed — the chord reader, and this is the standing limit on the harmonic layer.** The repair attempt
(root-support for sevenths, plus a half-bar split rule) raised every stored hand set but lowered accuracy on a fresh
72-bar core hold-out, so the **way-of-working hard stop fired and the change was reverted byte for byte**. What the
attempt bought:

- The reader's real accuracy on hard core bars: **45/72 strict, 48/72 on roots** (1007 4/12, 1008 14/23, 1009 27/37).
  Seven of 1007's eight misses fall in bars 26-40, around the dominant-pedal block.
- The error class has two mechanisms: the seventh a third below wins on score even when the triad explains the bar,
  and in other bars the triad cannot explain it at all because the leapt note fails the legality test.
- "Fewest chords wins" cannot be separated by a score margin: in 1007 bar 25, Bm7 scores 0.82 against D 0.81 plus
  G 0.80.
- A veto keyed on "the root is unsupported" breaks exactly the passages that matter — over a bass pedal the root
  always sits on a weak slot, which damaged 1009 bars 49, 51 and 53 inside the verified chain.

**Consequence for the design:** the harmonic layer is designed from the **hand-read root grid** (`chains.yaml`), not
from the reader's labels. Chord quality comes from M-A. Only about 17 core bars remain unread, so a further reader
repair cannot be validated on fresh family bars; validate on 1010, 1012 or 1006, or leave the reader as it is.

## 8. The design

Written from sections 2 and 6. Everything here is additive: the existing keyboard prelude path
(`data/genres/prelude.yaml`, the device-schedule Form, the break plan) is untouched, because its clock, its
two-stream events and its keyboard register frame are all measured wrong for this music (§2.2, §2.9).

### 8.1 The one idea

**A cello prelude is ONE line that states a chord per bar over a planned bass, and re-hears its own figure as the
harmony turns underneath it.**

The measurements decide the representation, and they refuse both routes the engine offers today:

- It is **not** two or three voices merged. Across 81 re-fits the figure never once keeps its slot-to-chord-member
  map (§2.10): Bach keeps the shape in pitch space and lets the harmonic reading of each slot change. A projection
  of planned voices onto one bow would keep the map, because that is what a voice is.
- It is **not** a two-voice texture with a voice dropped (the `D.solo` route the operator has rejected before).
  The bass here is a planned strand — re-struck pedals joined by leaps, entered by step, left by a tritone into an
  applied dominant (§2.6) — not a companion that happens to be silent.

So the piece is planned in three layers and realised as one voice:

1. **The plan** — which model prelude, its phases and proportions, the key plan, the pedal block, the high note, the
   close.
2. **The walk** — one chord per bar over a planned bass anchor per window.
3. **The line** — one tile per figure window, drawn as a graded distance from the tile before it, re-fitted rather
   than transposed, with the bass anchoring slot 0 and the seam carrying the leap.

Implied polyphony is a **constraint on the line**, never an object: a sounded seventh resolves down by step in the
same register, a leading tone rises in register (§2.11). Those are checks, not voices.
*(**SUPERSEDED at S3e, §13**, on the operator's question of 2026-09-18. The paragraph above it stands -- a strand is
still never a planned voice projected onto the figure's slots, which §2.10 refutes -- but the UPPER strand becomes an
object exactly as the bass anchor is one: a pitch per bar the line must reach. The measured reason is §13.1: the
lower strand is planned and behaves like Bach's, the upper strand is not and does not.)*

### 8.2 Layer 1: the plan (R4 — one model per piece)

- `data/models/cello_prelude/{bwv1007,bwv1008,bwv1009}.yaml`, authored from §2 and citing the mined data: bar count,
  metre, phase order with bar spans, the opening device, the departure bar, the key itinerary as degrees, the pedal
  block (degree, length, which end of the tile the pedal occupies), the climb method, the close.
- A piece **draws a model, then a key**; it does not recombine devices across models. Per model, what is drawn is the
  key, the figure material and the harmonic detail inside each phase.
- Length is the model's own (42 / 63 / 88 bars): block lengths do not scale with length (5 / 4 / 17), so scaling has
  no measured basis.
- The key plan per model: depart at 0.05-0.12 through an applied dominant, one or two close regions (within one
  accidental), home by 0.29-0.41, and — on the 1008 model — a late iv at 0.76-0.84 (§2.3).

### 8.3 Layer 2: the walk and the bass

- **Clock: one chord per bar.** An in-bar change is drawn only on beat 3, only near a cadence or in restated
  material, at about 1 bar in 20 (§2.10). The half-bar clock is not used.
- **Degrees** are drawn from the grammar in §2.2 (V→I 24/27 in major, 20/25 in minor; II→V 14/18; I to II, V, IV).
  Chains of four or more falling fifths belong to the 1008 and 1009 models only; the 1007 model gets cells of at most
  two links. *(Revised at S3a, §8.11: the model's chains and period-2 sequences are held at its bars as link classes,
  and the free bars are drawn from the grammar measured OUTSIDE them, conditioned on the architecture's anchors.)*
- **Chord members are planned by weight, not presence** (§2.10): the fifth may be absent (it is in 50 of 176 spans),
  the root may be absent in a rootless dominant, and the third is the member that carries the identity.
- **The bass is a plan of anchors**: one anchor per chord window, re-struck 1.2-2.2 times a bar, root under about
  half the windows. Pedals are runs of one anchor under a changing chord; they are entered by step and left by leap,
  with the tritone-to-an-applied-dominant exit available as a device (§2.6). The anchor seats on an open string by
  the role law (§2.12): D3 first, then G2 and A3; C2 and G2 never in the top role. *(Revised at S3d, §8.13: at a
  fixed register the open octave is chance (§2.12), so the role law is a law of register per role — the anchors
  live in Bach's own bass band, C2-A3, whatever the key — and the open string is a law of the pedal BLOCKS, which
  sit on it 5 times of 5 in the major models.)*

### 8.4 Layer 3: the line

Per figure window (half bar in 4/4, beat in 3/4):

- **Draw a distance, not a class** (§2.10): 0.03 exact repeat, 0.36 re-fit, 0.79 new shape, on the same scale for
  both tile sizes. The bar line decides where a change falls, not how big it is.
- **Hard rule: an exact repeat never crosses a root change** (0 of 176 pairs, one transposed exception).
- **Over a held bass with a root change, re-fit**: keep the rhythm and profile, move some slots by step onto chord
  tones of the new chord, and let the slot roles turn over (do not re-map members).
- **The tile opens on the third about half the time** after a root change with a moving bass; slot 0 carries a chord
  tone about 0.85 of the time, never always.
- **The seam carries the leap**: it falls in 0.63 of cases, and its size is set by the bass — median 2-3 semitones
  when the bass moves, **9 when a pedal holds**, landing back on the tile's anchor. Which end of the tile the pedal
  occupies decides whether the seam leaps down to it or up away from it (§2.10).
- **Leaps leave slot 0** (0.33 of intervals above a fifth there, against 0.09-0.17 elsewhere), and their size is drawn
  per family: leaping median 5 (p90 10), mixed 2 (p90 8), stepwise 2 (p90 4). The jump off the bass is drawn
  separately: +7 leaping, +4 mixed, +2 stepwise with a long tail (§2.12).
- **Scale runs are joins**: a falling run ends on the next window's lowest note; a run that reaches the next chord
  lands on its first note.

### 8.5 The close, and the chords

- Chords are placed **by position, not by form event**: the first chord falls at 0.75-0.98, and 13 of 18 chords sit
  in the last 8 bars (§2.5, §2.9).
- The final sonority is the **root-position tonic with its root doubled two octaves above the bass** (7, 16, 24
  semitones; 1007 omits the fifth), rolled per R3.
- The close follows the model: the dominant block running into the final chord (1007), block chords over a dominant
  bass (1008), or a new tonic pedal with chords, a trill and a scale (1009).

### 8.6 The checker (E010 is unreachable today)

The engine's checker **refuses all three Bach preludes** (§2.13), so the current gate would refuse a correct cello
prelude. Three changes, each falsifiable and each shipping the fixture it must reject:

1. **Scope the two repetition errors to the texture.** A beat repeated three times inside one bar is Bach's ordinary
   3/4 cello writing (1009 does it in 7 bars); a bariolage cell stated three times is the device itself. The
   repetition law must count repeats **across** bars for a one-line piece, not within one.
2. **Let the chromatic check see through an alternation.** `piece_checker_chromatic` reads only the adjacent note, so
   a chromatic line alternating with a pedal (1007 bars 37-39) never finds its resolution. It must look past the
   alternating anchor. This is a defect for any alternating texture, not only for cello.
3. **Add the single-line harmony checks that replace the ten dead pair checks**, calibrated so Bach passes:
   - a sounded seventh resolves down by step — **with pitch-class tolerance (an octave away counts) and a two-span
     delay window**. The strict form ("down by step, same register, within one span") fails Bach 11 times of 87; only
     the tolerant form reaches the 1-of-87 figure;
   - a leading tone rises — same tolerance (63 sounded, 4 unresolved in register, 1 genuinely);
   - the span states its root, **exempting the rootless dominant**;
   - accented dissonance capped per bar;
   - the figure-window's slot 0 carries a chord tone as a **band** (0.83-0.88), never as a hard rule.

   A calibration test runs these checks over Bach's three lines from the corpus and fails if any of them refuses him.

**Three calibration questions S5 must settle before writing these checks** (the S0 seam map found them; each is a
choice the mined data does not make for us):

- **Which "states its root" reading.** Three numbers exist for the same claim: 9 spans (the census's attack reading,
  doc §2.13), 12 (the checker's `_sounding`, which admits a note sustained into the slot) and 24 (the census's
  presence reading, §2.10). The check cannot be calibrated until one reading is chosen; the attack reading is the one
  the rest of this document uses.
- **The accented-dissonance cap has no margin and a circular source.** Bach's ceiling is exactly 4 in a bar, so a cap
  of 4 passes him with nothing to spare; and the mined figure reads each span's chord members *from the notes*, while
  a checker reads the *planned* chord. The cap must be re-derived against a planned grid, or stated as a warning.
- **The repetition scoping needs two mechanisms, not one.** "Count repeats across bars, not within one" spares all ten
  of BWV 1009's `literal_repeat` errors (a 4-event cell × 3 = exactly one 3/4 bar) but NOT BWV 1007 bars 31-33, where
  an 8-event half-bar cell × 3 spans 1.5 bars. The bariolage needs its own exemption, alongside the within-bar one.
  **Built 2026-09-23, the bariolage half only** (violin V1 step 3, `violin_prelude.md` S11.8; D019): P1
  (`checker/repetition_pedal.py`) exempts, in a one-voice bowed line, a literal run whose open string sits on
  one fixed onset of every beat over a chain of at least three whole bars, when the run itself holds fewer than
  two whole bars. On the built checker it clears 1007 bars 31-33 (open A3) and 1009 bars 45-47 (open G2), and
  nothing else in the family; the within-bar mechanism is NOT built, so 1009's other six (bars 21-23, 62, 64,
  66, 68, 70) still fire. The same step made the repeat-run law (#0491) read the notes with chords intact, so
  1008 bars 59-62 -- four chords over the stopped A2 -- no longer read as a stopped four-run.
  `data/mined/cello_preludes/checker_calibration.yaml` still records 1007 bar 31 and 1009 bar 45 as
  `literal_repeat` errors, and it is **OWED A RE-MINE BY THIS CAMPAIGN** *(superseded 2026-09-25: the record
  is now the committed test `tests/analysis/checker_bowed_preludes_test.py`, `cello_prelude_passage.md` §7.8,
  and the file goes with its miner at the rewrite's flip)*, carried as documented drift
  (violin V1 decision (i), 2026-09-23, under the operator's delegation; `violin_prelude.md` S11.8,
  S11.13). Its miner refuses because `chains.yaml` and `arc.yaml` carry the 2026-09-17 corpus stamp;
  re-mining those moves this Form's generator inputs (their leaves are promoted verbatim into
  `data/grammars/cello_prelude/`, R7), which is an ear-gated change of this campaign's, not the
  violin's; the file already predates #0491, W4 (`beat_octaves`, the vocabulary partition) and
  `final_sonority`; and the pending Stage-0 DB swap (`violin_prelude.md` S5.7) changes the cello
  sources from 2 actuators to 1, so a re-mine before it would be redone. **Re-mine the whole
  `cello_preludes` chain after the swap, then the calibration**; the miner's call site already passes
  the cello's open strings (`_repeat_margin_rows`), so that re-mine carries P1. The chain is already
  mixed -- `strands.yaml` was re-mined on the 2026-09-21 DB at `df2703ed4` (#0491) while the grammar
  is promoted from 2026-09-17, so `cello_prelude_grammar_test`'s
  `check_every_cited_mine_carries_the_promoted_corpus_stamp` is red on master (`data/mined/_readme.md`);
  the same re-mine and re-promotion closes it.
- **The chromatic fix reaches at most 11 of the 27 residual faults.** The other 15 are wrong-quality slots in a
  *constructed* plan, not a checker defect. The calibration test must run against the engine's own planned quality,
  never a grid built to make the test pass.

### 8.7 Instrument, consort, engraving, render

- `cello.yaml`: add `gm_program` 42 (**done at S1**), and the rolled-chord allowance of R3 (up to 4 notes at the close and at a
  cadence, 2 elsewhere). The string-reach model stays **inert** under R2 — the idiom is copied as style (§2.12), not
  enforced as geometry.
- A `cello` consort with one voice (**done at S1**), and its temperament certificate (owed, S6).
- `engrave_solo` gains a bass-clef staff. **Done at S1:** a solo staff reads its clef from the part's own register
  (`output/staff_clef.py`), so a cello line engraves in bass clef.
- Render through the VPO cello patch with `--target vpo`; the rolled chord needs a bowed-roll setting, which today
  exists only for the pianoteq target. (A record: the cello is the Philharmonia patch since 2026-09-28, and
  `--target` and `vpo` were retired 2026-09-29 -- the cello's dialect is its mix's, `target: philharmonia`.)

### 8.8 What the goal requires that this design does not address

- **The minor mode has no measured line grammar.** 1008 is the only minor model and it has no figure unit at all, so
  a minor piece would follow its plan with a figure vocabulary drawn from the major preludes. Ruling owed (§9).
- **Variety between pieces is thin by construction.** With R4, two pieces on the same model differ only in key, figure
  material and harmonic detail. Whether that is enough is an ear question.
- **Bowing, slurs, dynamics and tempo are not in the corpus** and cannot be designed from it; they are render
  decisions.
- **n = 3.** Every device is one instance per model: the design copies three pieces' architecture faithfully and
  claims nothing about a fourth architecture.
- **Nothing here predicts that the result is good music.** The measurements bound what is Bach-like; the operator's
  ear is the only oracle (E008).

### 8.9 Build stages, each with its gate

- **S0 — promote the grammar. DONE 2026-09-18.** `data/grammars/cello_prelude/` holds 348 sourced entries carrying
  982 promoted numbers across six files (walk, walk_degrees, line, line_seam, style, style_open_strings), and
  `data/models/cello_prelude/{bwv1007,bwv1009}.yaml` hold the two major models' architecture (ruling R5).
  `tests/analysis/cello_prelude_{grammar,model}_test.py` re-open the mined file each entry cites and fail on any
  disagreement, on a rounded value, on a bare number outside an entry, and on a model whose phases do not tile its
  piece. No engine change.
- **S1 — one voice end to end. DONE 2026-09-18.** `voice_count: 1` is admitted at resolve (the one hard refusal on
  this path); the `solo_line` Form is registered with its bar geometry; `data/genres/cello_prelude.yaml` and the
  `cello` consort exist; `cello.yaml` gains `gm_program: 42`; a solo staff now reads its clef from the part's
  own register (`output/staff_clef.py`), so a cello line engraves in bass clef instead of on permanent ledger lines.
  The model draws ONE model plan per piece and walks its roots through the promoted degree grammar; the FIGURE is a
  skeleton until S4.
  **Gate met:** seed 1000 composes 42 bars, 168 notes, **0 errors**, 3 warnings — `monotone_pitch_field` (the
  skeleton walk is diatonic; applied dominants arrive at S3) and two `bar_shape_repeat` (the skeleton keeps one
  contour while the line sits low; the graded distance of S4 replaces it). 137 targeted tests pass, lawcheck is
  clean, and the `.mid` sounds a cello.
- **S2 — the plan layer. DONE 2026-09-18.** Model file to phases, key plan, pedal runs, apex and close placement,
  carried as `FormalPlan.model_plan`; the model's metre governs through the new `pinned_metre` hook (§8.10).
  **Gate met:** both models' plan traces equal the prediction line for line (seed 1000 on 1007 in C, seed 1001 on
  1009 in F, 3/4). The compose surfaced a latent S1 skeleton loop (1001 bars 49-60, one `literal_repeat` error),
  left for S4's line by design (§8.10 Outcome).
- **S3 — the walk.** Bar clock, degree grammar, chains per model, beat-3 in-bar changes, and the bass anchor per
  chord window seated by the role law (§8.3; S2 plans only the model's pedal RUNS). Gate: the realised degree and
  root-motion distributions sit inside Bach's bands. **S3a (the walk of roots) DONE 2026-09-18** (§8.11): Bach's free
  grammar conditioned on the model's anchors and devices, gate met on both models. **S3b (the applied dominants)
  DONE 2026-09-18** (§8.12). **S3d (the bass anchors) DONE 2026-09-18** (§8.13): one anchor per bar on the grid,
  the move tied to the member it reaches; gate met on both models at the second design, after the first failed on
  1009's falling steps. **S3c (the beat-3 changes) is moved after S4**: it concerns the 1007 model alone (three bars
  of Bach's 42, none in 1009), and the line reads its chords per figure window, so a half-bar change lands in it
  without any change to S4. Next: S4, which plans the chord's seventh where the line sounds it; the bass then gains
  the seventh (the 4/2), and the run into 1009's closing pedal follows once the vocabulary holds V7 and the
  diminished seventh on V (§8.13, Owed).
- **S4 — the line.** Tiles, graded distance, re-fit, seam and leap rules, pedal anchor reset. Gate: error-clean
  surface — including seed 1001's bars 6-8 and 81-88, where the skeleton turns a held chord into identical bars
  (§8.11) — and the style statistics (§2.12) of the output inside Bach's bands. **S4a (the line itself) DONE
  2026-09-18** (§8.14, §8.15): one tile per figure window, the move drawn from the model's own counts and the tile
  seated on its bar's bass, the whole chain by conditioned sampling. Gate met on both models. The 1007 model
  composes 0 errors (seed 1000); the 1009 model trips only `literal_repeat`, four times — the beat repeated three
  times inside a 3/4 bar that §2.13 measured on Bach's own 1009 in seven bars — so **S5 lands before S4's
  error-clean gate is judged**, exactly as §8.14 says. Owed: S4b, S4c.
  **S4d (the cell grammar) DONE 2026-09-18** (sections 10-12.1), under operator ruling **R8**: S4a's
  third move drew the MODEL's own tiles, and the operator read the result as BWV 1007 transposed. The
  line now draws a SHAPE -- a rhythm and a contour -- from the family's pooled vocabulary at the one
  grain all three preludes share (the notated beat) and realises it into pitches by the family's own
  habits, so no Bach tile is copied. Gate met on both models over 200 draws; four of five confirming
  seeds compose error-clean and warning-clean, the fifth tripping only the `literal_repeat` class S5
  scopes. `solo_line_new_shape` and `solo_line_reach` are superseded and deleted.
  **S3e (the top anchors) DONE 2026-09-18** (section 13): the upper strand becomes an object, one
  planned roof per bar the line must REACH, so the walk hands the line a BAND and not a bound (the roof
  became one per FIGURE WINDOW at S3i, section 19). S4b is
  wired as a consequence of it, not as a stage. **S3f (the bass clock) DONE 2026-09-18/19** (section 14):
  the anchor sounds at the head of a figure window and nowhere else, and the piece ends ON it -- the
  first time a listener reported two strands in this Form. **S3g (the clock's COUNT) DONE 2026-09-19**
  (section 14.7, closing #0487): the piece's last figure window always carries, because `_final` requires
  the piece's last note to BE the anchor; and how many of a FREE bar's windows carry is drawn from the
  model's own `strikes_free` histogram rather than from the mis-derived `restated` share. Free-bar strikes
  per bar fall onto Bach's (1009 2.62 -> 1.75 against his 1.538; 1007 2.06 -> 1.78 against his 2.0) with
  the period intact, refusals over seeds 1000-1014 fall from 5 to 1, and **seed 1013 is the first
  error-clean piece the 1009 model has produced**. Owed by S3g: the exact PEDAL clock over-strikes on
  1009 (3.14 against his 2.194) and its ruling is the operator's (S14.7.8).
- **S5 — the checker.** The three changes of §8.6 with their must-reject fixtures and the Bach calibration
  test. Now also owes the style law of #0491: three identical ADJACENT notes inside one cell is a shape
  Bach wrote three times in 598 cells, and the line draws it two to four times as often. [2026-09-23:
  W4 (`fingerprints_w4_octaves.md`) touched `checker/` and `constants_piece.py` first, under the
  build-now ruling; this stage rebases over it. Any kind it adds registers in `PIECE_FAULT_KINDS` AND
  exactly one severity tier in the same commit, or `constants_piece.py`'s tier-partition assert fails
  at import. `beat_octaves` needs two voices, so it is silent on the solo line.]
- **S6 — chords, close, render, and the ear.** Rolled chords, the VPO render, then seeds delivered for the operator's
  ear (the only acceptance gate). **S6a (the stated close) DONE 2026-09-19** (section 16): the last bar
  is ONE event -- the model's own final chord, on the downbeat, held a whole bar -- where it had been
  four more semiquavers of figuration, which was the fault two blind readers put FIRST on both
  error-clean pieces. The chord was promoted and traced long before and never emitted. Owed by S6a: the
  upper strand's ARRIVAL at that chord, which is Bach's habit in 2 of 2 but cannot be built until the
  apex and the final chord stand in his relation -- his chord tops out 0 to 8 semitones below his apex,
  ours twelve (S16.4). Still unbuilt in S6: the close REGION (Bob: 1009's has no dominant chord in its
  last seven bars) and the render/ear leg.

### 8.10 S2, the plan layer: design and prediction (2026-09-18)

**What S2 builds.** The drawn model becomes the piece's plan, in the drawn key, and nothing else changes:

- **Model, then key, then metre.** The model is drawn per seed among the models of the piece's mode (R5 leaves
  only major ones; a minor piece refuses, naming R5). The key is the resolver's usual draw. The **metre is the
  model's** (1009 composes in 3/4): a new Form hook, `pinned_metre`, lets a Form that follows a model state its
  metre at resolve time, before tempo reads it; every other Form returns None and keeps its palette draw.
- **The key journey is the model's regions**, bar for bar: `journey_labels` returns the region degrees (1007
  `I V ii I`, 1009 `I V vi I`), so the brief's key path is the model's itinerary in the drawn key, and `plan_spine`
  places each key at its region's first bar. Nothing is jittered or rescaled.
- **One figuration span per phase, split where a key region changes inside it** (a span's key is constant by
  contract): 11 spans on 1007, 13 on 1009.
- **The model plan is carried whole** — arch, phases, regions, pedal runs with the dominant block, apex and climb,
  close window and final spacing — as a typed `ModelPlan` on `FormalPlan.model_plan`, so S3, S4 and S6 read it
  instead of re-drawing (A005). Pitches are carried as the model's own MIDI plus the pitch class in the drawn key;
  the seat (octave) is S3's role-law decision, not the plan's.
- **Pedal runs are plan data, not `FigurationSpec.pedal_degree`.** That field defaults to 1 on every span, so it
  cannot mark a span as holding a pedal (`harmonic_planner_dominant.py` says so), and its readers are other Forms'
  renderers.
- **The walk is S1's, unchanged:** one draw over the whole piece from the major-region grammar, sliced per span, each
  degree read in its bar's key. The harmony therefore changes only by where the keys fall. S3 replaces the walk.
- **The trace states the plan** (`L1 Model …` lines: model and transposition, arch, phases, keys, pedals, block,
  apex and climb, close; `L1 Spans`), which is what the gate reads.

**Prediction for the confirming compose** (seeds 1000 and 1001; the draws are pure functions of the seed):

- **Seed 1000 → BWV 1007 in C** (the model's G up 5), 4/4, 42 bars. Journey `C-G-Dm-C`, key journey
  `C@1 G@5 Dm@11 C@13`. Pedals: I=C 1-5 block, VI=A 8-9, V=G 10-11, I=C 16-18 block, IV=F 21-22 static, V=G 25-26,
  V=G 32-34 static, V=G 37-41 block (the dominant block, pedal at the tile's END, holding the apex). Apex C at bars
  39, 40, 42; climb `chromatic_line_over_the_pedal` from bar 37, +9 in 2 bars. Close bars 35-42, final chord bar 42
  at +16 +24 over the tonic. Spans 1-4 C, 5 G, 6-9 G, 10 G, 11-12 Dm, 13-15 C, then 16-18, 19-24, 25-30, 31-36,
  37-42 in C. The degree sequence is S1's, bar for bar; bars 5-10 are read in G and 11-12 in D minor.
- **Seed 1001 → BWV 1009 in F** (the model's C up 5), **3/4**, 88 bars. Journey `F-C-Dm-F`, key journey
  `F@1 C@8 Dm@14 F@29`. Pedals: I=F 7-8, VII=E 9-10, VI=D 11-12, III=A 22-24 block, VI=D 27-28, VII=E 29-30 static,
  I=F 31-32, I=F 34-35, V=C 45-61 block (the dominant block, pedal at the tile's START, holding the apex), III=A
  68-69, I=F 81-85 block. Apex C at bar 48; climb `rising_sequence_then_a_leap` from bar 37, +12 in 11 bars. Close
  bars 81-88, final chord bar 88 at +7 +16 +24. Spans 1-6 F, 7 F, 8-12 C, 13 C, 14-21 Dm, 22-28 Dm, 29-30 F, then
  31-36, 37-44, 45-61, 62-67, 68-80, 81-88 in F.
- **Both: 0 errors.** Every skeleton note is diatonic to its bar's key and inside its bar, so neither the chromatic
  warrant nor the span boundary can fire. `monotone_pitch_field` stays a warning (1000 sounds 9 pitch classes: C
  major plus F♯ and B♭; 1001 sounds 8: F major plus B♮); `bar_shape_repeat` warnings may come and go with the
  skeleton's contour, which S4 replaces.

**Outcome (one confirming compose, `output\s2_confirm` in the worktree).** **The plan layer is exactly as predicted
on both seeds**: every `L1 Model` line, the journey, the key journey, the 11 and 13 spans, and the per-bar harmony
(S1's degrees bar for bar, read in G at bars 5-10 and D minor at 11-12 on 1000; in C at 8-13 and D minor at 14-28 on
1001). Seed 1000 met the rest too: 0 errors, 9 pitch classes, one `bar_shape_repeat`. **Seed 1001 did not, and both
misses are mine, not the plan's:**

- **It sounds 9 pitch classes, not 8: a C♯ on every V in D minor** (bars 14, 17, 21, 25). The speller raises the
  leading tone of an arpeggiated minor dominant (`grid_harmony_spelling.spell_lines`), so my "every skeleton note is
  diatonic" held for the skeleton's raw pitches but not for the spelled ones. Correct harmony, warranted by the slot;
  nothing to change.
- **One ERROR, `literal_repeat`: bars 49-60 loop a 3-bar cell four times.** S1's walk drew ii-V-I four times running
  there (ii→V is 14 of 18 in the grammar, V→I 24 of 27, I→ii 10 of 27), and the skeleton figure is a pure function
  of degree, key and a direction that locks into the walk's own period — in 3/4 every 3-note triad sits low and
  rises — so a looping walk is a looping surface, note for note. **This is latent in S1, not made by S2:** S1 drew
  the same model and walk for seed 1001 (in 4/4), and its gate composed only seed 1000. It is **not patched** here:
  a skeleton that alternates or re-seats to dodge the checker is a knob turned to make a fault go away (the method's
  hard stop). The real line removes the mechanism: S4 draws each tile as a graded distance from the last and an
  exact repeat never crosses a root change (§8.4), and **S4's gate must show seed 1001 bars 49-60 error-clean.**

The C♯ miss and the loop were read off the outputs, not found by re-running; there was no second compose. No Bob or
Chaz checkpoint: the line is still a skeleton, with no music to judge.

### 8.11 S3, the walk: what the measurement adds, and the design (2026-09-18)

> **Note (2026-12-07), what of this section runs today.** The walk chain is `solo_line_walk` (the sampler,
> `_RUN_CAP = 2`), `solo_line_walk_anchors` (the anchors) and `solo_line_walk_rules` (the bar-line rules),
> reading a `WalkPlan` (`common/domain_walk_plan.py`) that the passage engine's frame supplies
> (`solo_line_frame_walk`); the free grammar is `data/grammars/bowed_prelude/walk_free.yaml`. The anchors
> that run are the tonic at bar 1 and the final bar, the final cadence, V under a static pedal and at the
> dominant block's first bar, a changing-harmony pedal run opening on a chord that holds the pedal, the
> pivot at a region's first bar, the block's and close's own degrees, a V->I in every region, and the line
> engine's `admits`. Three parts of the design below left with the model plans (commit 6444376cb,
> 2026-09-25): the model's devices held as class patterns at its bars (`chains.hand`, `sequences`; the walk
> now places no chain), the apex-bar anchor, and `walk_degrees.yaml` with the model files.

**Three facts §8.3 did not use,** all on the hand grid read at each bar's downbeat:

- **Most of the harmony is schemata, not free succession** [HAND, `chains.yaml` `hand_reading.chains` and
  `period_2_runs`]. Besides the chains, the grid carries *period-2 runs* — a two-chord cell restated at a constant
  step: falling fifth + rising step, V→I pairs climbing by step (1007 bars 9-14 and 16-21; 1009 bars 12-20, 57-63,
  68-73); rising fifth + falling fifth, the I-V oscillation (1009 bars 1-6); falling step + falling fifth (1009
  25-31); falling fifth + falling third in legs rising by step, the climb (1009 36-45). With the chains they carry
  about a third of 1007's chord changes and about two thirds of 1009's. §8.3's walk ("degrees drawn from the
  grammar") reproduces the link statistics and none of this order — the operator's standing steer is gestures,
  not statistics.
- **The architecture's harmonic anchors hold on both models' grids** [HAND]: every static pedal sits under a held V
  (3 of 3); every pedal run with changing harmony opens on a chord whose triad holds the pedal (16 of 16); every
  region's first root is diatonic in both the key it leaves and the key it enters — a pivot (6 of 6); every region
  contains a V→I in its own key (8 of 8); the dominant block opens on V and the apex bar's chord holds the apex's
  pitch class (2 of 2 each); the piece reaches the arch's close by V→I — V on the bar before the close, I on its
  first bar (1007 bars 41-42, 1009 bars 80-81); and the block and the close keep to the degrees the model's own
  block and close use (1007: block V and I, close I; 1009: close I, III and IV), which the grid's downbeats obey bar
  for bar.
- **A held chord is a prolongation of I or V** [HAND]: of the 18 downbeat bar lines where the chord does not change,
  16 hold I or V (one holds ii, one is the 1009 bar 13-14 pivot on G). A hold is a property of the degree, not a
  coin per bar.

And one defect in the S0 grammar, fixed: `walk_degrees.yaml`'s `root_motion` had promoted the M2 reader's link
classes (`parts.<bwv>.link_classes`) under `basis: hand`; it now carries the hand reading (1007: 30 links, falling
fifth 0.600; 1009: 74 links, 0.541), which is what §2.2 states.

**The walk (S3a) — the design that follows.** One chord per bar, drawn as a Markov chain over degrees CONDITIONED on
the architecture: exact conditioned sampling (backward messages over the bars, then a forward draw), so every anchor
holds and every free bar follows Bach's grammar as far as the anchors let it.

- **Grammar: the FREE moves and holds** — Bach's downbeat bar lines outside the static pedals and the devices, by
  mode and leaving degree: where the chord went and how often it stayed (a new census statistic, promoted to
  `walk_free.yaml`). Not the span transition table in `walk_degrees.yaml`: that counts the chains' and sequences'
  own links too, and the devices already sound theirs at the model's bars, so drawing free bars from it would
  sound the falling fifths twice. The free table is less fifth-bound (falling fifth 16 of 36 free moves in major,
  against 59 of 98 in the span table) and keeps the falling steps and thirds Bach's free bars use.
- **The model's devices at the model's bars, as class patterns, never as roots.** Each hand chain and period-2 run of
  the model constrains the LINKS inside it — the class of each root change, and a hold where Bach holds — so its
  degrees follow from its first root, which is drawn under the anchors. The devices are promoted into the model
  files (`chains.hand` and `sequences`).
- **Anchors:** bar 1 and the final bar on I; the FINAL CADENCE (V on the bar before the arch's close, I on its first
  bar); a static pedal held on V; a changing-harmony pedal run opening on a chord whose triad holds the pedal; the
  dominant block opening on V; the apex bar's chord holding the apex; the block and the close keeping to the
  model's own degrees there (`phase_degrees`, promoted into the model files); a V→I inside every region; a region's
  first chord a pivot, reached by the key it leaves.
- **Why the last two anchors were added before the confirming compose:** the first gate run passed, but working out
  the walk seed 1000 would draw showed the 1007 block walking V III I I I with no cadence into the final bar (41 I
  held into 42), and seed 1001's closing tonic pedal carrying five bars of V. The averages were inside Bach's bands;
  the ending was not his. Both anchors are his, 2 of 2.
- **No run of one link class past two links outside the model's devices** (a chain is four or more chords; 1007 has
  none, so a 1007 piece has none).

What varies between two pieces on one model: every free bar and the first root of every device (within its anchors),
then at S3b-S3d the chord qualities, the beat-3 changes and the bass. What does not: the keys, the pedals, where the
devices fall and their classes, the block, the apex bar and the close.

**The rest of S3, each its own step and gate:** S3b chord quality by weight (the applied dominant on a root that
falls a fifth: §2.13 measured that this one reading takes the chromatic faults on a root grid from 111 to 27); S3c
the beat-3 in-bar changes (the 1007 model's three); S3d the bass anchor per chord window, seated by the role law.

**Gate (S3a):** the sampler asserts every anchor and device on every draw (tested with fixtures it must refuse), and
Bach's own downbeat grid must be a draw it can make (every root admitted, every link allowed, positive weight). Over
200 draws per model, the pooled share of each link class and of each downbeat degree sits inside Bach's own share
for that model widened to two standard errors at his own count (a Wilson interval, so a share of 0 keeps a band).
**Retired 2026-09-25** (`cello_prelude_passage.md` S7.10, the rewrite's commit 3): the per-model bands and the
Bach-grid checks went with the model plans, and the per-model downbeat grid left `walk_free.yaml` with them. The
walk's tests now walk the passage engine's frame plans (`tests/solo_line_walk_test.py`, which also holds the
degree-numbering check), and the S3b gate (S8.12) pools its draws over them.

**Prediction for the measuring run** (1007 in C, 1009 in F; worked on paper from the free table's stationary
distribution — I 0.35, V 0.37, II 0.17, III 0.06, IV 0.04, VI 0.02 — plus each model's forced bars):

- **1007:** both of its sequences are FORCED to Bach's roots by their anchors (bar 11's two-bar A-minor region must be
  V-I, and the static V at 21 fixes the second from its end), so 19 of 42 bars are fixed and 23 are free. Links ≈
  falling fifth 0.49 (band 0.42-0.77), rising step 0.30 (0.13-0.44), rising fifth / falling step ≈ 0.07, falling
  third ≈ 0.04, no tritone. Degrees ≈ V 0.42 — the tightest margin, against a band starting at 0.375, because
  Bach holds V longer than the free table does outside the static pedals — I 0.33, II 0.12, III and IV about 0.05,
  VI 0.03, VII 0.
- **1009:** the devices fix most link classes, so the link shares sit near Bach's (falling fifth ≈ 0.54). The roots
  inside the devices VARY: the chain over the dominant pedal can start on three roots (its apex bar admits I, III
  or V), the chain at 9-13 on at least two. Degrees ≈ I 0.30, V 0.25, II 0.15, III 0.06, IV 0.07, VI 0.08,
  VII 0.03 — all inside.
- Both: every draw keeps every rule; more than half of 200 draws are distinct.

**Outcome of the first measuring run (before the last two anchors):** inside every band, and close to the prediction —
1007 falling fifth 0.517, rising step 0.268, V 0.422, I 0.325, II 0.122; 1009 falling fifth 0.566, I 0.328, V 0.279,
VII 0.034; all 200 draws distinct on both. Two detail misses, both about how far a device's roots vary: the 1009
chain at 9-13 is FORCED to Bach's start (its E start cannot be reached from bar 7 by any free move, its G start
leaves the V region without its V→I), and the chain over the dominant pedal starts on 2 roots, not 3. The free
table is sparse where a device begins, so fewer starts survive than the anchors alone allow.

**Prediction for the second run (with the final cadence and the block/close degrees):** the block and the close
tighten toward Bach's — 1007's block becomes V {V,I} I {V,I} V with its close I, so V rises to about 0.45 and III
falls to about 0.03; 1009's close keeps to I, III and IV after V→I at bars 80-81, so I rises to about 0.34 and V
falls to about 0.26. The link shares barely move. Every draw keeps every rule; the draws stay distinct.

**Outcome of the second run — the S3a gate met:** 1007 V 0.446, I 0.327, III 0.042, falling fifth 0.534; 1009 I
0.341, V 0.263, falling fifth 0.566; every share inside Bach's band, every draw keeps every rule, all 200 draws
distinct on both models, and Bach's own downbeat grid is a draw the walk can make on both
(`tests/analysis/cello_prelude_walk_rules_test.py`).

**Prediction for the confirming compose** (the walks are pure functions of the seed, computed beforehand): seed 1000
(1007 in C) plays `I II V I | G: II V I II V I | Dm: V I | C: III VI V I IV V I II V V I I V I V I II V I V V V I I
V V I I V I` — the block at 37-42 is V V I I V I, the final cadence V→I. Seed 1001 (1009 in F) keeps Bach's opening
and chain at 9-13 (both forced), starts the chain over the dominant pedal on V (bar 47), and closes with eight bars
of I (81-88) after V→I at 80-81. Checker: **1000, 0 errors** — its only three-bar hold, the static V at 32-34, gives
a four-note skeleton figure that alternates direction, so no bar repeats three times; **1001, exactly 1 error, a
`literal_repeat` at 81-88** — in 3/4 the skeleton's three-note tonic triad sits low and rises every bar, so eight
held bars are eight identical ones. That is the skeleton again (S4's gate), not the walk: Bach holds the tonic
through 81-83 and 86-88 himself. `monotone_pitch_field` warns at 9 pitch classes on both (the minor dominant's raised
leading tone adds C♯); `bar_shape_repeat` warnings come from the skeleton contour.

**Outcome (one compose, `output\s3a_confirm` in the worktree):** the traces are the predicted walks bar for bar —
every device line, 1000's block V V I I V I into its final I, 1001's close. Seed 1000 as predicted: 0 errors, 9
pitch classes. **Seed 1001 had one error more than predicted: a second `literal_repeat`, bars 6-8.** The walk holds
the F chord from bar 6 through bar 8 — bar 8 opens the C region on F, IV of C, the same chord as I of F: a pivot by
hold, which the rules allow and Bach makes himself (1009 bars 13-14, G held from G major into A minor). My
prediction listed held chords by degree AND key, so a hold across a key change escaped it; the walk did what it is
built to do, and the three identical bars are the skeleton's, like 81-88. No second compose. **S4's gate now names
seed 1001 bars 6-8 and 81-88** (the S2 loop at 49-60 is gone with S1's walk).

### 8.12 S3b, the applied dominants: design and prediction (2026-09-18)

> **Note (2026-12-07):** built as `solo_line_quality.applied_dominants`, reading the `applied` shares of
> `data/grammars/bowed_prelude/walk_free.yaml`. Two changes since: a bar is eligible only inside a frame
> section whose `applied` flag allows it (`solo_line_frame_walk.plain_bars`), and `plan_harmonic_grid`'s
> `secondaries` is now also passed by `prelude_arch`, `sectional_plan` and `phase_bank_journey`. The gate is
> `tests/solo_line_quality_test.py`.

**The facts** [HAND, census statistic 7]: the three preludes carry 19 APPLIED dominants — a dominant seventh on a
root other than V, or a major triad on a degree whose own triad is minor (1007's III7, I7 and two II7; 1009's A7s,
D7s, C7s, B7, E7). 15 resolve by a perfect falling fifth into the chord they make a tonic (one after holding a bar,
1009 59-60); the other 4 do not (1009 21 and 25 into a cadential 6-4 or a step, 31's C7 onto ii, 85's E7 onto the
closing tonic). Before a perfect falling fifth, by degree, pooled: major I 2 of 5, ii 4 of 12, iii 1 of 5, vi 1
of 5, vii 0 of 2; minor i 2 of 7, ii 2 of 4, VII 2 of 2. V is not counted: the planner already makes the key's
own dominant a dominant wherever it resolves to I.

**The design.** After the walk, every bar whose root falls a PERFECT fifth to the next bar's root (a move, into a
major or minor triad — never onto a diminished one) becomes the applied dominant of that chord with the mined
probability for its degree and mode; a degree the table does not list never does. The grid builds it as the
secondary-dominant slot the planner already has (`secondary_target`, numeral `V/x`), so its third is raised and
the checker warrants it; the opt-in is one new `plan_harmonic_grid` argument, `secondaries`, so every other genre
is byte-identical. The draw continues the walk's own seeded stream. Not modelled: the 4 applied dominants that
resolve otherwise, and the SEVENTH — on I (V7/IV) the chord differs from I only by its seventh, which is the
line's to sound or not (S4, by weight); the grid will carry it when S4 does.

**Gate and prediction.** Over 200 draws per model, each degree's applied share sits inside Bach's Wilson band at
his count, and every applied bar's next root is its target's tonic. Since the draw IS the mined share at every
eligible bar, the realised shares land on it — ii near 0.33, I near 0.40, iii and vi near 0.20, vii 0 (measured
over 200 draws: ii 0.31-0.34, I 0.38-0.41, iii 0.16-0.25, vi 0.24, vii 0). The confirming compose uses the same walks
as S3a; the draws, computed beforehand, make seed 1000's bar 29 V/V (its F♯ is already in the piece, so its pitch
field stays at 9 classes and keeps its `monotone_pitch_field` warning) and seed 1001's bars 19 (V/V in D minor, a
G♯), 38 (V/ii, an F♯), 44 (V/V) and 48 (V/IV, identical to I until the line sounds its seventh) — 11 classes, so
its warning goes. The errors stay the skeleton's two at 1001 bars 6-8 and 81-88: no applied dominant touches a
held chord. A minor key's V is major wherever it resolves, so a chord applied to it is named V/V, never V/v.

**Outcome — the S3b gate met, the compose as predicted** (`output\s3b_confirm` in the worktree): every applied
share inside Bach's band over 200 draws per model, every applied chord the dominant of the next, vii never applied.
Seed 1000: V/V at bar 29, 0 errors, 9 pitch classes with its warning. Seed 1001: V/V, V/ii, V/V, V/IV at bars 19,
38, 44, 48, 11 pitch classes and no `monotone_pitch_field` warning, the two skeleton errors at 6-8 and 81-88. One
change the prediction did not name: the raised thirds at 38 and 44 alter the skeleton's interval pattern, so one
`bar_shape_repeat` run (from 45) now reads as two (from 36 and 42) — a non-gating contour warning of the figure S4
replaces.

### 8.13 S3d, the bass anchors: what the measurement adds, and the design (2026-09-18)

**The anchor, measured** [MEAS on the notes, HAND on the roots; census statistic 8]. One anchor per bar — the walk's
chord window. In a bar of a pedal run it is the pedal. Elsewhere it is the lowest note struck in the bar that is a
triad member of the hand chord sounding at it (root, third or fifth, read without the weight floor: 1009's rising
roots at bars 72-75 are single weak sixteenths, and they are the bass) or that chord's weighted seventh. It is the
bar's plain lowest note in most bars; where it is not, the lowest note is a passing tone at the bar's end on its
way to the next anchor (1007 bar 28's E2 on the last sixteenth, over the F♯2 third) — the join S4 draws, not a bass.

**Five facts §8.3 did not use:**

- **At a fixed register the open-string octave is chance** (§2.12, ratio 1.07), so the role law is a law of REGISTER
  per role. Bach's bass register does not move with the key: the anchors outside the close span C2-A3 in the family
  (1007 C2-A3, 1008 C♯2-A3, 1009 C2-G3), and both major preludes span C2-G4 in G and in C (§2.8). The anchors are
  seated in that band in every key, never transposed with the model.
- **The open string is a law of the pedal BLOCKS**: every block pedal whose pitch class is an open string sits on
  that string — G2, G2 and D3 in 1007, G2 and C2 in 1009 (5 of 5; 7 of 8 in the family, 1008's closing A2 the one
  exception). The short pedals do not: 1009's two-bar pedals sit on C3, B2 and A2, a stepwise descent, not on C2
  and A3.
- **The final bar's anchor is the tonic at its lowest seat** — G2, D2, C2 (3 of 3) — and 1009's closing tonic pedal
  runs into it.
- **A free anchor never repeats the bar before or after it** (0 of 23 free bar lines in 1007, 0 of 37 in 1009): a
  repeated bass across a bar line IS a pedal, and the pedals are the model's.
- **The free anchors carry the model's character.** Outside the pedals, the devices that hold their bass and the
  close: 1007's 17 free anchors are third 8, root 5, fifth 4 (its bass moves through inversions: C♯3 under A7, D♯3
  under B7, F♯2 under D7); 1009's 31 are root 20, third 4, fifth 4, seventh 3. Their bar lines fall more than they
  rise — step down 6, step up 2, leap down 8, leap up 7 in 1007; 11, 3, 13, 10 in 1009 — and the leaps are fourths
  and fifths above all (family: 16 fourths, 14 fifths, 14 thirds of 62 leaps, none past 14 semitones).

**The design (S3d).** The anchors are one conditioned chain over pitches, sampled exactly as the walk is (backward
messages, then a forward draw), over SEGMENTS: a pedal run is one segment (every bar on one pitch), the arch's close
is one segment, every other bar is its own.

- **Fixed by the architecture:** a block pedal of an open-string class sits on its open string; the close sits on the
  tonic's lowest seat in the band (so 1009's closing pedal is the final bass); a bar of a device whose bass is its
  ROOT (1009's chains at 9-13 and 71-76) takes the root. The chains' bass class is promoted with them.
- **Drawn inside the band:** the octave of every other pedal run, and the member and octave of every free bar —
  a triad member of the bar's own chord in the grid (an applied dominant's raised third included).
- **Weights:** the member by the model's own free counts; the bar line by the model's own four classes (a step is 1-2
  semitones) times the family's share of that size; no repeat across a segment boundary; nothing past 14 semitones.
  The per-model numbers are promoted into the model files (`bass`), the family's into `walk_bass.yaml`.
- **Carried and traced, not yet sounded:** a `BassAnchor` per bar (pitch, member of its chord, and whether a pedal,
  the close or a root device fixed it) on `FormalPlan.bass`, traced as `L1 Bass`. The realiser reads it at S4; the
  skeleton figure stays until then, so the composed notes do not change.

**What the goal requires that this does not address:**

- **The seventh in the bass.** 1009 puts it there in 3 of 31 free bars (the 4/2 resolving down by step, 25-26, 77),
  and its two `inversion_stepwise` chains (62-69) walk down chromatically through 6/5s and 4/2s. The grid carries
  triads (§8.12 left the seventh to the line), so those bars are drawn as free bars until the grid carries the
  seventh by weight; the anchor chain then gains the member and its step down.
- **Where in the bar the anchor is struck and how often** (slot 0 in about half the bars; the `restated`
  share of 0.79 / 0.62 read here was the wrong quantity and S14.7 replaces it with the models' own
  `strikes_free`/`strikes_pedal` histograms; restated in 0.79 / 0.62 of
  figure windows, §2.6): the line's, S4.
- **The apex's seat**, which must agree with the block pedal's seat (the climb over the block): S4.
- **No separate weight for an applied dominant's leading tone in the bass** (1007: 3 of 3 free) or for the pedal edges
  (entered by step, left by leap, §2.6): one member table and one move table carry them on average only; the gate
  reports both as diagnostics.
- **No step runs.** A first-order chain does not draw 1009's stepwise run into its closing pedal (76-81); it is a
  diagnostic here and, if the ear misses it, a device.

**Gate (S3d).** Every draw: every anchor inside the band; every pedal bar on its run's pitch; every open-class block
on its open string; the close on the final seat; no repeat across a segment boundary; every free anchor a triad
member of its bar's chord; every root-device bar on its root (each with a fixture it must refuse). Bach's own free
anchors are admitted by the rules (a triad member of his chord, or one of the three sevenths, which are counted
apart) and every one of his free bar lines has positive weight. Over 200 draws per model, the free anchors' member
shares (root, third, fifth — Bach's counts without his sevenths) and the free bar lines' four class shares sit
inside Bach's own per-model shares widened to two standard errors at his counts (Wilson).

**Prediction for the gate run** (worked on paper from the weights; a free bar offers its chord's three members in
one or two octaves of the band). After a root, a falling fifth offers the new root a fourth up or a fifth down (a
leap of weight about 1.8 each, times the root's count) against the third a minor third down (1.0) or a sixth up
(0.5); a rising step offers the root a step up (0.9) against the third a fourth up or a fifth down (1.8 each). So
1007's thirds (8 of its 17) come mostly on the rising steps and its roots on the falling fifths — third ≈ 0.45, root
≈ 0.30, fifth ≈ 0.25 — while 1009's root count (20 of 28) wins nearly every move: root ≈ 0.70, third and fifth
≈ 0.15. Bar lines: leaps outnumber steps on both models, the fifths leap up and down at equal weight, the steps
fall more than they rise — 1007 step down ≈ 0.25, step up ≈ 0.10, each leap class ≈ 0.33; 1009 steps ≈ 0.25 in
all, step down ≈ 0.18 against a band from 0.17 (the tightest margin), leaps ≈ 0.75. Every draw keeps every rule;
Bach's own anchors pass every rule check.

**Outcome of the first gate run — FAILED, on the margin named:** every rule held on every draw, Bach's anchors
passed every check, and every share sat inside its band but one: **1009's falling steps, 0.110 against
[0.173, 0.461].** A full stop, and two defects behind it, both mine:

- **The weights were independent where Bach's are not.** A falling step lands on an inversion, never on a root:
  over the family's lines into free anchors, a ROOT is reached by a falling step 1 time in 40 (by a leap 33
  times), a third 7 times in 20, a fifth 4 in 14, a seventh 3 in 4. Multiplying a member weight by a move weight
  loses that tie, so 1009's roots (20 of its 28) took the moves and starved the steps. The prediction said so in
  its own words ("the root count wins nearly every move") and still forecast 0.18 — it was inconsistent with
  itself.
- **Two devices were counted as free habits.** 7 of 1009's 11 falling steps sit in the two devices this design
  does not draw: the 4/2 sevenths (bars 24-26) and the stepwise run into the closing pedal (G2 F2 E2 D♯2 D2 C2,
  bars 76-81, §2.6). S3a's own lesson — measure the free grammar outside the devices — applied here and was not
  applied. The run cannot be drawn on this grid at all: its D♯2 stands on a diminished seventh applied to V and
  its F2 on V7, neither of which the chord vocabulary holds yet.

**The redesign (second design).** Measured and drawn outside both devices, with the move tied to the member:

- **A step RUN is a device**: three or more successive bar lines stepping one way, read on Bach's own anchors
  (census statistic 8, context `run` where no pedal, chain or close already holds the bar): 1009's 76-81 alone in
  the major models (72-75 lies inside its rooted chain). Its bars are drawn as free bars until the chord vocabulary
  can carry it, and are left out of every free count.
- **Into a FREE anchor**, the weight is the model's count of that member × the family's share of the move class
  among the lines reaching that member × the family's share of the size within the class. **Into a FIXED anchor**
  (a pedal's first bar, the close, a root chain's bar), whatever precedes it: the family's share of the class
  among the lines entering a fixed anchor × the size share. The first bar weighs its member only. A repeat is
  never drawn (0 of 60 free lines in the major models; 1008's one repeat is counted apart), and a size the family
  never moved weighs nothing. The model file keeps only the members (its character: 1007's inversions, 1009's
  roots); the move tables are the family's (`walk_bass.yaml`), because how a member is reached is the bass idiom.
- **The gate compares like with like:** the free members (Bach's without his sevenths), the classes of the lines
  into free anchors (without the lines reaching his sevenths), and the classes of the lines into fixed anchors,
  each against Bach's own per-model counts at the same bars.

**Prediction for the second gate run** (paper, from the family's conditional shares): after the run is set aside,
Bach's 1009 reaches its free non-seventh anchors by a falling step only 2 times in 24 — a step down to a fifth at
bar 70 and to a root at 20 — so the gate's 1009 band is low, and the chain, drawing roots 80% of the time and
reaching a root by a leap 82% of the time, lands near it: step down ≈ 0.09, step up ≈ 0.10, leaps ≈ 0.40 each way.
1007's thirds bring its steps: step down ≈ 0.20, step up ≈ 0.08, leaps ≈ 0.36 each way. The entries into fixed
anchors step more than they leap on 1009 (its pedal pairs descend by step and its rooted chain rises by step:
steps ≈ 0.6) and leap more on 1007 (≈ 0.6). Members as before: 1007 third ≈ 0.45, root ≈ 0.30, fifth ≈ 0.25;
1009 root ≈ 0.80. Every draw keeps every rule; Bach's anchors pass every check.

**Outcome of the second gate run — the S3d gate met, with three quantitative misses** (200 draws per model; the
test's first attempt refused itself on a harness error, counting a line into bar 1, which its own population
guard caught). Every rule held on every draw, Bach's anchors passed every check, all 200 bass lines distinct on
both models, and every share sits inside Bach's band:

| | members root / third / fifth | into free: step ↓ / step ↑ / leap ↓ / leap ↑ | into fixed: step ↓ / step ↑ / leap ↓ / leap ↑ |
|---|---|---|---|
| 1007 in C | 0.39 / 0.31 / 0.30 | 0.11 / 0.05 / 0.39 / 0.46 | 0.31 / 0.11 / 0.38 / 0.21 |
| Bach 1007 | 5 / 8 / 4 of 17 | 4 / 1 / 6 / 6 of 17 | 2 / 1 / 3 / 2 of 8 |
| 1009 in F | 0.82 / 0.09 / 0.09 | 0.03 / 0.07 / 0.45 / 0.45 | 0.19 / 0.37 / 0.28 / 0.16 |
| Bach 1009 | 20 / 3 / 2 of 25 | 2 / 2 / 10 / 10 of 24 | 6 / 6 / 5 / 1 of 18 |

The misses against the paper numbers are all the same one: **the chain under-draws 1007's thirds (0.31 against a
predicted 0.45) and, with them, the falling steps** (1007 into free 0.11 against 0.20; 1009 0.03 against 0.09;
both within a few points of their band's floor). The paper weighed one bar at a time; on the drawn walks the
falling fifths dominate, and after a root the next root is a fourth or a fifth away, the two leap sizes that carry
half the family's leaps, so it outweighs the third its member count favours. Bach's 1007 gets its thirds from
the applied dominants' leading tones and from bass lines stepping into pedals (C♯3, D♯3, C♯2, F♯2), i.e. from
chords this walk draws differently. Inside every band, so no weight is moved: a weight tuned to the gate is the
knob-tweak the method forbids. Diagnostics, not gated: pedals are entered by step 0.48 (1007) and 0.46 (1009) of
the time, against Bach's 3 of 7 and 9 of 11; left by a leap 0.72 and 0.42 (Bach 6 of 7, 3 of 11); 1009's run
bars 76-81 are drawn free and step down on 7% of their lines — the run, as designed, is not there yet.

**Prediction for the confirming compose** (the anchors are pure functions of the seed, computed beforehand through
the same streams): seed 1000 (1007 in C) traces `L1 Bass: 1-5 C2 pedal | 6 D3 root | 7 G3 root | 8-9 A3 pedal |
10-11 G3 pedal | 12 D3 root | 13 G2 third | 14 C3 third | 15 B2 third | 16-18 C2 pedal | 19 G2 fifth | 20 D3 root |
21-22 F2 pedal | 23 C3 root | 24 E3 third | 25-26 G2 pedal | 27 B2 third | 28 C3 root | 29 D2 root | 30 B2 third |
31 E3 third | 32-34 G3 pedal | 35 C3 root | 36 E3 third | 37-41 G2 pedal | 42 C2 close` — both tonic blocks and
the dominant block on their open strings (C2, C2, G2), the V/V at 29 on its root. Seed 1001 (1009 in F) traces
its two-bar pedals descending F3 E3 D3 by step into C3 at 13 (Bach's C3 B2 A2 G2), the III block on the open A3,
B♭/D → A/C♯ → the D pedal at 25-28, the rooted chain rising F2 F3 G2 A2 A♯2 C3 (71-76, the held chord leaping its
octave as Bach's does), the dominant block on the open C2 and the close on F2. The `L1 Model devices` line of 1001
names each chain's bass (`bass root`, `held_pedal`, `inversion_stepwise`); 1007's has none to name. Nothing else
moves: the realiser does not read the anchors until S4 and the anchors draw last on the planner's own content
stream, so every `.note` and `.mid` is byte-identical to S3b's and the checker says what it said then — seed 1000
0 errors and 5 warnings, seed 1001 the skeleton's 2 errors (bars 6-8, 81-88) and 10 warnings.

**Outcome — the compose as predicted** (`output\s3d_confirm` in the worktree): both `L1 Bass` lines equal the
prediction token for token, 1001's devices line names its chains' basses, every `.note`, `.mid`, `.ly` and `.mxl`
is byte-identical to `output\s3b_confirm`, and the checker reports 0 errors and 5 warnings on seed 1000, 2 errors
(the skeleton's literal repeats at 6-8 and 81-88) and 10 warnings on seed 1001.

**Owed, in order:** the SEVENTH — the grid carries triads, so the line cannot sound a planned seventh and the bass
cannot stand on one (1009's 4/2 basses at 25-26 and 77, the stepwise inversions of its chains at 62-69); S4 plans
it where the line sounds it (§8.12), and the anchor chain then gains the member and its step down. After it, the
RUN into the closing pedal (1009 76-81), which needs V7 and the diminished seventh on V in the vocabulary.

### 8.14 S4, the line: what the measurement adds, and the design (2026-09-18)

**Four facts §8.4 did not use** [MEAS on the notes, HAND on the roots; the shape mine's pair rows]:

- **An exact repeat never crosses a BAR LINE, even under one chord**: 0 of 47 bar-line pairs in 1007 (14 of them
  under a held chord), 1 of 87 in 1009 (a transposed restatement). Inside the bar it is the commonest move under one
  chord — 1007 16 of 39, 1009 45 of 176. So "the bar line decides where a change falls" is a law, not a tendency.
- **The move is set by the harmony and the bar line together** (tile pairs, per model):

  | | 1007 exact / refit / new | 1009 exact / refit / new |
  |---|---|---|
  | same root, inside the bar | 16 / 5 / 18 | 45 / 37 / 94 |
  | same root, at the bar line | 0 / 4 / 10 | 0 / 1 / 12 |
  | root change over a held bass (bar line) | 0 / 6 / 6 | 0 / 11 / 9 |
  | root change, bass moves (bar line) | 0 / 1 / 14 | 1 / 3 / 50 |
  | root change, bass moves (inside) | 0 / 1 / 2 | — |

- **The vocabulary is small and the model's own.** Read as TEMPLATES — the rhythm in the model's currency, and each
  note as a diatonic step above the tile's hand root in its local key — 1007's 84 tiles are 64 templates (its
  opening `0 4 9 8 9 4 9 4`, G2 D3 B3 A3 B3 D3 B3 D3, comes back four times), 1009's 264 are 120 (its falling scale
  `9 8 7 6` thirteen times, its turn `2 0 2 4` twelve). About a fifth of tiles carry an alteration, and most of those
  are CHORD alterations — an applied dominant's raised third, D♯3 under B7 — which belong to the chord, not the
  figure.
- **Cells come back across bars in 1009** (its three tiles a bar, same shapes one bar on 18 times in 87 and two bars
  on 33 times in 86: the sequences at 9-12 and 37-44, the period-2 pedal block at 45-60), far less in 1007 (8 of 41,
  the tonic-pedal re-fits). The tile chain below carries the within-bar and bar-line moves; a bar-level cell is not
  modelled at S4a.

**The design (S4a, the line).** The line is PLANNED with the grid, at `build_spans`, and carried on the plan, so S4c
can make the grid carry the seventh the line sounds; the render only emits it (as the canon Form does). One TILE per
figure window of the model (1007's half bar of 8 sixteenths, 1009's beat of 4), drawn as a chain:

- **The context** of window *w* is its harmony against *w − 1* (same root; root change over a held bass; root change
  with a moving bass — the anchors of S3d decide which) and whether *w* opens a bar. **The move** is drawn from the
  model's own counts in that cell; an exact repeat is never drawn at a bar line or across a root change.
- **An EXACT repeat** copies the tile before it. **A RE-FIT** keeps the tile before it in pitch space and moves each
  note that is no longer a chord tone by the smallest scale step onto one of the new chord (Bach's moved notes go by
  step, 39 of 43 in 1007) — its bass slot onto the anchor, its contour string kept (81 of 81); a re-fit that cannot
  keep the contour is not offered. **A NEW SHAPE** is one of the model's own templates, from the same phase type,
  seated on the window's chord in its local key: its lowest note ON the bar's anchor when its bass member is the
  anchor's member (the anchor re-struck, as in 0.79 / 0.62 of Bach's windows), otherwise seated above it.
- **Templates are diatonic.** Every note is a scale step of the local key; a chord alteration comes from the grid
  when the line is spelled (the emission layer raises the naturals the slot declares), so a figure never carries
  another chord's accidental onto this one. Bach's chromatic non-chord inflections (the 1007 climb's G♯3 A♯3, bar
  26's A♯3) are dropped at S4a.
- **The seam chooses the seating.** Among the seatings a move offers (template and octave), each weighs as the
  family's seam of that signed size in that context — so the seam falls, three semitones under one chord, two when
  the bass moves, a leap back to the anchor over a pedal.
- **Register:** every note between the instrument's floor and the apex; only the apex bars may sound the apex.

**The rest of S4, each its own step and gate:** S4b the pedal devices — the dominant block (1007's pedal at the
tile's END under a chromatic climb to the apex; 1009's opening each tile under its chain) and the arrival on the
apex; S4c the SEVENTH, planned in the grid where the line sounds it with weight, and the bass anchor's 4/2.

**What the goal requires that this does not address:** the bar-level cell and its sequences (1009's 9-12, 37-44),
the chromatic inflections, the multi-stop chords and the close (S6), and bowing, slurs and dynamics (render).

**The checker comes first where it refuses Bach.** §2.13: today's checker refuses all three preludes, and its
within-bar repetition law fires on the move this design draws most under one chord in 3/4 (1009 repeats a beat
three times in 7 bars). If the S4a compose trips an error the checker also raises on Bach's own prelude, that error
is S5's (§8.6), and S5's genre-scoped change lands before S4's error-clean gate is judged; any other error is the
line's.

### 8.15 S4a as built: four things the measurement settled (2026-09-18)

Writing §8.14 as code forced four questions it had left open. Each was settled by measuring, not by choosing.

- **The re-fit is a ROOT-CHANGE device, and Bach's same-root re-fit is unbuilt.** §8.14's re-fit moves the notes
  that are no longer chord tones onto the new chord; under ONE root almost nothing is stale, so it yields almost
  nothing -- only the two non-chord steps that can swap (the 6th and 7th above the root, each a non-chord tone
  either side). But Bach re-fits under one root often (1007 5 inside + 4 at the bar line, 1009 37 + 1). Reading
  his pairs against the templates says why: his same-root re-fits keep the SHAPE id -- rhythm, chord sizes and
  the step/leap profile -- while each slot's chord-tone STATUS changes (1009 22:2>22:3, `9 4 7 8` -> `9 4 8 9`:
  slot 3 goes root -> non-chord, slot 4 non-chord -> third). Three of the 43 are a plain diatonic shift; the
  other 40 are not. **There is no measured rule for that yet**, so S4a offers only the re-fit §8.14 defines and
  states the consequence: inside a bar the line mostly either repeats its tile literally or states a wholly new
  shape, rather than the small variant Bach spins. That is the largest single gap in S4a's texture and the
  first thing S4b measures.
- **Silence is the SHADOW of a struck multi-stop chord**, in 21 of 21 silent tiles across all three preludes:
  every one of them sits in a bar whose first tile is a single multi-stop chord struck on the downbeat and held
  (1007 42, 1008 48/59-63, 1009 77/79/80/88). S4a writes no multi-stops (§8.14: they are S6's), so it draws no
  silent template -- a rest with no chord behind it would be Bach's structural silence scattered at random.
- **A window whose pool is empty is a REST.** Dropping the silent templates empties exactly one pool in the two
  models: 1007's `close` + inside-the-bar, whose only tile IS the silence under the held final chord. So the one
  rest S4a writes is the one Bach wrote, and it falls where he wrote it.
- **A tile STANDS ON its bar's bass; there is no octave to choose.** §8.14 read loosely offers each template at
  every octave between the anchor and the ceiling and lets the seam pick one. Built that way it fails at once:
  the seam prefers small intervals, so the line walks upward from wherever it starts and sits on its ceiling by
  bar 2, and only 12 of 42 bars ever sound the bass the plan drew them. §8.14's own sentence says otherwise --
  *its lowest note ON the bar's anchor ..., otherwise seated above it*, and *a leap back to the anchor over a
  pedal* -- and that is what is built: the base is the LOWEST the template's root allows with no note under the
  anchor, so the tile's lowest note is the anchor itself where that note takes the anchor's own diatonic class,
  and the step above it otherwise. A template too wide to fit under the bar's ceiling from there is too wide for
  that bar and is not offered. What the seam chooses is WHICH TEMPLATE.
- **A bar OPENS on its bass.** Seating alone still left the bass unstruck in most bars, because the anchor only
  sounds when the drawn template's lowest note happens to take its class. At a bar line the pool is therefore
  the templates whose lowest note does take it, when the model has any at that phase -- which reproduces Bach's
  own choices (1007's bar 2 over the G pedal: his tile's lowest note is the FIFTH of its root, which IS the
  pedal). Inside the bar the whole pool stands. The bass is then struck in 39 of 1007's 42 bars and 49 of
  1009's 88, against his own 16 of 18 free bars; his bass is struck 1.2-2.2 times a bar (§2.6), and where the
  model has no tile of the anchor's class the bar still only clears it.
- **The per-context seam histogram is too sparse to be a filter, so the three are POOLED.** §8.14 weighs a
  seating by the family's seam of that size *in that context*, and reads a missing size as a size never made.
  Their rows hold 344, 34 and 127 seams over 30, 19 and 21 distinct sizes, and the rule refutes itself on the
  first piece: 1007 in C bar 6 offers exactly one seam, a rising minor third, which the family makes 11 times
  under one root and, falling, 10 times when the bass moves -- but never rising in that context's 127 samples.
  The three rows summed ARE the family's whole seam census (the 505 of `seam.family.all_seams_read`), and the
  context keeps the two jobs it has support for: it conditions the MOVE, and through the bar's anchor it
  decides which seatings exist at all.
- **The line is drawn by conditioned sampling, like the walk and the bass.** A seam is a JOIN, so a tile is
  constrained at BOTH ends, and a window-by-window draw that weighs only the seam it arrives by paints the line
  into a corner -- it seats a tile ending two octaves above the next bar's bass, and the window after it has
  nothing the family would ever play. Drawn greedily, 1007 in C composed on 4 seeds of 20 and 1009 in F on 1.
  So the line takes the treatment `solo_line_walk` and `solo_line_bass` already take: a backward pass
  (`solo_line_reach`) weighs every way of FINISHING the line from each tile -- the state is the tile's last
  note, the only thing the next seam reads -- and the forward draw takes each tile in proportion to the seam
  onto it times that. Both models then compose on every seed. The MOVE and the SEATING are drawn together, each
  move's fillings normalised within it, so the move keeps the model's own share and the seam only chooses
  between that move's seatings; a move whose every filling is unreachable is simply not drawn.

**What S4a does not address, beyond §8.14's list:**

- **The bars whose anchor the model cannot strike.** Where no template of the bar's phase takes the anchor's
  diatonic class -- an anchor that is a non-chord tone under a pedal, mostly -- the bar clears its bass instead
  of striking it (1009: 39 of 88 bars). The realised share is reported in the `L1 Line` trace, and which window
  of the bar should strike it is S4b's measurement: 1007's dominant block puts its pedal at the tile's END, not
  its start (`block_tile_end`), which S4a does not read at all.
- **The piece's absolute register is the BASS draw's.** The line stands on the anchors, so a pedal seated on the
  lower of its two seats in the family's band puts the whole passage an octave below Bach's. That is S3d's draw,
  gated on the members and the move classes but never on the octave, and it is now audible.
- **No bar-level cell** (§8.14) and **no same-root variant** (above), so 1009's three-tiles-a-bar spinning is
  drawn tile by tile.

**Gate (S4a).** Every draw: every note between its bar's anchor and the register ceiling, and only an apex bar's
notes reaching the apex seat; every pitch natural in its bar's own local key, with the degree it carries; an exact
repeat only inside a bar under one root, and a re-fit only across a root change in one key; every new shape a
template of its window's own phase and bar position, seated at the one base its root and its bar allow. THE GATE compares
like with like: per harmonic context and bar position, the moves drawn over 200 draws per model sit inside the
model's own shares **among the moves that window OFFERED** (a re-fit is not offered where §8.14's rule yields
none, so those windows are left out of both sides), and the share of windows opening on a chord tone sits inside
the family's band (`line.yaml` `tile_opening.chord_tone_band`). Every refusal ships the input it must reject.

**Outcome (S4a, 2026-09-18).** Gate met on both models: 37 targeted checks over 200 draws each, 161 neighbouring
tests green, lawcheck clean. Two confirming composes, C major:

- **seed 1000 (the 1007 model): 42 bars, 656 notes, 0 errors, 0 warnings.** The E010 floor is met on this model.
- **seed 1001 (the 1009 model): 88 bars, 982 notes, 4 errors, all `literal_repeat`** (bars 29, 38, 71, 73 -- a
  4-event cell three times inside a 3/4 bar). That is the class §2.13 measured on Bach's own 1009 in seven bars,
  so by §8.6/§8.14 it is S5's and S4's error-clean gate on this model is judged after S5 lands.

**Bob, on seed 1000** (perceptual only). It reads as a cello prelude. The opening IS 1007's, transposed: `C2 G2 E3
D3 E3 G2 E3 G2`, and bars 2-5 spin that cell re-fitted onto each new chord, which is the idiom. The dominant block
at 37-41 produces the pedal alternation inside the tile (`B3 F3 G2 F3 B3 F3 ...`) without being told to -- it falls
out of seating every tile on the held bass. Bar 21 is a clean falling scale, bar 42 the single struck tonic under
its rest. Four faults, none of them S4a's own scope:

1. **A foreign colour where the template carries a seventh the grid does not.** Bar 1's second half is `F2 E3 B3 A3
   B3 E3 B3 E3` over a C chord -- five of its eight notes are non-chord tones, because the template is Bach's over
   a chord whose seventh his hand root implies and the triad grid does not carry. **That is exactly S4c.**
2. **No register arc.** The apex seats at C5 and the line never reaches it: the ceiling is a constant and nothing
   drives the line up to it, so bars 39-40 sit on a repeated cell where Bach climbs chromatically. **S4b.**
3. **A stutter on a repeated opening note** (bars 20 and 23 open `A3 A3` / `G3 G3`), and, on the 1009 model, a
   one-note tile repeated three times (its bar 2 becomes `F3 F3 F3`). An exact repeat of a ONE-NOTE tile is inside
   the model's counts but outside anything Bach writes; it is the `literal_repeat` class S5 scopes, and the
   narrower rule -- what may be repeated, not how often -- belongs with it.
4. **The whole piece sits an octave low**: the pedal of bars 1-5 drew C2 rather than C3, and the line stands on it.
   S3d's octave was never gated (only its members and move classes were), and S4a has made it audible.

**Chaz, on the same piece** (architectural only). The plan/render seam is clean: every note is decided in
`build_spans` and carried on `FormalPlan.line`, the render only spells and emits (A005), and the same seed draws
the same line. The one structural gap is that the register arc has no owner -- the apex is a ceiling, not a
target -- and the one structural risk is the draw ORDER: the bass is drawn without the line, so a bar line whose
two anchors are further apart than any tile of the bar can bridge has no line at all and rejects the seed (4 of
200 on 1007 in C, 0 of 200 on 1009 in F).

## 9. Rulings on the design (operator, 2026-09-17)

- **R5, major only first.** Build on the **1007 and 1009** models. The 1008 minor model waits until a major piece has
  passed his ear; its figures would otherwise be borrowed from the major preludes on no evidence (§8.8).
- **R6, the checker changes are genre-scoped first** (§8.6 items 1-2). The alternation blindness and the within-bar
  repetition error are fixed for the one-line texture now, so nothing already approved by ear changes. Widening them
  engine-wide is a later change with its own ear gate.
- **R7, promote at S0.** The measurements are distilled into `data/grammars/cello_prelude/` at the first build step,
  with a test proving each promoted number reproduces its mined source.

## 10. Rulings that reset the direction (operator, 2026-09-18)

The S4a confirming compose (seed 1000, the 1007 model in C) went to the operator's ear and came back:

> *"is a good start but it is very close to plagiarism of bwv1007. try to remain general"*

Two decisions followed, and they retire two of section 6's own rulings:

- **R8, the line is drawn from a SHAPE GRAMMAR, never from a model's tiles.** A new shape is a *shape* —
  a rhythm and a contour — drawn from the family's pooled vocabulary and realised into pitches on the
  window's own chord by the family's promoted habits. **No Bach tile is ever copied, transposed or
  re-seated.** This supersedes section 8.14's *"a NEW SHAPE is one of the model's own templates"* and the
  `figure.templates` half of the model files' figure block.
- **R9, the FORM is drawn from the family's bands.** Bar count, metre, phase proportions, key itinerary,
  pedal placement, apex position and close are drawn from what the three preludes measure, not copied
  from one of them. **This retires R4** (*one prelude per piece*), which section 8.2 built the plan layer on.

R1, R2, R3, R5, R6 and R7 stand. Section 11 is the measurement R8 and R9 rest on; sections 12 and 13
are the designs.

## 11. M-J: the family's shared cell vocabulary (measured 2026-09-18)

`data/mined/cello_preludes/cells.yaml`, written by `tools/mine_cello_prelude_cells.py`. It exists
because sections 2.7 and 8.14 read each prelude at ITS OWN figure unit — 1007's half bar of eight
sixteenths, 1008's and 1009's beat of four. That is the right unit for measuring what a piece does and
**the wrong unit for a vocabulary a new piece draws from**: at the half bar only 1007 has tiles at all,
so a 4/4 piece drawing "a tile of its phase" could only ever draw 1007's. That is the plagiarism the
operator heard, stated as a measurement.

**The grain.** All three preludes are re-tiled at the one grain they share: the **notated beat**, four
sixteenths in every one of them. 1008 and 1009 are *already* tiled there by `shape.yaml`, so the
re-grain is checked, not assumed: their cell counts, move tables and seam censuses come back
**identical** (`agreement_with_shape_yaml`), and eight cells read by eye off a note dump agree on notes,
profile and diatonic steps, 8 of 8. 1007 is the one prelude re-read, and nothing of its own half-bar
reading changes.

### 11.1 There is a family vocabulary, and it covers four cells in five [MEAS]

- **598 cells, 65 shapes.** A SHAPE is the onset grid plus the profile token of each interior interval
  (figures' sign x repeat / step <= 2 st / leap) — **no pitch, no chord, no key**, so two preludes in
  different keys state the same shape.
- **31 shapes are written by more than one prelude, and they cover 0.808 of all cells**; 15 are written
  by all three. Per prelude the vocabulary is nearly the same size (38 / 36 / 37), so no piece is
  contributing a private dialect.
- **Nine of the ten (phase x bar position) cells are reached by all three preludes.** The exception is
  `close/inside` (14 cells, 1009 alone), which is the written-out closing tonic pedal only it writes.
- **The rhythm is nearly constant**: 542 of 598 cells are four even sixteenths. A shape is therefore in
  practice a *contour*, and the vocabulary's breadth lives in the profile.

### 11.2 A shape becomes pitches by a rule with almost no slack [MEAS]

The measurement that makes R8 buildable. Per profile token, the interval's size in **diatonic steps of
the bar's own key**:

| token | n | what it does | arrives on a chord tone |
|---|---|---|---|
| `0` | 11 | repeats the pitch, 11 of 11 | 1.00 |
| `-1` | 405 | **exactly one step down, 396 of 405** | 0.32 |
| `+1` | 313 | **exactly one step up, 304 of 313** | 0.47 |
| `-2` | 425 | a leap down of 2-6 steps (188 / 80 / 58 / 68 / 16) | 0.83 |
| `+2` | 531 | a leap up of 2-6 steps (200 / 72 / 94 / 76 / 50) | 0.72 |

So **a step token has no freedom at all** and a leap token draws its size from one pooled histogram. The
rest of the realisation is three more pooled tables: the chord MEMBER the first note takes (third 188,
root 159, fifth 92, seventh 76, fourth 36, ninth 24, sixth 23), the **chord-tone share per slot**
(0.746 / 0.592 / 0.643 / 0.580), and the cell's SPAN (median 4 diatonic steps, p75 6, p90 9, max 14).

**A cell opens on its own lowest note in only 249 of 598** (0.42), and the lowest note falls at slot 1
in 142 and slot 3 in 113. Section 8.15's *"a bar OPENS on its bass"* was read at the model's half-bar
tile and does not survive at this grain: what survives is that the bar's lowest note is the anchor, not
that the bar's first note is.

### 11.3 The moves, and the one S4a could not see [MEAS]

At the beat grain, per harmonic context and bar position (618 pairs pooled):

| context | place | exact | re-fit | new shape | n |
|---|---|---|---|---|---|
| same root | inside the bar | 55 | 55 | 308 | 418 |
| same root | at the bar line | 0 | 3 | 29 | 32 |
| root change, bass held | at the bar line | 0 | 12 | 13 | 25 |
| root change, bass moves | at the bar line | 1 | 5 | 127 | 133 |
| root change, bass moves | inside the bar | 0 | 2 | 8 | 10 |

**Section 8.14's law survives the re-grain**: an exact repeat never crosses a bar line (0 of 32, 0 of 25,
1 of 133 — the one is 1009's transposed restatement).

**A fourth move appears that the half-bar reading hid: the RETURN to the cell TWO BACK.** 1007 letters
16 of its 42 bars `ABAB`, where *every adjacent pair is a new shape* and what makes it an alternation is
that cell 3 restates cell 1. Counted family-wide, a cell restates the shape two back in **115 of 392**
windows under one root inside the bar (0.29), and in **11 of 25** across a bar line over a held bass
(0.44) — the pedal block's period-2 writing. It is not one piece's: all three write it.

This is why the design draws the RETURN as a move rather than modelling a bar pattern. The bar-pattern
census is published beside it as the cross-check, and it is also the honest reason not to use it: at
three cells to the bar it rests on 151 bars of two preludes, but **at four cells to the bar it rests on
1007's 42 bars alone**.

## 12. S4d, the cell grammar: the design R8 asks for (2026-09-18)

**What changes.** Section 8.14's third move — *"a NEW SHAPE is one of the model's own templates,
seated"* — is replaced. Everything else S4a built stays and is reused: the windows and their seats, the
harmonic context, the seam grammar, the backward pass, the exact repeat and the re-fit, the bass
anchors, the walk. This is additive in the way the standing constraint means it: the layer that copied
is the layer that changes.

- **The window is the CELL**, the notated beat, for every piece. A 4/4 piece gets four windows to the
  bar where S4a gave it two. The model file's `figure` block stops being read by the line; it stays in
  the file as the promotion it is, and section 13 gives it its new role.
- **A new shape draws a SHAPE** — onset grid plus profile tokens — from the family's pooled vocabulary
  for its own (phase, bar position), in proportion to how often the family wrote it there.
- **The shape is realised into pitches** by 11.2, note by note in diatonic positions of the window's own
  key: a `0` repeats, a `+-1` moves exactly one step, a `+-2` draws its size from the family's
  histogram. Each arriving note weighs by the family's chord-tone share **for its own slot**, against
  the window's triad; the first note weighs by the family's opening-member table. Every note stays
  between the bar's anchor and its ceiling, and the bar's lowest note is its anchor.
- **The moves become four**: exact repeat, RETURN to the cell two back, re-fit, new shape, drawn from
  11.3's pooled table. An exact repeat is still offered only inside a bar under one root; a return is
  offered wherever the cell two back exists and its shape can be realised here.
- **Nothing is enumerated.** A cell admits thousands of realisations, so the draw is the same EXACT
  conditioned sampling the walk, the bass and the line already use, one level deeper: inside a cell a
  transfer pass over diatonic positions gives, for every (first note, last note), the total weight of
  every realisation joining them; over windows the existing backward pass then runs on **positions**
  instead of on enumerated fillings. The forward draw takes the first note, then the shape, then each
  interior note, each in proportion to its own weight times the weight of finishing from it.

**What this predicts.** Two pieces on the same chord in the same key will not share a cell except by the
coincidence the grammar allows; no cell of the output is any Bach cell's pitches; and the realised
distributions — the move shares, the per-slot chord-tone shares, the span, the opening member — sit
inside the family's own bands, which is what the gate measures. It also predicts what is LOST: the
figure no longer carries Bach's chromatic inflections (already true at S4a), and a shape says nothing
about which member a leap lands on beyond the chord-tone share, so the realiser will write chord tones
at the family's rate rather than at any one passage's.

**What the goal requires that this does not address.** The bar as a unit of shape organisation is
modelled only through the return, so a four-cell bar's `ABCD` and `ABAB` are drawn cell by cell rather
than as a bar; the close's multi-stops and silences are still S6's; and the register arc (S4b) is
untouched by this and still has no owner.

### 12.1 S4d as built: six things the measurement settled (2026-09-18)

Writing section 12 as code forced six questions it had left open. Each was settled by measuring, and
four of them were found by the gate rather than by reading the output — which is what the gate is for.

- **A shape's weight must be NORMALISED to its own mass.** A cell of one note is a product of two
  factors and a cell of four a product of seven, every one of them below one, so a raw mass makes the
  short shape hundreds of times likelier. Built that way the line spun one and two notes where Bach
  spins four: 575 notes over 168 cells against his 4-notes-in-542-of-598. Normalising each shape before
  weighing it by the family's count separates the two questions — how often the family wrote THAT
  SHAPE, and which of its realisations this register leaves — and the rhythm came back at once (154 of
  168 cells of four notes, his 0.906 against our 0.917).
- **The opening table already carries slot 0's chord-tone rate.** The table is a distribution over the
  seven diatonic steps, so its three triad entries sum to 0.271 + 0.311 + 0.164 = 0.746, which is
  exactly what the slot table reports. Multiplying the two counts one measurement twice and lifted the
  realised share to 0.897. The first note weighs by the opening table alone.
- **A RE-FIT is the mine's own class, and S4a's was a strict subset of it.** The figure mine calls a
  pair a re-fit when the two cells share a SHAPE id and not an exact one — one rhythm and one contour,
  realised twice. S4a read it instead as a transformation in pitch space, moving the stale notes of the
  cell before by a scale step. That offered almost nothing: 3 re-fits drawn where the family writes 13
  in 100, and the device by which Bach spins one figure through a changing chord was simply missing. A
  re-fit is now the cell before it, restated on this window's own chord, and the realised shares sit on
  the family's (0.12 against 0.12).
- **A note is weighed by what its PROFILE TOKEN lands on, not by its slot's marginal.** A slot's
  chord-tone share is a marginal over the tokens that reach it, so weighing by it states a consequence
  as if it were a cause: slot 1's 0.592 against 0.408 is a ratio of 1.45, far too weak to make a leap
  state a broken chord, and measured that way the leaps landed on chord tones 0.56 of the time against
  Bach's 0.72 and 0.83. Keyed to the token instead — the measurement that describes what a token does —
  they land at 0.69 and 0.79. The slot table stays as the gate's reference, which is its proper role.
- **A token's diatonic sizes must be held to the ones that realise it.** The mined histogram counts what
  Bach's SEMITONE intervals came to in diatonic steps, and the two readings do not always agree: 8 of
  the 405 step-down tokens move zero diatonic steps, because a chromatic inflection is a semitone that
  keeps its scale step, and 4 of the leap-ups move one, an augmented second. A line of natural pitches
  can state neither — it sounded a repeated note where the shape said step — and the design had already
  dropped Bach's chromatic inflections. With a step token held to one step and a leap to two or more,
  each in its own direction, **a realisation walks its shape by construction** and the gate checks it.
- **The exact repeat is a habit of a PIECE, not of the family — and this is the one place pooling was
  simply wrong.** At the beat grain 1007 repeats a cell in 3 of its 123 same-root windows inside a bar,
  1008 in 7 of 119 and 1009 in 45 of 176: 0.02, 0.06, 0.26. The family mean of 0.13 describes no prelude
  at all, and a piece drawn from it repeats like none of them — it also tripped the checker's
  `literal_repeat` by stacking three identical cells in a 4/4 bar, which 1007 never does. So a
  composition draws ONE habit (`line_habits.yaml`) and keeps it, as it draws one model. That is also
  what makes two pieces on the same form differ in texture the way Bach's three do: 1007's habit
  alternates (it restates the cell two back half the time), 1008's barely repeats at all, 1009's
  repeats its beat.

**What S4d does not address, beyond section 12's list.** The step tokens arrive on a chord tone 0.29 and
0.36 of the time against the family's 0.32 and 0.47: a step's landing is settled by where it left, so
the realiser cannot weigh it, and closing the gap would mean conditioning a note on the token AFTER it.
The smallest leap is drawn a little too often (0.51 and 0.47 against 0.45 and 0.38), which is the
register bound showing through — a third fits where a sixth does not. Both are recorded, neither is
gated, and neither is patched by a knob.

**Gate (S4d).** 63 checks, 200 draws per model, plus the move-share sweep over every habit against every
model. Every draw keeps every rule; every bar sounds the anchor it stands on; an exact repeat never
crosses a bar line or a root change; every cell's shape is one the family wrote and its notes walk that
shape interval for interval; the moves sit inside the drawn HABIT's bands; a leap lands on a chord tone
inside the family's band; and a cell that is not carrying the bar's anchor opens where the family opens,
on all seven steps. The anchor's own pull is asserted separately rather than averaged away: the cells
that sound it open on the root 0.42 of the time against the family's 0.27.

**Outcome (S4d, 2026-09-18).** Gate met on both models; 551 neighbouring tests pass; lawcheck clean.
Five confirming composes in C, seeds 1000-1004:

| seed | model | habit | bars | notes | errors | warnings |
|---|---|---|---|---|---|---|
| 1000 | 1007 | 1007 | 42 | 645 | 0 | 0 |
| 1001 | 1009 | 1008 | 88 | 1014 | 0 | 0 |
| 1002 | 1007 | 1008 | 42 | 649 | 0 | 0 |
| 1003 | 1007 | 1009 | 42 | 649 | 3 `literal_repeat` | 0 |
| 1004 | 1007 | 1008 | 42 | 653 | 0 | 1 |

**Four of the five are error-clean and warning-clean**, where S4a's 1009 model carried four errors. Seed
1003 drew 1009's repeating habit onto a 4/4 form and stacked three identical cells in a bar; that is the
class section 2.13 measured on Bach's own 1009 in seven bars, so by section 8.6 it is S5's and not the
line's. **A seventh thing the build settled, found by measuring rather than by reading the output: a
cell may not repeat the one before it where the law forbids a repeat.** The figure mine classes a pair
by its OUTPUT -- an exact repeat is a shared exact id -- so a re-fit or a new shape that realises the
cell before it note for note breaks the same law whatever it was drawn as, and 44 of 25,800 pairs did.
The identical realisation is one path through the cell, so it is removed exactly: its weight comes off
the seat it sits in and off its own shape's share of that seat, and the forward draw subtracts it from
whichever option continues along it (`solo_line_cell_realise.realise`'s `avoid`). No retry, no
rejection, no knob; the rate is now 0 of 25,800, and the gate checks the PITCHES rather than the move
label. The `monotone_pitch_field` warning S4a carried is gone: the wider vocabulary sounds ten pitch
classes where the templates sounded nine.

**The plagiarism is gone, and that is checkable rather than felt.** S4a's seed 1000 opened `C2 G2 E3 D3
E3 G2 E3 G2`, which is BWV 1007's own first tile transposed; S4d's opens on none of Bach's pitches, and
the gate asserts that two seeds on one model and key share no cell. What the output now shares with the
corpus is the SHAPE — a rhythm and a contour — of which 31 of the family's 65 are written by more than
one prelude, covering four cells in five.

**Bob, blind, on seeds 1000 and 1001** (fed the `.note` file and the rubric, nothing else). **Both: NOT
fit to audition.** The two readings agree, which makes them worth acting on:

1. **No register arc — the loudest fault, and the same one S4a drew.** On 1000: *"the high point is B4 at
   bar 6, reached before the piece has earned a thing, then flattened into a plateau by twelve further
   visits ... the shape is corrugation, not an arch."* On 1001: *"a flat band throughout ... its high
   point is F♯4, bar 19, reached by leap, left by leap, at 22% of the span ... it wriggles in place,
   then sinks."* The bar tops confirm it: seed 1000 touches its ceiling of B4 in nine of 42 bars.
2. **The cell repeated identically reads as a hiccup** — 1001: *"the same four notes twice in a row,
   bars 2, 8, 37, 48 ... it is not a pattern, it is a hiccup; the ear hears the machine."*
3. **No close.** 1000 ends on D3, a semiquaver, mid-stride, its tonic undercut by IV; 1001 collapses
   into the cellar from bar 81 and stops on E2 inside a run. *"It does not end. It runs out."*
4. **Register thrown about** (1000, bars 3, 13, 26, 42): leaps of 17 to 19 semitones with no strand on
   either side. Ten intervals of 15 semitones or more in 644.
5. Two smaller ones: a semiquaver missing at 1001 bar 21 beat 3, and a G♯3/G♮3 false relation three
   semiquavers apart at its bar 26.

**Chaz, on the same two pieces** (architectural only).

- **Bob 1. Cause: the ceiling is a constant and the climb is unread.** `solo_line_windows._seat` sets
  `ceiling = apex_midi - (0 if the bar holds the apex else 1)` for every bar of the piece, so the line
  is bounded but never *aimed*, and the backward pass has no register objective to carry. The plan
  already holds what is needed and nothing reads it: `PlanApex` carries `climb`, `climb_start_bar`,
  `climb_semitones` and `climb_bars`, parsed by `solo_line_plan_parts.apex`, and the only reader in the
  tree is the trace line in `solo_line_trace.plan_lines`. **This is S4b, and it is unwired rather than
  unbuilt** — the measurement (§2.4) and the plan data are both already there.
- **Bob 2. Cause: mostly Bach's own rate, partly a mislabelled move.** Measured over 8600 adjacent pairs
  per habit, identical neighbours occur at 0.023 / 0.042 / 0.159 against the habits' own exact-repeat
  rates of 0.024 / 0.059 / 0.256 — so the bulk is the corpus reproduced, and what Bob hears as a machine
  is the missing BAR-LEVEL organisation the design already names (a repeat inside `AAB` reads as a
  pattern; the same repeat scattered reads as a stutter). The genuine defect is the remainder: 44, 21
  and 89 of those pairs were drawn as a RE-FIT and realised identically, which the figure mine's own
  classes forbid — a re-fit has a different exact id by definition. Location:
  `solo_line_cell_pick.draw_cell` draws the re-fit from the shape's whole mass, which contains the
  realisation identical to the cell before it. Fix: exclude that one realisation from the re-fit's mass.
- **Bob 3. Cause: not built.** The close is S6 (§8.5): no module writes the final sonority, so bar 42 is
  filled from the vocabulary like any other bar.
- **Bob 4. Cause: the seam census is pooled over the harmonic contexts, deliberately (§8.15).** The
  pooled table carries 1009's dominant-block seams, 50 of whose 51 fall and whose median is 11
  semitones; pooled, they license a 17-semitone leap in a bar that has no pedal under it. The plan
  already distinguishes the case (`plan.pedals`, `plan.block`), so the fix is to condition the seam on
  the pedal block rather than to narrow the table.
- **Bob 5.** The dropped semiquaver is a 3-note shape drawn mid-stream: the vocabulary pools three
  preludes of different note density, and 56 of the family's 598 cells are shorter than four notes. The
  false relation is the grid raising an applied dominant's third inside a bar whose other cells sound
  the natural; the line writes natural pitch and has no rule against sounding both spellings of one
  class inside a bar (the same class as the two-voice engine's same-moment cross relation).

**What this settles about the two rulings.** R8 is done and the plagiarism is gone; R9 is not started.
Bob's verdict is that the piece is still not fit, and four of his five faults are stages this ruling
never touched — S4b (unwired), S6 (unbuilt), the seam's pooling (S4a's, recorded) and the bar-level
organisation (§12's own named gap). **The next work is S4b, and it is the smallest of them: the climb is
measured, promoted and carried on the plan, and only the ceiling reads the apex.**

## 13. The upper strand: compound melody as an object (2026-09-18)

The operator asked: *"bach's cello suites demonstrated compound melody. are we doing this?"* The answer
was **no, the bass half only** — §8.1 decided that implied polyphony is *"a CONSTRAINT on the line, never
an object ... Those are checks, not voices."* He then chose this over R9 and over S4b. This section
overturns §8.1's second paragraph and nothing else: the bass anchors (S3d), the walk, the cell grammar
(S4d) and the seam all stand exactly as built, and an upper anchor joins the lower one.

### 13.1 The output convicts the design, in one table [MEAS]

Per bar, the lowest note is the strand the plan draws and the highest is the one it does not. Bach at the
bar grain (`strands.yaml`'s `chord_window_series`, windows folded to bars) against the two S4d composes:

| | BWV 1007 | seed 1000 (its model) | BWV 1009 | seed 1001 (its model) |
|---|---|---|---|---|
| top moves by STEP | 0.463 | **0.220** | 0.333 | 0.299 |
| top moves by LEAP | 0.341 | **0.634** | 0.448 | 0.529 |
| top median move | **1** semitone | **4** | 2 | 3 |
| bass moves by LEAP | 0.390 | 0.512 | 0.322 | 0.460 |
| bass-to-top gap, median | 16 | 18 | 15 | 14 |
| gap p10 / p90 / max | 8 / 22 / 26 | 12 / 26 / 33 | 8 / 22 / 26 | 9 / 20 / 23 |

**The lower strand is an object and it behaves like Bach's; the upper strand is not an object and it does
not.** That asymmetry is exactly the asymmetry in the code, and it is the whole diagnosis.

Two refinements matter, because the obvious reading of the table is wrong:

- **The BAND is not the fault.** Seed 1001's gap sits inside 1009's at every point. A band that lands
  right on one model and 4-6 semitones wide on the other is a band nobody drew — it is the arithmetic of
  `[bass anchor, constant apex]` — but width is the *consequence*. The object is the MOTION.
- **The motion is wrong on both models**, and worst where Bach is most conjunct. 1007's top moves one
  semitone at the median and steps in 0.463 of its bar lines; seed 1000's moves four and steps in 0.220.
  A top that leaps 0.634 of the time belongs to no prelude in the family — the family's widest is 1011's
  0.552, and the three models' are 0.341 / 0.452 / 0.448.

**Why it comes out near the family's average rather than near the model's.** Nothing plans the top, so it
is whatever the pooled cell grammar leaves. This is §12.1's sixth finding again, one layer up: *the exact
repeat is a habit of a PIECE, not of the family*, and pooling describes no prelude. 1009 sits at the
family's leapy end, so seed 1001 looks nearly right by accident; 1007 is the conjunct outlier, so seed
1000 is furthest from its own model.

This is also the cause of **Bob's fault 1 and fault 4** stated as one number. He heard *"corrugation, not
an arch"* and *"register thrown about"*; both are `top median move = 4 semitones, leap 0.634`.

### 13.2 The upper strand is a VOICE, and the measurement says so three ways [MEAS]

All from `strands.yaml`, which has carried this since M3 and which no code has ever read.

- **It is conjunct where the bass is disjunct.** Top step 0.463 / 0.484 / 0.333 against bass step
  0.188 / 0.418 / 0.314; top median move 1-2 semitones against the bass's 2-3. The bass is a series of
  re-struck pedals joined by leaps (§2.6); the top is a line.
- **It arrives late, where the bass opens.** `top_first_strike_position` first_onset 0.167-0.265 against
  `bass_first_strike_position` 0.352-0.720. The bass plants the window; the top is reached inside it.
- **Its tendency tones resolve IN ITS OWN REGISTER, which is what makes it a strand and not a statistic.**
  A sounded seventh steps down in the next window 0.75-0.935 of the time, against 0.245-0.528 for the same
  step an octave away, and `negative_results.seventh_test_not_register_specific` is empty — no part fails
  the control. Leading tones rise at 0.714-1.0 against 0.389-0.938.
- **It carries pedals of its own**: `top_pedals_2_plus_bars_under_moving_roots` is 6 in 1007 (all
  *alternating* — the bars 31-36 bariolage, where the A3 is the half bar's top in 7 of 12 and its bass in
  only 2) and 4 in 1008. §8.3's pedal machinery is bass-only and this is its mirror.

### 13.3 Two joint tables, derived from the same file, that forbid the obvious design [MEAS]

S3d's gate failed once already on independent weights that Bach ties (§8.13's outcome: *"a falling step
lands on an inversion, never on a root"*). Both ties exist for the top as well, and this time they were
found on paper.

- **The top's move is conditioned on the BASS's move at the same bar line.** Top leap share, given what
  the bass did:

  | | bass same | bass step | bass leap | unconditional |
  |---|---|---|---|---|
  | 1008 | 0.091 | 0.429 | **0.621** | 0.456 |
  | 1009 | 0.483 | 0.300 | **0.600** | 0.461 |
  | 1010 | 0.214 | 0.172 | **0.571** | 0.337 |
  | 1012 | 0.133 | 0.344 | **0.560** | 0.354 |
  | 1007 | 0.353 | 0.444 | **0.136** | 0.271 |

  In five of six the strands move TOGETHER — the bass leaps and the top leaps, the bass holds and the top
  holds (1010 bass-same to top-same 0.500, 1012 0.622). **1007 is the exception and it inverts the rule**:
  its bass leaps while its top steps, 0.500 of the time. That is a per-model table, never a family one.
- **The arriving member is conditioned on the move.** A top LEAP lands on the root (1007 0.54, 1009 0.34);
  a top STEP lands on the third (1007 0.35, 1008 0.45) or a non-chord tone (1007 0.22); a top that HOLDS
  becomes a non-chord tone (1008 0.75). A held top over a changing chord *is* the suspension, and the
  measurement names it without being asked.

### 13.4 The design (S3e, the top anchors)

> **SUPERSEDED IN ITS GRAIN by S3i (section 19), 2026-09-19.** Everything below stands except that the
> roof is drawn once per FIGURE WINDOW and not once per bar: the strand whose motion this models changes
> pitch 2.0 times a bar in BWV 1007 and 3.0 in BWV 1009, and one pitch a bar is a quarter of that rate.
> The per-bar `by_bass_move` table survives and still governs the move that crosses a bar line.


The walk plans a BAND per bar — a floor and a roof — where it planned only a floor. Everything is the
mirror of §8.13, deliberately, because the bass chain works and its gate taught the lesson.

- **The object.** A `TopAnchor` per bar: its pitch, the member of the bar's chord it sounds, and what
  decided it (drawn, a top pedal run, the apex, the close). `FormalPlan` carries it beside `bass`.
- **Drawn after the bass, conditioned on it.** The bass chain runs first and is untouched — S3d stays
  byte-identical — and the top chain then draws with every bass anchor known, so the joint tables of
  §13.3 are available to it and the gap never has to be repaired afterwards.
- **The chain** is the same exact conditioned sampling: backward messages over segments, then a forward
  draw. **Fixed by the architecture:** a top pedal run holds one pitch (`strands.yaml` `pedals.top.runs`);
  the apex bars take the apex seat — so `apex_seat` stops being a global ceiling and becomes one anchor of
  this chain. **Drawn elsewhere:** the member and octave, weighted by the model's own
  `into_free[member][move]` times the family's size shares, **times the bass-move conditioning of §13.3**,
  and refused outside the model's own gap band.
- **The climb wires S4b as a consequence, not as a stage.** `PlanApex.climb`, `climb_start_bar`,
  `climb_semitones` and `climb_bars` are parsed and carried and read only by the trace. They become the
  top chain's constraint over the climb's bars: the roof is what climbs, which is what a register arc IS.
- **The line reads the roof as its ceiling, and must REACH it.** `solo_line_windows._seat` sets
  `ceiling = apex_midi - (0 if the bar holds the apex else 1)` for every bar; it reads the bar's top
  anchor instead. `positions()` then runs from the bass anchor at position 0 to the top anchor at
  position `height`, and the cell machinery carries **two** state bits where it carries one — touched the
  floor, touched the roof — because a roof that is only a bound reproduces the same corrugation one
  octave lower. `solo_line_cell_weights` already proves the pattern: *"carrying the bit rather than
  restricting the register is what lets the realiser draw from either mass exactly."*
- **What is NOT done: no slot-to-voice map.** §8.1's first refutation stands and is untouched — across 81
  re-fits the figure never once keeps its slot-to-chord-member map (§2.10), so a strand may not be a
  planned voice projected onto the figure's slots. A strand here is a PITCH per bar that the line must
  reach, exactly as the bass anchor is a pitch per bar the line must sound. Which cell inside the bar
  carries it is drawn, never fixed: Bach's top arrives at the window's first onset only 0.167-0.265 of
  the time, and the existing `touched` machinery already lets any cell of the bar carry the anchor.

**The measurement comes first (M-K).** Under R7 every promoted number is a verbatim mined leaf, and the
two joint tables of §13.3 exist in no mined file — they were derived here from `chord_window_series`. So
`tools/research/mine_cello_prelude_census.py` gains a `top_anchors` statistic mirroring its `bass_anchors` (one per
bar, on the same hand roots, over the R1 family): `into_free[member][move]`, `into_fixed`, the step and
leap sizes, the band, **`by_bass_move`**, and the gap band. That is promoted into
`data/grammars/cello_prelude/walk_top.yaml` and a `top` block in each model file, and
`cello_prelude_grammar_test.py` re-derives every number as it does for the bass.

### 13.5 What this predicts

Written before the build, on paper, per `way_of_working.md`:

- Seed 1000's top step share moves from 0.220 onto 1007's own 0.463 and its median move from 4 semitones
  to 1, because the top series is drawn from the model's table instead of falling out of a pooled cell
  grammar. Seed 1001's moves from 0.299 onto 1009's 0.333 — a small change, because it was already near.
- Its gap moves from median 18 / p90 26 / max 33 onto 1007's 16 / 22 / 26, as a consequence of the roof
  being drawn rather than by any width rule.
- The apex is reached at the plan's climb instead of the ceiling being touched in 9 of 42 bars, because
  no two bars share a ceiling any more.
- Bob's fault 4 shrinks but does not vanish: a seam *inside* a bar now crosses a drawn band, but a seam
  *across* a bar line still draws from the census pooled over the three harmonic contexts (§8.15).
- **The narrow bars come back, and that is the point.** Bach's gap p10 is 8 semitones and he writes bars
  far tighter — 1007 bar 35 spins 16 notes inside 5 semitones, 1010 bar 57 inside 4 — while seed 1000's
  narrowest bar of 42 is 9 and its p10 is 12. The composed line has no narrow bars at all. Narrow windows
  are 1.1%-10.9% of the family and they are full-length windows, not short ones (checked before designing,
  because a cell needs room: a 4-6 semitone band is 3-4 diatonic positions, which the cell grammar fills).

### 13.6 What the goal requires that this does not address

- **The close (S6), the bar-level shape organisation (§12's gap), `literal_repeat` (S5) and R9** are all
  untouched. Bob's faults 2 and 3 survive this entirely.
- **The INNER strand is still nothing.** `inner_chord_tone_share` is 0.607-0.856 and the inner non-chord
  tones are lines rather than arpeggio members — passing 0.484-0.694 against a chord-tone baseline of
  0.149-0.239, leap-both 0.105 against 0.457 — so there is a third measured strand between the two anchors
  and this design draws only the outer pair.
- **The seventh's resolution is a weight on the chain, not a guarantee.** §2.11 counts 76 of 87 sevenths
  resolving down in register and exactly 1 genuinely unresolved; a drawn chain reproduces a rate, and only
  a rule would reproduce the 1. Whether that gap is audible is the ear's.
- **The gap band is per model and the models are two.** R5 builds 1007 and 1009; 1008's numbers are
  family-pooled, so a piece on the 1008 model draws a band nobody measured for it.

### 13.7 S3e as built: what the measurement settled, and what it cost (2026-09-18)

**A note on the two gap figures.** §13.1's table reads `strands.yaml`, whose gap is the top above the bar's
LOWEST SOUNDING NOTE; the promoted `gap` (census statistic 9, `walk_top.yaml`) is the top above the bar's
BASS ANCHOR, which is what the chain draws and what the line stands on. They differ in the bars where the
anchor is not the bar's lowest note (§8.13's own definition: a passing note below the anchor is not the
bass). The design uses the anchor figure throughout; §13.1's is the diagnosis, not the target.

**Three things the build settled, each found by the gate rather than by reading the output.**

- **A class's share must be applied to the CLASS, not to each of its pitches.** A repeat offers exactly one
  pitch and it is always writable and in band; a step offers four, each of which must be diatonic in this
  bar's key, inside this model's gap over this bar's bass, and on a member the model's tops take. Weighing
  every pitch on its own therefore let FILTERING decide the class, and the roof repeated 0.389 of the time
  against BWV 1007's 0.195. Drawing the class first at its measured share and the pitch within it second --
  the order `solo_line_line` already draws a move and then the cell that fills it -- put it on 0.204.
- **The gap is a HISTOGRAM, not a range.** Admitting the model's band uniformly crowded the line into
  registers Bach barely used: he wrote a gap of 3 semitones once in 179 bars and one of 12 twenty-nine
  times, and a bar of three diatonic seats must still sound both its anchors and land where the chain asks.
  12 seeds of 200 had no line at all. The census had promoted `gap.sizes` and nothing read it; weighting by
  it dropped the refusals to nothing and put the realised gap exactly on Bach's -- p10 8, median 16, p90 22
  against his 8 / 16 / 22.
- **A member's weight is spread over the pitches that sound it.** The same error one level down: `members`
  counts MEMBERS, and a diatonic window holds four non-chord degrees against the triad's three, so a
  per-pitch weight hands the count to whichever member has most seats. The roof was a non-chord tone 0.486
  of the time against the model's own 0.195.

**Outcome: the prediction of §13.5 is met on the model it was measured against.** Five confirming composes
in C, seeds 1000-1004, against the same seeds at S4d:

| | Bach 1007 | S4d | S3e |
|---|---|---|---|
| top moves by STEP | 0.463 | 0.220 | **0.464** |
| top moves by LEAP | 0.341 | 0.634 | **0.333** |
| top repeats | 0.195 | 0.146 | **0.206** |
| top median move | 1 | 4 | **2** |
| bar span p10 / median / p90 | 8 / 16 / 22 | 12 / 18 / 26 | **8 / 16 / 22** |
| bars touching the piece's ceiling (of 42) | -- | 8 | **3** |

The 1009 model keeps its class shares (repeat 0.199) but steps 0.264 against Bach's 0.333 and leaps 0.537
against his 0.448. **The cause is upstream and this is what makes it visible:** the top's class is drawn
conditioned on the BASS's class at the same bar line (§13.3), and S3d's own bass leaps 0.460 on this model
against Bach's 0.322. A strand drawn faithfully from a bass that leaps too much leaps too much. That is a
finding about S3d, not about S3e, and it could not be seen before the top was an object.

**Composes.** Seeds 1001, 1002 and 1004 are error- and warning-clean. Seed 1000 carries one
`literal_repeat` and seed 1003 four -- every error of the five is that one kind, the class §2.13 measured
on Bach's own 1009 in seven bars and §8.6 assigns to S5, not to the line. S4d's seeds carried 0 and 3 of
it; the tighter band makes an identical cell likelier, because fewer pitches are available to distinguish
two cells on one chord.

**Gate.** 65 checks over 200 draws per model, plus the move-share sweep of every habit against every model.
Every draw keeps every rule; every bar sounds the bass it stands on **and reaches the roof it is drawn
under** (the new check, and S3e's own heart); an exact repeat never crosses a bar line or a root change;
the moves sit inside the drawn habit's bands; a leap lands on a chord tone inside the family's band; no
seed is refused. lawcheck clean; every new and edited module measured directly against M008 (the largest is
63 statements of 80).

**One gate check is RED and is not patched.** `check_a_cell_opens_where_the_family_opens` compares the cells
that sound NEITHER anchor against the family's opening table, and that population is now doubly selected:
with the band at Bach's own width the root above the anchor is frequently reachable only AT the anchor, so
root-opening cells are recruited into the anchor-carrying masks and the residue is depleted (1009 opens on
the root 0.195 of the time there against the family's [0.236, 0.309]). Pooled it is the mirror image --
0.312 against the same band -- because two anchors now pull more of the line than S4d's one did: 0.63 to
0.75 of cells touch an anchor. **Both populations fail by about four points and every anchor-keyed split is
biased the same way, so there is no fair population to move the check to, and widening its band to pass
would be exactly the knob the method forbids.** The realiser's own table is unchanged and its other
distributions all sit inside the family's. This wants the operator's ruling: it is either a real cost of
planning two anchors (and the check must be rebuilt against a reference measured the same way, which the
mined files do not carry) or a reason to weaken the roof from "must reach" to "may reach".

### 13.8 What S3e does not address

Everything in §13.6 stands. Added by the build:

- **The roof can never be a SEVENTH.** The grid carries triads (§8.12 left the seventh to the line), so no
  pitch class of a bar's chord is a seventh and the model's own count for it -- 0.171 of 1007's tops, 0.138
  of 1009's -- is unspendable. That mass falls to the non-chord tone, which is why the roof is one 0.44 and
  0.33 of the time against the models' 0.195 and 0.100. It is the same limitation §8.13 records for the
  bass, and it closes when the grid carries the seventh by weight.
- **The apex bars are not held to the gap**, by design (§13.4), and they are now the only place the band is
  open: the composed maximum span rose from 33 to 36 semitones, three octaves, in the three bars that hold
  the apex. Whether an apex reached over a bass three octaves below reads as an arch or as a hole is the
  ear's -- and blind Bob answered it without being told to look: seed 1002's bar 41 is *"three low notes dumped into the middle of the final climb, puncturing it"*. It is the one thing S3e made wider rather than narrower.
- **The top's median move is 2 semitones against BWV 1007's 1.** The class shares are exact; the size
  within a class is drawn from the family's pooled step and leap histograms, and the models' own medians
  differ. Recorded, not gated.
- **The INNER strand is still nothing**, and S6, S5, R9 and the bar-level shape organisation are all
  untouched. Bob's faults 2 (the repeated cell) and 3 (no close) survive S3e entirely.

### 13.9 The apex must be RESERVED, not merely placed (found by Bob, 2026-09-18)

S4a bounded every bar by `apex_midi - (0 if the bar holds the apex else 1)`, so no free bar could reach
the piece's highest note. Replacing that constant with a drawn roof dropped the guarantee silently: the
apex pitch sits inside the family's own top band, so a free bar could draw it. BWV 1009 places its apex at
**bar 48** and a free roof reached it at **bar 6**, after which the ceiling was touched in 9 of 88 bars.

Blind Bob heard exactly that, without being told what to look for: *"The piece reaches its highest note in
bar 6. It never goes higher. Bars 21, 24, 34, 36, 44, 48, 49, 66 all rise and bump the same ceiling and
come down again, so the ear stops believing in the ascents -- they are the same gesture eight times, not an
intensification."* Holding every non-apex bar strictly below the apex seat puts it back: 1 of 88 bars, and
that bar is 48. The 1007 model is unchanged (3 of 42, its own three apex bars), which is why the regression
was invisible on the model S3e was measured against -- 1007's apex in C sits at the top of the band anyway.

### 13.10 Bob, blind, on the two error-clean seeds (2026-09-18)

Fed the `.note` file and the rubric, nothing else. **Both: NOT fit to audition** -- but the two readings
settle what S3e did and what it did not, because they disagree about the arc and agree about the strands.

**The register arc is FIXED, and he says so unprompted** (seed 1002, the 1007 model, where the rubric
forbids unearned praise): *"it genuinely goes somewhere over the whole span: a rise through bars 7-15, a
real sag into a narrow G2-D3 trough at bars 21-24, then a long climb to a top C at bars 39-42 and a descent
off it. That arch is audible and it is the only structural thing in the piece that works."* At S4d the same
reader called the same model *"corrugation, not an arch"*. That is the measurement of S13.7 heard rather
than counted, and it closes Bob's fault 1 of S12.1.

**Compound melody is HALF built, and both readings name the missing half identically.** Neither hears two
strands. Seed 1002: *"One line. Not two strands, and this is not close ... these low notes recur at no
consistent pitch, on no consistent beat, and at no consistent interval ... The ear cannot hold a bass it
cannot predict."* Seed 1001 states the principle outright: ***"Compound melody needs registral AND metrical
invariance; only the first is here, and intermittently ... A pedal the listener cannot predict is not a
pedal -- the ear re-folds it into the one line."***

**That is precisely the half S3e built and the half it did not.** The two anchors now have planned PITCHES
and the gate proves every bar sounds both. Where in the bar they are struck is drawn by nothing:
S8.13 deferred it in its own words -- *"Where in the bar the anchor is struck and how often (slot 0 in
about half the bars; restated in 0.79 / 0.62 of figure windows, S2.6): the line's, S4"* -- and S4 never
built it. Measured on seed 1002: the bar's lowest note falls on beat 1 in **0.405** of bars and scatters
over 12 distinct pitches across 19 semitones, against Bach's `bass_first_strike_slot_0_share` of
0.449-0.720 and a role law that seats his bass on D3, G2 and A3. Bob's prescription -- *"the bass needs a
clock: a fixed register and a fixed beat it sounds on, every bar, without exception"* -- is a restatement
of two facts `strands.yaml` already carries (`first_strike_slot`, `first_strike_metric_level_in_bar`,
`strikes_per_bar`) and no code reads.

**His other faults are all stages this ruling never touched.** No close, on both (S6, unbuilt) -- *"I did
not hear the piece finish; I heard it get cut off"*. Literal half-bar self-repetition at 1002's bars 21,
24, 31, 34 (S5, and the drawn habit). Static single-harmony bars. Unreturned register tears at 1002's bars
10, 15 and 41, of which he calls bar 41 the damaging one -- *"three low notes dumped into the middle of the
final climb, puncturing it"* -- which is the apex bars' exemption from the gap band (S13.8), the one place
S3e made the register wider rather than narrower.

**So the next work is the CLOCK, and it is measured, promoted-able and unbuilt.** It is worth more than
S6 or R9 on the evidence of two independent blind readings that named it without being asked.

## 14. S3f, the bass clock: WHEN the anchor sounds (2026-09-18/19)

S3e gave the two strands planned PITCHES and the operator heard one voice: *"still only one voice jumping
around, not 2 in harmony"*. Blind Bob had said the same thing twice without being asked, and said what was
missing: *"compound melody needs registral AND metrical invariance; only the first is here"*, and *"the
bass needs a clock -- a fixed register and a fixed beat it sounds on, every bar, without exception"*.

### 14.1 The measurement: Bach's bass is PERIODIC, ours was not [MEAS]

The strike RATE was already right. What was wrong was the moment.

| | S3e | Bach 1007 |
|---|---|---|
| anchor strikes per bar | 1.93 | 2.17 |
| bass opens the bar | 0.38 | 0.45-0.51 |
| **gaps between strikes inside a bar** | **11 different values** | **one per pedal run** |

`strands.yaml` reads a `modal_strike_period_onsets` off every one of 1007's bass pedal runs and gets a
single number each time: **8, 8, 2, 8, 8, 16, 8, 2**. Eight onsets is the half bar -- the model's own
`figure.window`. Ours took gaps of 1, 2, 3, 4, 5, 6, 7, 8, 9, 12 and 14 in one piece. A stream the ear
cannot predict does not segregate, which is exactly what both readers reported.

**The `figure` block gets its new role.** S12 retired it from the line and said "section 13 gives it its
new role"; this is it. The figure unit is not what the line draws any more -- it is what the BASS counts.

### 14.2 The design

> **The ROOF's half of this is superseded by S3i (section 19):** both anchors now run on the FIGURE
> WINDOW's clock, where S14 ran the floor on the window and the roof on the bar. The floor's clock, which
> is what this section measures, is unchanged -- but it is now DRAWN BEFORE the roof, because what a
> window's cells may do decides which roofs they could ever reach (S19.4).


- **The clock's period is the model's `figure.window`** -- 1007's half bar of 8 sixteenths, 1009's beat.
- **Which windows carry the anchor** is drawn per bar; over a PEDAL it is exact, because that is where
  the periods were measured and where a listener can hold a second voice at all.
- **A carrying window OPENS on the anchor** at `opens_window` (0.524 / 0.437), pinned in the OFFER so the
  backward pass and the forward draw cannot disagree. *(2026-09-23, #0491: those two figures are the
  MARGINAL over every window, clear ones included, and the pin is drawn only in a carrying window, so it
  pinned too few -- 0.41 of 1007's windows against Bach's 0.51. The model now carries the conditional,
  the share of carrying windows that open on the anchor, read over the weave's no-adjacency windows:
  0.629 / 0.554. `cello_prelude_rules_layer.md` S5.)* This second draw is what makes the period audible:
  a strike somewhere in an eight-sixteenth window can fall on any of them, and pinning the grid while
  leaving the pitch free elsewhere left the gaps as ragged as before.
- **The clock is EXCLUSIVE**: a cell outside a carrying window may not sound the anchor at all. Bach's
  1007 pedal strikes 0.113 of its onsets against the 0.125 a strict period would give -- he sounds his
  bass slightly LESS often than the grid allows and never off it.
- **The piece ends ON its anchor** (`solo_line_cell_chain._final`). S8.13 measured that the final bar's
  anchor is the tonic at its lowest seat in 3 of 3 of the family, and the line simply ran past it: seed
  1002 struck its C2 on the last beat and left for a semiquaver E2. That is the operator's *"final
  cadence note missing"*, and it is one line -- not S6, which is still unbuilt.

### 14.3 The two bits run on DIFFERENT clocks, and that broke the invariant

The roof is a bar-level object; the floor now resets at every figure window. Requiring BOTH at the bar
line therefore contradicts the window clock -- at a bar end the floor bit only ever reflects the LAST
window -- and the gate caught it as bars that never sound the bass they stand on, on both models. The
bar line requires the ROOF; the floor is the window clock's, and every bar still sounds its bass because
every bar has at least one carrying window. **The apex bars, which the clock exempts (their band is the
architecture's and spans three octaves), carry their first window for exactly that reason.**

### 14.4 Outcome [MEAS]

Seed 1002, the operator's own comparison, at his approved tempo:

| | S3e | clock |
|---|---|---|
| strikes on the grid (slot 0 or the half bar) | 28% | **62%** |
| commonest gap between strikes | 4 | **8 -- the half bar** |
| strikes per bar | 1.93 | **2.19** (Bach 2.17) |

**Operator, on the rendered pair: *"clock2 is very close, starting to hear 2 voices well"*, and on the
close: *"fixed sounds right"*.** That is the first time in this Form's life that a listener has reported
two strands. Seeds 1000 and 1002 compose error- and warning-clean.

### 14.5 What WAS broken, and the measurement that fixed it (resolved 2026-09-19, S14.7)

Kept as written because it is the diagnosis the repair was built on; S14.7 is the outcome.

#### The diagnosis as it stood

**The 1009 model does not compose at all** (seed 1001 refuses in its last bar). The carrying rate is
derived from `restated`, which is the wrong quantity: its denominator is the figure windows inside LONGER
chord windows, not "every window after the first", so it yields 1.79 strikes a bar on 1007 where Bach
makes 2.17, and 2.23 on 1009 where he makes 1.86. On 1009, whose figure window is one cell wide, that
puts the bass in 2.2 of every 3 cells and leaves the upper strand no cell of its own.

**The right quantity is measured and promoted and NOT read**: `census.yaml`'s new
`bass_anchors.strikes_per_bar`, split by context because the two are different habits --

| | free bars | pedal bars |
|---|---|---|
| BWV 1007 | 1x10, 2x6, 4x1, 10x1 | **2x14**, 1x6, 3x1, 6x1, 7x1, 8x1 |
| BWV 1009 | **1x33**, 2x10, 3x9 | **3x18**, 1x11, 2x7 |

1009 strikes its anchor ONCE in 33 of its 52 free bars. Four attempts to draw from this histogram instead
all refused in the CLOSE region, on every seed, for a reason not isolated -- so the wrong rate is kept,
knowingly, because it is what the approved audio was drawn with. `clock.strikes_free` and
`clock.strikes_pedal` sit in both model files, promoted and unused, for whoever picks this up.

### 14.6 What this does not address

> SUPERSEDED IN PART by S14.7 (2026-09-19): the two red checks that were the 1009 model refusing are
> resolved -- one is green, the other halved from 182 of 200 seeds to 95 -- and a different one turned
> red. S14.7.9 carries the live ledger. The rest of this list stands.

- **S6 is still unbuilt.** The piece now ends on its tonic, held for a beat; S8.5's final sonority (the
  root doubled two octaves above the bass, rolled) is not written.
- **`literal_repeat` got worse, not better**: pinning a window's opening note to the anchor makes
  consecutive windows start alike. Seed 1003 carries 5 and seed 1004 one, where S3e's carried 3 and 0.
  (Under S14.7 seed 1003 carries 8. A different repeat grain -- three identical ADJACENT notes inside
  one cell -- is #0491.)
- **The upper strand has no clock.** Everything here is the bass. Bach's top arrives at a LATER onset
  0.70-0.79 of the time (S13.2) and nothing draws that; the roof is still only a pitch.

### 14.7 S3g, the clock's COUNT: two mined tables that disagree, and the reading that reconciles them (2026-09-19)

S14.5 named one defect (a wrong carrying rate) and reported that every attempt to replace it refused in
the close. Both halves were true and they were two different faults. Read in the chain, the close refusal
is not about the rate at all.

#### 14.7.1 The close refusal: the clock forbade the note the close arrives on [MEAS]

`solo_line_cell_chain._final` requires the piece's last cell to END on its bar's anchor -- S8.13 measured
that anchor is the tonic at its lowest seat in 3 of 3 of the family, and it is the operator's *"fixed
sounds right"*. The clock is EXCLUSIVE: a window it does not carry may not sound the anchor at all. So a
piece whose LAST figure window fell off the clock forbade its own final note, and the backward pass died
one cell earlier with every state zero. Read off seed 1001's own offers:

| window | bar | figure | carries | live masks |
|---|---|---|---|---|
| 261 | 88 | 0 | yes | floor |
| 262 | 88 | 1 | **no** | none, roof |
| 263 | 88 | 2 | **no** | none, roof |

Neither of the last two windows offers a single realisation that sounds the floor, and `_final` asks for
`(seat 0, floor|roof)`. 1009 draws two windows a bar at 0.617, so its last window stayed off the clock
0.383 of the time -- 38% of its seeds, dead, in the last bar. **The fix is one line and it is not a rate:
the piece's last figure window carries, exactly as a bar's first one does, because the piece's last note
IS a strike.** It is not additionally pinned open: `_final` fixes that cell's end, and pinning its start
as well would decide where a one-cell arrival begins, which nothing measured.

This is why the four attempts of S14.5 all died in the close whatever rate they drew: a lower rate leaves
the last window off the clock MORE often, so every honest replacement made the contradiction likelier.
The close had to be repaired first, and then the rate could move.

#### 14.7.2 The second refusal is the roof, not the close [MEAS]

With the close repaired, 1009 still refused on other seeds -- seed 1007 at bar 84, mid-piece. The chain
says exactly why. Bar 85's three windows drew: window 0 carrying AND pinned open, window 1 free, window 2
carrying AND pinned open. A pinned cell starts on the anchor, and bar 85's band is 21 semitones (MIDI 41
to 62), so no pinned cell can reach the roof:

| window | carries | pinned | the realisations it offers |
|---|---|---|---|
| 252 (85.0) | yes | yes | floor only, first note 0, **last note 0** |
| 253 (85.1) | no | -- | roof-touching ones all **end on the roof, seat 12** |
| 254 (85.2) | yes | yes | floor only, **first note 0** |

So bar 85's roof could only be reached by window 253, only by ENDING on it, and window 254 then had to
open 21 semitones lower on the anchor -- a seam the family never writes, weight 0. The bar was dead
because reaching its roof left the line where the next pinned window could not be entered from.

**The root is not the roof requirement and not the pin: it is the COUNT.** A bar that carries the anchor
in every window has no window left for its roof, and the roof is a bar-level object while the floor is the
window clock's (S14.3). Weakening the roof to a bound is refused (S13.1: bounded, the top leapt 0.634 of
the time against Bach's 0.341), so the count is what must be right.

#### 14.7.3 Two mined tables that appear to contradict each other [MEAS]

`strands.yaml` `figure_level.bass.strikes_per_window` -- the share of figure windows in which a bass
sounds at all:

| | 1007 | 1008 | 1009 | 1010 | 1011 |
|---|---|---|---|---|---|
| windows | 84 | 187 | 254 | 181 | 52 |
| share striking at least once | **0.988** | 0.947 | **0.992** | 1.000 | 1.000 |

Read alone that says the carrying rate is ~1.0 and `restated`'s 0.792 / 0.617 are far too LOW. But
`census.yaml` `bass_anchors.strikes_per_bar` says the opposite for a free bar:

| | free bars | pedal bars |
|---|---|---|
| BWV 1007 (2 windows a bar) | 1x10, 2x6, 4x1, 10x1 | **2x14**, 1x6, 3x1, 6x1, 7x1, 8x1 |
| BWV 1009 (3 windows a bar) | **1x33**, 2x10, 3x9 | **3x18**, 1x11, 2x7 |

1009 strikes its anchor ONCE in 33 of 52 free bars, which cannot be 0.992 of three windows.

**The two measure different pitches, and that is the whole answer.** `strikes_per_window` counts each
window's OWN bass: in a free bar the bass MOVES window to window, so all three windows sound a bass and
they sound three DIFFERENT notes. `strikes_per_bar` counts the bar's one planned ANCHOR, which is only one
of those three. Over a pedal the window bass and the bar anchor are the same pitch, and the two tables
agree: 1007's pedal mode is 2 of 2 windows, 1009's is 3 of 3.

**Our model plans ONE anchor per bar.** So the clock's own quantity is `strikes_per_bar`, split by
context, and `restated` -- one share, no context split, denominated in the figure windows inside longer
chord windows -- could never have been it. The 0.99 window share is not a rate we can draw: it describes a
bass that moves inside the bar, which is S13.6's inner strand and is not built.

#### 14.7.4 The design (S3g)

- **Per free bar, draw a strike count `k` from the model's `clock.strikes_free`.** The number of carrying
  windows is `min(k, windows in the bar)`: our clock lets a window sound the anchor at most once, and
  Bach's extra strikes inside one window are the cell vocabulary's business, not the clock's.
- **The carrying windows are the bar's FIRST `c`.** The bass front-loads -- it opens the bar 0.45-0.51
  (S14.1) -- and the top arrives at a LATER onset 0.70-0.79 of the time (S13.2), so the roof lives in the
  windows the bass has left. That asymmetry is measured; an even spread of 2 in 3 is not.
- **A pedal bar keeps its EXACT clock**, every window carrying and pinned open. That is Bob's *"a fixed
  beat it sounds on, every bar, without exception"*, it is the modal strike period of S14.1, and it is
  the MODE of `clock.strikes_pedal` in both models -- which `clock()` now asserts, so a model whose pedal
  mode is not every window fails loudly instead of being quietly exact.
- **The piece's last figure window carries** (S14.7.1), whatever the count drew.
- The apex bars stay the architecture's, exempt as before (S14.2).

#### 14.7.5 What this predicts

- 1009's free bars fall from 2.23 carrying windows to **1.54**, so most free bars keep two windows clear
  of the anchor and the S14.7.2 squeeze cannot form. 1009 composes on every seed.
- 1007's free bars fall from 1.79 to **1.44**; its 24 pedal bars of 42 are untouched, so the change is
  confined to 18 bars and the pedal -- where the two strands are actually audible -- is unchanged.
- The realised strikes per bar FALLS on both models. That is not a regression toward S3e: S3e's fault was
  eleven different gaps inside one bar, and the period is untouched here. The grid share should hold.
- **1007's audio changes**, so the operator's ear decides it. His approved seed 1002 is a 1007 piece.

#### 14.7.6 Outcome [MEAS]

Measured on the composed `.note` against the trace's own planned anchor, bar by bar. A gap is in
quarter-notes, so the figure window is 2 for the 1007 model (its half bar) and 1 for the 1009 model.

| | 1007 model, seed 1002 | | 1009 model, seed 1001 | |
|---|---|---|---|---|
| | S3f | **S3g** | S3f | **S3g** |
| strikes per bar | 2.12 | **2.00** | 2.86 | **2.32** |
| free bars | 2.06 | **1.78** | 2.62 | **1.75** |
| pedal bars | 2.17 | 2.17 | 3.22 | 3.14 |
| strikes on the grid | 66% | **69%** | 77% | **81%** |
| commonest gap | 2 = the half bar | **2** | 1 = the beat | **1** |
| bars never sounding their anchor | 1 | 1 | 0 | 0 |

Bach's own, from `census.yaml`: 1007 free 2.0 / pedal 2.42, 1009 free 1.538 / pedal 2.194.

**The free bars are the win and they are now Bach's**: 1009's fell from 2.62 to 1.75 against his 1.538,
1007's from 2.06 to 1.78 against his 2.0. The PERIOD did not loosen -- the grid share rose on both models
and the commonest gap is still exactly the figure window -- so this is not a retreat toward S3e, whose
fault was eleven different gaps in one bar.

Composability, over seeds 1000-1014:

| | before | after |
|---|---|---|
| seeds that refuse | 5 (1001, 1007, 1010, 1013, 1014) | **1 (1010)** |
| seeds error-clean | 6 | **8** |

1010's refusal is in the BASS layer (*"no bass honours every fixed anchor from bar 1 to the close"*),
predates this work and is untouched by it. **Seed 1013 is the first error-clean piece the 1009 model has
ever produced.**

#### 14.7.7 Two latent holes this surfaced, both fixed

Neither is the clock's; both were reachable before and the new draw reached them.

1. **The barred literal repeat was subtracted twice, in two different scalings.** `solo_line_cell_pick`
   weighed a shape by `shape_mass - path_weight`, each of which had already been divided by the shape's
   own total, while `solo_line_cell_realise` gated on `reaching - barred` in unscaled units. A shape of
   three step tokens joins two positions EXACTLY one way (a step token has no freedom: one diatonic step,
   in its own direction), so when that one way is the barred one the true weight is zero -- and scaled
   separately it came out ~1e-19. The draw took the seat and the realiser then refused the cell the draw
   had promised it (*"the chain offered an unreachable pair"*, seed 1011). Both sides now read one
   function, `solo_line_cell_realise.surviving`: one subtraction, in the realiser's units, scaled once.
2. **The MOVE was gated on raw mass, not on what the bar left it.** `_tile` offered a move when
   `weights[move].sum() > 0`, which does not know about the barred repeat, so a move whose every cell
   here was the forbidden one could be drawn and then found empty (*"no cell of this pool fits the
   window"*, seeds 1011 and 1014). The seat list is now built once by `cell_seats`, the move is gated on
   it, and the draw is handed the same list -- one computation instead of two, and they cannot disagree.

#### 14.7.8 What this does not address

- **The PEDAL bars still over-strike on the 1009 model**: 3.14 against Bach's 2.194, because the exact
  clock is pinned to the bar's window count and 1009 has three windows to 1007's two. Its own histogram
  is 3x18, 2x7, 1x11 -- the mode is every window, which is why exactness stands, but the mode is not the
  mean. Drawing the pedal count too would bring 1009 to ~1.8 overall and would also LOWER 1007's pedal
  from 2.17 against his 2.42, where exactness is already the closest this clock can get. So the pedal is
  left exactly as the operator approved it; whether it is drawn is his ruling, and it is an A/B of its
  own, not a number to move under him.
- **The tessitura invariant is still unread.** Bach's median pitch is 53-54 in all six preludes
  (`register.yaml` `median_midi`: 54, 53, 53, 54, 53) and nothing draws it. Measured on the fourteen
  seeds that compose: 53 or 52 in nine of them, but 50 in seeds 1002, 1003 and 1014 and 55 in 1000 and
  1012. Seed 1002 is the one the operator heard as *"the tessitura leans heavily to the bottom"*, and it
  is STILL at 50. Deliberately not built here: it moves where the whole piece sits, so auditioning it in
  the same breath as the clock would confound the A/B this change needs.
- `literal_repeat` is unchanged in kind (S14.6). Seed 1003 now carries 8 where it carried 5.
- Everything S14.6 lists that is not the 1009 model: S6's rolled final sonority, the upper strand's own
  clock, the inner strand.

#### 14.7.9 The gate: one red fixed, one halved, one NEW [MEAS]

`tests/solo_line_line_test.py`, 65 checks, measured on master and on this branch. This is the honest
ledger, not a pass count: **5 red before, 5 red after, a different five.**

| check | master | S3g |
|---|---|---|
| `check_the_moves_sit_inside_the_drawn_habits_bands[1009]` | red | **green** |
| `check_a_seed_no_line_joins_is_rare_and_says_so[1009-F]` | red, **182 of 200** | red, **95 of 200** |
| `check_every_bar_sounds_the_bass_it_stands_on[1009-F]` | green | **RED** |
| `check_a_cell_opens_where_the_family_opens[1007-C]`, `[1009-F]` | red | red (unchanged) |
| `check_a_leap_lands_where_the_family_lands[1007-C]` | red | red (unchanged) |

**The halved one.** `no_line_joins` refuses where S14.7.2 says it would: bars 80, 82, 85, 87 -- the close,
never the last bar any more. Halving it is what fixing the count bought; the residue is the squeeze
itself, a bar whose roof can only be reached by a cell wedged between two anchor-pinned windows, and the
cure for that is the upper strand's own clock, which is unbuilt (S14.6). The gate's figure is a WORST
CASE, not the composed rate: it fixes `home_key: F` and runs one fixed figure habit (`_habits()[0]`),
where compose draws the habit per seed -- over seeds 1000-1014 only one refuses, and that one is the
bass layer.

**The new one, and it is a real cost, not an artefact of counting.** `check_every_bar_sounds_the_bass_it
_stands_on[1009-F]` fails on its population clause: *a cell that does not sound the anchor opens 0 steps
above its root 0.183 of the time, outside the family's [0.236, 0.309]*. The mechanism is the EXCLUSIVE
clock, not the count. A floor-excluded cell may not touch the anchor, and where the anchor IS the chord
root -- which is most bars -- that cell cannot open on the root either. S3g gives a 1009 free bar two
floor-excluded windows of three instead of roughly one, so the excluded population grows and its bias
becomes visible. **Bach's non-anchor cells DO open on the root 0.24-0.31 of the time, because his bass is
not exclusive**: he can sound the root in a cell that is not the clock's.

That makes this the THIRD check to convict the same thing S13.7 named -- an anchor-conditioned population
judged against an unconditioned family reference -- and it is the same owed ruling: is exclusivity a real
cost we accept, or does the clock need to admit a root sounding that is not a clock strike? **Widening
the band to pass is the knob the method forbids.**

#### 14.7.10 Bob, blind, on the two error-clean pieces -- and one fault that is OURS [MEAS]

Two isolated readers, one per piece, fed the `.note` and the rubric and nothing else. Both: **NOT FIT**.
Their top-three faults converge, and only one of the three is this change's.

**Not this change's, and already known unbuilt.** Both named the CLOSE first: *"the piece does not
cadence -- it runs off the edge of the page on an unaccented semiquaver"* (1002, bar 42) and *"the last
seven bars idle on the tonic and stop on a short bottom C on a weak beat"* (1013, bars 82-88, *"no
dominant chord anywhere"*). That is S6, unbuilt (S14.6). The 1013 reader also convicted the 17-bar
dominant pedal (bars 45-61, *"a fifth of the piece goes nowhere"*) and the apex being *"a stab, not a
summit"* -- S13.8 and the architecture's, not the clock's.

**Refuted by the corpus.** The 1002 reader called bar 7 beat 2 *"a dropped stitch -- one semiquaver of
silence in an otherwise unbroken stream"*. The trace says **0 rests**; that cell drew the family's own
shape `1.2.3|-1 -1`, whose onset grid starts at slot 1. Bach wrote it, twice in the mined vocabulary. Not
a fault.

**OURS, and measured.** Both readers independently named runs of three or more identical adjacent
semiquavers as a top-three fault -- 1002 bars 17 and 22, 1013 bars 42 and 72 -- *"three separate bow
strokes on one unchanging pitch for no harmonic reason"*. The planned cells are the family's three
double-repeat shapes, `-1 +0 +0`, `+1 +0 +0` and `-2 +0 +0`. **Bach writes those three shapes exactly
once each, 3 cells in 598 (0.5%).** We drew them 2 in 168 cells on seed 1002 (1.2%) and 5 in 264 on seed
1001 (1.9%) -- and 0 in 647 before this change. The mechanism: when the chain asks a cell to move ONE
diatonic step across four notes, a double-repeat shape is the only thing in the family that does it
exactly, and `shape_matrices` normalises each shape to its own total, so a shape whose tokens have no
freedom keeps its whole weight where a leap shape loses most of its realisations to the band. **A rarity
Bach wrote three times is being drawn as an ordinary option.** Filed separately: it needs Bach's
adjacent-repeat rate mined properly and a style law the checker can fail, which is S5's, and it is not
the clock.

Rests fell rather than rose: seed 1002 carried 4 holes before this change and 1 after, and the trace
reports 0 rest cells.

#### 14.7.11 Two modules split at the M008 cap

The pre-commit hook refused the first commit: `solo_line_line` reached 85 logical statements and
`domain_model_parts` 82, against M008's 80. Both were split along the seam the design already draws, not
trimmed:

- **`composition_model/solo_line_clock.py`** takes `clock`, `floors` and the two draws behind them. The
  clock decides WHEN the anchor sounds; `solo_line_line` draws WHAT fills the window.
- **`common/domain_clock.py`** takes `PlanClock`, joining `domain_bass` (which pitch a bar stands on) and
  `domain_top` (the roof it reaches) as the third strand of the plan in its own file.

Confirmed a pure move: seeds 1000-1004 recompose byte-identical `.note` files.

## 15. Where the line SITS: the tessitura, and a degree table counted twice (2026-09-19)

The operator, on seed 1002: *"the tessitura leans heavily to the bottom"*. `register.yaml` says Bach's
median pitch is **53 or 54 in every one of the six preludes, in every key**, and nothing in the engine
reads it. This section measures which layer the drift is in, and fixes the one thing that is a bug.

### 15.1 The band is right; the line sits LOW INSIDE it [MEAS]

The scale-free quantity is the bar median's HEIGHT IN ITS OWN BAR, `(median - lo) / (hi - lo)`. It
separates "the band is seated low" from "the line sits low inside its band". From `register.yaml`
`per_bar` for Bach, and from the composed `.note` for ours:

| | bars | piece median | bar lo | bar hi | span | **height in bar** |
|---|---|---|---|---|---|---|
| BWV 1007 | 42 | 54 | 44 | 60 | 16 | **0.653** |
| BWV 1008 | 63 | 53 | 45 | 61 | 13 | **0.562** |
| BWV 1009 | 88 | 53 | 43 | 60 | 15 | **0.600** |
| BWV 1010 | 91 | 54 | 41 | 60 | 18 | **0.571** |
| BWV 1011 intro | 26 | 53 | 40.5 | 60 | 17.5 | **0.707** |
| BWV 1012 | 104 | 57 | 51 | 64 | 12 | **0.500** |
| ours, 1002 (1007) | 42 | **50** | 43 | 58.5 | 16 | **0.525** |
| ours, 1000 (1007) | 42 | 55 | 45 | 64 | 16 | **0.500** |
| ours, 1003 (1007) | 42 | **50** | 43 | 57.5 | 16 | **0.500** |
| ours, 1013 (1009) | 88 | 52 | 45 | 60 | 12.5 | **0.433** |
| ours, 1001 (1009) | 88 | 53 | 47 | 60 | 12 | **0.444** |
| ours, 1007 (1009) | 88 | 52 | 44 | 60 | 15 | **0.430** |

**Every Bach prelude sits at 0.500 or above; every piece of ours sits at 0.525 or below.** The bands are
Bach's -- our bar lo and hi are within a semitone or two of his, and the span is his -- so the drift is
not the bass band and not the gap band. It is where the line's weight lies between the two anchors. On
the 1007 pair it accounts for about two semitones of the three-and-a-half we are low; on the 1009 model,
where we sit at 0.43 against his 0.60, it is the whole of it.

### 15.2 The `opening` table counts DEGREES and is spent per POSITION [MEAS]

`solo_line_cell_weights._opening` prices a cell's first note as `tables.opening[(position +
root_offset) % 7]` -- the family's share of the diatonic degree that note takes above the chord root.
Positions run from the bar's ANCHOR (0) to its ROOF, and a band of ten seats therefore sounds the low
degrees TWICE: positions 0 and 7 are both the root, 1 and 8 both the second, 2 and 9 both the third.
Each is given the degree's whole share, so a degree the band happens to sound twice is counted twice.

Measured on seed 1002's own 168 cells:

| degree above the root | ours | the family |
|---|---|---|
| 0 | **0.363** | 0.271 |
| 1 | 0.030 | 0.038 |
| 2 | **0.226** | 0.311 |
| 3 | 0.065 | 0.060 |
| 4 | **0.226** | 0.164 |
| 5 | 0.012 | 0.047 |
| 6 | 0.077 | 0.109 |

And that is precisely what the two red opening-table checks report, seen from the free population's
side: a cell that does NOT sound the anchor opens on the root **0.232** of the time on 1007 and
**0.183** on 1009, against the family's [0.236, 0.309]. The arithmetic: in a ten-seat band a
floor-excluded cell has one root seat (7) at 0.271 while the second and third degrees have two seats
each, so the weights sum to 1.349 instead of 1 and the root's normalised share falls to 0.271/1.349 =
**0.201**. The degrees that happen to sit twice in the band steal share from the ones that sit once.

**The identical mistake was found and fixed one layer up, and its docstring records the cost.**
`solo_line_top._offer`: *"The member's weight is spread over the pitches that sound it, never given to
each of them... a per-pitch weight hands the count to whichever member happens to have most seats here.
Measured that way the roof was a non-chord tone 0.486 of the time against this model's own 0.195."* The
top anchor learned it; the cell's opening never did.

### 15.3 The obvious repair is REFUTED by its own measurement (built, run once, reverted)

The design was: spread a degree's measured share over the positions of this band that sound it, equally,
in `_opening`. Prediction, written before the run: the per-position weights sum to 1 whatever the band's
height, so the free population's root-opening share rises from 0.232 (1007) and 0.183 (1009) toward
**0.271**, inside the family's [0.236, 0.309]; and the tessitura barely moves, because the spread halves
positions 0-2 and 7-9 by the same factor and carries no upward push.

**It went the wrong way.** Built, composed once on seed 1002, measured on its own 168 cells:

| | before | after the spread | the family |
|---|---|---|---|
| degree 4 | 0.226 | **0.167** | 0.164 |
| degree 5 | 0.012 | **0.060** | 0.047 |
| degree 6 | 0.077 | 0.131 | 0.109 |
| degree 2 | 0.226 | **0.190** | 0.311 |
| degree 0 | 0.363 | **0.363** | 0.271 |
| **root-opening share, cells that do NOT sound the anchor** | 0.169 | **0.103** | 0.271 |

The middle degrees landed on the family's numbers, which is the spread working. But the quantity the two
red checks actually measure moved AWAY from the family, and degree 0 did not move at all. Reverted.

**The diagnosis, which is the deliverable.** The spread as written violates the very law it was copied
from. `solo_line_top._offer` spreads a member's share over the **LIVE** pitches that sound it, and keeps
the whole share when some are dead: *"A class whose pitches are all dead ends contributes nothing and
keeps its share -- the draw renormalises what is left -- so a bar never borrows weight from a move the
model did not make."* For a floor-excluded cell position 0 is DEAD -- the exclusive clock forbids it --
so half of the root's share was spread onto a seat that cell can never use and was simply lost. That is
why exactly the excluded population got worse.

And degree 0 did not move because the table does not decide it: **83% of the cells that sound the anchor
open ON it, and those are the clock's PIN, not a draw.**

So the repair has to happen where LIVENESS is known, and that is the problem: `_opening` sits inside
`shape_rows`, whose `lru_cache` key is `(shape, height, root_offset)` and carries no floor or pin. The
floor and the pin are applied later, by `solo_line_cell_offer.offer`, to the already-summed matrices --
by then the opening weights are baked in and cannot be renormalised per degree. **Moving the spread to
the offer means moving the cache boundary**, and that cache is what makes 200 draws of a piece
affordable (`solo_line_cell_weights`' own docstring: "Two bars whose register has the same shape share a
cache entry"). Adding the floor bit to the key multiplies the entries; recomputing per window loses the
cache. That trade is the design question, and it is not a one-line change.

### 15.4 What is NOT built, with its target

**Where the line's weight sits between the two anchors is still a by-product.** The target is measured
and stated in S15.1: the bar median belongs at **0.56 of its band** at the family median, never below
0.50, and Bach shapes it as an arc over the piece (`register.yaml` `arc.quarters`, 1007's four quarters
at 55.0 / 52.0 / 54 / 57, `bar_median_trend` +0.87 semitones per 10 bars). Nothing reads either.

**The degree table is still counted twice** (S15.2), which is a real bug on its own terms -- the weights
sum to 1.349 rather than 1 in a ten-seat band -- and both red opening-table checks are its symptom. Its
repair needs the cache boundary moved so the spread can see which seats the clock left live (S15.3).

**The largest single downward pull is the PEDAL PIN, and it is the operator's own device.** 39.3% of seed
1002's cells open at position 0, the bar's lowest note, and about 62 of those 66 are the pin, not the
table. 1002 has 24 pedal bars of 42; the pedal clock carries every window and pins every one open, so 48
cells of 168 -- 29% of the piece -- are required to start on the bar's lowest note. That is what he
approved by ear at S14.4, and it is also what holds the tessitura down. The two cannot both be had as
they stand, which makes this his ruling and not a number to move: either the pin stays and the cells
above it must climb further, or the pin is drawn rather than exact over a pedal.

## 16. S6a, the stated close: the last bar is ONE event (2026-09-19)

Two blind readers, one per error-clean piece, put the same fault first on both: *"the piece does not
cadence -- it runs off the edge of the page on an unaccented semiquaver"* and *"the final tonic is a
crotchet on beat 3, metrically weak and rhythmically short, so the piece is truncated rather than
concluded"*. This is that fault. It is structural, not distributional: the last bar was the wrong KIND
of bar.

### 16.1 The model data already said so, and nothing read it [MEAS]

Both models' own `close.rows` last entry:

| | bar | figure_class | onsets | multistops | modal_ioi |
|---|---|---|---|---|---|
| 1007 | 42 | **held** | **1** | 1 | null |
| 1009 | 88 | **held** | **1** | 1 | null |

**The final bar is not a figure at all -- it is ONE event, a chord, on the downbeat.** Ours was four more
semiquavers of figuration. And the chord itself was promoted long ago at `close.final_chord`, read into
`PlanClose.final_intervals`, printed in the trace on every compose -- and never emitted:

| | final chord | intervals over the lowest |
|---|---|---|
| 1007 | G2+B3+G4 | **16, 24** (the fifth omitted) |
| 1008 | D2+A2+F3+D4 | 7, **15**, 24 |
| 1009 | C2+G2+E3+C4 | 7, 16, 24 |
| 1010 | D#2+A#2+G3+D#4 | 7, 16, 24 |
| 1011 | C2+G2+E3+C4 | 7, 16, 24 |

The same shape in 5 of 5 preludes that write one: the tonic at its lowest seat, the fifth, the third an
octave up, and **the root two octaves above the bass**. `downbeat` in 5 of 6, `open_string_lowest` in 3.

### 16.2 The design, built

- The line is drawn for bars 1..N-1; **bar N is stated, not drawn** (S8.5: this model states its own
  final music). `solo_line_close.final_sonority` emits it.
- Each interval is **seated on the bar's own chord** rather than added as a semitone count, so a piece
  whose mode differs from its model's ends on its own triad -- the mined 16 is a major third plus an
  octave, 15 its minor, and the snap picks whichever this piece has. Provably unambiguous for a triad.
- **ONE onset, every member a whole bar long.** That is the mine's reading and the engine's own
  invariant: `theory.voice_line` refuses a staggered roll outright as a partial overlap (D008), and a
  co-onset equal-duration group IS a chord to every line reader, which reads its lowest member as the
  line -- so the piece's melodic last note is the tonic at its lowest seat, held for a whole bar. R3's
  "rolled" describes how a cellist sounds it, which is the performance's business, not the plan's.
- `solo_line_cell_chain._final` no longer lands the chain on a pitch: the last drawn cell may end
  anywhere the FAMILY can seam onto the chord's lowest note from, weighted by that seam. The chain ends
  by REACHING the chord, exactly as every other window reaches the one after it.
- The gate harness draws the same way, or it would not be comparing like with like.

### 16.3 Outcome [MEAS]

| | | |
|---|---|---|
| final chord, 1007 model in C | **C2+E3+C4** | its own shape, the fifth omitted |
| final chord, 1009 model in C | **C2+G2+E3+C4** | identical in shape to Bach's own 1009 |
| final chord, 1009 model in F | **F2+C3+A3+F4** | |
| seeds 1000-1005 + 1013 | **7 of 7 compose**, 5 error-clean | 1001 joins the error-clean set |
| gate | **5 red before, the same 5 after** | nothing new went red |
| `no_line_joins[1009-F]` | 95 -> **78** of 200 | master was 182 |

### 16.4 The ARRIVAL: measured 2 of 2, built, and REFUTED [MEAS]

Blind Bob's surviving close fault after the chord landed: *"the final top note is unreached; motion ends
on B2 and the chord's top is C4, a minor seventh of daylight. The highest voice of the final sonority
arrives from nowhere."* The corpus agrees, in 2 of 2:

| | penultimate bar's highest note | final chord's top |
|---|---|---|
| 1007 | F#4 (66) | **G4 (67)** -- a semitone below |
| 1009 | C4 (60) | **C4 (60)** -- the same pitch |

So the last drawn bar's ROOF was pinned to the chord's top or the semitone below it, and since the line
must reach its roof (S3e) the upper strand would arrive at the close by step or unison. Built. It works
where it works -- seed 1002's penultimate bar now peaks exactly on the chord's top C4 -- and it is
**wrong**, two ways:

1. **It cost a seed.** 1001 went from error-clean to refusing at bar 86: pinning that roof forces a band
   the chain cannot always fill, which is S14.7.2's squeeze, whose cure is the unbuilt upper-strand clock.
2. **It pulls the end of the piece DOWN, which is the opposite of the intent.** Seed 1002's penultimate
   bar peaked at G4 before and at C4 after. The reason is upstream:

| | apex | final chord's top | top - apex |
|---|---|---|---|
| 1007 | G4 (67) | G4 (67) | **+0** |
| 1008 | G4 (67) | D4 (62) | -5 |
| 1009 | G4 (67) | C4 (60) | -7 |
| 1010 | F4 (65) | D#4 (63) | -2 |
| 1011 | D#4 (63) | C4 (60) | -3 |
| **ours, seed 1002** | **C5 (72)** | **C4 (60)** | **-12** |

**Bach's final chord tops out 0 to 8 semitones below his apex. Ours sits twelve below -- outside his
whole range.** The chord is built correctly (anchor + 24, exactly his); it is the APEX that is too high,
because `apex_seat` transposes the model's apex by pitch class into a +/-6 band and 1007's G4 in G
becomes C5 in C. *(That `apex_seat` is gone: since 2026-09-23 the apex is its bar's chord's highest
member inside the slice's top band -- `cello_prelude_rules_layer.md` S12.7.)* So the piece climbs to a peak an octave above where it finally lands, and Bob heard
precisely that: *"the climax and the ending are not connected to each other"*.

**Reverted.** The arrival is right and cannot be built until the apex and the final chord stand in
Bach's relation. That is the next piece of work and it has a measured band: 0 to -8 semitones, never -12.

### 16.5 Two of Bob's close faults are REFUTED by the corpus

Recorded so they are not re-raised.

- *"No rhythmic broadening. The piece broadens four times elsewhere; at bar 41 it uses sixteen
  semiquavers. The one cadence that needed the brake got none."* **Bach does not brake either**: 1007's
  penultimate bar runs 16 onsets at 1/16 and 1009's runs 11 at 1/16, both straight into the chord.
- *"The chord has no fifth. C2-E3-C4 is root, third, octave; at the final cadence of a piece in C the
  fifth is not optional."* **1007's own chord is G2+B3+G4** -- root, third, root. The fifth's absence is
  the model's, promoted and sourced.

His remaining faults are not the close: thirty bars with no register event (the arch, R9, unbuilt), the
second strand switching off where the gap band is narrow, and the literal repeats of #0491.

## 17. The clock generalised: operator rulings of 2026-09-19, and the family's own numbers [MEAS]

Two rulings, given together, and the second is a correction of method:

> **"Draw the pin at Bach's rate."** (the pedal pin)
> **"Stop focussing on 'this piece' 'that piece'. Generalise."** (the pedal strike count)

The second is the one that matters. S14.2 made the pedal clock EXACT -- every figure window carries the
anchor and every one is pinned open on it -- and justified it as "where the periods were measured". The
periods were measured on BWV **1007**, and 1007 is the family's outlier. The exact pedal clock
generalised one piece's habit to every piece, which is precisely what the ruling forbids.

### 17.1 The label is not the data (again)

`strands.yaml` `pedals.bass.pedal_strike_rates` reads, temptingly:

| | every_figure_window_or_faster | about_once_a_bar |
|---|---|---|
| 1007 | **6** of 6 runs | 0 |
| 1008, 1009, 1010, 1011 intro | 1 | **24** |

Read as English that says the family strikes its pedal about once a bar and 1007 does not. It does not
say that. The miner computes `rate = "every_figure_window_or_faster" if per_bar >= 0.75 * windows_per_bar
else "about_once_a_bar" if per_bar >= 0.75 else ...`, so on a 3-window bar "about_once_a_bar" is any rate
from 0.75 up to 2.25 -- a bucket, not a rate. **The row's own `strikes_per_bar` is the data**, exactly as
the slot object is the authority over the trace's prose.

### 17.2 The family's pedal clock, pooled three ways

Per-run `strikes_per_bar` over the runs the pedal table admits (>= 2 bars under >= 2 roots):

| pooled over | runs | mean | median | slot-0 share |
|---|---|---|---|---|
| the grammar's family (1007/1008/1009) | 23 | **1.799** | 1.500 | **0.440** |
| every prelude movement mined | 45 | 1.870 | 1.000 | **0.436** |
| the two models only (R5) | 16 | 2.055 | 1.900 | 0.459 |

And `census.yaml`'s `strikes_per_bar`, pooled over the grammar's family:

| | bars | histogram | mean | mode | strikes ONCE |
|---|---|---|---|---|---|
| free | 116 | 1x82, 2x22, 3x10, 4x1, 10x1 | 1.466 | 1 | **0.707** |
| pedal | 77 | 1x31, 2x23, 3x19, 5x1, 6x1, 7x1, 8x1 | **2.078** | **1** | 0.403 |

**Three things this settles.**

1. **The free/pedal split is real and survives pooling** -- 1.47 against 2.08 -- so the two contexts stay
   two histograms. S3g's mechanism is right.
2. **The pedal's MODE is 1, not every window.** The exact clock gives 2 on a 1007-shaped bar and 3 on a
   1009-shaped one against the family's 2.08 mean; 1007 is right by accident and 1009 over-strikes by
   half again.
3. **The slot-0 share is a genuine family constant: 0.436-0.459 however the family is sliced** -- and it
   is nowhere near the 1.0 the exact clock forces over a pedal. The pin also FRONT-LOADS, pooled over
   the grammar's family: window 1 of the bar **0.554**, window 2 **0.439**, window 3 **0.290**, which is
   the same asymmetry S3g already reads into which windows carry.

### 17.3 The ruled design (S3h), and its promotion path

- **The clock's numbers become the FAMILY's**, pooled over BWV 1007/1008/1009, and live in the GRAMMAR
  (`data/grammars/cello_prelude/walk_bass.yaml`, which is already the family's bass habits) rather than
  in each model file. The model files' `clock` block joins `restated` as promoted-but-unread data.
- **The PEDAL loses its exemption.** Its count is drawn from the family's pooled pedal histogram, exactly
  as a free bar's is drawn from the free one, clamped to the bar's window count.
- **The PIN is drawn everywhere at the family's slot-0 share**, over a pedal as in a free bar -- by
  window number if the per-window table is promoted, otherwise at the flat 0.440.
- **Promotion, not hard-coding.** Neither pooled table is a verbatim leaf of a mined file today: the
  family-level `bass_anchors` block of `census.yaml` carries `into_free`, `step_sizes`, `leap_sizes` and
  `band` but not `strikes_per_bar`, and `strands.yaml` has no family-level `first_strike_slot` table. So
  `mine_cello_prelude_census.py` and `mine_cello_prelude_strands.py` each gain the family aggregate, are
  re-run against the main checkout's DB (both take `--db` and `--out`), and the values are promoted into
  `walk_bass.yaml` where the grammar test re-derives them. **The numbers in S17.2 are this session's own
  pooling and must be reproduced by the mine before any of them is read by code.**

### 17.4 What it predicts

- Pedal bars stop striking every window. 1007-shaped pieces barely move (2.17 against the family's 2.08);
  **1009-shaped pieces fall by about a third**, which is #0487's residue (S14.7.8) closed by measurement
  rather than by a special case.
- **Far fewer cells are pinned to the bar's lowest note**: over a pedal the pin falls from 100% of
  windows to about 0.55 / 0.44 / 0.29 by window number. In seed 1002, 48 cells of 168 were pedal-pinned;
  roughly 20 would be. **This is the first change that actually addresses "the tessitura leans heavily to
  the bottom"** (S15.4's third cause, and the operator's ruling (c)).
- **The risk is the thing he approved.** The bass sounds less often and lands on the beat less often, so
  the two-strand effect of S14.4 may weaken. That is his ear's call and he has asked for the change; the
  measurement says the current setting is one piece's habit imposed on the family.

### 17.5 The close's BASS was one pitch for eight bars, and that is why it had no cadence [MEAS]

`solo_line_bass_rules` owned every bar from the arch's close phase onward as ONE segment on ONE pitch --
its docstring: *"the arch's close is one (every bar on the final bass)"*, justified as *"the final bass
(3 of 3 in the family)"*. The measured fact is about the final BAR (S8.13); it was generalised to a phase
of up to eight bars. **The family disagrees in every case that can disagree:**

| | close bars | distinct bass pitches | what the bass does |
|---|---|---|---|
| 1007 | 1 (bar 42) | 1 -- G2 | its close IS one bar, so it cannot disagree |
| 1008 | 5 (59-63) | **2** | the DOMINANT A2 for four bars, then D2 |
| 1009 | 8 (81-88) | **3** | C2 for five (its model pedal is 81-85), then C4, then E2, then C2 |

With the tonic under all eight bars there **cannot** be a dominant, which is exactly what the blind
reader reported of a 1009-shaped piece: *"bars 82-88 contain no dominant chord anywhere... a plagal
wash"*. The family's close phase is not tonic-only either: pooled over the three,
`chains.yaml` `family.root_degrees_by_phase_type_hand.close` is **I 0.651, V 0.209, III 0.07, IV 0.07**,
and `two_chord_bar_contexts.close` says 0 of 14 close bars split into two chords -- one chord a bar,
moving.

**Built:** only the piece's FINAL BAR is the close segment. Every other bar of the close phase is owned
the way any bar is -- a pedal bar where a model pedal covers it, a root bar inside a rooted chain,
otherwise FREE and drawn on its own chord. The old "a pedal straddles the close" refusal becomes "a pedal
covers the final bar", which is the ambiguity that actually exists, and its reject fixture still
falsifies.

### 17.6 Outcome, and the hole all of this keeps hitting [MEAS]

S17.5 and the pedal draw of S17.3 are ONE change: correcting the bass made bars 81-85 genuine PEDAL bars,
and the exact pedal clock then over-constrained them, so the close correction cannot land without the
clock generalisation. Both, together, over ten seeds:

| | before | after |
|---|---|---|
| seeds composing | 7 of 7 (of a smaller set) | **9 of 10** |
| error-clean | 5 | **6** (1000, 1001, 1002, 1004, 1006, 1007) |
| seed 1003's errors | 8 | **3** |
| `key_corr` | 0.810 / 0.867 / 0.814 / 0.820 | **0.902 / 0.880 / 0.847 / 0.840** -- up on every seed |
| the line gate | 5 red | **4 red** |
| `check_every_bar_sounds_the_bass_it_stands_on[1009-F]` | red | **green** -- S3g's population cost, gone |
| the BASS gate | 3 red (the old rule, in tests) | **30 passed** |
| `check_a_seed_no_line_joins_is_rare_and_says_so[1009-F]` | 78 of 200 | **102 of 200 -- WORSE** |

The close now cadences. Seed 1001's bass reads `81-85 F3 pedal | 86 C3 fifth | 87 C2 fifth | 88 F2 close`
-- a tonic pedal, then the DOMINANT for two bars, then the tonic. The rise in `key_corr` on every seed is
that harmony returning.

**The cost is one number and it has one cause, now met from three directions.** `no_line_joins` rose
because a pedal bar may now draw every window carrying AND every one pinned open, and a cell pinned to
position 0 of a thirteen-seat band cannot reach that bar's roof -- so the bar is dead. Seed 1013's bar 85
is exactly that. **Nothing in the design guarantees a bar's roof is reachable**, and this is the third
piece of work the same hole has blocked: S14.7.2 (the mid-piece squeeze), S16.4 (the arrival, reverted),
and now this. The apex bars are already exempted from the floor for precisely this reason (S14.2).

**That makes the UPPER STRAND'S OWN CLOCK the blocking stage, not another patch.** It is already named
unbuilt in S14.6: Bach's top arrives at a LATER onset 0.70-0.79 of the time and nothing draws it, so the
roof is a pitch with no clock while the floor has one. The per-window pin rates measured in S17.2 (0.554
/ 0.439 / 0.290 -- the pin FALLS through the bar) are the beginning of that clock and would not on their
own close the hole: they move the all-pinned probability from 0.083 to 0.071 on a three-window bar.

## 18. TWO VOICES WOVEN BY ROLLING CHORDS -- the operator's redirection (2026-09-19)

> *"The brilliance of BWV 1007 is that there are 2 melodies, a soprano and a bass if you will, that are
> played as a series of rolling chords. It's almost as if there are 2 voices playing different melodies
> that are connected by the rolling chords. Maybe we should model this as two separate voices which are
> woven by the rolling chords."*

This section is the analysis that redirection asks for. **No engine code follows from it yet**: the
measurement it depends on does not exist.

### 18.1 Why this is right, and what it dissolves

S8.1 held that implied polyphony is *"a constraint on the line, never an object"*. S3e made the roof an
object -- **one pitch a bar**. S3f gave the floor a clock. Everything since has been spent making ONE
line touch those two pitches, and the same hole has blocked three separate pieces of work in one day:

- S14.7.2, a mid-piece bar whose roof could only be reached by a cell wedged between two anchor-pinned
  windows;
- S16.4, the arrival at the final chord, built and reverted;
- S17.6, a pedal bar drawing every window carrying and pinned, so its roof is unreachable.

**All three are the same fault, and it is architectural: a single line is required to touch two anchor
pitches, and nothing guarantees it can.** Two woven voices have no "reach the roof" constraint to fail,
because the roof is not a constraint -- it is a note in the soprano's own line. The redirection does not
patch the hole; it removes the thing that has the hole.

### 18.2 What the corpus already says [MEAS]

`strands.yaml`'s `chord_window_series` is already a two-strand reduction -- a bass and a top pitch per
chord window. Read as melodies, note to note:

| | step | leap | median |move| | moves over a fifth | span |
|---|---|---|---|---|---|
| **BWV 1007 top** | **0.479** | 0.271 | **1** | **0.042** | 17 |
| **BWV 1007 bass** | 0.188 | **0.458** | 2 | **0.188** | 25 |
| 1008 top / bass | 0.426 / 0.412 | 0.456 / 0.426 | 2 / 2 | 0.029 / 0.074 | 21 / 20 |
| 1009 top / bass | 0.326 / 0.337 | 0.461 / 0.337 | 2 / 2 | 0.067 / 0.135 | 19 / 23 |
| 1010 top / bass | 0.293 / 0.315 | 0.337 / 0.380 | 1 / 2 | 0.054 / 0.152 | 14 / 19 |

**In 1007 the two strands behave as different characters**: the top conjunct, moving a semitone at the
median and almost never further than a fifth (0.042); the bass disjunct, leaping 0.458 of the time and
past a fifth 0.188. That is a soprano and a bass, and it is why the operator named 1007. The contrast is
weaker in the others -- in 1008 both strands are mixed -- so 1007 is the family's clearest case, not its
average.

A figure NOT to cite: the two strands never cross in any of the 659 chord windows measured. That is
TAUTOLOGICAL -- the mine's `top` is the window's highest note and its `bass` the lowest -- and it is
evidence of nothing.

### 18.3 The number that convicts the present design [MEAS]

`figure_level` strike rates, BWV 1007:

| | strikes per bar | what the plan gives it |
|---|---|---|
| bass | 2.714 | one anchor a bar, struck 1-3 times by the clock -- **roughly modelled** |
| **top** | **4.048** | **one pitch a bar** |

**The soprano is a four-note-a-bar melody and the plan holds one pitch of it.** There is no soprano LINE
anywhere in the engine -- only a ceiling for one. That is the whole of the operator's *"still only one
voice jumping around, not 2 in harmony"*, and no amount of clock work on the floor can reach it.

### 18.4 What the redirection requires that it does not address

Three things, and the first blocks the other two.

1. **Which notes are the soprano.** The mine's `top` is a REDUCTION -- the highest note in a window --
   not a voice assignment. A soprano melody needs every note assigned: this note is the soprano's, that
   one is the bass's, that one is neither. Nothing measures this.
2. **What the FILLER is.** 1007's first half-bar is 8 notes. If the soprano holds ~2 of them and the bass
   1, the other 5 belong to neither melody -- they are the rolling chord. So the Form is not two voices;
   it is two voices AND an arpeggiation that fills between them, and the filler needs its own account
   (which chord tones, at what rate, in which register).
3. **The weave order, which cannot be a fixed pattern.** S2.10 measured that 0 of 81 re-fits keep their
   slot-to-chord-member map. **That refutes a FIXED slot-to-voice assignment** -- slot 0 is always the
   bass, slot 2 always the soprano -- and it is on the "must not be re-proposed" list for good reason.
   It does NOT refute two voices woven irregularly. But it does mean the weave is drawn, not stamped,
   and nothing measures what it is drawn from.

### 18.5 The measurement this needs first

A new miner, `tools/mine_cello_prelude_voices.py`, reusing strands' own `_tones` (A007, never
re-deriving the note stream):

- **Assign every note of the family's preludes to SOPRANO, BASS or FILLER** by a falsifiable rule, and
  report the rule's own ambiguity rate -- how often two assignments are equally good. A decomposition
  that cannot say how uncertain it is cannot be designed against.
- Per voice: notes per bar, step/leap shares, span, contour, and **how often the voice is silent** for a
  whole window or bar (a voice that rests is a voice; a ceiling cannot rest).
- The FILLER: its share of onsets, which chord member it takes, where it sits between the two voices.
- The WEAVE: within a window, the order the voices are visited, and how stable that order is -- the
  direct successor to S2.10's refutation, measured this time rather than assumed.

> **BUILT AND ANSWERED at S20 (section 20): the miner exists and the answer is NO.** Register continuity
> does not decompose the surface into voices -- the bands do not beat a null that keeps each window's own
> range, the strands come out spanning two octaves each and overlapping, and none of them ever rests. What
> survives is the WINDOW-grain reduction, not a note-level one.

**Built at S19 (section 19), in part: the RATE, not the voices.** The measurement below is still owed --
nothing yet assigns a note to a voice -- but the top strand now carries a LINE at the grain its pitch
changes at, which is what S18.3's surviving argument asked for.

**Until the rest exists there is nothing more to design against**, and the two-voice Form would be invented rather
than modelled. What it would REPLACE is the anchor-as-constraint layer (S3e's roof, S3f/S3g's floor clock
and its pin); what it KEEPS is the plan layer (S2), the harmonic walk and its applied dominants (S3a/S3b),
the family's cell and shape vocabulary (S4d -- which becomes the rolling chord's own material), and the
stated close (S6a).

### 18.6 The line DOES decompose into woven conjunct voices -- and the count is per PIECE [MEAS]

> **PARTLY RETRACTED, see S18.9.** The rule is register-blind: it separates SMOOTH RUNS, not a
> soprano from a bass. The cost/null result stands; the claim that the parts are VOICES does not.


The probe. Assign every onset of the merged line to one of k voices so as to MINIMISE the total absolute
melodic motion of all k voices summed, solved exactly by dynamic programming. **One parameter, k** -- no
register threshold, no reach limit, no retirement window, none of the invented numbers a
nearest-continuation rule needs and which would decide the answer by themselves.

**The null matters and my first one was wrong.** Shuffling the notes' order WITHIN EACH BAR leaves the
cost almost unchanged (1007 at k=2 came out 0.93x, i.e. the shuffle decomposed *cheaper*) -- because a
within-bar shuffle preserves the bar's pitch multiset and therefore its register bands, which is exactly
what the method measures. It cannot test them. The null that can is a GLOBAL shuffle, which breaks the
bands. Recorded because the first number looked like a refutation and was an artefact of the test.

Against the global-shuffle null, how much cheaper the real line decomposes:

| | k=2, bars 1-12 | k=3, bars 1-12 | k=2, bars 1-24 | k=3, bars 1-24 | verdict |
|---|---|---|---|---|---|
| **BWV 1007** | 1.18x | **1.60x** | 1.36x | **1.75x** | **THREE voices** |
| BWV 1008 | **1.23x** | 1.02x | **1.44x** | 1.27x | TWO voices |
| BWV 1009 | **1.92x** | 1.69x | **1.64x** | 1.50x | TWO voices |

**Stable across both window lengths, and the count is a property of the PIECE, not of the family.** 1007
-- the piece the operator named -- is the three-voice one: a bass, a connective inner voice, and a
soprano. That is his *"2 melodies... connected by the rolling chords"* with the connective tissue counted
as the voice it is.

BWV 1007's three voices over bars 1-24:

| | notes | mean pitch | span | repeat | step | **leap** | median |move| |
|---|---|---|---|---|---|---|---|
| bass | 109 | 49.4 | 36-57 | 0.49 | 0.44 | **0.06** | 1 |
| inner | 113 | 50.5 | 43-59 | 0.54 | 0.35 | **0.11** | **0** |
| top | 160 | 56.7 | 50-63 | 0.42 | 0.46 | **0.13** | 1 |

### 18.7 The number that convicts the anchor design

> **WITHDRAWN, see S18.9.** The leap shares below are what minimising melodic motion produces, so
> the comparison is circular. The rate argument of S18.3 is the one that survives.


**Bach's real voices are CONJUNCT. Our modelled strands are not.**

| | leap share |
|---|---|
| BWV 1007's three decomposed voices | **0.06 / 0.11 / 0.13** |
| BWV 1009's two decomposed voices | **0.16 / 0.17** |
| our composed TOP strand, after S3e's improvement | **0.333** (S13.7) |
| our composed BASS strand | **0.512** (S13.1) |

Ours leap three to eight times more often than any voice in the family. That is not a tuning gap: an
anchor is one pitch a bar joined to the next by whatever the figure happens to do, so its "melodic
motion" is an artefact of the figure, not a line. **A voice is conjunct because it is a voice.** This is
the strongest single argument for the redirection and it is independent of the ear.

### 18.8 What the probe does NOT settle

- **It has no FILLER category.** Every onset is assigned to some voice, so it answers *how many voices
  does this line imply* but not *which notes are melody and which are the rolling chord*. 1007's bass
  comes out at 4.5 notes a bar here against `figure_level`'s 2.71 bass strikes a bar, and the difference
  is exactly the notes a filler category would absorb. S18.4's first two requirements stand unmet.
- **The voices are not cleanly stacked.** Over 24 bars 1007's bass and inner have means 49.4 and 50.5 --
  they overlap, and are told apart by MOTION (median move 1 against 0, repeat 0.49 against 0.54) rather
  than by register. So a two- or three-band register model would not reproduce them.
- **k is chosen by the measurement, not by the model file.** If the count is a per-piece property then a
  model plan must carry it, and the two promoted models would carry 3 (1007) and 2 (1009).
- The probe is scratch, not a promoted miner: it reuses strands' `_tones` and `_select` (A007) but writes
  no `voices.yaml`. Promoting it is S18.5's job and should wait until the filler category exists, or the
  promoted numbers would have to be re-derived immediately.

### 18.9 RETRACTION: S18.6's rule is circular, and S18.7's convicting number with it

Read note by note against the music, the minimal-total-motion rule does not separate a soprano from a
bass. It separates SMOOTH RUNS, which is not the same thing and in places is its opposite:

- **BWV 1009 bar 1** is `C4 B3 A3 G3 F3 E3 D3 C3 | G2 E2 G2`. The rule puts the whole descending scale
  in one voice and the three low notes in the other. Cheap, and register-blind: within that bar the voice
  whose GLOBAL mean is lower is the high one.
- **BWV 1007 bar 4** comes out bass `G3 A3 G3 G3 G3 A3 G3 F#3`, inner `G2 G2`, top `B3 B3 ...`. **The
  actual bass, G2, is labelled "inner"**, because the labels rank by global mean pitch and the partition
  does not respect register at all.

**So S18.7 must be withdrawn.** Its table compared "Bach's voices leap 0.06 / 0.11 / 0.13" against our
strands' 0.333 and 0.512 and called it three to eight times. Those small numbers are what MINIMISING
MOTION produces -- the objective was low melodic motion, so its parts are conjunct by construction. The
comparison was circular and the factor is not evidence of anything.

**What survives, and why.**

1. **The rate argument stands**, because it reads a promoted measurement and not a partition:
   `figure_level.top.strikes_per_bar_mean` is **4.048** for BWV 1007 and the plan holds **one pitch a
   bar** for it. That is S18.3 and it is untouched by this retraction.
2. **The non-circular leap shares are the REGISTER reduction of S18.2** -- the mine's own per-window
   lowest and highest note, where the leap share is measured AFTER the assignment rather than minimised
   by it. BWV 1007: top step 0.479 / leap 0.271 / median move 1; bass step 0.188 / leap 0.458. Against
   our composed top's 0.333 and bass's 0.512 that is **close, not a factor of three** -- so on the honest
   measure our strands' motion is not the defect. The defect is the rate.
3. **The decomposition COST result is not invalidated, but it means less than S18.6 claimed.** The real
   line does partition into smooth strands more cheaply than a global shuffle (1007 k=3 1.75x), and the
   k that wins does differ per piece. That says the surface is built of smooth runs, which is what an
   arpeggiated figure is. It does NOT say those runs are a soprano and a bass.

**What a valid rule needs:** register continuity as the assignment criterion, with melodic behaviour
measured afterwards as an OUTPUT. The mine's per-window lowest/highest already is such a rule at the
window grain, which is why S18.2's numbers are usable and S18.6's are not. A note-level version needs a
voice to own a register band and keep it -- and the leap share it then reports is a finding rather than
a restatement of the objective.

**The lesson, which is the same one twice in one section.** S18.6 already recorded that the first null
was wrong because it preserved the very structure it was meant to test. The rule had the mirror-image
fault: it asserted the very property it was meant to discover. A measurement whose objective IS the
quantity being reported measures nothing.

## 19. S3i, THE SOPRANO AS A LINE: the redirection built at the figure-window grain (2026-09-19)

S18 is the analysis of the operator's redirection -- *"two separate voices which are woven by the rolling
chords"* -- and it ends without engine code. This section is the build, its measurements, and the one
thing it does not yet reach.

**What it does NOT claim.** It does not separate voices. Nothing here assigns a note to a soprano or a
bass, and S18.9's retraction stands: the only rule that ever did assign notes was register-blind and was
withdrawn. What is built is narrower and is exactly what S18.3 said was missing -- the top strand gets a
LINE of its own, at the rate its pitch actually changes, instead of one pitch a bar.

### 19.1 The rate, and the grain that carries it [MEAS]

`figure_level.top.strikes_per_bar_mean` is **4.048** in BWV 1007 and the plan held **one pitch a bar** for
it. But the strike count is not the number of distinct pitches: `strikes_per_window` is `{1: 34, 2: 16,
3: 26}` over 84 windows, so the top is RE-ARTICULATED two to three times inside a window and CHANGES once
per window. The figure already writes re-articulation; what was missing was a line for it to re-articulate.

So the grain is the FIGURE WINDOW, and the mine agrees twice over: it measures the top's motion there and
nowhere else (83 moves over BWV 1007's 84 windows, 249 over BWV 1009's 254), and a window's top is struck
in 82 of 1007's 84 and in all 254 of 1009's. Two roofs a bar for 1007's half-bar figure, three for 1009's
beat.

| | windows | moves | same | step | leap | median move |
|---|---|---|---|---|---|---|
| BWV 1007 | 84 | 83 | 0.422 | 0.301 | **0.277** | 1 semitone |
| BWV 1009 | 254 | 249 | 0.365 | 0.229 | **0.406** | 2 semitones |

The two models disagree outright, so this table is the MODEL's and never the family's. It is promoted as
`top.window_motion`, and its `by_class` histogram -- `same 35, down_step 14, up_step 11, down_third 6,
up_third 5, up_fourth 3, down_fourth 3, up_seventh 2, up_sixth 2, down_sixth 1, down_octave 1` for 1007 --
is the one table the draw chains on. The promoted `same_step_leap`, `up_share` and `down_share` are its
own summary; the loader re-derives all three from `by_class` and refuses a model whose two tables came
from different runs of the mine.

The existing `top.by_bass_move` is the BAR LINE's table -- one move in four on 1007 -- so it could never
be the soprano's line. It is kept and still governs the one move that crosses a bar line, because it is
measured there and because it INVERTS between models (S13.3).

### 19.2 The bar's gap is the MAX over its windows, and seating a window from it puts every window a fourth too high [MEAS]

This is the measurement the build turned on, and it was not in the plan.

| | bar-grain gap (census `top_anchors.gap`) | window-grain gap (`figure_level.bass_top_interval`) |
|---|---|---|
| BWV 1007 | median **16** semitones | median **12**, p10 5, p90 18 |
| BWV 1009 | median **15** | median **8**, p10 4, p90 19 |

A bar's top anchor is the highest note of the whole bar, so the bar's gap is a maximum over two or three
windows. Seating a per-window roof from it asks every window to climb to what only one of them reached:
nine or ten diatonic seats, in a window of four or eight notes. **The upper end of the bar band is still a
valid bound at window grain and its lower end is not** -- a window's top can never exceed its bar's top,
but it certainly sits below it -- and the old family band's floor of MIDI 46 was clipping 71 of BWV 1009's
88 bars, which is what decided the register rather than any measurement.

So the mine gained the window-grain histogram (`bass_top_interval.sizes` and `.band`, `stat_interval`),
promoted as `top.window_gap`. BWV 1009 writes **144 of its 254 windows 3 to 8 semitones apart**, where its
BAR gaps have their mass at 15. Re-running the mine reproduced every other value byte for byte, which also
proves the shared motion vocabulary extracted into `theory.melodic_motion` classes exactly as the miner's
private table did.

### 19.3 What was built

- `theory.melodic_motion` -- the signed melodic-motion vocabulary, ONE definition, read by the strands
  mine that publishes `by_class` and by the soprano that draws on it (the sibling of `theory.root_motion`).
- `top.window_motion` and `top.window_gap` promoted into both models, gated by the model test and by the
  loader's own re-derivation.
- `solo_line_top` draws one `TopAnchor` per figure window; `TopAnchor` carries its window index.
- `solo_line_windows` splits `BarGround` (everything a bar gives all of its windows) from `BarSeat` (that
  plus THIS window's roof), so the soprano can read a bar before any roof exists.
- `solo_line_cell_chain` runs BOTH anchor bits on the figure clock; a bar line opens a window, so this
  subsumes the old bar-end check rather than dropping it.
- `solo_line_clock` is drawn BEFORE the soprano and returns its flags per window (S19.4 says why).
- `solo_line_top_reach` -- the new law, below.

### 19.4 A roof must be one the window's own CELLS can reach [MEAS]

L030 says a line is never bridged by a leap the family never makes. That law was enforced after the fact:
the roof was drawn blind, the cell chain found no line, the SEED was refused. S18.1 named the cost and
counted three pieces of work blocked by it in one day. Asked of the family's vocabulary, the reach is not
uniform:

| phase, bar position | shapes | heights at which ONE cell can sound BOTH anchors |
|---|---|---|
| **close, bar_line** | **3 (14 cells, 12 of them a single note)** | **1 at 3 root offsets of 7, and 2 -- nothing above** |
| close, inside | 7 | 1, 3-12 |
| opening, bar_line | 9 | 2-12 |
| excursion / home_stretch / pedal_block | 8-40 | every height measured |

**Bach's close opens its bars on one note.** A single note cannot sound two anchors that are apart -- but
it sounds both when they are the SAME, which is the gap-0 window the mine finds once in BWV 1009's 254 and
never in BWV 1007's 84. So `positions` now admits a one-seat window, weighted by each model's own gap
histogram, which is why 1007 can never collapse onto its bass and 1009 can, rarely.

What the cells may do depends on the CLOCK -- a carrying window's opening cell must sound the bass, on its
first note if the clock pinned it, while every other cell must stay clear. Those three states admit
different heights, and requiring all three at once admits nothing at all at BWV 1009's close. **So the
clock is drawn before the soprano** and the roof is tested against the state actually drawn. That is the
right dependency in any case: WHEN the bass sounds is a bass-layer decision.

### 19.5 Outcome [MEAS]

| | roofs | per bar | drawn motion (same/step/leap) | model's | drawn gap median | model's |
|---|---|---|---|---|---|---|
| BWV 1007 in C | 82 over 41 bars | **2.00** | 0.33 / 0.34 / 0.33 | 0.42 / 0.30 / 0.28 | **12** | **12** |
| BWV 1009 in F | 261 over 87 bars | **3.00** | 0.31 / 0.25 / 0.45 | 0.37 / 0.23 / 0.41 | 12 | 8 |

The rate is Bach's, the soprano draws on every seed of both models, and 1007's realised gap median is its
model's exactly (it was 15 before the window-grain histogram was promoted). 1009's is still four semitones
high: its band's low end is where the reach filter bites hardest.

**BWV 1007 in C passes every line-gate check it passed at master.** BWV 1009 in F does not, and the
refusal count is essentially unmoved:

| line gate | master | after S3i |
|---|---|---|
| `no_line_joins[1009-F]` | red, **102 of 200** refused | red, **111 of 200** |
| `leap_lands[1007-C]` | red, 0.006 outside the band | red, 0.011 outside |
| `leap_lands[1009-F]` | green | **red, 0.004 outside** |
| `cell_opens[1007-C]`, `[1009-F]` | red (S13.7, structural) | red, unchanged |
| every other check, both models | green | green |

**A number published inside this session and then withdrawn.** Before the rest was closed off (S19.6) the
same gate read 53 of 200, which looked like a halving. It was not: 58 of those "successful" seeds had
written a REST into a planned window, so the line had not joined, it had gone quiet. Refusing instead of
resting put the count back to 111. **The rest was hiding the failure, and a figure measured against a
fallback measures the fallback.**

### 19.6 What blocks BWV 1009, and why it must not be patched

Every surviving refusal is the same fact: **for BWV 1009 a figure window IS one notated beat, so it is one
cell.** 1007's window holds two, which is why it passes. One cell must now sound both anchors AND seam to
its neighbours, and the refusals sit at the bar-line seam (13 of 18 measured) in the two TAILS of the gap
histogram -- gap 0, and gap 21-24.

The seam is a forward/backward disagreement, not a reachability one: the backward pass sums over the
previous window's seats, the forward draw commits to one of them, and where that pitch seams into nothing
the window used to be written as a REST -- a hole where the plan had named two anchors, which the gates
then read as a bar that never sounds its bass. **That fallback is now closed**: a window the family's
vocabulary cannot fill AT ALL is still a rest, but a window it CAN fill that this draw has left no move
into refuses the seed and says so (operator: *"fallback is a sin"*). The failure is the same failure; it
is now counted rather than hidden.

**Four follow-on faults came out of one change** -- the blind roof, the clock's order, the one-seat window,
and now the seam. That is the coupled-space signal `way_of_working.md` names, so the attempt stops here
rather than chasing the fifth. Two things are owed before it resumes, and neither is a knob:

1. **The seam belongs in the plan or nowhere.** Either the soprano's chain weighs a PAIR of roofs by
   whether some cell can seam between their windows -- the same move S19.4 made for the anchors, one
   level up -- or the roof requirement is wrong for a one-cell window and a measurement has to say what
   replaces it. Guessing between those two is what the hard stop forbids.
2. **`leap_lands` has drifted 0.004-0.011 outside its band on both models.** A downward leap lands on a
   chord tone slightly less often than the family does. It was already out on BWV 1007 at master (0.006),
   so this is a nudge and not a new class of fault -- but it is the gate that says the line states broken
   chords rather than wandering, and the per-window roof is what moved it.

### 19.7 What this does not address

- **The soprano is still not a VOICE, only a line of window tops.** S18.4's three requirements stand:
  which notes are the soprano, what the filler is, and what the weave order is drawn from. This changes
  the rate and nothing else about the Form.
- **The apex is unmeasured at this grain.** Every window of an apex bar takes the apex seat, which is
  S3e's rule read at the new grain; whether Bach holds his apex across a whole bar's windows is not
  measured.
- **`TopGrammar.gap` and `.gap_sizes` and `PlanTop.gap_band` are no longer read** by the window draw --
  all three are BAR-grain. They stay promoted and checked at load, because the check is what makes a stale
  promotion a red test.
- **The ear has not heard any of this.** No audition was rendered: BWV 1009 does not compose cleanly, and
  delivering only the model that does would be delivering half the family.

## 20. M4, THE ASSIGNMENT MINER: register does not decompose the line into voices [MEAS]

S18.5 asked for a note-level assignment with a falsifiable rule and a reported ambiguity rate, and S18.9
said what it must not be. `tools/mine_cello_prelude_voices.py` is that miner; it writes
`data/mined/cello_preludes/voices.yaml` and it reproduces byte for byte.

**The answer is no.** Register continuity does not find a soprano, a bass and a filler in the surface of
these preludes. Recording why, and how far the rule got, is the result.

### 20.1 The rule, and why its outputs are findings

Inside each window the struck tones are sorted and cut into `k` CONTIGUOUS register groups, the cut chosen
to minimise each group's squared deviation from its own mean -- exact 1-D k-means, every cut enumerated,
so there is no initialisation, tolerance or iteration to tune. Strand `i` is the `i`-th lowest group.
Across windows a strand is that register ORDER **and nothing else**: no nearest-continuation, no reach
limit, no retirement window. The only free parameter is `k`, and every part is published at k = 2, 3, 4
with none chosen.

Because the objective is within-window register compactness, everything else the file reports -- step and
leap shares, median move, span, silence, drift, weave order, the middle strands' chord functions -- is
unconstrained by it and is therefore a finding. That is the shape S18.9 demanded and S18.6 failed.

Its own validation: the strands mine's 33 hand-read passages. A pitch a human read as the window's bass
must land in the lowest strand and one read as its top in the highest. **30 of 30 asked agree.** The other
three are not asked and are named: two BWV 1008 windows hold fewer notes than strands, and one's top is
HELD IN from the window before, so it was struck -- and assigned -- there.

### 20.2 The null that works, and the one that does not [MEAS]

`null_flat_within_window` keeps each window's note count and its two extremes -- so its tessitura and its
span are untouched -- and redraws every interior pitch uniformly between them. The only thing it destroys
is the grouping under test.

`null_global_shuffle` is kept in the file as a recorded failure. Shuffling the part's pitches globally
draws each window from the whole piece's three-octave range where a real arpeggio spans one, so it
separates into register groups BETTER than Bach: 1007's band gaps came out 5 and 4 semitones against the
music's 4 and 2. **It is the mirror of S18.6's first null** -- that one preserved the structure it meant to
test, this one relaxes a structure the test depends on -- and it is the second time on this campaign that
a null had to be thrown away. A null holds everything constant except the claim.

### 20.3 What the measurement says [MEAS]

Against the null that works, at k = 3, figure windows:

| | band gaps, real | band gaps, null | strand spans (semitones) | silent window share |
|---|---|---|---|---|
| BWV 1007 | 4, 2 | 3, 3 | 23, 22, 20 | 0.000, 0.000, 0.000 |
| BWV 1008 | 3, 3 | 3, 3 | | |
| BWV 1009 | 4, 3 | 3, 4 | 26, 26, 26 | 0.000, 0.000, 0.000 |
| BWV 1010 | 5, 4 | 5, 5 | | |
| BWV 1011 intro | 4, 2 | 3, 3 | | |
| BWV 1011 fugue | 2, 2 | 3, 3 | | |
| BWV 1012 | 2.5, 3 | 3, 3 | | |

**Three findings, and all three say the same thing.**

1. **The bands do not separate.** Not one part's gaps beat the null; three are worse than it. Bach's
   windows are no more banded than a window with random interior pitches in the same range.
2. **The strands are not bands at all -- they are the whole compass, three times over.** BWV 1007's come
   out C2-B3, F#2-E4, B2-G4, each spanning close to two octaves and overlapping almost entirely. A
   listener cannot track a "voice" whose range is the other voices' range.
3. **No strand ever rests** -- 0.000 in every part at every k. That is forced by the rule (each window is
   cut into k non-empty groups), and it is exactly the property S18.5 named as the test of a voice: *a
   voice that rests is a voice; a ceiling cannot rest.* The rule cannot produce one.

The one thing that does beat the null is conjunctness, and only in one piece:

| BWV 1007, k=3 | strand 0 | strand 1 | strand 2 |
|---|---|---|---|
| leap share, real | 0.178 | 0.155 | 0.145 |
| leap share, null | 0.258 | 0.298 | 0.249 |

| BWV 1009, k=3 | strand 0 | strand 1 | strand 2 |
|---|---|---|---|
| leap share, real | 0.383 | 0.263 | 0.306 |
| leap share, null | 0.344 | 0.495 | 0.319 |

1007's slices are genuinely smoother than random-within-range; 1009's are not -- its lowest strand is
*less* conjunct than the null. **So the conjunctness is a property of one piece, not of the decomposition**,
and on its own it cannot carry a three-voice reading. This is the third time a conjunctness number has had
to be read against a null on this campaign, and the first time the null was fair.

### 20.4 What this refutes, and what it does not

**Refuted: that the surface can be labelled note by note into a soprano, a bass and a filler by register.**
S18.4's first requirement has now been attempted by the only rule S18.9 left open, and answered no. A
three-voice reading of these preludes is not available below the window grain.

**NOT refuted, and untouched:**

- **The operator's redirection.** "Two melodies woven by rolling chords" is a claim about what the music
  *sounds like*, and the WINDOW-grain reduction that supports it -- the window's lowest and highest --
  still stands, still has the seventh-resolution proof behind it (0.84 / 0.90 in register against 0.26 /
  0.34 an octave away), and is what S3i already draws on.
- **The rate argument (S18.3).** Untouched; it reads a promoted measurement, not a partition.
- **That there is FILLER.** 417 of BWV 1007's 654 onset groups and 689 of 1009's 975 are neither their
  window's lowest nor its highest, and the middle strands here take 0.35-0.42 of the surface. The filler
  is real; what is refuted is that it is a third VOICE rather than arpeggiation.

### 20.5 What the next attempt would have to be

Register was the last criterion S18.9 left standing, so a fourth attempt needs a new kind of evidence, not
a new partition. Two are available and neither has been tried:

1. **Assign by voice-leading obligation rather than by position.** A seventh that resolves down by step,
   a leading tone that rises -- the strands mine already proves those happen IN REGISTER and not an octave
   away, over hundreds of windows. A rule that assigns a note to the strand whose *obligation* it
   discharges would be measuring something the objective does not contain. It needs the resolution pairs
   as its seed and would only ever label a minority of notes -- which is honest, and its coverage would be
   the finding.
2. **Stop looking for a third voice and model what is measured**: two window-grain strands and an
   arpeggiation between them whose grammar is already mined (70% / 75% chord tones; of the rest 48% / 69%
   passing and 32% / 13% neighbour, every one stepwise-connected to a neighbour within two onset groups,
   1.000 against a 0.70 / 0.59 baseline). That requires no new assignment at all.

The second is the cheaper and is what S19.6's open question already needs an answer to.

## 21. S4e, THE WEAVE: the surface is two strands and what the harmony leaves between them (2026-09-20)

Operator, 2026-09-20, choosing between S20.5's two ways on: *"do the second one"* -- stop looking for a
third voice and model what is measured. This is that design. It replaces the CELL as the generator of the
solo line's surface (S4d), which is the cost, and it is stated plainly in S21.5.

### 21.1 The measurement that makes it buildable [MEAS]

The filler was the unknown: 417 of BWV 1007's 654 onset groups and 689 of 1009's 975 are neither their
window's lowest note nor its highest, and 70-75% of those state a chord tone. The question was how much
freedom that leaves, because freedom would need a contour model and no contour model is measured.

**It leaves almost none.** For each inner chord tone, counting the seats of its OWN chord member that lie
strictly between the window's bass and its top (`voices.yaml` `filler_seats`):

| | inner chord tones | one seat | two seats | forced share | two-seat: Bach takes the UPPER |
|---|---|---|---|---|---|
| BWV 1007 | 247 | 218 | 29 | **0.883** | 0.793 |
| BWV 1008 | 193 | 191 | 2 | **0.990** | 0.500 |
| BWV 1009 | 373 | 325 | 48 | **0.871** | 0.833 |
| BWV 1010 | 368 | 290 | 78 | **0.788** | 0.910 |
| BWV 1011 intro | 74 | 61 | 13 | **0.824** | 0.923 |
| BWV 1012 | 543 | 493 | 50 | **0.908** | 0.580 |

**Fix a window's two extremes and say which chord member a note states, and the pitch follows.** That is
the operator's *"2 melodies connected by the rolling chords"* read literally: the rolling chord is not free
material woven between the voices, it is what is LEFT once the two voices and the harmony are fixed. There
is nothing else in it to model.

### 21.2 The weave is measured per SLOT, and it is a distribution, not a map [MEAS]

`strands.yaml` `harmony_stated.figure_slots.rows` already gives, for every slot of the figure window, how
often that slot sounds the window's bass, how often it sounds its top, and the chord function of everything
else. BWV 1007, eight sixteenths to the half bar:

| slot | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|---|
| sounds the BASS | **0.524** | 0.099 | 0.207 | 0.061 | 0.024 | 0.122 | 0.122 | 0.222 |
| sounds the TOP | 0.238 | 0.160 | 0.293 | 0.146 | **0.524** | 0.098 | **0.451** | 0.160 |
| chord-tone share | 0.890 | 0.873 | 0.800 | **0.487** | 0.817 | 0.854 | 0.646 | 0.914 |

The bass owns the downbeat, the top owns slots 4 and 6, and slot 3 is where the passing notes go (its
chord-tone share collapses to 0.487 against 0.89 at the downbeat). The shares do not sum to one because a
strand's pitch may sound at several slots of one window -- 1.381 slots for the bass, 2.070 for the top --
which is the same fact as `strikes_per_window`.

**This does not contradict S2.10.** That refuted a FIXED slot-to-chord-member map, 0 of 81 re-fits keeping
theirs. A per-slot DISTRIBUTION is drawn, not stamped, and two windows on the same chord differ.

Every note is on the grid: `off_grid_notes` is 0 at figure level in both models, so a slot model loses
nothing.

**THE MODELS NO LONGER PROMOTE THIS TABLE -- they promote its NO-ADJACENCY companion** (#0491,
operator ruling 2026-09-22). `solo_line_weave_deal` forbids a slot the pitch the slot before it
sounded, so a band read off EVERY figure window measures a generator that does not exist; the ruling
declared the reference population, not any column, the mis-specified thing. `strands.yaml` therefore
carries `harmony_stated.figure_slots_no_adjacency` beside the table above, the same histogram over only
those windows in which no onset repeats the onset before it, and `weave.rows` in both model files is
promoted from it -- the whole row, because it is ONE table over ONE population and `notes` sets the
Wilson width of the strand gate as well as the chord-statement gate. The table above stays the
whole-population read and is still what S22.5's pooled family scalars come off.

What the constraint costs, per part (windows dropped of the part's own figure windows): BWV 1008 **0 of
187** and BWV 1009 **2 of 254** -- the law is nearly free there -- against BWV 1007 8 of 84, BWV 1010 5 of
181, BWV 1012 **44 of 208** and the BWV 1011 introduction **18 of 52**. The two expensive parts are the
ones whose figures restate a pitch inside the window; neither is a model.

### 21.3 The generator

Per figure window, given the bar's bass anchor (S3d), the window's roof (S3i/S19), the clock (S3f/S3g) and
the window's chord:

1. **The bass's slots.** If the clock says the window carries, draw the strike count from the model's own
   `strikes_per_window` for the bass and the slots from `bass_share`; slot 0 is forced in when the clock
   pinned it. A window the clock leaves clear takes none.
2. **The top's slots.** Draw the count from the top's `strikes_per_window` and the slots from `top_share`,
   over the slots the bass did not take.
3. **Every remaining slot** draws a chord function from that slot's own measured distribution and takes the
   seat of that member strictly between the two strands -- the only one, 79-99% of the time, and the upper
   of two at the model's measured share.
4. **An `nct` draw** steps between its neighbours: every inner non-chord tone in the corpus is
   stepwise-connected to a neighbour within two onset groups (1.000 against a 0.70 / 0.59 chord-tone
   baseline), 48% / 69% of them passing and 32% / 13% neighbour.

### 21.4 What it predicts

- **Nothing can fail.** No note has to REACH anything: the two strands are PLACED at their own slots and
  the rest is filled. `no_line_joins` stops existing as a failure mode, and with it S19.6's seam, S18.1's
  hole, and the three pieces of work it blocked (S14.7.2, S16.4, S17.6).
- The realised per-slot chord-tone shares reproduce the model's -- that is the gate.
- The bass sounds 1.381 slots a window and the top 2.070 in BWV 1007: Bach's own rates, by construction.
- The two strands' realised interval is the planned gap, also by construction, so `bass_top_interval`
  stops being something to hope for.

### 21.5 What the goal requires that this does not address

- **R8 is superseded for the surface.** *"No Bach tile is ever copied, transposed or re-seated: what the
  output shares with the corpus is the shape."* Under this design the family's 65 shapes are no longer the
  generator; they become a GATE -- the output's shape distribution is measured against theirs. That is a
  replacement of a working, ear-approved layer and it is the operator's call, taken on 2026-09-20.
- **The `nct` slots are the one real freedom left** -- about 30% of BWV 1007's filler -- and they are
  constrained only to step. Passing and neighbour are measured as shares, not as a rule for choosing
  between them at a given slot.
- **Double stops are not written.** BWV 1009 sounds 283 notes at slot 0 over 254 windows, so some of its
  downbeats are two notes; this writes one note per slot.
- **The move grammar goes unread.** S4d's exact-repeat / re-fit / new-shape counts (`line_moves`,
  `line_habits`) have no place in a weave, so whether the output repeats a window as Bach does (a habit
  measured per piece: 0.02 / 0.06 / 0.26) becomes an OUTPUT to measure rather than an input to draw.
- **It does not make the soprano a VOICE.** S20 closed that off: the strands are a window-grain reduction
  and nothing here labels a note as belonging to a melody. What this builds is the texture the reduction
  describes, which is as far as the measurements reach.

### 21.6 As built: every seed draws, and the two residuals are measured [MEAS]

Built as `solo_line_weave` over `common.domain_weave` and `solo_line_weave_grammar`, with the weave table
promoted into both models and gated by the model test. `solo_line_top_reach` is DELETED: S19.4 filtered the
roof by what the family's cells could span, and a roof that is placed never has to be spanned.

**The prediction held exactly.** 200 seeds of 200 draw a surface for BOTH models -- BWV 1007 in C at 656
notes over its 41 drawn bars and BWV 1009 in F at 1044 over its 87 -- against `no_line_joins` refusing 102
of 200 at master and 111 after S3i. **The failure mode is gone, not reduced**, and with it S18.1's hole and
the three pieces of work it blocked. `check_every_seed_draws_a_surface` states it as a law.

The realised weave reproduces the model's shape. BWV 1007's top peaks on slots 4 and 6 (0.510 and 0.427
against the model's 0.524 and 0.451) and its bass owns the downbeat; slot 3's chord-tone share stays down
where the model puts the passing notes. **BWV 1007 in C passes every gate.** BWV 1009 in F misses two, and
both are measured rather than guessed:

1. **Its bass sounds slot 0 0.455 of the time against a band topping out at 0.451** -- three thousandths
   over. A first version was far worse, at 0.627 against 0.524 in BWV 1007, because slot 0 was FORCED by
   the clock's pin and then offered again on its own share: the downbeat was counted twice, which in turn
   squeezed the top off a slot it owns 0.238 of the time. The clock's pin means precisely that the bass's
   first strike is slot 0, so an unpinned carrying window now strikes anywhere but there. What is left is
   the windows the clock leaves clear, where the lowest note is whatever filler happens to be lowest.
2. **Its slot 0 states a chord tone 0.800 of the time against a band from 0.848** -- and the breakdown
   names the cause. Of that slot's notes, the filler is a non-chord tone 0.112 of the time where the model
   says 0.110 of ALL its slot-0 notes are, so the filler's own rate is about double. **A narrow window is
   why**: each chord member has ONE diatonic step and may have no seat between the two strands, while the
   non-chord steps are three and almost always do, so the draw renormalises onto them. The arpeggiation is
   pushed off the chord exactly where the two strands sit closest.

The second is the more interesting, because it is not a coding fault: it says the planned GAP is sometimes
too narrow to arpeggiate the harmony, which is a fact about the interaction of S3d's bass, S3i's roof and
the chord the walk chose. It needs a measurement -- how often Bach's own windows are that narrow, and what
he states in them -- before it is worth changing anything.

### 21.7 Outstanding

- **S4d's generator path is now unread by the Form.** `solo_line_line`, `solo_line_cell_chain`,
  `solo_line_cell_pick`, `solo_line_cell_realise`, `solo_line_move` and `solo_line_seam` still load and
  are still tested, but nothing composes with them. S21.5 says the family's shapes become the GATE; until
  that gate is written they are a library with one caller, the tests. Whether to keep them is the
  operator's call and it should not be taken by drift.
- **The shape gate itself is not written.** Nothing yet measures whether the woven surface's figures are
  the family's, which was R8's whole content.
- **No audition.** The ear has heard none of this.

### 21.8 Bob, blind, on the woven surface: NOT FIT -- there is no figuration [MEAS]

Composed `cello_prelude` in C, seeds 1000-1002. Seeds 1001 (88 bars, the 1009 model) and 1002 (42 bars,
the 1007 model) are error- AND warning-clean at the checker, so E010 is satisfied and the Bob checkpoint
ran on 1002. His verdict is **not fit to be heard**, and his sentence is the spec:

> *"There is no figuration. The piece has a bar-by-bar chord plan and a register arch, and then fills each
> bar with sixteen unordered notes, roughly one in seven of them a repeat of the note before it... it is
> texture without a surface."*

Every number he read off the file is confirmed:

| Bob's observation | measured |
|---|---|
| "one in seven is a repeat of the note before" | **102 immediate repeats of 659 notes = 0.155** |
| "35 of the 41 bars have at least one repeated pitch" | **36 of 42** |
| bar 13 "seven F3s out of eight notes" | that bar spans **3 semitones over 16 notes** |
| bar 30 "wobbling between three adjacent pitches" | spans **4 semitones over 16 notes** |
| "most bars carry three chords' worth of pitch classes" | **median 5 pitch classes a bar** against a triad's 3 |
| bar 11's C natural beside a C#, and an A#2 "in no chord in earshot" | `G2 A2 C#3 C#3 C3 A#2 E3 C#3 ...` |

**The root cause is the one S21.5 named and understated.** `filler_seats` asked *given the member, is the
pitch forced?* -- and it is, 0.883 of the time. It never asked whether the MEMBER SEQUENCE across slots is
correlated, and the generator draws each slot's member independently. Two adjacent slots drawing the same
member take the same forced seat, which is a repeated note; adjacent slots drawing distant members zigzag.
Bach's bar 1 rolls -- `G2 D3 B3 A3 B3 D3 B3 D3` -- and ours scatters: `E3 D3 E3 G2 E3 C2 C2 C3 C2 E3 G2 C2
E2 E2 E3 E3`. **The forcing decides which pitch states a member; the ORDER of the members is the figure,
and nothing models it.**

> **UPDATE 2026-09-21 (#0491, `s/f0491-repeat`, NOT merged).** Half of "nothing models it" is no longer
> true: `solo_line_weave_deal` strikes the seat the previous slot took out of the live set, so two
> adjacent slots can no longer take the same forced seat. Measured over three composed pieces, repeat
> links per note fall from **0.1657 to 0.0194** (Bach's family: 0.0110), the longest run from **14 to 2**,
> and onsets inside a run of three or more from 650/6709 to **0/2366**. What is still unmodelled is the
> member SEQUENCE proper -- the roll of Bach's `G2 D3 B3 A3 B3 D3 B3 D3` -- because forbidding the
> restatement removes the stall without supplying the contour. And the construction is **not gated**: it
> costs `tests/solo_line_weave_test.py::check_a_slot_states_the_chord_as_often_as_the_model_does[1007-C]`,
> green on master and red here at **0.769** against the model's floor of 0.780. The first root cause
> proposed for that — the filler's member draw being conditioned on the taken seat, so the repeat rule
> was deducted from the chord-tone marginal — was BUILT and is REFUTED as the cause: it put `[1009-F]`
> back on master's own share and moved `[1007-C]` from 0.776 to 0.769. The live suspects are
> `_strand_slots`' no-adjacency rule and `solo_line_top._floor`, neither measured. #0491 carries it;
> the band is Bach's own and is NOT to be widened.

**One of his faults is REFUTED by the corpus.** He called the harmony smeared -- "most bars carry three
chords' worth of pitch classes", bar 4 holding C, E, B, A, G and D. Bach's own median is **5 pitch classes
a bar** in both BWV 1007 and 1009, which is ours exactly. The figure states more than a triad because it
passes and neighbours between chord tones, and that is the idiom rather than a fault. Recorded here, as
S16.5 records his two refuted close faults, so it is not re-raised.

**And the repeat fault is confirmed against both Bach and the layer this replaced** (20 draws):

| | immediate repeats | bars carrying one |
|---|---|---|
| Bach BWV 1007 | 0.026 | 0.167 |
| Bach BWV 1009 | 0.006 | 0.057 |
| the CELL path (S4d) on 1007 | **0.018** | 0.173 |
| the WEAVE (S4e) on 1007 | **0.155** | 0.857 |

**The cell vocabulary was already writing Bach's figuration to within a thousandth, and the weave undid it
eight and a half times over.** (Both figuration rows are BWV 1007, which drew 20 of 20 on either path, so
they compare like with like.)

What the cell path canNOT do is draw BWV 1009 reliably, and the rate depends on which state it is read in:
**102 of 200 refused at master** (the roof once a BAR), **111 of 200 after S19** (the roof per figure
window, with its reach filter and the rest closed off), and **20 of 20 in this branch as it now stands**,
because S19.4's reach filter was deleted when the weave made it unnecessary. The last number is this
branch's own intermediate state and must not be quoted as the cell path's: the honest figure is that the
cell path refuses BWV 1009 about half the time, always in the close, and always because one cell is asked
to sound both anchors and still seam to its neighbours. Nor is it the cell path's *only* defect --
`cell_opens` is red on both models (S13.7, structural) and `leap_lands[1007-C]` on master.

**Corrected 2026-09-21 (#0492): "about half the time" is no longer the honest figure -- it is ALL of the
time.** Measured on master `47213309`, BWV 1009 in F refuses **200 of 200**, every seed at window 257
(bar 86), because 1009's figure window IS its notated beat and its 261 windows therefore hold exactly
ONE cell each: a single four-note cell must contain both anchors and still seam to its neighbours, where
1007's half-bar window gives two cells to do it with (1007 draws 195 of 200). The branch's own "20 of 20"
was not an intermediate state after all. With no draws at all, five further checks of
`tests/solo_line_line_test.py` were passing on an empty population; `_draws` now refuses instead, so the
file's honest ledger on master is **11 red, not 4**. The derivation is in the finding.

That is the argument of S21.9: the figuration is the cell's and must be kept; the roof-as-target is what
1009 cannot satisfy and is what must go.

Two further faults of his are not the weave's and are recorded so they are not re-raised against it: the final
sonority C2+E3+C4 is BWV 1007's own last chord transposed (G2+B3+G4), and it is written as one sustained
event where Bach rolls it -- a realisation matter (S6a); and the register fusion of bars 1-5 and 16-19 is
the bass anchor and the roof sitting in one octave, which is S3d and S3i, not S4e.

### 21.9 What the three attempts of 2026-09-19/20 settle, taken together

Each of the session's designs failed in a way that rules out a direction, and the three together leave one
standing.

1. **S3i/S19 -- the strands as TARGETS the figure must hit.** Architecturally infeasible: a cell asked to
   touch two planned pitches cannot always do it, and patching that spawned four follow-on faults (the
   blind roof, the clock's order, the one-seat window, the seam). BWV 1009 refused 111 of 200.
2. **S20 -- the strands as a note-level VOICE assignment.** Refuted by measurement: register continuity
   does not decompose the surface, the bands do not beat a fair null, and no strand can rest.
3. **S4e/S21 -- the strands PLACED and the harmony filling the rest.** Every seed draws and the harmony is
   right, and Bob says the result is gravel, because the cell vocabulary was carrying the figuration all
   along and this design threw it away.

**What is left is the synthesis, and all three point at it: keep the CELL as the generator -- it is what
makes a surface a surface -- and make the strands WEIGHTS on it rather than targets it must hit or slots
it must yield.** Concretely, the cell chain's state carries the window's realised highest seat and its
window-to-window transition is weighted by the model's `window_motion`; the roof is then an OUTPUT the
chain is steered toward, never a pitch that must be struck, so nothing can fail and nothing has to be
placed. That is the answer given on 2026-09-20 before S21 was built, and S21 is the measurement that earns
it: **the figure is not decoration over a plan, it is the thing itself, and the plan has to be expressed
through it rather than instead of it.**

> **R10 (operator, 2026-09-20) RETIRES R4 for the second time and supersedes this document's plan layer.**
> *"study bach's cello preludes... write that out as a set of rules... totally ignoring what we studied in 1,
> draw from 2."* The master design is `cello_prelude_rules_layer.md`; this section is the measurement it
> rests on, and `cello_prelude_phrasing.md` is its phrasing half. Sections 8.2, 8.10 and 9-10's R4 material
> describe a plan layer that R10 replaces.

## 22. S4f, THE POOLING SETTLEMENT: which of the five per-piece tables are really per-piece (2026-09-20)

Five tables carry a docstring that says they cannot be pooled across the models, and every one of them is
a reason the generator needs a `model:` key at all. If a table is not really per-piece, the key is dead
weight and the piece is a random draw from a family it could have drawn from directly. This section reads
the actual mined values for all six preludes and settles each of the five, one of three ways:

- **BIMODAL** -- the pieces fall into `k` NAMED ways. The rule is *draw one of these ways*, not average them.
- **SCATTERED** -- no centre and no modes. No rule can be made from the family; the quantity has to come
  from somewhere else.
- **POOLABLE** -- they agree, and the docstring's claim is wrong.

Sources: `data/mined/cello_preludes/{census,strands}.yaml`, read with the worktree's own venv. `census.yaml`
covers BWV 1007/1008/1009 only (`meta.slice.catalog_numbers`); `strands.yaml` covers 1007, 1008, 1009, 1010,
1011 intro, 1011 fugue and 1012. The 1011 fugue is excluded throughout: its `harmony_stated.figure_slots.level`
is `chord window (the bar)`, not a figure window, and it has no `figure_level` block at all.

### 22.0 The finding that reorganises the other five [MEAS]

The six pieces' hold rates, measured independently on each strand at that piece's own figure window:

| | 1007 | 1008 | 1009 | 1010 | 1011 intro | 1012 |
|---|---|---|---|---|---|---|
| top holds (`window_motion.same`) | 0.422 | 0.162 | 0.365 | 0.111 | 0.157 | 0.295 |
| bass holds (`figure_level.bass.motion.same`) | 0.494 | 0.130 | 0.410 | 0.144 | 0.020 | 0.300 |
| `clock.restated` | 0.792 | 0.456 | 0.617 | 0.631 | 0.533 | 0.675 |

**r(top holds, bass holds) = +0.945 over the six, +0.982 with the 1011 intro dropped.** r(bass holds,
`restated`) = +0.783. The two strands do not have two hold rates; the PIECE has one, and both strands and
the clock inherit it. Everything below is a consequence: the tables look per-piece because they are each
reading one per-piece number through a different window, and they disagree about that number's value only
where they disagree about the grain.

### 22.1 `top.by_bass_move` -- BIMODAL (tied / untied), on evidence that no longer exists for four of the five pieces [MEAS]

The docstring says: *"1008, 1009, 1010 and 1012 leap both strands together (bass leap to top leap 0.56-0.62
against their own 0.34-0.46 unconditional), and BWV 1007 inverts it, its bass leaping while its top steps."*

Neither half survives a re-read.

**The quoted numbers are stale.** They are S13.3's table, and the mine has been re-run since:

| | S13.3 bass-leap to top-leap | current | S13.3 unconditional | current |
|---|---|---|---|---|
| 1008 | 0.621 | **0.679** | 0.456 | **0.491** |
| 1009 | 0.600 | **0.643** | 0.461 | **0.468** |
| 1007 | 0.136 | **0.250** | 0.271 | **0.350** |

**And four of the five rows cannot be re-derived at all.** `census.yaml`'s slice is 1007/1008/1009; there is
no `top_anchors` block for 1010, 1011 or 1012, and no joint bass/top move table exists anywhere at any grain
for them. S13.3's 1010 and 1012 rows are unfalsifiable against the mine as it now stands.

**The "inversion" is not there.** 1007's bass-leap row is `same 5 / step 7 / leap 4` = 0.312 / 0.438 / 0.250
against an unconditional 0.200 / 0.450 / 0.350. Its top does *not* step more after a bass leap -- 0.438
against 0.450, a lift of -0.012. What rises is `same` (0.312 against 0.200). "Its bass leaping while its top
steps" describes a cell that did not move.

Tested properly, on (bass leaps vs not) x (top leaps vs not), Haldane-corrected:

| | odds ratio | 95% CI | G-test of the full 3x3 against its own marginal |
|---|---|---|---|
| 1007 | **0.497** | 0.13 - 1.90 | G=5.12, df=4, **p=0.275 (no signal)** |
| 1008 | **4.429** | 1.49 - 13.20 | G=12.83, df=4, p=0.012 |
| 1009 | **2.937** | 1.14 - 7.54 | G=8.76, df=4, p=0.067 |

Heterogeneity of the three odds ratios: **Q=6.67, df=2, p=0.036** -- one common tie is rejected. 1007
against 1008+1009 pooled: **z=-2.52, p=0.012**.

**Verdict: BIMODAL, k=2, and the second mode is UNTIED, not inverted.** Mode A *tied*: bass leap raises top
leap, pooled OR 3.4 (1008, 1009). Mode B *untied*: the top's class is independent of the bass's, OR 1
(1007, whose CI straddles 1 and whose own table carries no signal at n=40). Nothing in the mine supports a
third, inverting mode, and 1007's n is too small to establish one even if it were real.

### 22.2 `top.window_motion` -- SCATTERED in the class mix, POOLABLE in the size [MEAS]

| | 1007 | 1008 | 1009 | 1010 | 1011 intro | 1012 | spread |
|---|---|---|---|---|---|---|---|
| same | 0.422 | 0.162 | 0.365 | 0.111 | 0.157 | 0.295 | 3.80x |
| step | 0.301 | 0.292 | 0.229 | 0.100 | 0.353 | 0.290 | 3.53x |
| leap | 0.277 | 0.546 | 0.406 | 0.789 | 0.490 | 0.415 | 2.85x |

Homogeneity across the six: **G=117.74, df=10, p=1.4e-20.** Not poolable as it stands, and the docstring is
right that 1007 and 1009 disagree.

**But the grain is not the reason, and re-expressing at a common one makes it worse.** Windows per bar are
2.00 / 2.97 / 2.89 / 1.99 / 2.00 / 2.00. Converting each share to a rate per bar:

| | same | step | leap |
|---|---|---|---|
| spread as stored (per window) | 3.80x | 3.53x | 2.85x |
| spread re-expressed per bar | **4.70x** | **4.33x** | 2.93x |

Sorted, `leap` runs 0.277, 0.406, 0.415, 0.490, 0.546, 0.789 -- a continuum with 1010 trailing off the end,
not two modes. So: **SCATTERED**, and it is a real per-piece property, not a measurement artefact. The
grain confound would push the other way (a longer window should show *less* holding) and does not: 1012's
window is the longest at 3/4 of a whole note and holds 0.295, while 1008's is the shortest at 1/4 and holds
0.162.

**The size inside a move is a different story and it pools.** Mean absolute move over non-`same` moves:

| 1007 | 1008 | 1009 | 1010 | 1011 intro | 1012 |
|---|---|---|---|---|---|
| 3.43 | 4.00 | 4.03 | 4.55 | 3.87 | 4.80 semitones |

1.40x across the family against 3.80x for the class mix. (The full size-class histogram is still
inhomogeneous, G=167.62, df=40 -- 1010 writes 0.55 thirds against 1007's 0.23 -- but its first moment is
family-flat.) **The table is two quantities welded together: a per-piece mix and a family-wide size.**

### 22.3 `top.window_gap` -- BIMODAL on the octave, SCATTERED in location [MEAS]

Semitones are semitones, so this table is already at a common unit; only the sampling rate differs, and a
normalised histogram is insensitive to it. This one needs no re-expression at all.

| | 1007 | 1008 | 1009 | 1010 | 1011 intro | 1012 |
|---|---|---|---|---|---|---|
| p10 / median / p90 | 5 / 12 / 18 | 3 / 7 / 14 | 4 / 8 / 19 | 6 / 12 / 22 | 3 / 10 / 20 | 4 / 9 / 15 |
| mean | 12.23 | 7.59 | 10.04 | 12.93 | 11.15 | 9.88 |
| octave-class share | 0.131 | 0.075 | 0.028 | **0.243** | 0.077 | **0.245** |
| n at 12, vs a local background of 10/11/13/14 | 4.00x | 2.00x | **0.60x** | **13.82x** | 2.00x | **6.19x** |

**Location: SCATTERED.** Means run 7.59 to 12.93 in an unbroken line; medians 7, 8, 9, 10, 12, 12. No modes.
Nothing in the mine predicts it either -- r with window length +0.40, with notes per window +0.37, with the
top's strike rate -0.01. The centre of this distribution is a register fact, and register is decided
elsewhere; the family cannot supply it.

**Shape: BIMODAL, and the mode has a name.** The octave-class share splits cleanly with a gap between 0.077
and 0.131: **{1010 0.243, 1012 0.245, 1007 0.131}** against **{1009 0.028, 1008 0.075, 1011 intro 0.077}**.
The Poisson test against a smooth local background agrees -- 1010 p<1e-6, 1012 p<1e-6, 1007 p=5.5e-4 against
1008 p=0.025, 1011 intro p=0.19, **1009 p=0.88 (no spike whatever)**. The two ways are *octave weave*, where
the strands habitually sit an octave apart, and *close weave*, where they sit inside one. The docstring
treats the whole histogram as per-piece and so never names this.

### 22.4 `clock.strikes_free` / `strikes_pedal` / `opens_window` -- POOLABLE, at the BEAT [MEAS]

The docstring defends splitting free bars from pedal bars: *"1009 strikes once in 33 of its 52 free bars and
on every beat in 18 of its 36 pedal bars, so a pooled rate describes neither."* The split is real but it is
the *smaller* of the two effects in the table, and the larger one is unhandled.

| mean strikes | 1007 (4/4) | 1008 (3/4) | 1009 (3/4) | spread |
|---|---|---|---|---|
| free, **per bar** (as stored) | 2.000 | 1.174 | 1.538 | **1.70x** |
| pedal, **per bar** (as stored) | 2.417 | 1.353 | 2.194 | **1.79x** |
| free, per WINDOW | 1.000 | 0.396 | 0.533 | 2.53x |
| free, **per BEAT** | 0.500 | 0.391 | 0.513 | **1.31x** |
| pedal, per beat | 0.604 | 0.451 | 0.731 | 1.62x |
| pedal / free ratio | 1.208 | 1.153 | 1.426 | -- |

**The bar is the wrong grain and so is the window.** The bass strikes on BEATS, and 1007 is in 4/4 while
1008 and 1009 are in 3/4, so a per-bar histogram encodes the metre as if it were a habit. Re-expressed per
beat the free rate tightens to 1.31x; per window -- the grain the rest of S19 uses -- it *loosens* to 2.53x.

**And the free/pedal split is one shared number.** Homogeneity of the three pedal/free ratios:
**Q=0.695, df=2, p=0.707 -- one ratio holds, and it is 1.302.** The docstring is right that a pooled RATE
describes neither context, and wrong about the fix: the two histograms are not two independent facts but one
per-piece base rate times a family-wide pedal multiplier.

`opens_window` is 0.524 / 0.406 / 0.437 / 0.425 / 0.615 / 0.389; homogeneity G=11.96, df=5, p=0.035, which is
carried almost entirely by the 1011 intro's 0.615 on n=52. The other five span 0.389-0.524 around 0.42.
*(2026-09-23, #0491: these are the MARGINAL -- the window's lowest note first struck on slot 0, over
every window. The clock applies its pin only to a window that carries the anchor, so the rate it needs
is the conditional, and the composer's two models now read that (0.629 / 0.554 over the no-adjacency
windows). The family constant promoted from this section is still the marginal and must be re-read as
the conditional before S4 wires it -- `cello_prelude_rules_layer.md` S5.)*
`restated` (0.456-0.792, G=37.08, p=5.8e-07) is not poolable, but S22.0 shows it is not an independent
quantity either -- it is the piece's hold rate read through the bass.

**Verdict: POOLABLE.** The docstring's claim is about the wrong axis.

### 22.5 The whole `weave` block -- POOLABLE at the window HEAD, SCATTERED below it [MEAS]

This is the table the "each piece's own window" objection is really about, so it gets the re-expression in
full. The slot grids are genuinely different -- 1007 and the 1011 intro run 8 sixteenths to a half bar,
1008 and 1009 run 4 sixteenths to a beat, 1010 runs 4 eighths to a half bar, 1012 runs 6 eighths to a dotted
half. **Re-expressed as a fraction of the window they become directly comparable, and 1008, 1009 and 1010
land on the identical 0, 1/4, 1/2, 3/4 grid while 1007's even slots land on it too.**

| window fraction | 1007 | 1008 | 1009 | 1010 | 1011 intro | 1012 | spread |
|---|---|---|---|---|---|---|---|
| **sounds the BASS** | | | | | | | |
| 0 | 0.524 | 0.409 | 0.392 | 0.393 | 0.356 | 0.363 | **0.168** |
| 1/4 | 0.207 | 0.148 | 0.239 | 0.147 | 0.250 | -- | 0.103 |
| 1/2 | 0.024 | 0.168 | 0.119 | 0.000 | 0.143 | 0.205 | 0.205 |
| 3/4 | 0.122 | 0.396 | 0.263 | 0.413 | 0.059 | -- | **0.354** |
| **sounds the TOP** | | | | | | | |
| 0 | 0.238 | 0.403 | 0.272 | 0.383 | 0.311 | 0.206 | 0.197 |
| 1/2 | 0.524 | 0.161 | 0.320 | 0.131 | 0.357 | 0.174 | **0.393** |
| 3/4 | 0.451 | 0.352 | 0.342 | 0.061 | 0.235 | -- | **0.390** |
| **chord-tone share** | | | | | | | |
| 0 | 0.890 | 0.935 | 0.890 | 0.944 | 0.930 | 0.951 | **0.061** |
| 1/2 | 0.817 | 0.690 | 0.877 | 0.949 | 0.810 | 0.879 | 0.259 |
| 3/4 | 0.646 | 0.679 | 0.663 | 0.922 | 0.529 | -- | 0.393 |

**The head pools and nothing else does.** Chord-tone share at the window head is 0.890-0.951 across all six,
a spread of 0.061 -- one number, 0.92. Bass share at the head is 0.356-0.524 (five of six inside
0.356-0.409). Below the head the spreads are 0.20-0.40 on quantities whose whole range is 0-1, which is no
constraint at all.

**And the grain is NOT the excuse for the interior.** BWV 1007 and BWV 1010 are both in 4/4, both take a
half bar as the figure window, and after re-expression they sit on the same fractions. They still disagree
by 0.29 on bass share at 3/4 (0.122 against 0.413) and by 0.39 on top share at 3/4 (0.451 against 0.061).
Same metre, same window, same grain, opposite answers. The interior of the weave is per-piece for real.

**Verdict: POOLABLE at fraction 0, SCATTERED at every other fraction.**

### 22.6 What the common grain buys, and what it does not

The question this section was set was whether "cannot pool" really means "never re-measured at a shared
grain". Both answers occur, and they are not the same table:

- **Re-measuring FIXES the clock.** Per bar its free rate spreads 1.70x; per beat, 1.31x. The per-bar
  histogram was encoding 4/4-versus-3/4 as a stylistic habit. This was never a per-piece fact.
- **Re-measuring EXPOSES the weave's head.** At the raw slot index, 1007's slot 3 and 1009's slot 3 are
  different metrical objects and the table looks hopeless. At the window fraction, the head lines up across
  all six and gives one number.
- **Re-measuring makes `window_motion` WORSE.** Per bar the spread rises from 3.80x to 4.70x. There was
  never a grain problem here; the pieces simply differ.
- **`window_gap` never had a grain problem.** Semitones are semitones. Its location is scattered because it
  is a register fact, not a habit.
- **`by_bass_move` cannot be re-measured at all** for four of the five pieces S13.3 cites, because the
  census slice no longer covers them.

### 22.7 The rule shapes to code

One per-piece number survives -- the hold rate of S22.0 -- and everything else is either a family constant,
a named mode, or a register decision made elsewhere. A piece-free generator draws:

1. **`hold` in [0, 1], ONE draw per piece, given to BOTH strands and to the clock.** The observed six are
   0.111, 0.157, 0.162, 0.295, 0.365, 0.422; draw uniformly from that band, or from the six as a discrete
   set. `top.window_motion.same` = `hold`; `bass.motion.same` = `hold` (r=+0.945 justifies the single
   number); `clock.restated` follows it (r=+0.783) and is not stored separately.
2. **`weave_mode` in {octave, close}, ONE draw per piece.** `octave` sets the gap's octave-class share to
   ~0.24 and its median to 12; `close` sets ~0.05 and a median of 7-8. Nothing else in the gap table is
   drawn -- see (6).
3. **`tie` in {tied, untied}, ONE draw per piece**, replacing `by_bass_move` entirely. `tied` applies an
   odds ratio of 3.4 to the top's leap probability when the bass leaps at a bar line; `untied` applies 1.0,
   i.e. the top's class is drawn from its own marginal and the bass is not consulted. Weight the draw 2:1
   toward `tied` on the evidence that exists, and note that the evidence is three pieces.
4. **Move SIZE is a family constant.** Mean absolute move 4.1 semitones over non-`same` moves; draw the size
   from the pooled family histogram, never a per-piece one.
5. **The clock is `strikes_per_beat_free` x a family multiplier.** Store one per-piece free rate near 0.47
   strikes per beat, multiply by **1.302** on a pedal bar, and convert to the bar by the metre's beat count.
   Delete `strikes_free` / `strikes_pedal` as separate histograms. `opens_window` is a family constant of
   0.42.
6. **The gap's LOCATION comes from the register plan, not from the family.** The family supplies only the
   shape: the mode's octave preference from (2), and a spread of p90-p10 = 11-17 semitones. The centre is
   whatever the piece's bass seat and the top's compass make it.
7. **The weave is a family constant at the window head and a free choice below it.** At fraction 0: chord-tone
   share 0.92, bass share 0.40, top share 0.30. At every other fraction the family constrains nothing, so
   the generator is free to let the CELL decide -- which is exactly what S21.9 concluded on other grounds.

8. **`conjunctness` in [0, 1], ONE value per piece -- and PINNED, not drawn (added 2026-09-20).** The
   share of the top's MOVES that are steps rather than leaps. It runs 0.112 (1010) to 0.521 (1007)
   across the family: **4.65x, the widest spread of any quantity on the top strand**, and (1)-(7)
   above cannot set it. `hold` is the only top dial they have and r(hold, conjunctness) = 0.692 --
   an r-squared of 0.48, against the 0.945 that justified collapsing the top's hold into the bass's
   -- while (4) correctly sends move SIZE to a pooled constant, which leaves nothing choosing step
   against leap. A generator built to (1)-(7) therefore gives every piece the family's AVERAGE
   conjunctness, and 1007 is as unreachable as 1010.

   **This is the register half of compound melody**, which S14's blind Bob named as one of its two
   requirements and S13.1 convicted the design on: Bach's 1007 top steps 0.463 of its bar lines and
   moves one semitone at the median, where the composed seed stepped 0.220 and moved four.
   **Operator ruling 2026-09-20 -- the goal is compound melody, "no more, no less" -- pins it at the
   conjunct end, 0.521**, rather than drawing it from the attested range: drawing it would draw a
   prelude that is not a compound melody at all. It is the first pinned rule in this layer, and the
   pinned value is the family's own maximum.

**Net: the model file's five per-piece tables collapse to FOUR per-piece scalars (`hold`,
`conjunctness`, `weave_mode`, `tie`), four family constants, and one register decision that was
never the family's to make.** Of the four scalars, three are drawn and `conjunctness` is pinned; and
`tie` is blocked on `census.yaml` covering three preludes — no longer on the root grids, which
`_READ_ROOTS` supplied for the other three on 2026-09-20 (S22.8, and rules_layer §6 S4).

### 22.8 What this does not address

- **Three pieces is not a sample for `tie`.** The BIMODAL verdict on `by_bass_move` rests on 1007 against
  1008 and 1009, and 1007's own table carries no signal at n=40. Re-mining `top_anchors` over the full
  six-piece slice is the only thing that would settle it, and it is the prerequisite for (3) above.
- **The docstrings and S13.3 are now wrong on the record** and must be corrected in the same commit as any
  code change here: `solo_line_top_tables.py`'s module docstring, `domain_top.py` lines 15 and 124, and
  S13.3's table, all of which quote values the current mine does not produce.
- **`hold` is measured, not explained.** It correlates with nothing else in the mine that was tested. It is
  a per-piece scalar because the family gives no way to derive it, which is the honest version of "cannot
  be pooled" -- one number, not five tables.
- **Nothing here has been heard.** Every verdict is a measurement; whether a piece drawn from three scalars
  sounds like a prelude is Bob's question and then the operator's.
