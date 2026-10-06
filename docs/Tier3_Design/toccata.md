# Tier3_Design — The Toccata

Status: DESIGN, 2026-10-06. No code beyond the measurement tool (`tools/toccata_measure.py`). Opened on the
operator's word the same day (*"toccata, go"*), while the subject resweep blocks the imitative lanes.

**R10 binds** (CLAUDE.md): study → rules → compose. Every number below is measured from `canonical.db`. The
composer reads the RULES distilled here, never a named Bach piece.

---

## 0. Verdict

A toccata is a CHAIN OF CONTRASTING SECTIONS joined without a break. It opens on a free running line
across the whole keyboard and ends in one or two fugues; an Adagio usually sits before the fugue, and a free
run often returns at the end. Two of its section kinds have no engine here: the **free passaggio** on a
keyboard, and **free-voiced chords** of 3-6 notes. The engine has struck exactly one kind of chord: the
duetto's Device D (`episode/pseudo_third.py`), which doubles a line a third above as an equal-duration
note in the same voice. The checker, engraver and humaniser already carry that path (S4). Nothing writes
a chord of 3 or more notes, and the harpsichord's `max_simultaneous: 3` per hand is carried as the
"Phase-3 seam" (`common/domain_instrument.py`, `VoiceCapability`) and read by no generator. The fugue
already exists (`fugue4`, the sinfonia).

So the build starts where the genre's identity and the engine's gap coincide: **the opening (T1)**, a
running line punctuated by full chords, ending in a cadence. It needs no subject, so the resweep does not
block it, and it is a self-contained 8-20 bars that can be heard alone.

**The final aim is the four-voice toccata** (operator, 2026-10-06: *"the final aim is 4-voice toccata,
right?"*). Four is its CEILING of real lines, not a count every section holds:

| section | lines (stored parts) | sounding |
|---|---|---|
| FREE / CLOSE | 1 | 1 |
| ADAGIO | 3-4 | up to 6 |
| FUGUE | 4 (910, 913, 915/2) or 3 (911, 914, 915/3, 916) | — |

The full target is a 4-voice fugue on `fugue4`, a free-voiced Adagio up to 6 sounding notes, and the free
line alone. The 3-voice fugue (the sinfonia) is Bach's other half, not a fallback.

This settles the operator's 2026-09-29 rename (`data/genres/praeludium.yaml`): *"nothing in it is a
toccata's -- no sections, no free passagework, no fugue"*. The toccata is exactly those three things.

## 1. The slice

- **Core: the seven manualiter toccatas BWV 910-916** (harpsichord; 24 stored movements). The stored
  movements do not match the sections one for one, so sections are hand-cut (S2.2).
- **Excluded from the counts:**
  - **912**: its two stored movements hold 111 bars, a fraction of the work.
  - Until 2026-10-06, 915's preferred movements mixed two source segmentations, so 915/1 contained 915/2.
    The corpus fix (S8) prefers the bwv three-way split whole, and 915 is counted on it.
- **Wider, for T1's line study only:** the free passages of the fantasias (903, 904, 906), the organ
  toccatas' manual passaggi (538, 540, 564, 565, 566), and the Pachelbel toccatas (5, legacy DB). Not
  counted below.

**Everything is read off the decorated corpus; nothing is re-derived.**

- Texture per 4-bar window (notes per bar, treble:bass, `homo`, register):
  `.venv\Scripts\python.exe tools\analysis\form_digest_cli.py --corpus D:\projects\serenda\corpus --catalog BWV --numbers 910,911,912,913,914,915,916 --out <dir>`
- Tier 2 per movement (key areas, cadences, themes): `tools\analysis\run_cli.py`, same slice
  arguments, `--sample 0`, read `payload\tier2\`.
- Per section (S2.2's cuts): `.venv\Scripts\python.exe tools\toccata_measure.py`. It reads
  `tCadence`, `tSlice` and `tNoteDeco` over the hand cuts.

## 2. What Bach's toccatas do

### 2.1 The section kinds

| kind | what it is | evidence |
|---|---|---|
| FREE | one line running alone, 16ths and 32nds | one part, one note sounding: 915/1 bars 1-3 have every onset in one actuator and a largest sonority of 1; the form digest's window there reads treble:bass 4:95, `homo` 0.0 |
| ADAGIO | 3-4 parts; held chords, suspensions, recitative runs | S2.5: the chordal section |
| IMIT | a short imitative build, without a fugue's length | Tier-2 `THEMES` entries |
| FUGUE | staggered entries; parts build 1 → 2 → 3(→4) | Tier-2 `THEMES`: subject and answer entries |
| CLOSE | the free line returns, then the final chords | as FREE |
| CONCERTO | solo runs against struck tutti chords (916 only) | S2.5 |

Tier 2's section layer cannot cut these. 1,210 of 1,230 movements carry the identical template
exordium/body/conclusion, and the report says so.

### 2.2 The section chains (hand-cut, `SECTIONS` in the tool)

| BWV | chain |
|---|---|
| 910 | FREE(18) · ADAGIO(22) · FUGUE(88) · FUGUE 3/4 (56) · CLOSE(9) |
| 911 | FREE(4) · ADAGIO(29) · FUGUE(143) |
| 913 | FREE(6) · IMIT(26) · FUGUE(88) · ADAGIO(25) · FUGUE 3/4 (151) |
| 914 | FREE(5) · IMIT(8) · IMIT(28) · ADAGIO(29) · FUGUE(65) · CLOSE(7) |
| 915 | FREE 3/2 (3) · ADAGIO 3/2 (13) · FUGUE(50) · ADAGIO(16) · FUGUE 12/16 (111) · CLOSE(4) |
| 916 | CONCERTO(56) · ADAGIO(24) · FUGUE 3/4 (98) |

The cuts inside a stored movement (910/1 at bar 19, 910/3 at bar 57, 911/1 at bar 5, 913/1 at bar 7, 914/1
at bar 6, 914/4 at bar 66, 915/1 at bar 4, 915/2 at bar 51, 915/3 at bar 112) were read by eye off a per-bar texture and entry
read. That read has been deleted in favour of the harness, which agrees at its 4-bar resolution. 915's
two were re-read bar by bar after the corpus fix: one actuator with a largest sonority of 1 for bars 1-3,
then four parts; four evenly busy parts to bar 50, then one runner over three held parts. The cuts are
not yet checked against a score (S8).

**Corrected at T1's study:** 911/2 bars 1-5 were first cut as a second FREE. They are the fugue's
first voice alone. Tier 2's themes put the subject's head at bar 1 and the answer, in another part,
at bar 6, and the line's compass is 13 semitones, against 31-46 for every free sweep.

**Rules, stated n/n:**

1. **It opens free:** 5/6. The sixth (916) opens with the concerto.
2. **It ends with a fugue,** followed by a free CLOSE in 3/6.
3. **An ADAGIO precedes a fugue:** 6/6. It stands between two fugues in 2 cases (913, 915).
4. **A second fugue is in triple time:** 3/3 (3/4, 3/4, 12/16). The single fugue is in triple time in
   1/3 (916).
5. **The key stays home.** Every section is in the tonic.
The archived exploratory grammar (`docs/archive/toccata_notes.md`, never measured) was
`free strict (free strict)* free`, with no two strict panels adjacent. The measurement refutes both halves:

- **Strict panels sit side by side:** 910 has FUGUE · FUGUE, 914 has IMIT · IMIT.
- **It ends free in only 3/6.**

Its other points (free panels may be recitative, virtuosic or chordal; a free panel is not an episode)
agree with S2.4 and S2.5.

6. **Lengths** (bars):

| kind | range | median | n |
|---|---|---|---|
| FREE | 3-18 | 5 | 5 |
| ADAGIO | 13-29 | 24 | 7 |
| FUGUE | 50-151 | 88 | 9 |
| CLOSE | 4-9 | 7 | 3 |

### 2.3 How sections join (`tCadence`, each section's last two bars)

**Where the corpus states a close, it is almost always a tonic cadence.** 16 of the 28 sections have one stated:
- 14 are IAC or PAC in the home key (914/2 has an IAC in E major beside its E-minor final);
- one is an unclassified final (916/2);
- one is a HALF CLOSE: **915's first Adagio ends HC at bar 16**, straight into the fugue.

The Adagios that end a stored movement are 910/1 (IAC), 914/3 (PAC), 915/1 (HC), 915/2 (IAC) and 916/2
(unclassified). So the Adagio-to-fugue half close happens in Bach, once in this slice. It is a choice,
not the rule.

**At an interior cut the corpus mostly states nothing.** It states a close at 1 of the 9 cuts inside a
stored movement (915/3's fugue, PAC at bar 111). Four movement ends state none either (911/1, 913/3, 914/4,
916/1). The cadence pass reads a movement's final arrival and the interior arrests it can see, so an
unstated seam is unread, not shown to be open.

**Withdrawn.** The first draft claimed that FREE lands on V, that the Adagio half-closes, and that a fugue
before a CLOSE avoids the tonic. Those came from the bass of each section's last onset, an ad hoc
reading the corpus's own cadence layer contradicts: 910/1 closes IAC, and 915/3 closes PAC before its
CLOSE. Its one surviving instance is 915/1's half close, and that is read by the cadence layer, not by a
last onset. The seam is therefore an open question for T3. Reading it needs a cadence pass over the
interior cuts, from the existing `interpret_cadence` machinery, not a new reader.

### 2.4 The free line (FREE and CLOSE; the running part)

| measure | value |
|---|---|
| compass | 31-46 semitones: 2½ to almost 4 octaves, the whole keyboard |
| steps (`tNoteDeco`, \|interval\| ≤ 2) | 0.47-0.70 of moves (913: 0.20, an arpeggio sweep) |

It is a sweep of scale and broken chord, carried by one stored part even where the hands alternate. Its
gestures (sweep shapes, turning figures, pedal oscillation, where it lands) are T1's study (S6).

### 2.5 Chords (`tSlice`: the notes sounding at each onset, held notes included)

| kind | ≥3 sounding | ≥4 sounding | largest |
|---|---|---|---|
| FREE | 0.00-0.04 | 0.00-0.01 | 1-4 |
| **ADAGIO** | **0.60-0.95** | **0.40-0.62** | **5-6** |
| ADAGIO, recitative (914/3) | 0.18 | 0.08 | 6 |
| IMIT | 0.40-0.88 | 0.09-0.55 | 4-5 |
| FUGUE | 0.23-0.69 | 0.00-0.43 | 3-5 |
| CLOSE | 0.09-0.67 | 0.00-0.27 | 3-5 |
| CONCERTO (916) | 0.40 | 0.19 | 6 |

- **The Adagio is the chordal section.** Four or more notes sound at 40-62% of its onsets. The fugues sit at
  0-22%, except 915's (43%, its hammered episodes), and the free line is about 0.
- The largest sonority, 6, is three notes in each hand: the harpsichord actuator's `max_simultaneous: 3`.
  The split between the hands is not measured. `tSlice` counts what sounds, not which hand plays it.
- The number of sounding notes changes from onset to onset (3 to 6 inside one Adagio). This is Bach's
  free-voiced keyboard texture (freistimmig), not a fixed number of lines.

The first draft printed a struck-only "hand chord" count from an ad hoc reader. It depended on how each
MIDI file split a chord across tracks, and has been withdrawn.

## 3. What the build needs, against what exists

| section | needs | exists | gap |
|---|---|---|---|
| FREE / CLOSE | a sweeping keyboard line carrying its own harmony, landing in a cadence (the seam is open, S2.3) | `solo_line` (the violin/cello `passage` engine: one line carrying its harmony, but placed by open strings and a string compass, with a string-corpus slice); `device_schedule` running lines (patterned cells, not free) | a keyboard passaggio: slice, gestures, compass, hand alternation |
| chord punctuation, tutti, final chords | 3-6 sounding notes, ≤3 per hand, voiced and voice-led | the **two-note** equal-duration double-stop path (Device D; checker, engraver and humaniser read it, S4). `max_simultaneous` is read by no generator | **the chord technique**: that path widened to 3 per hand (S4) |
| ADAGIO | free-voiced chords and durezze (chains of dissonant suspensions), recitative runs | nothing | built on the chord technique |
| FUGUE | 3-4 voice fugue in the home key, ending where the seam says | `fugue4` (4 voices, keyboard), the sinfonia (3 voices) | the seam (S2.3, open); the triple-time second fugue on a transformed subject (T4); subjects after the resweep |
| the chain | sections in one piece, attacca, seam contracts, metre changes inside one score | `assembly/suite_composer.py`: movements under one home key, but as separate pieces | the join (S5) |

**What the T1→T3 approach does not address:**

- The concerto opening (916, one case).
- Motivic links between sections (913's second fugue on a variant of the first subject).
- Organ toccatas (pedal; the organ formation exists). All three wait for T4 or a ruling.

## 4. The chord technique: widening the double-stop path that exists

- **A technique, not a genre (M009).** It is usable wherever a keyboard strikes: the toccata, a prelude's
  fermata chord, any final cadence.

**The path that exists** (the duetto's Device D, built 2026-08-24):

| layer | how it reads a chord in one voice | where |
|---|---|---|
| producer | an equal-duration member co-onset with a real attack in the SAME voice, certified clean where it is generated: inside the compass, and no parallel perfect against another voice (`find_pair_parallels`); dropped otherwise | `episode/pseudo_third.py` |
| line reading | the chord collapses to its HEAD, the lowest member. The upper members are invisible to the vertical checks, because "the head IS the real line" | `theory.voice_line.voice_lines` via `checker/piece_checker_timeline._split_by_voice` |
| **D008** | **any other overlap inside a voice is refused** | the same reader |
| crossing / unison | one voice id is never paired against itself: "a chord is not two voices colliding" | `checker/piece_checker_crossing.py` |
| parts checks | `part_fusion` / `part_collision` read each part by its TOP | `checker/piece_checker_parts`, `checker/part_slices.py` |
| engraving | one chord per onset | `output.chord_group` |
| humaniser | the members' onsets re-joined onto the head's, so they are struck together | `humanisation/chords.py` |

**What the widening must face (operator, 2026-10-06: *"chords in the same will probably trigger a
checker"*):**

- **D008 is the wall a keyboard chord meets first.** Bach's left hand holds a chord while the right hand
  runs, which is fine: different voices. But one hand that holds a chord and moves one finger is a
  member outliving its siblings, and D008 refuses it. T1's rule therefore keeps every chord
  equal-duration inside its voice; a held note under motion belongs to another voice. Whether Bach's
  Adagios need more than that is measured before T2. That is the hard stop for this wall: one attempt,
  then record it (way_of_working.md).
- **Head-only vertical checks.** With 3 notes in a hand, the two upper members are unchecked by the piece
  checker by design. So the producer must certify them, as Device D does: no parallel perfect against
  another voice's line, and inside the compass and the hand's `reach` (`method: span`). That certification
  extends from one double to two members.
- **Bach precedent before the certification rule is written:** within a thick chord stream, Bach
  doubles freely and may move inner members in parallels. That gets measured over `tSlice` / `tMotion`
  first, and only shown faults are licensed (way_of_working.md item 4).
- **The parts checks read the TOP**, so a chord's top note is that part's line for fusion and collision.
  T1 checks that this is the intended reading for a keyboard formation. It is, for distinct bodies
  (K9d); on one keyboard, both hands are one body.
- **What must not change:** Device D's duetto output. The widening is additive (way_of_working.md). It
  generalises the producer's certification, and the readers above already take any number of members.

## 5. The chain (decided at T3, not before)

There are two shapes:

- **(A) The assembly plus a join.** Each section is composed by the existing driver as today, under a
  seam contract (end degree, start degree). The join puts them into one piece.
- **(B) A `sectional` Form.** One plan owns the chain, its seams and its metre changes, and hands each
  section's body to the engine that renders it (the `prelude_arch` precedent: own the plan, render
  through the shared engine).

- **What (A) does not address:** the plan authority. Each fugue's own driver decides its close, but the
  chain needs it to close on 5. `planner_authority.md` says one plan decides.
- **What (B) costs:** a Form. The old `sectional` (deleted at T1, `vm_migration.md` S5.6a) was a
  seed-drawn running/chordal layout with no corpus behind it. Its restore line is NOT this design; only
  the name carries over.
- **Recommendation: B**, designed at T3 against `planner_authority.md`. T1 and T2 do not depend on it:
  each composes a self-contained section.

## 6. Stages

| stage | builds | blocked by | heard as |
|---|---|---|---|
| **T1 Opening** | keyboard passaggio + the chord technique: a free line across the keyboard (a scale or broken-chord sweep, S6a) landing by step into the Adagio's opening chords | nothing | a standalone opening of a few bars plus the Adagio's first bars |
| T2 Adagio | the rest of the Adagio: free-voiced chords, durezze, recitative runs, its close | T1's chords | the opening and its whole Adagio |
| T3 First toccata | the chain (S5 B) · FREE → ADAGIO → FUGUE → CLOSE (the 911/914 shape), fugue on `fugue4`/sinfonia | the resweep's promotion | one piece |
| T4 | second fugue in triple time on a transformed subject (910/913/915 shape); concerto opening; organ | T3 | — |

**T1's study, before its design:**

- the free line's gestures over the widened slice (S1): sweep shapes, turning points, where it lands;
- the run-to-chord junction (where a run lands, how many notes the chord takes, which hand);
- chord spacing and doubling per hand;
- the motion between successive chords (S4).

Its written prediction comes with its design, per `way_of_working.md` § *Process weight*.

## 6a. T1's study (2026-10-06): the opening is a line alone, and the chords are the Adagio's

Reproduce: `.venv\Scripts\python.exe tools\toccata_t1_study.py passages|line|chords --db <canonical.db>`.
It reads the corpus as fixed on 2026-10-06 (S8). The free-line figures are measured by the solo-cello
study's own `mine_cello_prelude_figures.measure_section`, imported, so the line has the same unit,
engine class, scale-run, 32nd-run and sequence readings the passage engine was built on.

**The free line** is a FREE-LINE PASSAGE: a maximal run of bars with at least 8 onsets, where at least
90% of the slices sound one note. The rule reproduces the hand cuts (910/1 b1-4, 913/1 b1-6, 914/1 b1-5,
915/1 b1-3, the closes). Two exclusions:
- a fugue subject stated alone, inside FUGUE/IMIT;
- single-actuator files, where nothing ever overlaps (903).

The 7 toccata FREE/CLOSE passages:

| measure | reading |
|---|---|
| two gestures | SCALE SWEEP in 32nds (910/1, 911/1; organ 564): stepwise families 0.75, 3-4 scale runs of 7-9 notes, a 16-note unit. BROKEN-CHORD SWEEP in 16ths or triplets (913/1, 914/1, 915/1, the closes of 910 and 915): leaping or mixed families, no scale runs |
| compass | 31-44 semitones (the concerto's solos: 24) |
| contour | no one shape: from the top down (915/1 apex at 0.02 of the line) or up to the top (914/1 at 0.90, 910's close at 1.00) |
| **landing** | **7/7: the line's last note moves by step (1-2 semitones) onto the next event, and 7/7 that event is one or two notes, never a struck chord.** 911 B2→C3, 915 F♯2→G2 (leading tone onto the next section's tonic), 914 F♯4→G4 |
| return | 915's close restates its opening: the same compass and apex/nadir positions |

**Struck chords**, meaning one onset of the merged surface striking at least 3 notes, per S2.2 kind:

| kind | struck / onsets | sizes | doubled (member) | parallel perfects, successive equal-size chords |
|---|---|---|---|---|
| FREE | **4 / 718 (0.01)** | 3-4 | — | — |
| ADAGIO | 305 / 2187 (0.14) | 3:171 4:115 5:17 6:2 | 0.50 (root 80, third 29, fifth 20, seventh 7) | 0.06 any member, **0.00 outer** |
| CLOSE | 40 / 304 (0.13) | 3-4 | 0.15 | — |
| FUGUE | 1768 / 10753 (0.16) | mostly 3 | 0.44 | 0.01, 0.00 outer |
| CONCERTO (916) | 189 / 812 (0.23) | 3-6 (38 six-note strikes) | 0.50 | **0.77** any member (octave-doubled blocks), 0.00 outer |

The two-hand split is an inference: the split minimising the wider hand's span. In the Adagio the fuller
hand holds 2 notes in 79% of chords, 3 in 19% and 4 in 3%. The wider hand's median is 7 semitones, its
maximum 15. That matches the actuator's `max_simultaneous: 3` and a tenth-plus reach.

**What this does to T1.**
- **The ruled premise is refuted.** T1 was ruled as "the opening: a run with struck chords" (S7). Bach's
  free openings strike almost none: 4 in 718 onsets. They are one sweeping line, 3-6 bars long (910's
  is 18, with runs over held notes), landing by step into the next section.
- **The run-against-struck-chords texture is the CONCERTO's,** ruled T4.
- **In a T1-T3 toccata, the chords are the Adagio's,** the section T2 builds.

**For the chord technique, whichever stage builds it (S4):**
- a hand strikes 2-3 notes;
- half of all chords double, the root first;
- inner and doubled members may move in parallel perfects (6% in the Adagio, 77% in a tutti block);
- the outer voices never do (0/0).

That is the Bach precedent a certification rule licenses, fault by fault.

The question this puts to the operator is in S7.

## 6b. T1's study, second half (2026-10-06): how an Adagio opens after the free line

Reproduce: `.venv\Scripts\python.exe tools\toccata_t1_study.py adagio --db <canonical.db>`. For each of
the 7 Adagios it reads:
- the hand-over (the previous section's last note against the Adagio's first onset);
- its first struck chord;
- its first 4 bars (onsets, struck chords, `tHarmony` spans by function and root degree);
- its first suspension and appoggiaturas (`tNoteRole`).

**T1's cases are the 3 that follow a FREE line.** n = 3, so each rule below is stated n/n and is a
spine, not a band.

| | 910/1 b19 | 911/1 b5 | 915/1 b4 |
|---|---|---|---|
| hand-over | C♯4 → C4 (−1), into the **top** of a struck chord | B2 → C3 (+1), into the **bass**, tonic | F♯2 → G2 (+1), into the **bass**, tonic |
| first struck chord | on the landing: 4 notes, bass on 2 (V/V) | bar 2, half a beat in: 5 notes, tonic | half a beat after the landing: 3 notes, tonic |
| struck chords per bar, bars 1-4 | 2 1 2 2 (3-4 notes) | 0 1 0 1 (5 notes) | 2 1 1 1 (3-5 notes) |
| onsets per bar | 4-10 | 18-28 | 7-18 |
| harmony spans, bars 1-4 | 11 | 6 | 8 |
| first suspension | bar 2 | bar 8 | none in the section |

**The rules for T1:**
1. **The landing is a semitone step onto the Adagio's first downbeat (3/3).** Twice it goes into the
   bass as leading tone to tonic (911, 915). Once it goes into the top of a chord struck on the downbeat
   (910).
2. **The chords arrive at once.** The first struck chord comes at the landing or within a bar (3/3). Where
   the landing is a bare bass note, the chord follows half a beat later (915) or in the next bar (911).
3. **The opening is chords UNDER a line that keeps moving.** There is one or two struck chords per bar
   while the onsets stay at 4-28 per bar: the line does not stop when the chords come. It is the R
   texture of S2.1 (a running line over sparse support), not block chords.
4. **The Adagio's first BASS is the tonic in 2/3 (911, 915) or degree 2 in 1/3 (910); its first HARMONY
   (`tHarmony`) is the tonic (911), V/V (910), or iv over the tonic bass (915).** It changes 1.5-2.75 times a
   bar. *Corrected at T1b:* the first draft read "harmony opens on the tonic" off the bass alone. The miner
   reads the first harmony span, and 915's is iv, not i.
5. **Suspensions are not T1's.** Only 1/3 has one in its first bars. The chains of suspensions (durezze)
   are T2's, as the rest of the Adagio.

**Context, the 4 Adagios that do not follow a free line:**
- After a fugue or a movement end, 3/4 strike a full chord at or near the first downbeat: 913/3 six notes,
  916/2 four, 915/2 at three quarters of the bar.
- 916/2 and 915/2 bring suspensions in their first two bars.
- 914/3 is the recitative: it strikes nothing until bar 9.

**What T1 builds, then (its design comes next):**
- the free line (S6a: a scale or broken-chord sweep, 31-44 semitones, landing by step);
- the landing (rule 1);
- about four bars of Adagio in which a line keeps running over chords of 3-5 notes, struck one or two
  times a bar, from a first harmony of i, V/V or iv over a tonic bass (rules 2-4).

The chord technique (S4) carries the struck chords. Under D008 a struck chord's notes are of equal length
in their voice, and the running line is another voice. That is exactly the shape rule 3 measures.

## 6c. T1's design (2026-10-06; critique rounds 1 and 2 folded)

**T1 builds:**
- the free line, 3-6 bars (S6a);
- its semitone landing (S6b rule 1);
- about four bars of Adagio in which a line keeps running over chords struck under it (S6b rules 2-4);
- the engine's own close.

It is one short harpsichord piece in two parts (`voice_count: 2`) at one tempo. A slow pulse with the line
in 32nds is how 911/1 and 915/1 carry both under one heading. Its metre is **4/4 only** (910, 911). The third witness, 915, is in 3/2, and 3/2 has no half-bar clock
(`metre.py:86-92`: three is odd, so the clock drops to `bar`). No prelude figure is in 3/2 either. 3/2
waits on a 3/2 cells slice and a 3/2 final, named data work.

**Critique round 1** (one critic, build and music) returned two FATALs, both in the free-line half, and
five MAJORs. All are folded below. The fatals forced a rethink of the free line: it is no longer `D.solo`.
- **F1: `D.solo` cannot sweep.** It tiles the invariant cell, rotating in place and re-seated on each chord
  root (`base_recipes.yaml:34,95`).
- **F2: one part cannot hold the compass.** A harpsichord hand spans 36 semitones (right hand 53-89, left
  hand 29-65), and 3 of the 5 free lines exceed it (911 42, 913 41, 915 44).

**Critique round 2** returned one more FATAL, about where the sweep lives, and four MAJORs. All are folded.
- **F1': the sweep cannot be a per-bar primitive.** A `_REALIZERS` primitive is pure, per run and per bar,
  and voiceless (`realize_context.py:18,81-84`; `RawNote` has no voice). So the sweep is its own SPAN
  REALIZER (6c.3).
- That is a scope correction, not a wall: the build is larger than round 1 stated, and 6c.3 now says how
  much.
- Under the process (one round, a second only after a FATAL), there is no third round. The scope goes to
  the operator instead.

### 6c.1 Which engine

- **The violin/cello `passage` engine is NOT usable.** It is string-structural, not parameterised:
  - it anchors the tonic on an open string, and asserts that the instrument names some, which a keyboard
    does not (`solo_line_frame_keys.py:75-78`);
  - it has one grain per piece and only the bowed fall/pin figures;
  - it composes whole preludes ending on fixed gestures, with no pitch to hand over to.
- **The `device_schedule` Form carries T1,** with the VM as its only figure engine (A002):
  - **The free line is VM figure runs.** `realize_scale` (a mined run of N diatonic steps, mined currency
    and direction) and `realize_broken_chord` (a compass-bounded arch over a held harmony) are the run
    shapes (`realize_table._REALIZERS`). Neither travels: each run restarts at the chord root, every bar
    is re-seated on its root (`realize_span.py:115-120`), and every span has one runner. What T1 adds is
    the SWEEP span realizer, below.
  - **The Adagio opening is the runner over the HELD support family.** It strikes on strong beats and at
    each new chord, and holds to the next strike (`spun_request.py:156-162`). No built contract seats
    it, since `swap_dialogue` trades the carrier and `fixed_leaping_bass` leaps on every spin
    (`device_schedule_contract.py:44-58`). It needs a third contract, below.

### 6c.2 Data-driven, and how

Every musical decision is a mined value drawn per piece, never a literal in code (L029).

1. **`data/mined/toccata/t1.yaml`**, written by `tools/toccata_t1_study.py --out` with a
   `provenance.json` (the cello slice's convention). Each value carries its witnesses, n/n, over the T1
   population itself:
   - **free line:**
     - family: scale (910, 911) or broken chord (913, 914, 915);
     - currency per family;
     - length in bars;
     - compass, 31-44 semitones across BOTH hands;
     - contour: from the top or to the top;
     - run lengths (scale runs of 7-9 notes);
     - harmony spans. Read first: 910 b1-4 holds 5, 911 2, 913 10, 914 2, 915 1. "One or two harmonies"
       holds in 3/5, so it is a draw, not a rule;
   - **landing:** into the bass as leading tone to tonic (911, 915), or into the top of a chord struck on
     the downbeat (910); always a semitone;
   - **Adagio opening:**
     - the first bass (the tonic twice, degree 2 once) and the first harmony (tonic, V/V, iv over the tonic bass: 1 each);
     - changes per bar, 1.5-2.75;
     - struck chords per bar, 0-2;
     - support attacks per bar (single notes as well as chords), measured at T1b, since the held family
       strikes 2-3 times a bar and Bach's single-note support between chords is unmeasured;
     - chord sizes and the hand shares, re-read over the three openings rather than all 305 Adagio
       chords. 911's opening chords are all 5-note strikes, outside T1 (6c.5);
     - the runner's onsets per bar;
     - Q4's gap between the support's top and the runner.
2. **A toccata-openings schedule slice** under `data/grammars/device_schedule/`, in the format
   `preludes.yaml` uses. Its path is fixed by S6b (the sweep → the Adagio opening → `D.close`). Three
   openings cannot estimate transitions, so its `members` are AUTHORED witnesses, and its `meta` says so:
   the readme calls these files promoted mined artefacts, and this one is not.
3. **The genre:** `data/genres/toccata.yaml`, with `occasion: toccata` restored in
   `data/taxonomy/legality.yaml` with `legal_forms: [device_schedule]` (T3 adds its own Form). It carries
   every key a device-schedule genre needs (see `prelude.yaml`, `praeludium.yaml`):
   - `form`, the schedule slice;
   - `contract` (the new one), `texture` (its preset);
   - `register_slice`, `harmonic_rhythm` (`half_bar`: the Adagio's measured 1.5-2.75 changes a bar);
   - `metre: [4, 4]` (4/4 only at T1, above);
   - `consort: harpsichord`, `voice_count: 2`;
   - `cell_source` and the cells slice, as far as the Adagio's runner uses the cell.

### 6c.3 New code, each a technique, never a genre (M009/M010)

- **The sweep (the free line).**
  - **A new VM primitive in `_REALIZERS`.** Its docstring names the case, "add the primitive if a new
    note-maker is genuinely needed". It chains scale or broken-chord runs across the span, each run
    starting where the last ended, travelling to the drawn apex or nadir over the drawn compass.
  - **A new SPAN REALIZER,** a sibling of the pedal gather's bar loop (`realize_span`), NOT a `_REALIZERS`
    primitive (F1'). It owns what no primitive can:
    - the pitch carried from bar to bar, so each run starts where the last ended;
    - the travel to the drawn apex or nadir over the drawn compass;
    - the hand changes;
    - the landing target.

    It shapes each run with the existing ladders (`realize_ladder`) and the scale and broken-chord run
    rules.
  - **The route is new code throughout:**
    - a policy in `POLICIES` / `_POLICY_REALISE` (`device_schedule_device_isa.py:42,292`);
    - a figure family;
    - a branch in `realize_plan.vm_figure_bars`, which today claims only pedal, as bar figures, and spin,
      delegated whole (`realize_plan.py:56-60`);
    - a device in `base_recipes.yaml` (data);
    - a span texture seating TWO runners in turn, since `SpanTexture` has one. The idle part's companion
      is the existing `tacet` (`realize_companion_table.py:87`).
  - **It is carried by BOTH parts (F2), and the hand changes only at a RUN boundary (M9).** A run is played
    by the hand that started it, and the next run moves to the other hand only when it would leave the
    current hand's range. The ranges are the instrument's `actuators[].range` / `tessitura_*`
    (`harpsichord.yaml`), so the change has a stated source, not a split constant (L029). It cannot
    ping-pong inside a broken chord. Among run boundaries it prefers one that is also a harmony-slot
    boundary, where `chord_not_stated` reads one voice per slot (Q6). One part rests while the other
    plays, so the line never sounds two notes at once. A part may re-enter far from its last note: the checker compares only contiguous notes,
    so that is no fault (Q6).
  - **Its harmony holds for the drawn spans (M6).** A pedal bar is only "held" because the half-bar clock
    does not split it (`harmonic_planner_clock.py:14,76-83`); its root still moves each bar. Holding one
    to a few harmonies across 3-6 bars is decided by the body walk, whose `body_max_root_run` is set per
    genre. So the sweep span declares its drawn harmony spans to the walk: per-span new code. The
    Adagio runs on the half-bar clock (4/4 only, above).
  - **Its span length is drawn per piece** from layer 1's 3-6 bars. `ScheduleGrammar.bars_of` returns one
    integer per device per slice (`device_schedule_grammar_load.py:66-69`), so a per-piece draw is new
    code.
- **The landing.**
  - The sweep's last note is drawn a semitone from the next span's first downbeat note, into the bass or
    a struck chord's top as layer 1 draws, and the sweep must reach it.
  - It is ONE decision with the harmony: a leading-tone landing needs the sweep's last beat on dominant
    harmony, and the 910 case needs it on V/V.
  - **It needs a look-ahead (M8).** The Adagio's first support note is planned at plan time in the
    line-plan door, and the sweep renders later. Q7 found that every span already carries the piece-wide
    door, so the sweep READS its successor's planned first downbeat note, as `planned_successors` does,
    and computes the semitone against the spelled pitch.
  - It replaces the solo-carrier draw for this span. The sweep is carried by both parts, so `D.solo`'s
    `solo_lead_part` (about 0.19 lower, from the preludes) is not consulted.
- **The held-support contract.** The third contract, modelled on `fixed_leaping_bass`: `spin_family`
  returns the held family, `swap_period` returns None. It comes with its texture preset.
- **The chord technique (S4).** A new module family named for the technique, at the seam the second read
  located: after `spell_and_emit` in `realizer/spun_gesture.py`, before `assert_in_range`.
  - **Notes:** it adds 1-2 members to the SUPPORT part's chosen attacks, never the runner's, so D008
    holds: the runner is another voice, and a member has its attack's length.
  - **Choices from layer 1:** size and rate.
  - **Doubling is not drawn at T1.** A hand's span is 10 (`harpsichord.yaml:30-45`; R8's ruled 12 is
    read only by the census tools), so a one-hand chord holds no octave. Doubling arises only where the
    runner coincides with a member's pitch class. M4's fold, named in 6c.5.
  - **Certification, generalised from Device D:**
    - a member exists only on a real support attack, at its length;
    - inside the compass and the hand's reach (`ActuatorReach.can_hold`: `max_simultaneous` 3, span 10);
    - **never above the runner's concurrent note** (M5: the crossing check reads heads only), and no
      nearer to it than Q4's measured gap;
    - no parallel perfect against the runner, the bass (the head), or a member of the next chord. That
      is stricter than Bach's 6% inner parallels, so nothing he forbids is licensed;
    - otherwise the member is dropped, and every drop is traced (D003);
    - it is the one new reader of `VoiceCapability.max_simultaneous` beside Device D's gate.
  - **Must be confirmed at T1a:** that nothing after `spell_and_emit` in the spun path ties or trims a
    support note. Device D appends after the tied surface for exactly that reason (`pseudo_third.py:26-31`),
    and `chord_group`'s equal-duration assert would fire (`chord_group.py:34`).
- **Engraving.** Staves are assigned per note (`staff_layout.py:134-140`, `staff_excursion.py:77-130`,
  `staff_assign.py:86-97`), so a chord near the split can cross staves today. A chord is assigned as one
  unit.

### 6c.4 Open questions, answered in writing at T1a before any code

- **Q1** (contract), **Q2** (the sweep's home, a new span realizer) and **Q3** (harmonic rhythm: the
  clock for the Adagio, a per-span hold for the sweep) are ANSWERED above.
- **Q4 ANSWERED (T1a, 2026-10-06).**
  - **Bach's gap.** In the three openings' first four bars, the RUNNER is the busiest actuator and the
    SUPPORT every other one; sounding means onset ≤ t < the MIDI gate, since the inter-onset reading
    truncates the held support. At every support attack, the runner is **above the support's highest
    sounding note: 58/58** (910 18/18, 911 26/26, 915 14/14). The gap is 2-10 (median 7), 3-18 (median 11)
    and 3-9 (median 5) semitones.
  - **So the certification's rule is the spine:** a chord member lies below the runner's concurrent note,
    by at least a whole tone (the minima are 2, 3 and 3). Layer 1 stores the gaps with their witnesses. The
    measurement moves into `tools/toccata_t1_study.py` at T1b, where layer 1 is written; it was read once
    here with a scratch reader.
  - **The checker is silent there.** `part_fusion` and `part_collision` visit only pairs on DIFFERENT
    bodies (`PairScope.distinct_pairs`, `piece_checker_parts.py:1-14`). A harpsichord's two hands are one
    player (L004), so on T1's formation both are silent, and the support's top member is read by nothing
    in the checker. The shared-body crossing check reads heads (the lowest member). The member
    certification is therefore the ONLY guard of the runner/member relation, and it holds Bach's 58/58.
- **Q5 ANSWERED: safe.** Nothing after `spell_and_emit` ties, merges, trims, deletes or re-times a support
  note on the spun path:
  - `realize_spun_delegate._keyed` only stamps the key (`:72-77`);
  - `span_render_loop.py:89-106` only reads;
  - `driver_pipeline.py:154-156` only appends the cadences;
  - `apply_breaths` returns keyboard voices verbatim (`playability/breath.py:59-61`);
  - the output's barline split (`score_source._split_one`, `:53-83`) cuts by onset and duration alone, so
    a head and its equal members split identically and `chord_group` stays satisfied.

  The tie hazard Device D dodges is the episode path's `tie_suspensions` (`render_finalise.py:220-221`),
  which the spun path never runs. **Consequence for T1d:** members appended after `spell_and_emit` miss the
  joint `spell_lines` pass, so the chord technique spells its members itself (Device D spells its double
  as a separate line, `pseudo_third.py:148`).
- **Q6 ANSWERED: a far re-entry after a rest is not a fault.** The checker has no melodic-leap-size kind
  (`common/constants_piece.py:105-188`; `PIECE_LEAP_MIN_SEMITONES` is an analyser/realizer threshold).
  Every rule that compares a note with its predecessor requires the two to be contiguous, so a rest breaks
  it (`piece_checker_exposed_seconds.py:53-63`, `piece_checker_dissonance.py:172,216-236`,
  `piece_checker_proximity.py:137-139`, `piece_checker_exposed_sustain.py:106-110`). No rule caps a part's
  rest outside woven pieces.
  - **One WARNING can arise:** `chord_not_stated` exempts a slot only where ONE voice sounds across all of
    it (`piece_checker_harmony.py:72-81`). A hand change inside a harmony slot is two voices, so a missing
    chord tone there can warn.
  - **The sweep therefore changes hands at a run boundary that is also a slot boundary where it can.** That
    is a preference in the hand rule, not a new literal: the slot boundaries are the grid's.
- **Q7 ANSWERED: the next span's plan exists before render, and the seam needs no new plumbing.**
  - Both fills run at plan time: fill 1 in `stamp_spans` (`device_schedule_model.py:369-373`), fill 2 in
    `plan_spun_lines` (`driver.py:227`).
  - `stamp_door` puts the one piece-wide line-plan door on EVERY span's carrier, pedal spans included
    (`spun_line_door.py:26-31`). So the sweep's own
    `spec.gait_variant.line_plan[support_part][(spec.start_bar + spec.bars, 0)]` already holds the next
    span's planned first downbeat note.
  - **The precedent to copy is `planned_successors`** (`spun_line_planned.py:54-67`), which already gives a
    dialogue span each part's first note of its successor. The sweep reads its successor the same way, so
    6c.3's "the loop passes it forward" becomes a READ of the door, and `span_render_loop.py` is unchanged.
  - **Two cautions.** Door notes are `RawNote`s with natural MIDI, spelled later (`domain_line_plan.py:34`),
    so the semitone landing is computed against the SPELLED target, or a chromatic alteration can break
    it. And the sweep is realised at render, not planned in fill 2, whose time-ordered chain
    (`spun_lines.py:10`) would plan it before its successor exists.

### 6c.5 What T1 does not address (named, not hidden)

- **5-note strikes.** They put members in the running hand: 17 of the Adagio's 305, and every chord of
  911's opening. T1's largest strike is 4 (support 3 + runner 1).
- **Doubling inside one hand,** since no hand reaches an octave at span 10. Settling R8's 12 for the
  toccata is the operator's call, not T1's.
- **Suspensions,** and the Adagio's length and close (T2). T1 closes after about four bars with the
  engine's cadence, an audition frame, not Bach's form.
- **The concerto opening** (T4; the operator's favourite, kept at T4 by his choice, 2026-10-06).
- **A tempo change inside the piece.**

### 6c.6 Stages and the written prediction

| stage | builds | gate |
|---|---|---|
| T1a | Q4-Q7 answered in this section (DONE 2026-10-06) | the design reads true |
| T1b | `data/mined/toccata/t1.yaml`, written by `tools/mine_toccata_openings.py` with its corpus stamp (DONE 2026-10-06) | the artefact reproduces from the fixed corpus |
| T1c | the sweep span realizer (policy, family, `vm_figure_bars` branch, two-runner texture, device), the run-boundary hand change, the per-span harmony hold, the look-ahead, the landing | targeted tests (never two notes at once; a hand change only at a run boundary; a landing that is a semitone); one compose |
| T1d | the held-support contract and the chord technique + certification + chord-unit engraving | targeted tests with must-reject fixtures (a member on no attack, out of reach, above the runner, a parallel fifth); one compose |
| T1e | the piece | checker error-clean (E010), Bob spot-check, a render to `d:\downloads\serenda\` |

**Prediction for T1e's compose** (two seeds, one minor, one major):
- bars 1 to 3-6: one line, never two notes at once, changing hands only between runs, compass at least
  31 semitones, one family per piece (scale runs in 32nds, or broken chords in 16ths/triplets),
  over one to a few held harmonies;
- its last note a semitone from the next downbeat's bass (or a struck chord's top), from dominant (or
  V/V) harmony;
- then about 4 bars of right-hand running over a left-hand support striking 2-3 times a bar (the held
  family's behaviour, an ENGINE expectation that T1b checks against Bach), 0-2 of those strikes chords
  of 2-3 notes, a first harmony of i, V/V or iv over a tonic bass, then the half-bar clock;
- a tonic close;
- checker errors 0.

**Faults that must not appear:**
- a D008 overlap;
- two notes at once in the sweep;
- a chord member in the running part, or above the runner;
- a chord across two staves;
- a member out of compass or reach;
- a parallel perfect introduced by a member.

**Hard stops:** `way_of_working.md` § *Hard stops*. One failed attempt at a structural wall (the sweep's
span realizer, the look-ahead) is recorded and abandoned, not retried.

**Moved at T1b, by the repo's no-readerless-code rule:**
- the LOADERS of layer 1 arrive with their first readers: the sweep's at T1c, the held support's at T1d;
- the schedule slice, the genre file and its legality row arrive with the registry entries they name: the
  sweep device at T1c, the contract and texture at T1d. A slice naming an unregistered device, or a genre
  naming an unregistered contract, is refused at load. A legality row without a preset was retired on
  2026-09-15 because it only resolved to a FileNotFoundError.

**Size, stated for the operator:**
- T1c is the large stage: a new kind of VM span (realizer, policy, family, route, texture) and a per-span
  harmony hold. The look-ahead shrank at T1a to a read of the door (Q7);
- T1d is moderate: a contract, the chord technique and a staff rule;
- T1a-T1b are data and reading.

## 7. Operator rulings (2026-10-06: *"yes to all three"*)

1. **Instrument: harpsichord**, as BWV 910-916 are. Organ toccatas later (T4).
2. **T1 first: the opening, a run with struck chords**, heard alone before anything else is built.
3. **The concerto opening (916's solo runs against tutti chords): T4.**
4. **T1 is the free line landing into the start of the Adagio** (2026-10-06, after T1's study S6a showed the
   opening strikes no chords). It is heard landing by step, and then the chords arrive, as in 910, 911 and
   915. T2 is the rest of the Adagio (durezze, recitative runs, its close).

## 8. Corpus record and limits carried into T3

- **915's overlap: FIXED 2026-10-06 at its root, which was wider than 915.** The named family cuts
  915 in two and the bwv family in three, and the per-ordinal choice mixed them. The same fault,
  one piece of music under two ordinals of two families, sat in BWV 807, 808, 810 and 895. Selection
  now bars it (`segmentation_witness.py`, certify invariant 15e; `canonical_entity_model.md` E18,
  amended). The bwv three-way split of 915 is preferred whole, and S2.2's 915 cuts are re-read
  against it.
- **912 is stored incomplete** (111 bars, about half the work): no fuller source is held. It stays
  out of the counts (S1).
- **The hand cuts in S2.2 are unchecked against a score.** They must be confirmed, or replaced by a
  segmentation read from the corpus, before T3 leans on the section lengths (S6).
