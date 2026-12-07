# Solo string chaconne: the study of BWV 1004/5 and its rules

**Status (2026-11-25): S0 measured; the operator's rulings recorded (§6); the 16-statement arc approved (§7);
S1 written (§8): the rule slice `data/grammars/chaconne/` and its loader, tested. S2 built (§8.9): the `ground_line`
engine composes an error-clean piece; the similarity gate is built (§8.10); the rolled triple and quadruple stops
are owed.** The
genre is new. It takes the general features of the Ciaccona that closes Partita 2 in D minor, BWV 1004:
its form, its families of ground, its rate of motion and its use of chords. The notes are composed afresh.
R10 governs the sequence: study, then rules, then composition. The composer reads the rules alone and never
the named piece.

## 1. The source

`corpus/canonical.db`, movement 21 (`vMovement`): *Ciaccona*, BWV 1004, ordinal 5, 3/4, D minor, one
actuator, 3,085 notes on 2,315 onsets, `metre_authority = midi`. It is the only preferred solo-violin chaconne
in the corpus. The two nearest relatives serve other forces: the choral *Ciaccona* of BWV 150 (movement 315, 3/2)
and the organ passacaglia BWV 582 (`../passacaglia/_readme.md`). This study therefore measures a single witness.
§5 sets out what that implies for S1.

Bar numbers below are the movement's own (`vNoteStrict.bar`, 1-based). Bar 1 holds the pickup: the theme
enters on its second beat (tick 480 at 480 ppq).

## 2. Method

Every measure is read from `vNoteStrict` (`junk_reason IS NULL`), ordered by `onset_tick`.

- **Statement.** A run of four bars that starts on beat 2 of bar 4k−3 and ends on the downbeat of bar 4k+1,
  for k = 1…64. The grid fits the movement exactly: the 64th statement ends on the final chord at bar 257,
  beat 1, tick 368,640.
- **Implied bass.** The lowest pitch in each of eight half-bar windows per statement: beats 2–3 of each bar,
  then the following downbeat. The value is in semitones above D.
- **Rhythm level.** The modal inter-onset interval within a statement.
- **Beat figure.** For each beat, the onset offsets within the beat, read on a 40-tick grid that resolves
  both sixteenths and sextuplets, plus the contour of the top note at each onset. The contour counts
  repetition, step (1–2 semitones), third (3–4) or leap (5 or more), each signed.
- **Ground family.** Read from the bass path, in this order. **T** (theme bass): C♯ on beat 2 of the
  statement's second bar, then D on the next downbeat. **P** (pedal): six or more equal windows. **C**
  (chromatic): four or more descending semitone moves. **R** (rising): four or more ascending steps.
  **L** (lament on the downbeats): C or C♯ on the second bar's downbeat, then B♭ or B on the third.
  **F**: a statement whose family the half-bar windows leave unread. That happens when figuration carries the
  lowest note away from the bass, or when the bass moves on a beat the windows merge.

## 3. Measurements

### 3.1 Form

The grid of four-bar statements holds exactly for all 64 statements. The mode divides the piece into three
sections. The section boundaries are read from the accidentals: F♯ replaces F♮ throughout statements 34–52.

| Section | Statements | Bars | Share |
|---|---|---|---|
| D minor | 1–33 | 1–133 | 52% |
| D major | 34–52 | 133–209 | 30% |
| D minor | 53–64 | 209–257 | 19% |

Statement 33 is the hinge into the major: its bass descends chromatically from C to A. The opening statement
returns note for note as statement 63 (Jaccard similarity 1.00 on pitch and onset). Statement 32, the last
statement of the first section, recalls statement 2 (Jaccard 0.50). The major section opens with a chordal
statement of its own, in the dotted-quarter rhythm of statement 2.

### 3.2 The ground

| Family | Count | Statements |
|---|---|---|
| L, lament on the downbeats | 26 | spread across all three sections |
| F, unread by the windows | 24 | 15 in moving figuration (e.g. 11–13, 54–56), 9 chordal (e.g. 25–28, 50–52) |
| T, theme bass | 7 | 1–4, 7, 32, 63 |
| C, chromatic descent | 4 | 5, 9, 29, 33 |
| P, pedal | 2 | 43 (A), 44 (D) |
| R, rising | 1 | 49 (D–E–F♯–G–G♯–A) |

The cadence is the constant: the lowest note on the closing downbeat is D in 54 of 64 statements. The window
before it is A in 38, E in 9, C♯ in 7 and G in 6. The opening and the top of the descent vary, while the
arrival holds. Statements 28, 49 and 55 climb towards the dominant, while 29 and 33 descend chromatically to it.
L appears in all three sections. The pedal and the rising chromatic ground belong to the major section, and the
chromatic descents to the minor.

### 3.3 Rate of motion

The sequence of rhythm levels, by statement (16th = sixteenth, 32nd = demisemiquaver, 6-let = sextuplet
sixteenths):

| Section | Statements: level |
|---|---|
| D minor | 1–2 chords · 3–6 dotted · 7 eighths · 8 16ths · 9 eighths · 10–16 16ths · 17–19 32nds · 20–21 16ths · 22 32nds · 23–30 chords · 31 32nds · 32–33 chords |
| D major | 34 chords · 35–37 eighths · 38–44 16ths (43–44 over a pedal) · 45–46 eighths · 47–52 chords |
| D minor | 53 dotted · 54–56 16ths · 57 32nds · 58–60 16ths · 61–62 6-let · 63–64 chords |

Each section opens chordal and slow, accelerates in steps, reaches a change of texture at its height and
returns to chords. The changes of texture are statements 23–30 (chords, marked arpeggiando in the source),
43–44 (bariolage over a pedal) and 61–62 (sextuplets). The highest notes fall at the end of the first
acceleration (G6, statement 22, bars 85–89) and in the major section's run (F♯6, statement 40, bars 157–161).
The range over the whole piece is G3–G6, MIDI 55–91.

Statements 23–30 hold chords at the rate of one per beat. The corpus records the arpeggiando as written,
so S1 must author the arpeggiation pattern from the bariolage figures of BWV 1001–1006.

### 3.4 Pairing and the length of an idea

Consecutive statements, counted over beats whose rhythm appears in the preceding statement:

| | Rhythm shared | Figure (rhythm + contour) shared |
|---|---|---|
| Within a pair (1→2, 3→4, …) | 0.93 | 0.47 |
| Across pairs (2→3, 4→5, …) | 0.76 | 0.40 |

Pairing is real at the level of rhythm and modest at the level of figure. A rhythm level holds for runs of 1 to
8 statements: 23 runs in all, of which 8 last one statement and 4 last seven or eight. The dominant beat
figure repeats in the next statement 17 times in 63, every one of them a chord-led statement (2, 4, 24–30, 33–34,
48–52, 64). The idea that persists across a stretch is the rate of motion and the texture. Within that stretch the
figure changes almost every statement, and §8.4 measures it changing on almost every beat. This qualifies the toccata study's finding of "one idea and one process
per section" (`../toccata/study_2026-10-08/_readme.md`). In the Ciaccona the process is the constant and the
contour is the variable.

### 3.5 Chords

Of the 2,315 onsets, 1,857 are single notes, 218 double stops, 168 triple and 72 quadruple. Multiple stops
therefore make up 20% of onsets. They cluster in the chordal statements at the start and end of each section,
on the downbeats of the dotted statements, and in the bariolage of statements 43–44 and 60.

## 4. What S1 takes from this

The rules, expressed as YAML and read by the planner:

1. **Form.** A whole number of four-bar statements, each entering on beat 2 and cadencing on the tonic downbeat.
   There are three sections, home mode, parallel mode, then home mode (minor–major–minor in the source), in
   shares of about 52/30/19. The major opens with its own chordal
   statement, and the opening statement closes the piece.
2. **Ground.** A chosen family per statement from T, L, C, P and R, with the cadence fixed: tonic on the downbeat,
   dominant (or its substitutes E, C♯ and G) before it.
3. **Arc per section.** Chords lead into an accelerating ladder of rhythm levels, then a change of texture at the
   height, then chords again. Runs of 1–8 statements hold a level, and pairs share their rhythm.
4. **Figure.** A fresh contour on every beat within a held rhythm level, generated on the window's chord. S1's
   finer measurement replaced the S0 proposal of a figure held per statement and borrowed from BWV 1001–1006:
   the source changes its contour on 273 of 280 moving beats (§8.4).
5. **Chords.** About a fifth of onsets as multiple stops, placed where §3.5 places them.

The surface engine is the violin `passage` engine. The plan is the passacaglia's `ground_variation` extended to
a harmonic ground. The checker needs a similarity gate against movement 21: an ERROR when a run of N
consecutive pitch and rhythm intervals matches the Ciaccona. N is set in S1, with fixtures it must reject.

## 5. A single witness

The violin prelude's rule files require two witnesses for each value (`../violin_prelude.md`). Here one movement
supplies the form, the ground families and the arc. S1 therefore needs one of two rulings: the Ciaccona as the sole
witness for those three, tagged as such, or BWV 150 and BWV 582 as second witnesses for the ground families alone.
The figures and chords sit within the existing two-witness discipline, because they are drawn from the
whole BWV 1001–1006 set.

## 6. The operator's rulings (2026-11-25)

1. **Length: 64 bars.** That is 16 statements, from beat 2 of bar 1 to the final downbeat in bar 65, a quarter of
   the Ciaccona's length.
2. **Instrument: any solo string.** The plan is independent of the instrument. Each instrument's tuning and compass
   govern its multiple stops, bariolage and open-string pedals.
3. **Key: any key.** The middle section is in the parallel mode of the home key.
4. **Witness: BWV 150 and BWV 582 serve as second sources for inspiration.** The form, the ground families and the
   arc rest on the Ciaccona and are tagged with it as their source. The two other works may suggest ground variants
   and textures. S1 records each such borrowing as inspiration and leaves the rule's value grounded in the Ciaccona.

## 7. The arc at 16 statements

The Ciaccona's shares of 52/30/19 give 8, 5 and 3 statements. Each section keeps its own chords-to-height-to-chords
arc, compressed. Pairs share their rhythm, as §3.4 measures.

| Statements | Bars | Section | Rate and texture | Ground |
|---|---|---|---|---|
| 1–2 | 1–9 | home | chords; the theme and its varied repeat | T |
| 3–4 | 9–17 | home | dotted, then eighths | L |
| 5–6 | 17–25 | home | sixteenths, then demisemiquavers to the first high point | L, C |
| 7 | 25–29 | home | the change of texture: arpeggiated chords | L or F |
| 8 | 29–33 | home | chords; chromatic descent to the dominant, the hinge | C |
| 9 | 33–37 | parallel | chords; a new theme of its own | T-shaped, in the new mode |
| 10–11 | 37–45 | parallel | eighths, then sixteenths to the second high point | L, R |
| 12 | 45–49 | parallel | bariolage over a dominant then tonic pedal | P |
| 13 | 49–53 | parallel | chords, the return toward the home mode | L |
| 14 | 53–57 | home | sixteenths | L |
| 15 | 57–61 | home | the last change of texture: demisemiquavers (sextuplets in the source; §8.9) | L |
| 16 | 61–65 | home | the opening statement, note for note, then the final chord | T |

Statement 16 repeats statement 1 as the Ciaccona's statement 63 repeats its statement 1. That repetition is the
piece's own material, so the similarity gate against movement 21 is unaffected. The checker's literal-repeat rule
needs the same certified exemption that the passacaglia's ground already has.

## 8. S1: the rules

The rules live in `data/grammars/chaconne/` (its `_readme.md` maps the files). Each value is a record held by
`composition_model/solo_line_frame_records.py`, the discipline both preludes use. A value from the one source
enters through `door: ruling`, tagged with ruling C4 (§6). A value the source cannot supply enters through
`door: provisional`, tagged with C-S1, the go-ahead to write S1. The operator's ear, Bob or a second witness can
retire each of those. `composition_model/ground_line_rules.py` loads the slice and holds its files to one
another. `tests/ground_line_rules_test.py` proves that every slice holding a `ground.yaml` loads, and that nine
doctored copies are refused. The piece-free valve (`tests/analysis/solo_line_rules_piece_free_test.py`) reaches
the slice through its `_population.yaml`. The measurement scripts are scratch work, as M0's were; their numbers
are recorded here.

### 8.1 Architecture

The chaconne is a genre on the one `solo_line` Form: one sounding line carrying its own harmony. A second line
engine, `ground_line`, sits in the registry beside `passage` (`composition_model/solo_line_engines.py`). The
`passage` engine draws a prelude's frame, so the chaconne needs an engine of its own; the Form, the instrument
seat and the render are shared. The engine follows the plan-then-execute ruling (`../plan_execute.md`). The
planner draws the whole piece: the home key and mode, a ground option per statement, the harmony over every
window, and the rate, texture and stops of each statement. A plausibility check reads that plan against the
instrument before a note is written. The executor then writes the line left to right, beat by beat, taking the best
local option and never backtracking. The checker reads the result once, and any fault it finds is a bug in the plan
or the executor. The module and engine names are technique names (M009); `chaconne` names only the data.

### 8.2 Harmony from the bass

`harmony.yaml` derives the chord over each window from the bass path. It uses no chord written in the source.
The rules apply in order: the cadence, the approach to it, a pedal, a chromatic descent, a leading tone, then a
step by the rule of the octave ([gjerdingen-2007-galant-style](../../Tier6_Reference/bibliography.md#gjerdingen-2007-galant-style)),
a leap and a repeat. Worked by hand on two minor paths, they give the classical harmonisations of the lament
([rosand-1979-descending-tetrachord](../../Tier6_Reference/bibliography.md#rosand-1979-descending-tetrachord)):

| Path | Windows 0–7 | Chords the rules give |
|---|---|---|
| T, the theme bass | 1 1 ♯7 1 ♭6 4 5 1 | i, i held, V6/5, i, VI, iv, V7, i |
| C, the chromatic descent | 1 ♯7 7 ♮6 ♭6 5 ♯7 1 | i, V6, v6, IV6, iv6, V, V6/5, i |
| R, the inspired rising ground | 1 2 2 3 3 4 5 1 | i, V4/3, held, i6, held, ii∅6/5, V7, i |

The source's chords in the T statements are i, ii∅4/2, V6/5, i, VI, ii∅6/5, V7, i. The rules agree with them on six
of the eight windows and give a plainer chord on the other two. The hinge's cadence takes the mode of the section
that follows, as the source's statement 33 lands in D major.

### 8.3 Rates, textures and stops

`texture.yaml` holds five rates and four textures. The rates are chords in the sarabande bar, dotted, quavers,
semiquavers and demisemiquavers (the source's sextuplets have no legal duration, §8.9). The textures are chordal, running, arpeggiated and bariolage. The
stop shares are measured by rate: chords 0.70, dotted 0.46, running semiquavers 0.00 in 14 of 29 statements,
bariolage 0.54–0.73. Of the source's 458 multiple stops, 48% are double, 37% triple and 15% quadruple. The source
writes the arpeggiated passage as chords, so the breaking pattern is authored (low, middle, high, middle, in
semiquavers) and provisional.

### 8.4 Figures, beat by beat

The S0 reading in §3.4 held that the figure changes from statement to statement. The finer S1 measurement shows it
changing on every beat. Over the 25 statements with eight or more moving beats, 273 of 280 contours last a single
beat, and a statement sounds 5 to 11 distinct contours in its twelve beats. Neither the beat maxima nor the beat
minima form a stepwise voice: the maximum moves by leap on 120 of 242 beat changes, and the minimum falls on the
beat's first onset in 111 of 274 beats. `figure.yaml` therefore generates each beat. It draws a contour from the
rate's pool, weighted by the source's counts, and never the contour of the beat before. The executor realises it on
the window's chord: a third or a leap lands on a chord member and a step on the scale, with the window's bass as its
lowest note. A contour is a shape of four signs, common to the whole idiom, so drawing one is learning from the
source rather than copying it. The similarity gate checks the result (§8.6).

### 8.5 Any solo string

Every pitch rule counts from the instrument file: the floor is its lowest open string, the high points sit 5 and 6
semitones below the top of its compass, and a bariolage pedal must be one of its open strings. Measured from the
ceiling, the high points stay inside every compass: violin G6 and F♯6, viola E5 and E♭5, cello A4 and G♯4. Measured
from the highest open string, as first drafted, the viola's apex would have overshot its compass by three semitones.

The instrument files admit two simultaneous notes (`max_simultaneous: 2` for violin, viola and cello). The source's
triple and quadruple stops, 52% of its stops, are played as rolled chords, and S2 needs a rolled-stop model in the
playability layer (`docs/Tier2_Architecture/playability.md`) before a triple stop can be planned. Until then, the
stop sizes cap at the instrument's limit, and a three- or four-note stop is unplanned rather than substituted.

### 8.6 The similarity gate

A token is one move of the top line from one onset to the next: its interval and its inter-onset time. Across the
72 other movements of BWV 1001–1012, the longest run of tokens any of them shares with the Ciaccona is 11 (the
Presto double of BWV 1002), and seven movements reach 9. These are the scales and arpeggios the idiom holds in
common. On a melody alone, without the rhythm, the Allemanda of the same partita shares 18. `similarity.yaml` sets the
gate at 12 tokens of interval and rhythm: the shortest run that only a copy reaches. The gate is a checker ERROR. It
reads a fingerprint (hashed runs of twelve tokens, written into `data/mined/` by a corpus tool) and never the
source's notes. Its must-reject fixture is a twelve-token excerpt of the Ciaccona, transposed.

### 8.7 What the inspiration sources gave

BWV 150/7 states a rising ground under every statement, B–C♯–D–(E)–F♯ in four bars of 3/2. It supplies the second
minor option of family R. BWV 582 states an eight-bar ground with two bass notes to the bar, which confirms the
two-window bar the Ciaccona's own measurement gave. Neither supplies a figure.

### 8.8 S2: the build and its prediction

S2 builds, in order:

1. the `ground_line` engine: the planner, the plausibility check and the executor (§8.1);
2. the rolled-stop model in the playability layer, with fixtures it must reject (§8.5);
3. the fingerprint tool and the similarity gate in the checker (§8.6);
4. the reprise exemption in the literal-repeat check, certified against the plan as the passacaglia's ground is;
5. the genre file `data/genres/chaconne.yaml`: `form: solo_line`, `line_engine: ground_line`,
   `plan_models: chaconne`, metre 3/4, and a consort for each solo string.

The prediction for any seed, any key and any solo string is as follows. The piece is 65 bars long: the home mode
in bars 1–33, the parallel mode in 33–53, the home mode again in 53–65. Statements 1–2 and 16 are chordal and
identical in 1 and 16. The apex falls in statement 6 (bars 21–25), and the second high point in statement 11 (bars
41–45). Statement 12 rings an open string under a moving voice. The cadence downbeat of every statement is the
tonic. The checker reports no similarity ERROR and no literal-repeat ERROR on statement 16. Hard stops: a plan that
the plausibility check refuses for any key on any of the three strings, a checker ERROR on the first compose, or a
second compose on the same change.

### 8.9 S2 as built (2026-11-25)

**Built.** Items 1 and 5 of §8.8, and the seam the double stops need:

- The engine, in eight modules under `src/composition_model/`, each within M008. `ground_line_rules` is the loader.
  `ground_line_harmony` derives the chords. `ground_line_plan` is the planner. `ground_line_engine` holds the hooks
  and the plausibility check. `ground_line_write`, `ground_line_textures` and `ground_line_moves` are the executor.
  `ground_line_grid` lays the grid. The engine is registered as `ground_line` in `solo_line_engines.py`.
- The double stops ride the grip channel the keyboard grips already use (`emission.grip_emit`). `PlanSpans` and
  `FormalPlan` gain `line_grips`, and the solo line's render passes it to `spell_and_emit`. The field is empty for
  every other line, so every other genre's output is unchanged.
- The genre `data/genres/chaconne.yaml` and the occasion `chaconne` in `data/taxonomy/legality.yaml`. The piece-free
  valve now counts a walk slice only where a genre names one, since this engine walks no harmony.
- Tests: `tests/ground_line_rules_test.py` (ten must-reject fixtures) and `tests/ground_line_harmony_test.py`, which
  shows that the rules give the §8.2 harmonisations and that a doctored rule moves them. Both pass, with the valve:
  35 tests.

**Changed on the way, each at its cause:**

1. *No sextuplets.* The duration lattice (`VALID_DURATIONS`, L006) holds no third of a beat, and nothing in the
   system writes a tuplet. Statement 15 therefore sounds in demisemiquavers, the nearest rate on the source's own
   ladder, and the loader now refuses any rate whose notes would last an illegal duration. This changes the approved
   arc in one cell, and the operator is told so.
2. *The ceiling.* The ordinary ceiling is 6 semitones above the highest open string, the source's median. Measured
   from the compass top, it would have left a viola too little room above its bass.
3. *The harmony's rule order.* The leading tone precedes the chromatic descent, a descent stops at the dominant, and
   the approach keys only the dominant, the fourth and the second. Worked through the hinge, the earlier order gave
   the raised fourth a 6/3 instead of its applied dominant.
4. *The arpeggiation.* The first compose broke the same voicing on every beat and tripped the checker's literal-repeat
   ERROR (bars 26–27, one cell six times). Its top note now moves beat by beat as a melody, never repeating the beat
   before; the bass and the middle follow.

**The compose** (D minor, seed 1000, violin): 65 bars, 640 notes, **0 errors**, 1 warning (`bar_shape_repeat` at bar
33). Every prediction above holds: the home key in bars 1–33, D major in 33–53, D minor in 53–65. Statement 16 is
statement 1 note for note, and the literal-repeat check passes it with no exemption, so item 4 of §8.8 is unneeded.
The high points sound G6 in statement 6 and F♯6 in statement 11. Every statement cadences on D. The range is G3–G6,
the source's own. There are 64 double stops and every duration is legal. The bariolage pedal of statement 12 is A3, a
stopped note on the G string, as the source's statement 43 is. The unhumanised MIDI is delivered to
`d:\downloads\serenda\chaconne_Dm_1000.mid` for the operator's ear (audition gate, 2026-11-21).

**Owed.** Item 2: the rolled triple and quadruple stops, which need the instrument model to admit more than two notes.
A solo viola consort, since `--consort` names violin and cello today. And one plan question for the ear: the lament
family has two minor options, so statements 3–5 and 7 drew the same bass path. A rule that a statement avoids the path
of the statement before, as the figures avoid the beat before's contour, would vary them. (Item 3 landed: §8.10.)

### 8.10 The similarity gate as built (2026-11-25)

- **The token and the hash** live once in `checker/source_similarity.py`: one move of the top line, its interval in
  semitones and its inter-onset time in quarters, hashed over runs of `run` tokens. The tool and the gate share them
  (A007).
- **The fingerprint** is `data/mined/chaconne/source_fingerprint.yaml`: 2,249 hashed runs of twelve, written by
  `tools/corpus/mine_source_fingerprint.py` from canonical.db movement 21, and no notes. The tool re-proves the
  calibration each time it runs. Across the 72 other movements of BWV 1001–1012 the longest shared run is 11 (BWV
  1002/4), and seven movements reach 9, as §8.6 measured. It refuses to write a fingerprint whose run that family
  reaches.
- **The gate** is the checker ERROR kind `source_copy`, registered in `PIECE_FAULT_KINDS` and `PIECE_ERROR_KINDS`. The
  final gate (`driver_pipeline`) adds its faults beside the hand-reach faults. `driver_similarity.source_fingerprint`
  finds the fingerprint through the genre's `plan_models` slice: a slice holding `similarity.yaml` names it in its
  `fingerprint` record, and the fingerprint's run must equal the rule's. Every other genre is checked against no
  source.
- **Proved.** `tests/source_similarity_test.py` covers the must-reject half: a line refused by its own fingerprint and
  by its transposition; exactly twelve copied tokens refused and the same notes with the last move changed passing; a
  re-rhythmed copy passing; malformed fingerprints and path-shaped slice names refused; every genre's slice resolving.
  Run live on the source itself, the committed fingerprint refuses the whole Ciaccona, and a 40-onset excerpt of it
  transposed a minor third and displaced. The chaconne (D minor, seed 1000) still composes with 0 errors and no
  `source_copy`. A violin prelude (B, seed 1004) composed on this tree is byte-identical to the same compose on the
  main checkout, so the new seams leave the other genres untouched.

