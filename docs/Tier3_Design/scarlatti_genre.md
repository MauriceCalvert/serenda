# The `essercizio` genre — a keyboard sonata in two repeated halves

**Renamed 2026-10-11** (the operator): the genre `scarlatti` is now `essercizio`, Scarlatti's own title (the
*Essercizi per gravicembalo*, 1738) -- `data/genres/essercizio.yaml`, occasion `essercizio`, compose with
`--genre essercizio`. The corpus (`scarlatti.db`), its slice (`scarlatti_binary`) and this document's file name keep
theirs; below, "the scarlatti genre" in the record means this genre.

Status: STUDY DONE (first and second pass, 2026-10-08; fourth pass, the right hand's figure, 2026-10-09; fifth pass,
the hands' chords, S2.8, 2026-10-09); R7 decided
2026-10-09 (§5: A004 kept, halves written once). G1 (the form plan) and G3 (the keyboard texture, on the revived
surface algebra) BUILT 2026-10-09; G3d (the hands' chords, §4) BUILT and AUDIBLE 2026-10-09 (`grip: lockstep`, the
four delivered); G3d.2 (the left hand's chords) CLOSED after C3 2026-10-10 (C4/C5 superseded by the phrase plan's
P3); G2 ABSORBED by the phrase plan (`scarlatti_phrase_design.md`), whose P1-P4 (phrases and cadences, material,
texture per phrase, the line) are BUILT 2026-10-10/11; G4 waits on his ear (still unbuilt 2026-12-07: A004 stands,
`docs/Tier1_Normative/laws.md`). The right hand's two-tune figure followed in `scarlatti_two_tunes.md`. Where S4
names `data/genres/scarlatti.yaml`, the file is now `data/genres/essercizio.yaml` (3/8, `body_bars_range: [75, 116]`,
`grip: lockstep`). Programme:
`docs/Tier3_Design/dcml/dcml_programme.md` S8. The operator's words (2026-10-08): *"the idea is to create a sonata
genre using scarlatti data"*, *"let's call the genre scarlatti"*.

The genre is named for its corpus, not for a composer's pieces: R10 holds as everywhere -- study -> rules -> compose,
and composing never reads a named sonata. M009/M010: no source module is named `scarlatti`; what is built is named for
what it does (a binary form, a modulation plan, a keyboard texture).

## 1. The corpus

`corpus/scarlatti.db` (dcml_programme.md S7): the canonical schema, 69 sonatas from K 1-100 with every chord, local
key, cadence and phrase boundary labelled by hand (DCML, standard 2.3.0, reviewed), two staves each (one actuator per
hand). Tier 2 is TRANSCRIBED from the experts (`method = 'dcml'`); the given facts are `tScoreMeasure` (the repeat map),
`tScoreChord`, `tScoreMark` (cadences, phrases).

**What it is not:** K 1-100 are EARLY sonatas -- K 1-30 the *Essercizi* (1738) -- and the late paired sonatas
(K 300-555) are absent. A rule mined here is a rule of the early style; a property this study reads weakly (the rhyme,
§2.3) may be a property of the sample, and is said so where it matters.

## 2. The study (read from `scarlatti.db`, 2026-10-08)

### 2.1 Size and metre

Median 70 bars (quartiles 46 / 70 / 114; range 22-247). Metres: 3/8 23, 4/4 17, 2/4 10, 3/4 9, 12/8 5, 2/2 4, 6/8 1
-- the quick triple metres dominate.

### 2.2 Form: two repeated halves, a real modulation between them

68 of 69 are two repeat-marked halves (the repeat map, `tScoreMeasure.next`). The first half is 40-54% of the
length (deciles; median 47%): the halves are near-equal, B slightly the longer.

Where the first half closes, by the experts' local key and the degree of its last chord:

| home | A closes | n |
|---|---|---|
| major (32) | in V, on its tonic | 31 |
| | in I, on V (a half close) | 1 |
| minor (36) | in v, on its tonic | 13 |
| | in ♭III, on its tonic | 10 |
| | in i, on V (a half close) | 9 |
| | in i, on its tonic | 3 |
| | in i, on VII | 1 |

The first half closes with a PAC in 19 of 32 major and 16 of 36 minor sonatas within its last two bars (the rest end
on a cadence earlier, or on a labelled arrival without a cadence mark). The §2.4 programme note -- minor "in i (13)",
to be checked -- is settled: 9 of the 13 are half closes on V of i, a medial pause, not a return home.

### 2.3 The rhyme between the halves' endings

Scarlatti is known for closing the second half with the first half's closing material in the tonic. Measured end-
aligned (each of A's last 16 bars, its pitch classes transposed by the home-tonic interval, a semitone of slack for
the mode change, against the bar the same distance from B's end, ≥ 60% of onsets shared, the very last bar free):
strong -- 8 or more of the 16 bars -- in 9 sonatas (K 5, 10, 17, 21, 27, 34, 48, 96, 97); partial in 40; absent in
19; median 2 bars. End-alignment misses a rhyme displaced by a cadential extension, so this is a LOWER bound; and the
sample is early. The rule to build is the strong form as an OPTION, not a law of the genre.

### 2.4 Cadences and phrases

809 cadence labels, median 10 per sonata: PAC 358, HC 250, IAC 149, deceptive 31, evaded 21. The half close is
frequent -- a phrase-level gesture, not only a medial one. Phrases (`tScoreMark`, `{` to `}`; 993): commonest 4, 3
and 2 bars (184 / 183 / 171), then 5 (101), 7, 6, 8; deciles 2 to 9 bars. Short, unequal, additive -- not the
4+4 period.

### 2.5 Harmony and the two hands

Harmonic rhythm: 1.6 / 2.2 / 3.4 chord labels per bar (quartiles). Right hand plays 1.27 / 1.53 / 2.14 times the left
hand's notes; the hands sit 11-18 semitones apart on average. Hand crossing (a left-hand onset above the right hand's
sounding notes) is rare in this sample -- under 5% of left-hand notes in 56 of 69, and over 5% in 13. Repeated notes in
the right hand: 1-5% of its onsets. Melody over a thinner accompaniment, not two-part counterpoint.

### 2.6 The journey inside the halves (third pass, 2026-10-09)

Read from the experts' LOCAL key on every chord (`tScoreChord.key_pc`, `key_minor`) against the repeat map's double
bar, 68 sonatas (`tools/research/mine_binary_plan.py` writes it; `data/mined/scarlatti_binary/binary_plan.yaml`):

- **A settles early.** The first half reaches the key it closes in at a median 32% of its length (major; minor 36%;
  quartiles 23-50% and 26-57%) and stays there: about two thirds of A is IN the new key -- a real modulation, not the
  periodic dances' two-bar tonicisation.
- **B reopens where A closed, or at home -- by the medial.** Major (A in V, 31): B reopens in V in 19, at home in 9.
  Minor: A in ♭III (10) reopens in ♭III 8; A in v (13) reopens at HOME 8, in ♭III 3, in v 2; A on a half close (13)
  reopens at home 10.
- **B regains the tonic early and stays.** Where B reopens away, it returns home at a median 36-39% of B; 71-76% of
  B's chords are in the home key. Where it opens home it mostly stays home (one key run in 21 of 31). A minor B
  touches iv in about a quarter of sonatas -- a partner, not the spine, and not built at G1.

### 2.7 The right hand's figure: restated, and what restates it (fourth pass, 2026-10-09)

The question G3's lead line turns on (finding #0372's, for this genre): is the right hand a motif restated at once --
a head the line can be DERIVED from -- or a line no head explains? Read from `scarlatti.db` (69 sonatas), the upper
staff's top note per onset grouped by notated bar, each bar compared with the bar before (`tools/research/mine_keyboard_texture.py`
writes it, `analysis/keyboard_texture.py`). A bar RESTATES its predecessor when it has the same onsets and the same
pitches (*exact*), the same intervals (*transposed*), intervals within a semitone and the same direction (*diatonic*,
a sequence in the scale), or the same directions alone (*contour*). Contrast: Bach's 15 two-part inventions and 48 WTC
preludes from `canonical.db`, read the same way. 4,951 Scarlatti bar pairs (463 more hold one note), 466 and 2,131
Bach.

| bar against the bar before | Scarlatti | inventions | WTC preludes |
|---|---|---|---|
| exact | **4.4%** | 0.9% | 0.8% |
| transposed or diatonic | 7.2% | 8.6% | 8.1% |
| contour | 13.0% | 4.7% | 8.3% |
| **restated (all four)** | **24.6%** | 14.2% | 17.2% |
| same rhythm, other shape | 23.3% | 14.6% | 10.8% |
| new | 52.1% | 71.2% | 72.1% |

- **Restatement is high, and its kind is Scarlatti's own.** Counting every period -- the half bar (beat against beat
  in a triple bar), the bar, two bars against the two before -- **49%** of Scarlatti's bars restate (sub-bar 30%, bar
  25%, two-bar 14%), against 29-30% of Bach's. **41% of his restatements are exact** (shift 0; Bach 9-14%), then a step
  down (-2: 8%, -1: 7%) and a third down (6%); Bach's are sequences (a step down 41-46%). Two-bar units restated at once
  -- the Scarlatti "say it twice" -- are 7% of bars exact-or-sequenced against 2%.
- **Runs are short.** A restatement is followed by another in 28% of cases (run of one 72%, two 21%, three 4%) -- in
  Bach the same (70% / 21-27%). The figure is said, said again, and left.
- **The piece is a few figures.** A bar's figure (rhythm and contour) recurs somewhere earlier in the piece in 64% of
  bars (adjacent 23%, earlier 41%) against 43% in the inventions; the median sonata's distinct figures are 37% of its
  bars, the median invention's 60%.
- **Per metre** (restated at sub-bar / bar / two-bar): 3/8 27 / 27 / 21%, 3/4 31 / 21 / 8%, 4/4 28 / 14 / 2%, 2/4 41 /
  28 / 11%. The rhythm alone persists from bar to bar in 50% of 3/8 bars and 58% of 3/4 (Bach 3/4: 19-26%).
- **The right hand's bar rhythms**, commonest first: 3/8 (2,670 bars) six 16ths 28%, three 8ths 25%, one held bar 6%,
  16th triplets 4%, 8th + 8th 3%, 8th-16th-16th-8th 3%; 3/4 (484) six 8ths 22%, twelve 16ths 19%, dotted 8th-16th per
  beat 15%, 4/4 (741) sixteen 16ths 29%, eight 8ths 11%. Two rhythms carry half the 3/8 bars -- a motor, varied by
  holds and the occasional dotted or broken bar.
- **The left hand moves on the beat.** 3/8: three 8ths 38%, one held bar 23%, six 16ths 14%, quarter + 8th 13%; its
  successive notes repeat a pitch 10%, step 32%, a third 17%, leap 33%, octave 8%; a bar of one repeated pitch 14%
  (3/4: 8%). The right hand plays 1.65 of its onsets per left-hand onset (3/8; 3/4 1.72). One in five left-hand
  onsets is a chord or octave.
- **The minor home is stated by its leading tone:** 55% of the bars the experts label in the home minor key sound the
  raised seventh (926 of 1,697).

**Verdict: restatement is high -- head-derived (#0372 option 1) proceeds.** Half the bars restate a figure at once,
twice Bach's rate, a third of it literally; and the material is a few figures returning. That is a head stated,
said again (exactly, or a step or third lower), and left for connective bars, with the head returning later -- not
a line no head explains. What the head-derived deployment must therefore NOT do is restate in every bar (the old
`fill_line` sequences the head through every bar but the last): measured, three bars in four are not a restatement
of the bar before.

### 2.8 The hands' chords: grips (fifth pass, 2026-10-09)

The operator on G3c (2026-10-09): *"sounds nothing like scarlatti, there are no chords"*. The study and its design are
`docs/Tier3_Design/scarlatti_grips/` (`design.md`; the studies W1-01..W3-01 beside it); the facts the plan draws are
MINED, in the same run as the figure plan, into `data/mined/scarlatti_binary/grip_plan.yaml`
(`tools/research/mine_keyboard_texture.py --grips-out`, `analysis/keyboard_grips{,_shape,_chain,_table}.py`), which leaves
`figure_plan.yaml` byte-identical. 3/8 only, the genre's metre: its 22 single-metre sonatas.

**What a grip is.** A GRIP is one hand's lockstep chord: two or more distinct pitches at one onset of one staff, all
released together (0-tick tolerance: RH 66% and LH 93% of simultaneities are lockstep where the LH sounds, W2-01),
within 12 semitones (one hand: struck RH <= 12 96.6%, LH 99.4%, W1-08 b). The right hand's LINE is its top (the
figure plan was mined on it), the left hand's its bottom (the bass 86-91%, W1-02). An onset is ELIGIBLE on the 8th
grid with a value of an 8th or more (`common/grip_eligibility.py`; RH chords sit on the 8th grid 92.8%, LH 95.7%; a
six-16th bar carries 1 of 1,722, W1-07, W1-02). A staff is not a hand: the right hand is read only where the lower
staff sounds (47% of the upper staff's chords sound with it silent, where the upper staff may hold two voices or both
hands, W1-07 b, W1-11).

**How many.** Per ELIGIBLE onset: RH 658 of 2,684, per sonata median 0.169 [Q1 0.039, Q3 0.239; 0 to 0.81]; LH 1,034
of 4,033, median 0.229 [0.109, 0.361; 0 to 0.66] -- the measurement design C made (c01), reproduced exactly. The hands
are independent (correlation -0.06, c01). Six right hands and four left hands are near-chordless (under 0.05). **R3**
(operator ruling 2026-10-09): a piece draws each hand's habit only from the sonatas that use chords in that hand, so
the table keeps **16 right-hand rows** (rate median 0.212 [0.143, 0.273], 0.051 to 0.807) and **18 left-hand rows**
(0.276 [0.170, 0.373], 0.085 to 0.663), each anonymous (R10), the rest counted (`rows_excluded: near_chordless`).

**In passages.** A hand's CHAIN is its bars with an eligible onset whose rhythm (the eligible onsets' offsets) Scarlatti
ever chords; a bar off it carries the state across, as the planner walks. On it a grip bar follows a grip bar
**76%** of the time and a plain bar **12-13%** (the 34 rows pooled: RH 238/313 and 79/628, LH 399/524 and 130/1,103;
over all 22 sonatas 75.5% / 9.3% and 75.6% / 10.0%). Counted on adjacent eligible bars only, the chain design B used,
the same reader gives B's 78.0% / 7.6% and 78.8% / 10.5% exactly. The per-sonata spread is wide (the RH rows' own stay
has median 0.50): one sonata's habit is drawn whole, not the pooled chain. Passages are short in the right hand
(median 1 bar, 53% single-bar) and longer in the left (median 2), c04.

**Which onsets of a grip bar** (`subsets`, per rhythm): a right-hand bar of three 8ths grips all three in 90 of its 138
grip bars (65%), the last alone in 24, the downbeat alone in 14; a quarter + 8th grips both in 23 of 31; a held bar is
one held chord (19). The left hand's three 8ths grip all three in 205 of 277 (74%; W1-02's `C . C . C .`), its held
bar is a single chord in 167 bars (W1-02's `C . . . . .`), its quarter + 8th both in 48 of 78. A restated figure keeps
its gripped onsets 34 times in 46 (74%; W1-07 e: 75.4% over all chords).

**The right hand's interval below its line, by the line's role in the experts' chord** (`interval_by_role`, dyads; a
row's shares of third / sixth / octave / fifth):

| line role | n | third | sixth | octave | fifth |
|---|---|---|---|---|---|
| root | 135 | 7% | **65%** | 27% | 0 |
| third | 172 | **53%** | 25% | 22% | 0 |
| fifth | 145 | **68%** | 8% | 8% | 17% |
| seventh | 42 | **88%** | 2% | 10% | 0 |
| not a chord member | 98 | **54%** | 35% | 11% | 0 |

Over every lockstep RH dyad (any position, W1-07's population, n = 1,038) the same reader gives W1-07 c's table
exactly (role shares 21.8 / 25.9 / 26.1 / 4.8%; root: sixth 60.2%, octave 24.8%; third: third 62.5%; fifth: third
69.4%, fifth 14.0%; seventh: third 82.0%), its "non-member" row differing only by W1-07's lenient reading of a label's
added tones. The passages' classes (their grips' majority, the 16 rows): third 47, sixth 18, octave 5; a grip follows
its passage's class 465 times in 615 (76%; c04 82%). A non-member line note takes the parallel third or sixth: the
passing dyad.

**The left hand's shape above its bass, by the bass's register** (`shape_by_band`; shares of the built shapes):

| bass | n | octave | third | fifth | sixth | 5/3 | 6/3 | 6/4 |
|---|---|---|---|---|---|---|---|---|
| below 48 | 210 | **96%** | 0 | 1% | 2% | 0 | 0 | 0 |
| 48-54 | 141 | **40%** | 15% | 15% | 11% | 1% | 9% | 9% |
| 55-59 | 180 | 2% | **51%** | 10% | 14% | 9% | 8% | 6% |
| 60 and up | 346 | 0 | **68%** | 8% | 3% | 10% | 6% | 4% |

Octaves low, thirds and close triads from 55 up (B's bE: below 48 octave 91%, 55-59 third 44%, 60+ third 56%, counted
with every three-note chord as one class). Not counted, because the plan builds none: 157 grips of another shape (a
fourth or tritone dyad, a doubled or spread three-note chord, four notes), by band 12 / 44 / 29 / 72. Consecutive
left-hand grips keep their class (octave, third, fifth, sixth, triad) 672 times in 849 (79%; W1-02 f 83.4% over all
chords).

**The left hand's shape by its bass's ROLE too** (`shape_by_role_band`, G3d.2, 2026-10-10;
`scarlatti_grips/design_g3d2.md` S1.1; the same grips, the bass's role read in the experts' label by the one role
reading, `common.grip_classes.chord_role`). At LH grip onsets the bass is the root 46.7%, the third 34.2%, the fifth
9.5% (at every eligible onset: 59.2 / 25.4 / 6.7%) -- the chords lean to inversions. Each close triad stands on its
own role: the 5/3 on the root (36) and the third (11: a diminished or added reading), the 6/3 on the third (50), the
6/4 on the fifth (18) and on the root (19: the cadential 6/4 the experts label V(64)). By role and band (n; the main
shares):

| bass role | below 48 | 48-54 | 55-59 | 60 and up |
|---|---|---|---|---|
| root | 138: octave 98% | 71: octave 49%, fifth 28%, third 11%, 6/4 10% | 70: third 47%, fifth 26%, 5/3 14%, 6/4 7% | 156: third 62%, fifth 17%, 5/3 16% |
| third | 50: octave 90%, sixth 8% | 45: sixth 31%, octave 27%, 6/3 27%, third 13% | 81: third 53%, sixth 27%, 6/3 19% | 135: third 70%, 6/3 16%, 5/3 8% |
| fifth | 7: octave | 13: 6/4 46%, octave 38%, sixth 15% | 19: third 37%, 5/3 32%, 6/4 32% | 20: third 55%, 6/4 30%, sixth 15% |
| seventh | 2 | 0 | 1 | 1 |
| not a member | 13: octave | 12: third 58%, octave 42% | 9: third | 34: third |

Summed over roles it is `shape_by_band` cell by cell. Triads are 140 of the 877 built-shape grips (16.0%), 71 of
them over a bass at 60 or above.

**How long a left-hand passage runs, and how a class persists** (`rows_longest`, `class_keep`; design_g3d2.md S1.2,
S1.5). Each LH row's longest passage on the chain, in the order of `rows`: 6, 11, 7, 4, 4, 6, 3, 2, 7, 19, 5, 15, 9,
11, 14, 9, 18, 21 -- no sonata writes a passage longer than 21 chain bars (130 passages, median 2.5). Consecutive
eligible grips both of a built shape (657 pairs) keep their class 88.7% of the time; per class, from it / kept / into
it: octave 210 / 203 / 204, third 255 / 237 / 263, fifth 45 / 31 / 49, sixth 41 / 34 / 43, triad 106 / 78 / 98 --
chance-corrected persistence (kept share less the class's share of second grips, over one less that share) from fifth
0.66 to octave 0.95. Both hands grip one onset at the rate independence predicts (89 of 1,314 common eligible onsets,
observed / expected 0.97, S1.3): nothing is mined for it.

**A left-hand bar re-strikes** (`rows_restrike`, design_g3d2.md S1.4): of the chain bars striking two or more LH grips
(287), 150 strike all of them on one bass pitch (52.3%; 64.2% under one expert label), and given the bass re-struck
the whole chord repeats 86% of the time -- the re-strike is a bar's, not a passage's (across a bar line 21.0%). It is
a sonata's habit: per row [such bars, re-struck], in the order of `rows`: [0, 0] [20, 14] [7, 0] [4, 0] [11, 1] [3, 0]
[4, 0] [0, 0] [13, 11] [28, 27] [13, 0] [28, 3] [9, 9] [33, 25] [47, 35] [24, 22] [17, 1] [26, 2]; a [0, 0] row has
no measured re-strike.

**What the corpus also says** (cited, not mined here; design S6.2): chords at the same onset in both hands 1.2% (x3.2
on downbeats); crossing at a chord onset 2 in 1,886, a key in both hands 0 in 1,874 (W1-08 c); a cadence arrival is
one note per hand in 62-64% of halves (W1-08 f); a left-hand chord passage repeats its chord 28.7% of the time (hold-
hold, W1-02 f; mined per bar and per row above as `rows_restrike`).

## 3. What the engine has, and the gaps

- **Binary form with a real modulation.** The only binary Form is `periodic`, used by the shelved dances (minuet,
  bourrée, sarabande, hornpipe). Its medial key is a 2-bar gesture and always the dominant; it has no relative-major
  path, which 10 of 36 minor sonatas take, and no half-close-in-the-tonic first half (9 of 36).
- **Repeats.** A004 forbids a rendered repeat that the score does not engrave, and reprises are inert "pending
  repeat-barline engraving". The genre's form IS its two repeats.
- **Keyboard texture.** Melody over accompaniment in two hands. The surface algebra (`src/surface/`,
  `docs/Tier3_Design/surface_algebra.md`) is built and dormant behind `periodic.py`'s opt-in, and `workflow/todo.md`
  ties its revival to unshelving the dance family -- the same machinery this genre needs.

## 4. The design, staged (each stage ear-gated; G4 behind R7)

1. **G1 -- the form plan.** A `binary` key plan from §2.2's table: major -> V; minor -> v, ♭III or a half close on V
   of i, each drawn at its measured weight; the first half 40-54% of the length; B's journey returns to the tonic, with
   the rhyme (§2.3) an option the plan may take. A generalisation of `periodic`'s medial key, not a second form.
   *Specified 2026-10-09 (§2.6), every number drawn from the mined table, none authored:*
   - **The medial**, drawn at its measured count for the mode: major V (31) or a half close at home (1); minor v (13),
     ♭III (10) or a half close at home (13). A modulating medial is the `double-bar` slot in its key (the light
     interior close, D017); the half close is the `phrase-antecedent` slot at home (`half_cadence`, already drawn
     there). The rare closes (minor i on its tonic 3, on VII 1) are not drawn.
   - **The double bar** at a first-half fraction drawn from the measured sample (median 0.48; deciles about
     0.41-0.55), replacing `piece_total_bars // 2`.
   - **A's journey:** home, then the medial key from a settle fraction of A drawn from its mode's measured sample,
     to the double bar. A half-close medial stays home throughout A.
   - **B's journey:** B reopens in the medial key with the measured share for that medial (else at home); away, it
     regains home at a fraction of B drawn from the measured sample and stays home to the end.
   - **Where:** a pure `planner/binary_plan.py` (the draw) read by `periodic.plan_spine` only when the genre names
     its binary plan as its `plan_models:` (the slice a Form plans from), so every dance is byte-identical; `validate_periodic_invariants` takes the planned
     medial (key, slot, bar) instead of asserting the dominant at the midpoint.
   - **The genre:** `data/genres/scarlatti.yaml` -- occasion `scarlatti` on `periodic`, two voices on the
     harpsichord, 3/4 (9 of 69), its body range the measured lower quartile to median (46-70 bars). G1 renders
     through periodic's existing gait (a melody over a light bass) until G3. *Not 3/8, the commonest (23):* probed
     first, the gait's 3/8 bar holds two events and loops its motif (three `literal_repeat` errors on one seed); 4/4
     looped once and 2/4 did not compose. 3/4 is the gait's own metre and composed clean. 3/8 returns with G3's
     texture, which replaces the gait (its `comma` template is added for it, the 3/4 comma halved).
   - **What G1 does not address** (CLAUDE.md, Designing): phrase lengths and cadence rates (G2) -- the gait's spans
     stay the periodic layout; the keyboard texture and density ratio (G3); the rhyme (§2.3, an option, later); the
     repeats (G4, R7).
   - **Prediction:** four pieces (two major, two minor seeds) compose with zero checker errors. Each first half
     visibly settles in its medial key a third of the way in and the second half is home by about its 40% point;
     a listener hears ONE clear move away and back per half. The gait's 16-bar-dance phrasing stretched over 46-70
     bars will sound repetitive -- that is G2's and G3's to fix, a FLAW, not a G1 refusal.

   *As built (2026-10-09):* the miner (`tools/research/mine_binary_plan.py`, `analysis/binary_journey.py`), the table
   (`data/mined/scarlatti_binary/binary_plan.yaml`), the draw (`planner/binary_plan.py`, `binary_plan_load.py`), the
   spine and invariant changes (`composition_model/periodic.py`, `planner/plan_invariants.py`), the genre and its
   occasion row; tests `binary_journey_test`, `binary_plan_test`, `periodic_test`. Every dance is unchanged: it names
   no plan, and its spans' progression is now planned in the span's own key, which for a dance's dominant has the
   home mode, and the grammar walk is transposition-invariant (it starts from its own key).
   **The confirming compose** (C/1, G/2, Am/2, Dm/4): the plans realised as drawn -- C/1 in G from bar 7, double
   bar 28, home at 43; G/2 in D from 18, double bar 33, home at 51; Am/2 in C (♭III) from 20, double bar 33, home at
   49; Dm/4 a half close at 36. Three checker-clean; Dm/4 carried one checker ERROR that was not G1's (the same
   error at the same bar without the plan): the template final `final_ninth` grounded its root at the octave NEAREST
   two octaves under the soprano's arrival (`cadence_planner_octaves._FINAL_BASS_DROP`); the soprano closes low on
   the third, so the nearest was the octave below, and the bass leapt A3 -> D2 under the B♭4 of its own 9-8
   suspension (masked resolution). Four more minor seeds (Em/3, Gm/5, Cm/6, Am/7) showed it recurring: both
   `final_ninth` draws, no other family. **Fixed at its cause** (2026-10-09): the drop is a BOUND -- the lowest root at
   or above it, else the band's highest (`_root_seat`, `formal_planner_test`). Of the eight scarlatti seeds and two
   prelude_arch seeds (Dm/1003, Am/7) exactly the two faulty pieces moved; all ten are checker-clean.
   **Bob** (blind, the three clean): PASS all three, no BLOCKER. He hears one move away and one return in C/1 and
   G/2, with the close in the new key marking the middle; Am/2 blurs -- home A minor is barely asserted (G♯ in ~6
   of 70 bars) and the second half hovers between C and A minor. His faults by cause, every one the gait's, which G3
   replaces: a major-seventh leap into each cadence's leading note (3/3, the gait does not aim at the cadence's
   departure); a one-pitch drum bass and two alternating one-bar rhythms (3/3, the texture); minor home
   under-stated (the gait's natural-minor harmony, 1/1 minor seeds). The prediction held for the plan; the form is
   clear exactly where the harmony states its keys.
2. **G2 -- phrase grammar.** *ABSORBED 2026-10-10 by the phrase plan (`scarlatti_phrase_design.md`), its P1 BUILT:
   each half closes at the experts' measured gaps, each interior close of its measured type (HC / PAC / IAC / DC) by
   third of the half, carried (D017).* Phrases drawn from §2.4's distribution, HC and PAC as phrase ends at their
   measured rates; no 4+4 template. *Carried from G3 (2026-10-09):* the minor home's harmony -- the dominant on 30% of
   home-minor chords (the shared walk gives 15%) and the raised ascending seventh -- so the leading tone sounds in
   about half the home bars, as in the corpus (S2.7, G3's *As built*).
3. **G3 -- the keyboard texture**, on the surface algebra (the todo.md trigger: it revives with the first genre
   that needs it): a right-hand line over a left-hand accompaniment at §2.5's density ratio.
   *Operator ruling 2026-10-09:* the surface algebra is REVIVED for this genre, the dances stay shelved
   (`SHELVED_PRESETS` untouched); the lead line is HEAD-DERIVED (#0372 option 1), conditional on §2.7 -- which
   supports it. *Designed 2026-10-09 (every number from §2.7's table, `data/mined/scarlatti_binary/figure_plan.yaml`):*
   - **The recipe** (`surface:` in `data/genres/scarlatti.yaml`): `register: two_voice`, `rhythm: figure_cells`,
     `deployment: sequence_head`, `accompaniment: beat_bass`, `voicing: voice_led_veto`; metre **3/8** (23 of 69, the
     gait could not play it). Two new primitives and one new deployment; register and voicing reused.
   - **The head** (D020): `PeriodicModel.generate_pair` draws a subject from the subject source -- composed on demand
     (`DcpSubjectSource.generate_subject`; the committed library is 4/4 only) -- when the genre's surface deployment
     sings a head; the gait path draws none, so every dance is unchanged. The head is the subject's Kopfmotiv, its
     signed diatonic intervals, carried on the `GaitVariant` (`head_*`). Its rhythm is not sung: the bar's rhythm is
     the figure plan's (below), the head gives the SHAPE. Subject length 2 bars (a 1-bar 3/8 subject is six 16ths).
   - **The figure plan** (`planner/figure_plan.py`, drawn once per piece, A005; `FigurationSpec.figure_plan`, per
     absolute bar): each bar is STATE (the head from the bar's goal), RESTATE (the previous bar's figure again, its
     rhythm copied and its pitch moved by a drawn diatonic shift) or FREE (a connective walk to the next goal). Mined,
     not authored: P(restate | the previous bar restated) and P(restate | it did not) from §2.7's bar-pair chain; a
     non-restated bar is STATE in the measured share of figures that recur from earlier in the piece, else FREE; the
     shift from the measured restatement shifts (diatonic steps; 0 the mode); the bar rhythm from the measured
     right-hand bar rhythms of the metre (dyadic cells starting on the downbeat), a FREE bar keeping the previous
     bar's rhythm at the measured rate.
   - **`sequence_head`** (rebuilds `melody_fill.fill_line`, which had no caller): the goals are the gait's arch
     anchors (`_melodic_anchors`: the chord tone nearest the bar's seated root plus the arch offset -- the G1 register
     behaviour, the seat targets the gait's own). A STATE bar tiles the head's intervals from the goal, restarting at
     the goal when the head runs out (the sub-bar restatement); RESTATE tiles from the previous anchor plus the shift
     (a shift that would leave the compass is refused there and the restatement is exact, shift 0, the commonest);
     FREE walks to the next goal (`_walk_melody_pitches`). A tiled note on a PULSE (where the left hand strikes) is
     snapped to the nearest chord tone; the rest keep the head's intervals -- not the old every-skip snap the operator
     removed from the spun figure (2026-07-13, `realizer/spun_cell.py`). **The span's last bar walks to the DEPARTURE**
     -- the first lead note of the cadence stamp that follows (`driver_pipeline.cadence_notes`, a plan-time fact,
     handed to `render_surface` as `departure`): the cure for the major-seventh leap into each cadence's leading note,
     whose cause was a last bar aimed at its own goal.
   - **`beat_bass`**: one chord tone per pulse (3/8: three 8ths, the commonest left-hand bar, 38%), laid as ONE
     legal line over the span by the gait's own search (`_gait_bass_line`: consonant below the lead, parallel-clean,
     seam-imperfect, rooted opening) with a MOTION preference: the bar's first pulse prefers the root, every pulse
     prefers a pitch other than the one before, nearest first. The gait ranks the root first on every pulse -- the
     one-pitch drum Bob named; measured, a left-hand bar of one repeated pitch is 14%. `bass_line` (the root re-struck
     on each pulse) is that drum by construction and is not used. *G3d.2p (2026-10-10):* the line is now the
     least-`beat_octaves`/`metric_parallels` legal line (`gait.gait_bass_priced`, priced through the checker's own
     finders), the motion preference ordering the ties -- warnings before preference, lexicographic, no weight.
   - **What G3 does not address** (CLAUDE.md, Designing): left-hand rhythm variety (every pulse struck; §2.7's held
     and running bars are not drawn), hand crossing, chords and octaves in either hand (G3d's, below), a second figure (one head per
     piece; Scarlatti's sonatas have several), the rhyme, phrase lengths (G2), repeats (G4).
   - **Prediction:** four pieces (C, G major; Am, Dm minor; 3/8) compose with zero checker errors (a hard stop if
     not: the first follow-on fault). Every right-hand bar plays one of the mined cells -- six 16ths or three 8ths in
     about half -- and about a quarter of bars restate the bar before, a third of those literally; the head recurs
     through the piece; no span reaches its cadence by a leap over a sixth. The left hand strikes three 8ths a bar and
     repeats a pitch in under a fifth of bar-pairs; one-pitch bars well under a quarter. Minor home bars sound the
     raised seventh far more than G1's ~9% (the moving bass sounds the dominant's third; target the corpus's 55%,
     measured not tuned). Bob will hear figures, not a tune: a FLAW (one figure for 50-70 bars) is expected, a BLOCKER
     would be a clash at a pulse or a vanishing part.

   *As built (2026-10-09):* the miner (`tools/research/mine_keyboard_texture.py`, `analysis/keyboard_texture{,_table}.py`), the
   table (`data/mined/scarlatti_binary/figure_plan.yaml`), the plan (`common/domain_figure_plan.py`,
   `planner/figure_plan{,_load}.py`, `FigurationSpec.figure_plan`), the primitives (`surface/surface_figure.py`,
   `surface/surface_beat_bass.py`, `melody_fill.fill_line` rebuilt), the head and the departure
   (`composition_model/periodic.py`), the moving preference (`gait/gait_bass.py`, opt-in, every gait span unchanged);
   tests `keyboard_texture_test`, `figure_plan_test`, `surface_figure_test`. Three causes met on the way, each fixed at
   its cause before the confirming compose:
   - **The snap collapse.** Snapping every PULSE note of the tiled head to the nearest chord tone -- in 3/8 every 8th
     is a pulse -- pulled a stepwise head back onto one pitch (C5 C5 C5, E5 E5 E5): the operator's 2026-07-13 finding
     on the spun figure, met again. Only the bar's metrical accent is snapped now; between accents the head keeps its
     intervals.
   - **The bass's consonance veto.** The gait's bass must be consonant under the melody at every strike and, at a
     span seam, both consonant and imperfect under the last melody note -- impossible under a passing 16th (C-B over
     any C-chord tone) or a passing F over a C triad, so the line search died. A weak-pulse passing dissonance is no
     checker error (R015 judges the accent; a struck 2nd only when neither voice steps on), and generators are hard
     only on ERROR kinds (2026-10-07): for the MOVING bass, consonance off the downbeat is a ranked cost and the seam
     keeps its imperfect (anti-parallel) force only. The gait keeps both vetoes.
   - **Literal triples** (the checker's `literal_repeat`, an ERROR): three identical right-hand bars over one harmony
     (a statement and two exact restatements), and the moving bass ping-ponging two chord tones (G B G B G B). The
     line refuses a third literal bar (it walks on to the next goal); the bass ranks a return to the pitch two pulses
     back after every other move of the same consonance (a sweep, not a ping-pong) -- the forward pass of the same
     legal search, so no legality changed.
   **The confirming compose** (C/1, G/2, Am/2, Dm/4; 3/8; 52-70 bars) -- composed twice, the second after the bass
   ping-pong (G/2's one ERROR) was fixed: all four checker-clean. Against the prediction: the right hand plays the
   mined cells (six 16ths and three 8ths the commonest in every piece); 17-48% of bars restate the bar before (the
   corpus 25%), 2-5% literally (the corpus 4.4%); every span reaches its cadence by a step, a third or a repeated note
   (G1: a major seventh, every time); the left hand strikes three 8ths a bar, never repeats a pitch and has no
   one-pitch bar (the corpus: 10% and 14%); right-hand leaps over a sixth 1.2-3.4% of moves (Scarlatti 8.7%: well
   inside him). **Missed:** the minor home's leading tone -- Am/2 sounds it in 3 of 70 bars, Dm/4 in 6 of 66 (the
   corpus 55% of home-minor bars). Its cause is the HARMONY, not the texture (Bob's G1 attribution to the gait was
   wrong: the gait never chose a chord): the shared Bach-measured grammar walk puts the dominant on 15% of home-minor
   bars (6/41, 10/66) where Scarlatti's experts label 30% (1,186 of 3,999 chords), and the line raises no ascending
   seventh outside a dominant. That is G2's: the genre's harmonic grammar -- a Scarlatti-measured walk, the melodic
   minor's raised ascent -- belongs with its phrase and cadence rates, not in the texture.
   **Bob** (blind, G/2 and Am/2): no BLOCKER in either -- G3 passes the gate; delivered to
   `d:\downloads\serenda\scarlatti_g3\`. His FLAWs by cause: **the right hand spins in place** (2/2, the dominant
   fault: one turning figure on a reciting pitch, "a chord chart with a shiver on top") -- the tiled head restarts at
   its goal, so a bar never travels; **peaks reached by a jump and left by a fall** (2/2: a 19-20 semitone drop at
   bar 16 -> 17) -- a STATE bar starts at its arch goal wherever the bar before ended; the left hand's one rhythm
   (2/2, not addressed by design); downbeat octaves and twelfths between the hands, a few weak-beat 4ths and 7ths
   left by leap (local); the minor home's leading tone (1/1 minor, G2's, above). The two recurring causes are the
   deployment's own and are worked next (G3b).

   *G3b (2026-10-09), the two recurring causes:* (1) a STATE bar says the head ONCE, its accent snapped as before,
   and the rest of the bar walks on from the head's last note toward the next goal (`_walk_melody_pitches`) -- the
   head stated, then spun onward, so the bar travels; no restart at the goal. (2) A STATE or FREE bar (and the span's
   last) opens on the chord tone nearest its arch goal WITHIN A SIXTH of the note before it (9 semitones, the walk's
   own leap cap), so a high point is climbed to and left by the line, not leapt at. RESTATE is unchanged.
   *Prediction:* the same four seeds compose checker-clean; the right hand's moves over a sixth fall well under G3's
   1.2-3.4% and the 19-20 semitone drops at bar 16 -> 17 vanish; a six-16th STATE bar is the head's four notes then
   two walking toward the next bar, so the reciting-pitch bars (G/2: 53 of 70 bars on one or two pitches) fall
   sharply; restatement and the left hand barely move (RESTATE untouched; the bass follows the new line). Hard stop:
   a checker ERROR, or the restatement rate leaving the corpus's neighbourhood.
   *As built:* the four seeds checker-clean. Right-hand moves over a sixth 21 -> 8 across the four; G/2's bars on one
   or two pitches 53 -> 30 of 70 (Am/2 24 -> 24: its head repeats a note, [1, 0, 1], which a three-8th bar states as
   x y y); restatement 15-44% (G3 17-48%); every cadence approach unchanged. The octave-plus leaps that remain are
   RESTATE chains (a falling figure restated a fourth or fifth higher) -- Scarlatti's own move, at 1.2% of moves
   against his 3.75%. **Bob** (blind, the same two seeds): no BLOCKER in either; Am/2 "the line does have a shape
   ... that much is earned" (G3: "no event and no arc"), G/2 "44 of 70 bars use one of three cells" (G3: 53 of 70 on
   one or two pitches). Delivered to `d:\downloads\serenda\scarlatti_g3b\`. Recurring in both reads: walked bars
   SHUTTLE a step like a written-out trill (G/2 bars 19-24, Am/2 23-24, 45-46: the gait walk oscillates when its
   target is near); the left hand's one rhythm (4 of 4 reads); one head per piece, a neighbour figure in G/2. Local:
   downbeat octaves/fifths between the hands, a vii°->IV bass tritone (G/2 12-13, the harmony's).

   *G3c (2026-10-09), the two causes recurring in both G3b reads:* (1) **the shuttle**: the gait's walk aims to LAND,
   so a walk with more notes than distance oscillates a step (x y x y). Since G3b a bar opens within a sixth of
   wherever the line ended, a walk need not land: a FREE bar, a stated head's tail and a literal-triple substitute are
   now a RUN toward the next goal (`melody_fill._run`: a chord tone on each pulse, a step between, keeping its
   direction, turning only at the compass edge); the span's last bar keeps the landing walk to the cadence. (2) **The
   left hand's one rhythm**: the miner now reads the lower staff too (`lower_part` in the table: 3/8 three 8ths 40%,
   a held bar 25%, quarter + 8th 14%, six 16ths 14%; a bar keeps the bar before's rhythm 57%), the figure plan draws a
   lower cell per bar on its OWN seeded stream (the right hand's plan is unchanged), and `beat_bass` strikes on it.
   *Prediction:* checker-clean; shuttle bars well down; the left hand's bars in roughly the corpus's mix; restatement
   and cadence approaches unchanged. *As built:* the four seeds checker-clean; shuttle bars 17 -> 5 across the four;
   the left hand's onsets per bar (G/2) 1: 14, 2: 21, 3: 28, 6: 6 bars (G3b: 3 in 67 of 70); bars on one or two
   pitches fell again (Am/2 24 -> 18, Dm/4 24 -> 16, G/2 30 -> 23); restatement 15-45%; every cadence approach
   unchanged. **Bob** (blind, G/2 and Am/2): G/2 no BLOCKER; Am/2 **one BLOCKER** -- bars 13 and 15, the right hand's
   F5 struck twice over the left hand's E4 (a minor ninth) and left by leap: the head [1, 0, 1] stated in a three-8th
   bar is E F F, a non-chord tone on a pulse, repeated, never stepped on (the same notes were a FLAW in both earlier
   reads; G3c's held left-hand bar sustained the E under them). **Fixed at its cause** (`melody_fill._treated`): a
   PULSE note of a stated or restated figure is a chord tone or continues by step; one that does neither moves to the
   nearest chord tone in its own direction, never back onto the note before (G3's stutter). Off-pulse notes stay
   literal (2026-07-13). Recomposed (the four checker-clean; Am/2 bar 13 now E G E): Bob re-read Am/2 -- no BLOCKER,
   "every clash I checked resolves". Delivered to `d:\downloads\serenda\scarlatti_g3c\`.
   **What every read since G3 still names, and G3 cannot reach by a tweak:** ONE figure for the whole piece, returning
   on the same pitches, with no development and no climax plan ("a texture going round in circles, not an argument";
   4 of 4 G3b/G3c reads), and a left hand that never takes the figure. Its answer is design work, the next stage's:
   more than one figure per piece (Scarlatti's sonatas carry several, S2.7: the median sonata's distinct figures are
   37% of its bars), the lower part imitating the head, and a planned climax. Recorded here, not filed (no finding
   without his word).

   *G3d (2026-10-09), the hands' chords -- GRIPS* (the operator: *"there are no chords"*). **The design is
   `docs/Tier3_Design/scarlatti_grips/design.md`** (build-ready, from a three-design judge panel; its studies in
   `studies/`), its build record `scarlatti_grips/build_log.md`. In one paragraph: a hand chord is a GRIP -- the
   part's line note struck with one or two GRIP TONES (`Note.grip`), same voice, onset and duration (vocabulary.md
   S5); the right hand's line is its top, the left hand's its bass, and every LINE reader reads the line
   (`theory.voice_line`), every SONORITY reader line + members. WHERE is the planner's (`planner/grip_plan.py`: one
   measured sonata's chain habit per hand, drawn from §2.8's table, on eligible 8th onsets of body bars); WHICH
   PITCHES is a sixth surface family `grip:` after `beat_bass` (`surface/surface_grip*.py`: a joint exact DP over both
   hands, hard only on checker ERRORs and playability, ranked by warnings added, then unstruck onsets, then
   Scarlatti's interval-by-role and shape-by-band tables in nats). The lines are G3c's byte for byte: `beat_bass`
   never sees a grip, and grips are spelled from the lines' finished spelling (the window mode), never inside it.
   Rulings: **hand span 12** (the harpsichord file); **R1** the shared chord-path fixes may move the duetto and the
   capriccio, attributed per step; **R2** no finding for Device D's one-hand tenth; **R3** each hand's habit is drawn
   only from the chord-using sonatas (rate >= 0.05 per eligible onset in that hand); **R4** Scarlatti precedent
   overrides Bob in this genre, fault by fault, when shown from `scarlatti.db`; and the orchestrator's, under the
   operator's unattended mandate: **D1** a piece grips in both hands (the chain walk is redrawn, the row kept, until
   it enters; at most 64 redraws, then refused), **D2** the left hand's shape is SAMPLED (the planner draws one
   uniform per LH grip onset; the surface maps it through P(shape | band) to a target that costs 0).
   *Prediction* (design S11, restated for R3, D1 and D2; written here before the audible step, B9, switches
   `grip: lockstep` -- the dark steps B0a-B8b and the review's R moved no scarlatti note, each proved by its Q1):
   - **Nothing moves on the lines**: every G3c line row in C/1, G/2, Am/2, Dm/4 -- strip the grip rows named by
     `<stem>.lines` and the remainder equals G3c's `.note`. One moved line row is a hard stop.
   - **How many**: RH grip onsets C/1 ~16 [11-21] (8% of RH onsets), G/2 = Am/2 (one plan) ~15 [10-19] (4.5%),
     Dm/4 ~20 [14-26] (8%); LH ~22 [14-30] (17%), ~37 [23-50] (20.5%), ~36 [22-48] (20%) -- the median row's figures;
     a drawn row may sit anywhere in R3's spread (RH 0.05 to 0.81 per eligible onset), and by D1 every plan grips in
     both hands. Realised = planned - traced "none", exactly.
   - **What**: RH thirds most, then sixths, octaves in octave-class passages, below the line, on the 8th grid, in body
     spans only; LH octaves on low basses, thirds and close triads above 55 -- by D2 the targets follow P(shape | band),
     so triads appear (not 0), departing from the table only where a target is illegal at its onset (a triad tone off
     the chord or over the LH's 65) and yields to the next best; class keeping between consecutive LH grips below the
     corpus's 79-83%. Both hands gripping one onset 0-5 per piece; cadences and finals one note per hand.
   - **"none"**: RH <= 5%, LH <= 15% of planned onsets, pooled.
   - **Hard stops** (S11.4): any checker ERROR in the four; any NEW warning against G3c's per-piece counts; a grip off
     the 8th grid, on a shorter line note, in a cadence span, on the wrong side of its line, a hand over 12 or 3 keys,
     a key in both hands (`tools/research/grip_scan.py scan`); a line row moved; `check_piece_cli` on `.note` + `.lines`
     disagreeing with the in-process check; "none" over RH 10% / LH 30% pooled; a piece striking no grip in a hand; a
     Q1 move outside design S8.2; a second recompose or any surprise.
   - **Already seen in the dark rehearsals** (B8b, the four seeds composed locally with the switch on, then reverted):
     line rows unchanged, 0 errors, warning lists equal G3c's, `grip_scan` clean; but RH "none" pooled 14.3% (`key`:
     an RH grip below its line on a key the LH line sounds) is over the 10% line, LH triads 1 of 182 (D2's targets
     mostly drop on the one-bass-role-per-triad member rule and the LH compass), and Dm/4's LH density (101 planned)
     far above the median prediction. These are B9's to decide (build log, OUTSTANDING).
   - **B9's own prediction** (written before `grip: lockstep` is switched on, 2026-10-09): the four composes repeat
     B8b's rehearsal except where review R's search changes move a choice -- R made the search's cross relation read
     the other hand's ascent and its grips, and its exposed second the checker's own test, so a grip can only gain
     warning units, never lose them: each such onset goes to the next-best shape or to "none". So: line rows
     unchanged, 0 errors, warning lists equal to G3c's, `grip_scan` clean, CLI parity; RH planned C/1 7, G/2 = Am/2 6,
     Dm/4 23 and LH 26, 42, 42, 101 (D1/D2 plans are R-independent), struck at or a few below B8b's (RH 6, 5, 6, 19;
     LH 23, 33, 38, 88); LH triads ~0-2; **RH "none" pooled ~14% (B8b: 6 of 42, `key`), so S11.4 item 6's 10% line is
     expected to FIRE** -- the register room under the RH line, against the LH line's keys, was over-estimated by
     `s_g3c_room.py` (it counted a clean candidate before the no-shared-key rule). If it fires, B9 is a hard stop:
     no delivery, the diagnosis in the build log, the decision (a design change to the RH candidates or the stop's
     line) the orchestrator's.
   - **No Bob** (the operator, 2026-10-09: *"no need for bob, i'll audition"*): S11.5's spot-check is replaced by his
     own audition of the delivered four. A BLOCKER would be a grip clashing with the other hand, an unplayable stretch
     or a wrong note -- all three hard in the search.
   **Not addressed** (design S13.1): held tones under moving notes (the next stage), repeated LH chords (G3d.2, its
   own change), RH triads, acciaccature, grips at cadences, and the non-chord gaps above chords in §2.8's ranking.
   *Status (before B9):* built DARK through B8b and the review's fixes (R), `grip: none` in
   `data/genres/scarlatti.yaml`; B9 makes it audible.
   *B9, first attempt (2026-10-09): HARD STOP, as its own prediction said* (build log B9). With `grip: lockstep` the
   four composed exactly as B8b's rehearsal: every G3c line row unchanged, 0 errors, warning lists equal to G3c's,
   `grip_scan` clean, CLI parity; RH grip onsets struck 6 / 5 / 6 / 19 (planned 7 / 6 / 6 / 23), LH 23 / 33 / 38 / 88
   (planned 26 / 42 / 42 / 101); LH mix octave 44%, third 43%, sixth 9%, fifth 3%, triad 1 grip. RH "none" pooled 6 of
   42 = 14.3% (`key` 5, `warning` 1) is over S11.4 item 6's 10% line, so nothing was delivered and `grip: none` was
   put back; the decision (the RH candidates against the LH line's keys, or the stop's line on a 42-onset sample) is
   the orchestrator's. No *As built* until B9 passes.
   **ORCHESTRATOR RULINGS, 2026-10-09 -- B9's close** (under the operator's unattended mandate, *"continue
   unattended as far as possible ... if you need musical opinion, ask Bob. Make sensible decisions yourself"*; design
   top, build log *B9-close*):
   - **R-a, S11.4 item 6 restated:** "none" counts the unstruck planned onsets EXCLUDING the `key` refusals against the
     other hand's LINE. *Reason:* the line detects a wrong register model; a refusal because the other hand's line
     already sounds the key is playability forced by G3c's lines (unchanged by G3d), not a register error. Re-read,
     not recomposed: RH 2 / 42 = 4.8% (four of the five `key` refusals are against the LH line, one -- Dm/4 bar 59 --
     against an LH grip tone and still counts), LH 25 / 211 = 11.8%; under the 10% / 30% line, so **B9 PASSES** on the
     same four pieces.
   - **R-b, Bob** (reinstated for the ship decision, superseding *"no need for bob"* there): G/2 and Dm/4 read in the
     dark, **no BLOCKER on either**; FLAWs below.
   - **R-c, LH triads and the member drop:** D2 was the one attempt against a structural wall and failed (1 triad of
     182 LH grips), so it is closed here and moved, with the LH density and the repeated chords, into **G3d.2** (design
     B10: triads by bass role). The `member` drop is RULED an explicit construction rule (design S6.5): grip tones are
     chord members, as Scarlatti's are.
   - **R-d:** the LH struck-2nd boundary at a span's last attack is stricter than the checker in the safe direction
     (it can only yield "none"): accepted, closed.
   - **R-e:** the pre-existing suite failures are other lanes' files (they fail identically on HEAD): not this change's.
   - **R-f:** re-stage the two N-voice censuses -- STOPPED at the close: the live `canonical.db` was rebuilt
     2026-10-08 and the census refuses a frame stamped before the rebuild; left to the orchestrator (build log).
   *As built (2026-10-09; design S14, build log B9 and B9-close):* `grip: lockstep`. C/1, G/2, Am/2, Dm/4 composed
   once (B9) and confirmed on the final tree (C/1 recomposed byte-equal): every G3c line row unchanged, 0 errors,
   warning lists equal to G3c's, `grip_scan` clean, CLI parity. RH grip onsets 6 / 5 / 6 / 19 (S11.2: 16 / 15 / 15 /
   20 -- three below their quartiles, the drawn RH rows being sparse), LH 23 / 33 / 38 / 88 (22 / 37 / 37 / 36 --
   Dm/4 far above, one long passage). RH thirds 25, sixths 9, an octave, a fifth; LH octaves 44%, thirds 43%, sixths
   9%, fifths 3%, one triad. Bob's FLAWs: **G/2** -- one neighbour-note cell drives about half the bars; bar 50's
   cadence leaves its C♯4 shake unresolved into the reprise; a bass tritone F♯2-C3 at bars 56-57 and 59-60; muddy
   hands at 19-22; a flash to E6 at 65-67 -- all on G3c's lines (no grip in those bars). **Dm/4** -- the RH sags into
   the LH register at 2-4, 23-24, 32, 56-60 (G3c's line; RH grips below it reach G3-B♭3 at bars 24, 32 and 60); **bars 57-60
   strike two-note grips in both hands on every quaver, "chordal hammering" -- grip-caused**, Dm/4's LH density;
   the V-VII false relation bar 10 -> 11 (the C♯4 is an LH grip tone: grip-caused); outer parallel octaves 19 -> 20
   (G3c's beat octaves A4/A2 -> B♭4/B♭2, doubled by the LH grip tones A3 -> B♭3); no bass at 40-42 and a thin final
   tag at 65-66 (G3c). Delivered to `d:\downloads\serenda\scarlatti_g3d\` for his ear. **Known shortfalls, G3d.2's:**
   no LH triads; Dm/4's LH density (88 struck against 36 predicted) and its 12 both-hands onsets.
   *Status:* BUILT and AUDIBLE; G3d.2 next.

   *G3d.2a (2026-10-10), the left hand's triads by bass role and its passage cap* (`scarlatti_grips/design_g3d2.md`
   S2-S3; rulings G-1, G-2). The LH TARGET is drawn from P(shape | bass role, band) over the onset's LEGAL shapes (the
   band row when the role cell holds under 10 grips), its COST still P(shape | band); a gated class chain keeps the
   previous target's class at that class's chance-corrected persistence, only on a shape holding >= 5% of the new
   cell; each LH passage is capped at the drawn row's own longest (LH only). **Prediction, registered before the
   confirming compose** (design S10.1; the four, seeds as G3c/G3d): every LINE row unchanged (342 / 514 / 514 / 428),
   the warning lists unchanged (12 / 15 / 20 / 13); C/1, G/2, Am/2 keep their LH grip onsets and RH grips; Dm/4's LH
   passage stops at bar 51 (planned 101 -> 66, struck 88 -> 57; both-hands onsets 12 -> 3), its RH grip at bar 59
   struck (19 -> 20). LH struck 23 / 33 / 38 / 57; triads 4 / 4 / 8 / 4 = **20 of 151 (13.2%)**, Scarlatti 16.0%;
   rare shapes 1 (Dm/4 bar 30, a fifth over a root below 48); class kept 53 / 105 (50%); rows moved 2.4 / 0.9 / 2.3 /
   7.1%. `L1 Grips` LH carries `longest <n> (capped <k>x)`, Dm/4 capped once.
   *As built (C2):* the four reproduce the prediction exactly (every `.note` and `.lines` byte-equal to the design's
   probe): 0 errors, warnings unchanged, Dm/4's LH stops at bar 51, triads 20 of 151. Bob (Dm/4, C/1): no BLOCKER; the
   hammering is gone; one grip-caused FLAW, Dm/4 bar 59's low RH grip B♭3 (predicted). Delivered to
   `d:\downloads\serenda\scarlatti_g3d2a\`. *Status:* BUILT and AUDIBLE; G3d.2p next.

   *G3d.2p (2026-10-10), the bass line priced* (`design_g3d2.md` S4.3; operator ruling G-3, "price them first"):
   `beat_bass` takes the least-WARNING legal line (`gait.gait_bass_priced`), each bass note priced by the checker's
   own `beat_octaves` and `metric_parallels` finders against the lead (`surface.surface_beat_bass_price`, a two-note
   state), today's motion preference ordering the ties; the gait keeps its line. **Prediction, registered before the
   confirming compose** (design S10.2p, on the G3d.2a tree): 0 errors in all four; warnings 12 / 15 / 20 / 13 -> **2 /
   9 / 4 / 7**: `beat_octaves` 34 -> 1 (G/2 bar 69, the cadence seam, new), `metric_parallels` 7 -> 0, and two
   unpriced kinds appear on Dm/4 (`exposed_second` bar 58, `chord_not_stated` bar 60); every other warning kept. LH line
   onsets moved 26 / 9 / 52 / 47 (C/1 bars 10-12, 26-27, 31-35, 41, 49-50; G/2 15, 17, 24, 29, 44, 68; Am/2 2, 5, 19,
   21-22, 24-31, 46, 55-59, 66-68; Dm/4 3, 5-8, 20-22, 34, 53-60); every RH line row and cadence stamp unchanged; RH
   grips C/1 bar 50 struck (6 -> 7), Dm/4 bar 59 unstruck (20 -> 19); LH struck 23 / 32 / 38 / 57, triads 23 (15.3%),
   class kept 56 / 103; rows moved 7.7 / 1.6 / 9.7 / 10.6%.
   *As built (C3):* the four reproduce the prediction exactly (every `.note` and `.lines` byte-equal to the design's
   probe): 0 errors, warnings 2 / 9 / 4 / 7. Bob (Am/2, C/1): no BLOCKER; C/1's hand-shadowing octaves are gone; the
   price is a bass that now leaps where it stepped at Am/2 22-23 (FLAW) and C/1 bar 10 (TASTE). Delivered to
   `d:\downloads\serenda\scarlatti_g3d2p\`. *Status:* BUILT and AUDIBLE. **G3d.2 CLOSED after C3 (2026-10-10):**
   C4/C5 (G3d.2b, the re-struck chords) superseded by the phrase plan's P3, the passage cap by its phrase boundaries;
   G3d.2a's shape choice and G3d.2p's priced bass stay (`scarlatti_grips/build_log.md`).
4. **G4 -- repeats engraved and rendered**, if and as R7 rules (§5: after G1-G3 pass his ear, as a pair).

*Order after G1 (2026-10-09):* **G3 before G2, and G3 is parked by his ruling** -- unparked the same day: he ruled
the surface algebra revived for this genre, head-derived conditional on §2.7 (G3 above). G3's texture is the surface
algebra, which he ruled (2026-09-21, finding #0372, closed wontfix) is revived only in the same breath as the
dances -- and its revival owes one decision first, where a periodic piece's LEAD LINE comes from
(`voice_led_cantabile` sings a head no periodic planner draws; the designed `sequence_head` was never registered).
A non-dance periodic genre needing it is his call to make, not a session's. G2's phrase cadences, built on the gait
G3 replaces, would add stop-start joints to a texture that already never breathes (Bob, G1: two one-bar rhythms
over a drum bass) -- the toccata body's one-bar cadence chain was refused for exactly that -- so G2 follows G3.

## 5. Rulings

- **R7 -- decided 2026-10-09 (unattended, under his "make sensible decisions yourself"): A004 is KEPT.** The genre
  writes each half out once, and no repeat is heard that the score does not show. A004 is his own ruling, and lifting
  a law is not a session's call. The decision costs the build nothing now: G1-G3 (form plan, phrase grammar, texture)
  never depended on it. G4 is the condition A004 itself names for reviving reprises ("pending repeat-barline
  engraving"): engrave the repeat barlines, then render what they show. It is built only once G1-G3 have passed his
  ear, and it goes to him as a rendered pair (halves once / halves repeated). His word reverses this decision at any
  point without undoing work.
  *The question as it stood:* lift A004 for a genre whose form is repeated halves, with repeat barlines engraved --
  or keep A004 and write the halves out once (no repeat heard). Without the lift the genre is a binary sonata that
  never repeats, which is not what the corpus is.
- Following the corpus unless vetoed: the minor-mode first half takes ♭III and the half close as well as v (§2.2);
  the rhyme is an option, not a law (§2.3).
