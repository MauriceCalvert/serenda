# Tier3_Design — The Toccata

This is the Capriccio campaign and its measured design record. Its early sections call the work a toccata. The standalone organ Toccata has its own `manual_pedal` route, described in the organ toccata pilot.

**Renamed 2026-10-09:** the genre this record designs is now the **capriccio** (operator: *"to me, toccata is an organ
work"*; `vocabulary.md` §8). The text below is kept as written; read "toccata" as "capriccio" wherever it names our
piece, and as Bach's where it names BWV 910-916.

**Names and paths a reader follows today (checked 2026-12-07).** The sections below keep the names of their day:
- our genre file `data/genres/toccata.yaml` and occasion `toccata` -> `data/genres/capriccio.yaml`, occasion
  `capriccio`; `toccata.yaml` and the `toccata` occasion now belong to the organ toccata (`manual_pedal` Form);
- `data/mined/toccata/` -> `data/mined/manualiter_toccata/` (`t1.yaml`, `t2.yaml`, `fugue_ideas.yaml`);
- the free-line witness loader `planner/sweep_measures.py` -> `planner/opening_witnesses.py`;
- the suite `toccata_fugue` and `tools/toccata_fugue.py` -> `capriccio_fugue` and `tools/capriccio_fugue.py`;
- the genre `fugue4` -> `fugue` (renamed 2026-11-23);
- the suite `capriccio_work_three` -> `capriccio_work` (its three-part fugue became the default 2026-10-10); the
  four-part work is `capriccio_work_four` (`data/taxonomy/suites.yaml`);
- the consorts `harpsichord4_hands`, `harpsichord4_woven` and `harpsichord3_woven` -> one `harpsichord` consort with
  layouts (`data/consorts/harpsichord.yaml`, consolidated 2026-11-22): the capriccio plays `four_hands`; the woven
  fugue consorts were retired, and `tools/capriccio_fugue.py` takes `--fugue-consort` and `--fugue-layout`;
- the S6q sequence body's code (`tools/mine_toccata_sequences.py`, `seq.yaml`, S6q.2's `planner/sequence_*.py` modules,
  `tests/toccata_sequence_test.py`) was deleted 2026-10-09 (below).
The study tools under `tools/research/` and `tools/analysis/` keep the names used here.

**Standalone Capriccio, 2026-11-23.** If the brief leaves the idiom open, the seed draws the body's process from
the Capriccio occasion's palette: chordal, arioso, or a fast section followed by arioso. Each keeps the free sweep
and its Adagio entrance. A brief, suite movement, or `--idiom` can pin the process.

Status: T1 BUILT on the `sectional` Form (S6d-S6g). The four-part opening and close are on master; the opening's
step walk still refuses some seeds (S6f.3-S6f.5; as of 2026-10-07. The 2026-10-10 stress screens, S6hh-S6ss,
composed all 27 of their seeds).

T2 BUILT 2026-10-07 (S6h-S6n): the body after the opening, a chain of short ideas realised by the chordal search.
T3a BUILT 2026-10-08 (S6o): the `toccata_fugue` assembly, the toccata then a `fugue4`, one work (today the
`capriccio_fugue` suite, composed by `tools/capriccio_fugue.py`, its fugue the `fugue` genre).

**2026-10-08: his ear REFUSED the T2 body** (*"the intro is ok-ish but the rest isn't anything like bach's
bwv910,11,12"*). The study over every keyboard toccata (S6p) finds the cause: Bach's sections are one idea carried by
one process, ours a mosaic of one-bar cells. S6p.4 lists what a redesign must do.

**S6q BUILT 2026-10-08** (his *"1. yes"*): the body after the opening is ONE model, 910/2's sequential Adagio bar,
carried by sequence through a path of local keys with the hands exchanged (`idiom: sequence`; `--idiom chordal` keeps
the S6h-S6n body). Errors 0 on the four seeds; Bob, blind, no BLOCKER on Gm/1005 and C/1000, both hearing one idea
carried; delivered `_s6q` for his ear. Next: the chain's order (S6p.4 item 2). **Retired as the default 2026-10-09**
on his ear (`toccata/toccata_implement.md` S4i: the one-bar V7 -> I through the keys heard as transposition however
its links vary): the genre's idiom is `chordal`, `capriccio_work` no longer draws the `sequence` chain. **Its code
deleted** the same day (S4i's last paragraph): `--idiom sequence` is refused; this section stays as the record.

**S6s LANDED 2026-10-09** (the chain's order, S6p.4 item 2; his *"capriccio_work_Gm_1005 approved, land it"*): the
`fast_arioso` idiom puts a short FAST section (one COUNTER subject in its four forms, 7-8 bars, home key, on the
arioso's carrier rules) before the arioso, inside the first movement, Bach's 911/913 order; suites
`capriccio_fast_arioso_fugue` and `capriccio_work`'s third chain. On the way (S6s.5-S6s.9): the phrase-length draw
conditioned on every phrase having a legal close, and the struck second neither voice resolves caught by the checker
(a repeat is no resolution) and refused by the capriccio searches. Open: the fast section's rate (3.3-3.4 onsets a beat
against Bach's 4.1-5.3), D/1010's long arioso (his "ugly").

**2026-10-08, later: what that one process is, measured.** `toccata/toccata_fragments.md` records it (index:
`toccata/_readme.md`): a fugue woven from two ideas that keep their rhythm and vary their pitches at the leaps,
episodes that sequence one two-line bar in the running value, a fixed key order carried by subject entries, and where
chords are struck. Companion studies `toccata/toccata_keys.md`, `toccata_chords.md`, `toccata_filler.md`; a first
composer for the subject + countersubject (911's case) and a variation operator in `src/paired_ideas/`
(`toccata/toccata_subject.md`). The next step, implementing it in the build, started from the prompt
`D:\projects\serenda-wt\_prompts\toccata_implement.md`: **S6r** (`toccata/toccata_implement.md`) measures our fugue with
Bach's rulers, maps each finding to the engine and stages five changes, for his word.

Opened on the operator's word on 2026-10-06 (*"toccata, go"*), while the subject resweep blocks the imitative lanes.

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
- Per section (S2.2's cuts): `.venv\Scripts\python.exe tools\research\toccata_measure.py`. It reads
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
5. **The key stays home, with two exceptions.** Every section is in the tonic but two: 915/2 (bars 1-50) is in
   B♭ major, the relative major, and 916's Adagio in E minor (corrected 2026-10-08, `toccata/toccata_keys.md`, which
   also measures the journeys INSIDE the sections: the fugues move tonic and dominant, then the relative, then the flat
   side, never more than four fifths from home).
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
  *Since G3d (2026-10-09, `docs/Tier3_Design/scarlatti_grips/design.md` S4):* the checks are no longer head-only.
  The LINE kinds (the parallels, the repeats, the resolutions) still read the head; the SONORITY kinds read every
  member (`checker.piece_checker_sonority`: range, chromatic warrant, struck second, crossing and unison on the hand
  envelope, cross relation, exposed second). On the G3D Q1 (step B5) the capriccio's live members -- the sequence
  stacks (80 thirds, 16 carrying the witness's raise) and the arioso octave -- added no fault of any kind: every
  raised stack member is licensed by the harmonic warrant (its slot, with its line note's ascent).
  **Recorded, not filed (operator ruling R2, 2026-10-09):** the two-part support's `realize_support.certify` (c)
  DROPPED a member for a parallel perfect -- a WARNING kind, which the 2026-10-07 ruling (CLAUDE.md *Out of the rut*)
  makes a COST in a generator, never a veto -- as Device D's `episode.pseudo_third._drop_parallels` does
  (`duetto_genre.md` S3.3a). The two-part support, its certification with it, was deleted the same day (unreachable
  once every sectional body carries inner parts); Device D's drop predates the ruling and is kept as designed; no
  new producer copies it (the scarlatti grip search prices, G3d S4.4).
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
- **Superseded at T3 (S6o.1):** the study found no seam for a plan to decide. Bach's Adagios close on the tonic and
  his fugues open with the subject alone, and ours already does both. So T3a is shape (A), the `toccata_fugue`
  assembly. (B) stays the route for a half close into the fugue, a subject from the toccata, and one score.

## 6. Stages

| stage | builds | blocked by | heard as |
|---|---|---|---|
| **T1 Opening** | keyboard passaggio + the chord technique: a free line across the keyboard (a scale or broken-chord sweep, S6a) landing by step into the Adagio's opening chords | nothing | a standalone opening of a few bars plus the Adagio's first bars |
| T2 Adagio (BUILT, S6h) | the rest of the Adagio: free-voiced chords, durezze, recitative runs, its close | T1's chords | the opening and its whole Adagio |
| T3 First toccata | T3a (S6o.1, BUILT): the `toccata_fugue` assembly (shape A) -- FREE → ADAGIO → FUGUE (the 911 shape; the CLOSE after it not yet), fugue on `fugue4`, one player | -- | one piece |
| T4 | second fugue in triple time on a transformed subject (910/913/915 shape); concerto opening; organ | T3 | — |

**T1's study, before its design:**

- the free line's gestures over the widened slice (S1): sweep shapes, turning points, where it lands;
- the run-to-chord junction (where a run lands, how many notes the chord takes, which hand);
- chord spacing and doubling per hand;
- the motion between successive chords (S4).

Its written prediction comes with its design, per `way_of_working.md` § *Process weight*.

## 6a. T1's study (2026-10-06): the opening is a line alone, and the chords are the Adagio's

Reproduce: `.venv\Scripts\python.exe tools\research\toccata_t1_study.py passages|line|chords --db <canonical.db>`.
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

Reproduce: `.venv\Scripts\python.exe tools\research\toccata_t1_study.py adagio --db <canonical.db>`. For each of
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

1. **`data/mined/toccata/t1.yaml`**, written by `tools/research/toccata_t1_study.py --out` with a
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
    door, so the sweep READS its successor's planned first downbeat note and computes the semitone
    against the spelled pitch.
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
    runner coincides with a member's pitch class. M4's fold, named in 6c.5. *(2026-10-09: the operator ruled
    the harpsichord hand span 12, so `harpsichord.yaml` states 12 and a hand reaches the octave; the members
    still double no pitch class by their own rule, and the chordal body's bass window reads the new span --
    G3d step B6, `docs/Tier3_Design/scarlatti_grips/build_log.md`. The "span 10" below and in 6c.5 and 6d.2
    is T1's record.)*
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
    measurement moves into `tools/research/toccata_t1_study.py` at T1b, where layer 1 is written; it was read once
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
  - So 6c.3's "the loop passes it forward" becomes a READ of the door, and `span_render_loop.py` is
    unchanged. (*Corrected at T1c:* `planned_successors`, first cited here as the precedent, RENDERS its
    successor rather than reading the door. The door read stands alone, for a spun successor's sounding
    seats, and the Adagio opening is spun.)
  - **Two cautions.** Door notes are `RawNote`s with natural MIDI, spelled later (`domain_line_plan.py:34`),
    so the semitone landing is computed against the SPELLED target, or a chromatic alteration can break
    it. And the sweep is realised at render, not planned in fill 2, whose time-ordered chain
    (`spun_lines.py:10`) would plan it before its successor exists.

### 6c.5 What T1 does not address (named, not hidden)

- **5-note strikes.** They put members in the running hand: 17 of the Adagio's 305, and every chord of
  911's opening. T1's largest strike is 4 (support 3 + runner 1).
- **Doubling inside one hand,** since no hand reaches an octave at span 10. Settling R8's 12 for the
  toccata is the operator's call, not T1's. *(He settled it 2026-10-09: the harpsichord hand span is 12,
  G3d; doubling inside one hand is still not drawn.)*
- **Suspensions,** and the Adagio's length and close (T2). T1 closes after about four bars with the
  engine's cadence, an audition frame, not Bach's form.
- **The concerto opening** (T4; the operator's favourite, kept at T4 by his choice, 2026-10-06).
- **A tempo change inside the piece.**

### 6c.6 Stages and the written prediction

| stage | builds | gate |
|---|---|---|
| T1a | Q4-Q7 answered in this section (DONE 2026-10-06) | the design reads true |
| T1b | `data/mined/toccata/t1.yaml`, written by `tools/research/mine_toccata_openings.py` with its corpus stamp (DONE 2026-10-06) | the artefact reproduces from the fixed corpus |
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

**T1c build plan (2026-10-06, from two read-only maps of the device_schedule code):**

*Correction to Q7.* `planned_successors` does not read the door: it RENDERS the successor
(`spun_line_planned.py:54-67`). The door read stands on its own:
`spec.gait_variant.line_plan[part][(spec.start_bar + spec.bars, 0)].notes[0]`. It exists only for a SPUN
successor's sounding seats (`spun_line_door.py:26-39`), and the Adagio opening is spun.

| component | seam (file:line) | new |
|---|---|---|
| device + policy | `device_schedule_grammar_load.py:34` DEVICES; `device_schedule_device_isa.py:42,131-136,292` | `D.sweep`; policy `sweep`; `_sweep` realiser |
| figure family | `constants_figuration.py:122-134`; `constants_texture.py:190` PRINCIPAL_BY_FAMILY; `device_schedule_recipe_device_parse.py:48`; `device_schedule_figure_schedule.py:59-66`; `device_schedule_owner.py:180-210`; `device_schedule_plan_tree_block.py:47` | `FIGURE_FAMILY_SWEEP`, NOT in `SPUN_FIGURE_FAMILIES`; its row, allowance, owner cause, gloss |
| span length | `device_schedule_geometry.span_bars_of` (`:78`), re-fixed after `tile()`, like `widen_gather_backward` | a seeded draw (own salt) over layer 1's witness lengths (4, 4, 6, 5, 3) |
| held harmony | `device_schedule_sounding_roots.fixed_body_roots` (`:91`) with `FixedRoot(hold=True)`; the clock's `walked`; the sounding guard's hold exemption | the drawn span count; the LAST span is the landing's harmony (V for a bass landing, V/V for a top landing). The body walk keeps the earlier ones |
| route | `realize_plan.vm_figure_bars` (`:60`); dispatch beside `STATE_SUBJECT` in `realize_span.py:190-192` | the sweep branch |
| the sweep | sibling of the pedal loop; reuses `key_pos_midi`, `RealizeCtx` run shapes (`realize_scale` travels when its start position is carried), `spell_and_emit`, `assert_in_range`, `seam_faults` | the loop; carried end pitch; a monotone broken-chord rung walk (the pedal arch turns inside every bar); the run-boundary hand change; the door read and the semitone landing (on the SPELLED target); its own emit, keyed by the frame on both voices (`_keyed`, `realize_emit.py:26-63`, keys the holder differently); its own contract in place of the per-bar `assert_run_realizes` |
| texture | `domain_span_texture.py:97-135`; `texture_plan.py:96` | the sweep family's row; both seats sounding, the idle part's run is silent at render; the pedal-only `holder_by_bar` invariant scoped away from the sweep |
| data | `base_recipes.yaml`; `data/grammars/device_schedule/toccata_openings.yaml` with the `meta` stamp `brief_mined_gate` demands (`slice == schedule_type`, `genre == occasion`); `data/genres/toccata.yaml`; the legality row | the device; the authored slice; the genre; the occasion. The layer-1 loader for the sweep's draws |

**The genre at T1c is temporary in one key.** T1d's held-support contract does not exist yet, so T1c's
genre uses the praeludium's built `fixed_leaping_bass` contract and `leaping_bass_2v` texture for the
spans after the sweep. T1d replaces both. That is a data change, and the only scaffold.

**T1c's prediction** (two seeds, one minor, one major, 4/4, harpsichord):
- bars 1 to 3-6 are the sweep: a drawn family and currency, compass at least 31 semitones, one note at a
  time, hand changes only between runs, its last note a semitone from the next span's planned first
  downbeat note;
- then the praeludium texture (running line over a leaping bass) until `D.close`;
- checker errors 0.

**Must not appear:**
- two notes at once in the sweep;
- a hand change inside a run;
- a sweep note outside its hand's range;
- a landing that is not a semitone;
- a `holder_by_bar` assert on a non-sweep span.

The tests come with each component, each with its must-reject fixtures.

**SUPERSEDED 2026-10-07 by S6d** (T1 moved to the `sectional` Form; the `device_schedule` registry entries below were reverted unbuilt). The record follows.

**T1c status (2026-10-06, end of session; the work is UNCOMMITTED in `serenda-wt\toccata`).**

Built:
- **The device and its registries:**
  - `common/constants_sweep.py` (`FIGURE_FAMILY_SWEEP`, `FIGURE_SWEEP`, `STRIKE_SWEEP_TURN`), re-exported by
    `common.constants`;
  - the `sweep` policy, the `hold` harmony op and the `_sweep` realiser (`device_schedule_device_isa.py`);
  - `D.sweep` in `DEVICES` and in `base_recipes.yaml`;
  - its `PRINCIPAL_BY_FAMILY` row, the bar figures, the owner cause (spin), the plan-tree gloss and the
    `hold` op line.
- **The draw type** `common/domain_sweep.py` (`SweepDraw`: one free-line witness row taken whole, and one
  hand-over row).
- **The loader** `planner/sweep_measures.py`: `sweep_measures_path`, read from the slice's `sweep:` block, and
  `load_sweep_witnesses`. It reads the real `t1.yaml`.

Not built:
- the seeded draw module, the exact span length after `tile()`, and the held harmony with the landing
  chord fixed (`fixed_body_roots`);
- the `FigurationSpec.sweep` field and its stamp;
- the route (`vm_figure_bars`, the `realize_span` dispatch) and the sweep span realizer;
- the slice, genre and legality data;
- the `sweep` top key in `device_schedule_grammar_load._TOP_KEYS`;
- every test.

The operator lifted the M008 statement caps until the end ("ignore statement caps until the end"). Every
over-cap module is split at the gate.

**The Adagio's runner is NOT a tiled cell, so T1d needs a redesign before it is built.** The operator ruled
that the toccata mines its own cells. Phase 12 over all 21 toccata movements (the analysis engine,
`--numbers 910-916`, the fixed corpus) yields **2 cells, both from fugues** (910/2, 913/4), and excludes 18
movements as through-composed: no invariant cell.
- The spun engine T1c's interim genre and T1d's held-support Adagio both rely on TILES a mined cell. The
  Adagio opening's running line has none to tile.
- **The likely answer:** the Adagio's runner is the sweep's free-line machinery, not a spun span. It would run
  in the right hand over the held support, which strikes the chords: a sweep-like span with a sounding
  support, rather than a cell spin.
- This changes T1d's design, and T1c's interim genre, which borrowed the praeludium's spun texture for the
  spans after the sweep. It is redesigned in writing, one critique round, before T1d is built.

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

## 6d. T1 redesigned (2026-10-07): the `sectional` Form, the sweep, and the Adagio as a line over a struck support

**Verdict.** No span of T1 is spun, so T1 leaves `device_schedule` and takes S5's recommended shape (B) now: a
`sectional` Form whose plan owns the chain and hands each section to its own span realizer. The sweep (S6c.3) and
the chord technique (S4, S6c.3) stand as designed. What changes is their host, and the Adagio opening's runner.

### 6d.1 Why the host changes

- **The Adagio's runner is no tiled cell** (S6c.6: phase 12 mines 2 cells from 21 toccata movements, both
  fugal). The spun span tiles a cell, so the Adagio opening cannot be one, and T1 has no spun span at all.
- **Every `device_schedule` pass after the walk exists for the spun cell:** the probe cell drawn from a
  `<slice>_cells.yaml` pool the toccata does not have; the metre palette drawn from that pool; the break plan; the
  pre-cadence gather; the tenure law and owner schedule; both line-plan fills; the phrase breaths. With no spun
  span each needs a per-family exemption, and T1c's registry work was already threading the sweep through eight
  of them (owner cause, plan-tree gloss, bar figures, texture row, ...). That is the coupled-space signal: the
  host is wrong, not the passes.
- **S5 already chose B for T3.** The chain (FREE → ADAGIO → FUGUE → CLOSE) needs one plan that owns its sections
  and their seams (`planner_authority.md`: one plan decides). T1 is its first two sections. The old `sectional`
  Form's restore line is still not this design; only the name carries over (S5).
- **Kept, unchanged:** the mined layer 1 (`data/mined/toccata/t1.yaml`), the sweep's draw type
  (`common/domain_sweep.SweepDraw`) and witness loader (`planner/sweep_measures.py`), the S6c.3 sweep rules (both
  hands, a hand change only at a run boundary, the semitone landing) and the S6c.3 chord certification.
- **Reverted:** T1c's uncommitted `device_schedule` registry entries (`D.sweep`, the `sweep` policy, the `hold`
  op, the owner cause, the gloss, the bar figures, the `PRINCIPAL_BY_FAMILY` row). Off that Form they have no
  reader (the no-readerless-code rule); none was committed or heard.
- **Cost:** a Form (one `CompositionModel` subclass, a registry entry, a legality row). The base class's default
  spine plans the key journey (one key) and appends the shared final cadence, so the close is the engine's own.

### 6d.2 The plan (`build_spans`)

**Critique round (one critic, build + music, 2026-10-07): one FATAL and ten MAJORs, all folded below.**
- **F1:** the 915 rows are 3/2 and 914's free line 3/4, so their per-bar rates cannot be drawn into 4/4. Every
  witness row now states its `metre`; the draw takes only the piece's own. The 4/4 pool is the free lines of 910,
  911 and 913 and the openings (hand-over + Adagio) of 910 (top) and 911 (bass). The first harmony is therefore V/V
  or i, and every body is 8-10 bars (`MIN_BODY_BARS` 8).
- **M1:** the registry entries are the model registry, `_FORM_DEFAULT_MIN_BARS` / `_FORM_DEFAULT_BARS_RANGE`, a
  `forms: sectional` and an `occasions: toccata` row in `legality.yaml`, the genre file, and the genre's `plan_models:` slice
  naming the witness rows (the brief's existing key, so `ResolvedBrief` does not grow past its M008 cap).
- **M2:** no texture is stamped (item 7 withdrawn): with no texture preset nothing reads one.
- **M3:** the plans travel as `FigurationSpec.sweep` (`SweepPlan`) and `FigurationSpec.support` (`SupportPlan`).
- **M4:** a held sweep harmony is re-stated over its group's later bars after the grid is built; the quality draw
  would otherwise re-draw it (i then i7).
- **M5:** V/V is placed through the grid's `secondaries`, and a top landing's first strike is the bass and its
  third alone (910: B♯ is V/V's third), so the line lands on the third.
- **M6:** the sweep's last held harmony is V for both landings (the landing note is V's third or its root), so a
  two-group sweep is i then V.
- **M7:** the landing and the Adagio opening are drawn as ONE work's rows, and the free line among those ending on
  the landing's side of their compass (`end_height` below 0.5 for a bass landing).
- **M8, M9, M10:** see 6d.3 (runs that never restate, the runner/bass parallel guard on the real consecutive pair,
  passing notes from the slot's raised scale).

1. **Draws** (seeded, each on its own salt, at plan time; A005; `planner/opening_draw.py`): one opening witness, a
   work's `handover` row and its `adagio_opening` row together, and one `free_line` row on the landing's side, each
   taken WHOLE, from the piece's metre only.
2. **Sections:** the sweep, its row's own length (4 or 6 bars); the Adagio opening, its row's own length (4 bars).
   `body_bars` is their sum, so the base spine appends the close after them and the lengths are exact by
   construction (no tiling). `--bars` is refused.
3. **Roots** (`planner.phrase_plan.plan_phrased_body`, the existing walk, with `FixedRoot`s): the walk runs over
   one VIRTUAL bar per held sweep harmony plus one per Adagio bar, then expands.
   - The sweep holds `h` harmonies, `h` = its row's `harmony_spans` clamped to [2, its bars]: the line opens on
     the tonic and ends on the landing's harmony, so it holds at least two. Its bars split into `h` near-equal
     groups, each one root.
   - Fixed: the first group = 1; the last group = 5 (M6: the landing note is V's third or its root); the Adagio's
     first bar = the handover row's `start_root_degree` (1, or 2 sounded as V/V); the last two body bars = the
     final prep's V/V and V where `takes_dominant_prep` says so (`device_schedule_sounding_roots.tail_roots`, made
     public for this). Everything else is walked, `max_root_run` 1 across the virtual bars, so adjacent held
     harmonies differ.
4. **The grid** (`plan_harmonic_grid`, the existing planner): the sweep bars are passed as `walked`, so the
   half-bar clock holds each on one chord; the Adagio bars take the half-bar clock (`harmonic_rhythm: half_bar`;
   S6b rule 4: 1.5-2.75 changes a bar); the quality route draws sevenths as for the other figuration Forms.
5. **The support plan** (the chord technique's producer, at plan time, on the Adagio span; `planner/support_plan.py`):
   - one STRIKE per grid slot of the span (1-2 a bar on the half-bar clock), held to the next strike;
   - its bass: the slot's root, the first in the lowest octave at or above the left hand's `tessitura_low`
     (`harpsichord.yaml`), each later one in the octave nearest the bass before it, below the hand's top less its
     reach; the first strike after a bass landing is the tonic (S6b rule 4);
   - **chord strikes:** in bar `i` the first `struck_per_bar[i]` strikes are chords; a chord's support size is
     its `struck_sizes` entry less the runner's note, capped at 3 (`max_simultaneous`): 1-2 members above the
     bass;
   - **members:** chord tones of the slot nearest above the bass, the third first, no pitch class doubled (no
     octave fits a span of 10), the stack inside `reach` (span 10; 12 since the 2026-10-09 ruling, which moves
     the bass window -- `sectional_chordal.bass_window` reads the instrument span -- and keeps the no-doubling rule).
6. **The landing target** (S6c.3's look-ahead, now a plan read): a bass landing's target is the support's first
   bass; a top landing's is its first strike's top. The sweep's last note is the target minus the row's `step`.
7. **No texture** (M2): the support span names its runner as its `lead_part` (the upper hand); nothing else is
   seated, since without a texture preset no reader asks.

### 6d.3 The two span realizers (render time; pure functions of the plan)

**The sweep** (S6c.3's rules):
- **Contour:** four waypoints, `(0, start)`, `(apex_at, apex)`, `(nadir_at, nadir)`, `(1, end)`, with `end` the
  landing note, `nadir = end − end_height × compass`, `apex = nadir + compass`, `start = nadir + start_height ×
  compass`. `start_height` and `end_height` (where the first and last note sit in the compass, 0 at the nadir, 1
  at the apex) are two new witness fields, mined by `tools/research/mine_toccata_openings.py` beside `apex_at`. A compass
  the hands' TESSITURA cannot hold under that end (left hand `tessitura_low` to right hand `tessitura_high`) is moved
  inside it and traced, never moved off the landing; the runs around it may visit the keys beyond, never past the
  keyboard (built first against the hard range, the line parked on its bottom key: F1 seventeen times).
- **Runs:** the line is cut into RUNS. A scale sweep's runs take the row's `scale_runs` lengths in turn (7-9
  notes), each a diatonic run; a broken-chord sweep's run is one beat of chord rungs. A partial run comes first, so
  the last run, which walks into the landing, is always whole. Each run continues one step past the last one's end,
  in the direction that leaves it nearest the contour (a steep stretch keeps going, a flat one turns back): the
  rolling waves of 910 b1-2. **No stretch of one or two beats may follow an identical stretch** (M8; the first
  build swung between two equal waves): where a run would make one, it starts a step further on.
- **Hands:** a run is played by one part. It moves to the other part only when it would leave the current hand's
  range (the voice's `Instrument` range, the actuator's; `Scoring.voice_compass` is the keyboard's union) and fits
  the other's; a run neither holds is cut where it leaves. The idle part rests (Q6).

**The Adagio opening: a running line over the struck support** (new; S6b rules 2-3):
- **Rhythm:** each bar's note value is the power of two whose count per bar is nearest (in log) the row's
  `runner_onsets_per_bar` entry: 910 → quarters, quarters, quarters, eighths; 911 → eighths, 32nds, 16ths,
  halves; 915 → quarters, eighths, eighths, 16ths. The line does not stop under a strike.
- **Pitch:** each slot's first note is a chord tone of the slot; the slot's other notes walk by step into the NEXT
  slot's first note (`line_steps.step_path`), through the slot's raised scale (M10). The next first note is the
  chord tone about half the slot's moves away, in the direction the line already travels until its window turns
  it: two quarters step, sixteen 32nds run about an octave. Spare moves become turns of at most a fifth,
  alternating sides (the first build circled one note in identical waves: a literal repeat), tried away-first and
  past-the-target-first.
- **Floor:** every runner note sounds at least the drawn row's smallest gap (2-3) above the support's sounding top
  (Q4: 58/58 in Bach) and inside the right hand's range, under its `tessitura_high`.
- **Outer voices:** a slot's first note is refused where it makes a parallel fifth or octave with the bass against
  the note BEFORE it (M9: the pair the checker reads).

**The chord technique's certification** (S6c.3, applied once both lines exist): a member exists only on a real
support attack, at its length; inside the left hand's range and reach (`ActuatorReach.can_hold`); at least a
whole tone below the runner wherever both sound; no parallel perfect against the runner, the bass or the next
strike's member at its position. A member that fails is dropped and traced (D003). Members are spelled with their
bass in the span's one `spell_and_emit` (Q5's caution does not arise: the span emits its voices once).

**Engraving:** a chord is one staff unit (S6c.3), checked against `staff_assign` at T1e.

### 6d.4 What this does not address (named, not hidden)

- **911's texture.** Its Adagio opening passes 32nd figures between three parts over a pedal; the support here is
  one part striking. T1 draws 911's row for its RATES only (note values, strike counts), never its counterpoint.
- **Bach's Adagio runners are recitative:** mixed values inside the bar, ornamental turns. This runner holds one
  value a bar. The audition decides whether that reads as a line or as an exercise.
- **The sweep's figure is a run, not a motif.** Bach's free lines sequence a short figure across the keyboard
  (911 b2-3, 915 b1-3); the rolling run keeps their direction, rate and compass only.
- **5-note strikes and suspensions** (S6c.5), **3/2** (S6c), the Adagio's rest and close (T2), the chain (T3).

### 6d.5 Prediction (T1e: two seeds, one minor, one major)

- Bars 1 to 3-6: one line, never two notes at once, compass ≥ 31 semitones (narrowed only where traced), one
  family per piece, changing parts only between runs, over 2+ held harmonies, its last note a semitone from the
  support's first bass (or first top).
- The next 4 bars: the upper part running in the drawn values (never resting); the lower part striking once per
  harmony slot (1-2 a bar), 0-2 of those strikes chords of 2-3 notes, every member at least a whole tone below the
  runner; a first harmony of i, iv or V/V; V/V and V in the last two bars.
- Then the engine's close; checker errors 0.
- **Must not appear:** a D008 overlap; two notes at once in the sweep; a member in the runner's part, above the
  runner or within a whole tone of it; a member out of range or reach; a parallel perfect a member introduces; a
  chord across two staves; a landing that is not a semitone.
- **Hard stops:** `way_of_working.md`. The first follow-on fault ends the attempt.

### 6d.6 Bob, two rounds, and the redesign they forced (2026-10-07)

**Round 1** (Cm/1000 on the 910 opening, Gm/1005 on 913 + 911): both refused. Folded: the line starts on the tonic
(5/5 witnesses do); top landings are not drawn at T1 (910's chord is two hands wide); the runner's window is capped
at the population's largest gap (18); the runner rises then falls; the close is seated from the plan.

**Round 2** (Cm/1000 913 + 911, Dm/1002 911 + 910): both refused again. The faults that are T1's, by cause:

| cause | faults (Bob's words) |
|---|---|
| the sweep is a greedy zigzag of fixed-length runs around the contour, so a flat stretch of contour loops | "the same 30-note loop twice" (1002 b3-4), "rocks between two shapes" (1000 b1-4), "swings between A♯4 and C6 without going anywhere" (1002 b1-2) |
| the runner's note value changes every bar (one value per bar from the row's onsets) | "a sampler, not a passage" (1000 b7-12), "dead bar" under halves (1000 b10), "energy lost" in eighths after the sweep |
| chord members chosen chord by chord, with no voice-leading | a seventh "neither prepared nor resolved", a false relation G4 against G♯3, a doubled leading note (1002 b5-8; 1000 b10) |
| the close's window floored at the support's lowest bass, above the line the body sounded | the close's bass pushed into the right hand's octave (1000 b11-12) |

Every patch between the two rounds spawned another fault (narrow windows, a descending start, a wobble at the apex):
the hard stop that says the DESIGN is wrong. So the sweep and the runner are redesigned, not patched again.

**The sweep, redesigned: a SEQUENCE along the contour.** Bach's free lines restate a figure along a moving path: 911
b2-3 drops a turn-and-run an octave every half bar, 915 b1-3 a broken-chord group a step or a third every half bar.
So each RUN now travels from one ANCHOR to the next -- the contour's pitch at the run's start and end, snapped to the
ladder -- by `line_steps.step_path`, its spare notes a turn at its start. Successive anchors move STRICTLY the way
the contour goes (at least a step per run), so a restated shape is always a transposition, never a loop, and the
line follows the contour exactly instead of chasing it. The zigzag's repair rules (no restated stretch, moving turns,
turning at the band's edge) go with it: their cases cannot arise.

**The Adagio's runner and support, redesigned.**
- **One note value for the span:** the power of two whose count per bar is nearest (in log) the row's MEAN runner
  onsets per bar (911: 13 a bar → 16ths; 910: 5 → quarters). S6b rule 3 asks for a line that keeps moving; the
  per-bar values read each bar's count off a texture that mixes values inside the bar.
- **Members voice-led, triads only:** each strike's members are the chord's third, fifth or (where the bass is not
  the root) root -- never its seventh, never a raised natural (the leading tone stays the runner's to state and
  resolve) -- chosen nearest the previous strike's members.
- **No false relation:** a runner note may not sound the natural of a pitch class the next strike raises, unless it
  steps straight into it (G -> G♯ in the runner itself).
- **The close's floor is the body's:** the lower of the support's lowest bass and the sweep's planned nadir.

**Faults left to the engine's close** (the retrieved Bach final, rendered by `cadence.cadence_gesture_render` as for
every running genre): its gesture's own part-writing (Bob 1000: an unprepared seventh, the hands meeting on one key;
1002: the support out-busying the lead at the cadence). T1 closes on the engine's cadence as an audition frame
(S6c.5); they are inherited, reported to the operator, not T1's to fix.

### 6d.7 Rounds 3-4 and the hard stop (2026-10-07): T1 is built, and NOT released for audition

**Built** (all on the `sectional` Form, 0 checker errors on five seeds: Cm/1000, Dm/1002, D/1004 with `--affect
Majestaet`, Gm/1005, Am/1008):
- the free line, a sequence of runs from anchor to anchor along the drawn contour, compass 43-45 semitones, both hands
  in turn, landing a semitone into the support's first bass (every seed);
- the Adagio opening: one runner value over the span, a support striking once per harmony slot with voice-led triad
  members, the chord technique's certification (members dropped and traced), the runner's guards (window, false
  relation, parallels against the bass on every pair the checker reads);
- the close seated from the plan.

**The written prediction (6d.5), checked:** one line, never two notes at once (tests); compass at least 31 (43-45);
hand changes between runs only; the landing a semitone (trace, every seed); one strike per slot; chords of 2-3 notes;
every member at least a whole tone below the runner; first harmony i (V/V no longer drawn, 6d.6); V/V then V before
the close; checker errors 0; the support's chords engrave as one unit on one staff (D/1004, `<b, d fis>1`; the PDF compiles).

**Bob, rounds 3 and 4 (Cm/1000, D/1004): refused both times.** By fault, the record:

| fault | owner | why |
|---|---|---|
| the free line's descending conveyor of scale cells over one held chord (1004 b1-4) | **Bach** | 911 b2-3: the same turn-and-scale cell restated an octave lower each half bar over a held i (`tools/research/toccata_t1_study.py`'s passages; the free-line dump of 2026-10-07) |
| the broken-chord opening hovering low (1000 b1-3) | **Bach** | 913 b1-4: one cell (`x D4 C#4 D4`) four times a bar for three bars around D3-D4 |
| a lone bass held under the runner (1004 b7) | **Bach** | 911 b5: C3 alone, held six beats, under the runner |
| no breath from the free line into the Adagio | **Bach** | 911 b1-8 and 915 b1-7 run straight on |
| the hands colliding, a doubled seventh, a hollow V, D5 struck five times, the cadence in the tenor (1000 b11-12, 1004 b9-10) | **inherited** | the engine's retrieved Bach final, rendered per line from the drawn part homes (`cadence.cadence_gesture_render`), as for every running genre; T1's close is an audition frame (S6c.5) |
| the runner: passing notes on strong beats against the chord, arches that wriggle in place, no apex (1004 b5-8, 1000 b9-10) | **T1's** | the runner's slot heads are chord tones, its beats are not; and its window sits the runner in the tenor (below) |
| the hand-over stutter: the incoming hand restates the outgoing hand's last notes (1000 b4, b6) | **T1's** | a run's turn block at its start walks back over the notes the last run ended on |
| a bar of the opening restating an earlier one (1000 b3 = b1) | **T1's, fixed in round 4** | no run may restate an earlier run |

**The hard stop.** Every round since the first spawned a follow-on fault (narrow windows, a descending start, a
wobble at the apex, a literal loop), and the Adagio texture met a STRUCTURAL WALL: Bach's runner sits 2-18 semitones
above a support that carries INNER PARTS (911's reaches G4); T1's support is one hand in the bass register. Measured
against it, the gap either pins the runner in the tenor (crowding, noodling: rounds 3-4) or, uncapped, lets it float
two octaves clear of its chord (the hollow climax of round 1). Per `way_of_working.md` (one failed attempt at a wall:
record it and move on) the lane stops here, the change unreleased: **no audition render was delivered**. **On the operator's request (2026-10-07, "render the current seeds anyway") the five seeds were rendered regardless, to `d:\downloads\serenda\toccata_{Cm_1000,Dm_1002,D_1004,Gm_1005,Am_1008}`, unreleased by Bob, for his ear.**

**His ear on the five renders (2026-10-07):** *"they start with a solo riff, which works when it's fast enough, but
the development afterwards is weak and lacks body. toccata_D_1004 is the best."* Read against the draws (traces):
- **The free line passes when fast.** D/1004 and Dm/1002 drew 911's row: a scale sweep in 32nds, 4 bars. Cm/1000,
  Gm/1005 and Am/1008 drew 913's: a broken-chord sweep in 16ths, 6 bars. The sweep is KEPT; whether the slower 16th
  broken-chord line is what failed "fast enough" is read before the 913 row is drawn again.
- **"Weak and lacks body" is the Adagio opening** after it: the structural wall of item 1, confirmed by ear. T1's
  support is one left-hand voice in the bass; Bach's carries inner parts.
- **D/1004 (911 sweep + 911 Adagio row, `--home-key D --affect Majestaet`) is his reference:** it is re-composed
  and compared first, and its free line stays unchanged.

**What T1 needs next (design work, not a patch):**
1. **The Adagio's support with inner parts** -- Bach's opening support is two or three voices (S6d.4: 911's
   texture), not one hand; the runner's window is then measured against the inner part, as Bach's 58/58 is. This is
   T2's texture brought forward, and it settles the wall.
2. **The runner's beats on chord tones** -- every beat head a chord tone (passing notes between), an arch with a
   planned apex, measured against the witnesses' runner contours.
3. **The free line's FIGURE** -- a mined vocabulary of free-line figures (the witnesses' per-beat cells: 911's
   turn-and-scale, 913's pedal cell, 914's low-note-and-turn, 915's broken group, plus the fantasias and organ
   passaggi of S1), sequenced along the contour, in place of rule-made runs; and the hand-over stutter, which goes
   with it.
4. **The close after a sectional body** -- the engine's retrieved final rendered per line under the toccata's drawn
   part homes collides and loses its bass; whether that is the toccata's homes or the engine's, it is read before T3.

## 6e. The Adagio with body (2026-10-07): the support as voices, the runner above them

**Verdict.** The operator's "weak and lacks body" is the support having no inner parts. Bach's three openings sound the
bass plus one or two INNER PARTS that are lines, attacking 4-5 times a bar between them, with the runner above them.
T1's support is a bass with occasional chord members in its own voice, attacking about once a bar, so the runner sits
in the tenor over nothing (the wall of S6d.7). T1 therefore goes to four parts: runner, alto, tenor and bass. The
members become voices, the runner is measured against the alto, and its beats land on chord tones under a planned apex.

### 6e.1 The study (2026-10-07)

Reproduce: `.venv\Scripts\python.exe tools\research\toccata_t1_study.py support --db <canonical.db>`. For a composed piece, add
`--note <piece.note> --bars lo-hi`. It samples the sounding stack every 32nd (onset to MIDI gate) and counts:
- the notes under the top;
- the INNER notes, strictly between the lowest and the highest;
- how the inner parts move;
- the gap from the top to the next note down.

| | 911/1 b5-8 | 910/1 b19-22 | 915/1 b4-7 (3/2) | T1 D/1004 b5-8 | T1 Dm/1002 b5-8 | T1 Cm/1000 b7-10 |
|---|---|---|---|---|---|---|
| attacks under the top, a bar (inner) | 11.0 (4.8) | 7.5 (3.8) | 5.8 (5.0) | 2.2 (1.0) | 2.5 (1.0) | 2.2 (0.8) |
| inner moves: step / held / leap | 9 / 0 / 7 | 9 / 3 / 1 | 13 / 1 / 4 | 1 / 0 / 2 | 0 / 0 / 3 | 0 / 0 / 2 |
| median inner note | 1/8 | 1/4 | 1/2 | 1 | 1/2 | 1/2 |
| top to the next note down, median (range) | 9 (2-19) | 6 (2-15) | 5 (2-17) | 10 (3-17) | 13 (5-19) | 12 (5-19) |

**The texture, read note by note** (`vNoteStrict`):
- **911 b5-8:**
  - the bass C3 is held a bar and a half;
  - a tenor walks by step in eighths (D♯3 E3 F3 G♯3; G♯3 G3 F3);
  - an alto holds (C4 for a half; D4 with B4 for a half);
  - the runner moves above them;
  - five-note strikes fall at b6 beat 3 and b8 beat 1.
- **910 b19-22:**
  - four parts move in quarters;
  - an inner part re-strikes its common tone and steps (C♯4 C♯4 C♯4 C4 | B3 A♯3 B3 C♯4 | B3 A3 G♯3);
  - the bass moves in halves and quarters;
  - the top is a slow, ornamented line.
- **915 b4-7:**
  - a pedal G2 is held a bar;
  - two inner parts hold halves and move by step at the harmony change (A♯3 held over E3, G3, F3);
  - the runner sits a fourth to a sixth above them.

The beat heads and the apex come from a beat-by-beat read of the top note against `tHarmony`.

**The rules (n/n):**
1. **The support is the bass plus one or two inner parts that are LINES** (3/3).
2. **The inner parts hold or step.** Of 47 moves, 31 are steps, 4 are held and 12 are leaps.
3. **They attack 3.8-5.0 times a bar between them** (3/3). T1's support attacks 0.8-1.0 times a bar.
4. **The runner sits over the inner parts,** a median 5-9 semitones above the next note down (3/3). T1's runner sits
   10-13 above a bare bass: in the tenor, because nothing sounds between.
5. **The runner's beats are chord tones.** The top note at the beat belongs to the `tHarmony` chord at 30/38 beats
   (911 10/13, 910 12/13, 915 8/12). Its apex falls near the middle of the four bars in the two 4/4 openings (911 at
   0.44 of the span, 910 at 0.50) and at the start in 915 (0.08).

### 6e.2 The design

**Parts.** The genre goes to four parts on `harpsichord4_hands`. Its formation, `keyboard_4_hands`, puts the soprano on
the right hand, the alto and the tenor on either hand and the bass on the left, with a hand span of 12. The parts are
read in REGISTER ORDER, the consort's indices top first:
- the first part is the runner (the lead);
- the last part is the bass;
- the parts between are the inner parts.

The Form therefore works at any part count from 2 (no inner part, T1 as built), and the genre's `voice_count` decides.

**The sweep is untouched.** It runs in the two outer parts, the hand-bound ones, as it does now, and
`sweep_contour.keyboard` reads those two parts only. The inner parts rest through the sweep. They enter at the Adagio's
first strike: Bach's support enters with the landing or half a beat after it (S6b rule 2).

**The strikes** (plan time, `planner.support_plan`). There is one strike per harmony slot, and the bass is unchanged.
Every strike sounds the inner parts with the bass. Their HEADS are chosen together, one strike at a time:
- **Pitch classes.** The heads take the slot's triad: root, third and fifth. Three exclusions:
  - never the slot's seventh: held unprepared it is round 2's fault, and suspensions are T2's (S6b rule 5);
  - never a raised natural: the leading tone is the runner's to state and resolve;
  - never the natural of a pitch class the next slot raises: that is the false relation of S6d.6.
- **Doubling.** The root may double the bass's class: Bach doubles the root first (S6a). Two parts never take one key
  (one key per pitch, `playability_hand_reach._one_key_twice`).
- **Order and spacing.** Bass < tenor < alto. The alto sits at most 12 above the tenor. The tenor sits at most the
  body's hand span (12) above the bass, so the left hand can hold the bass and the tenor.
- **The first strike** is in close position above the bass: the member nearest above it, then the next, the third
  first.
- **Each later strike** takes the heads nearest the previous ones: the least total motion, keeping a common tone.
  Two refusals apply:
  - no parallel fifth or octave between any two of the three support parts;
  - the triad stays complete among them unless its third is raised. V's third is the runner's (below).

This is the member rule (`chord_members`) widened. A member was a candidate note in the bass's voice; it is now one note
per inner part. The members-in-the-bass's-voice path retires, because its members are now voices. The certification of
S6d.3 becomes the runner's floor (below), so a planned head is never dropped. An inner part that loses a note would rest.

**Between strikes** (plan time). An inner part holds its head to the next strike. Where the next head is a third away
(two scale steps), the part holds for all but the last INNER VALUE and passes through the scale step between them in
that value: 911's tenor, 910's B3 A♯3 B3. A passing note that would make a parallel fifth or octave against another
support part is not taken: the part holds and moves at the strike.

The inner value is mined per Adagio row as `inner_value` (`tools/research/mine_toccata_openings.py`, by the study's `support`
reading): the median inner note, a quarter in 910 and an eighth in 911.

**The runner's window** (the wall, settled). The window is measured from the support's sounding TOP, which is now the
alto, by the drawn row's gaps (910: 2-10; 911: 3-18), as Bach's are measured. Where the left hand cannot hold the bass
to the alto (alto − bass > 12), the right hand holds the alto under the runner. There, the window's ceiling is at most
alto + 12. The width rule of `SupportPlan.window` (widening over a lone bass) retires with the lone bass.

**The runner** (S6d.7 item 2):
- **Value.** It runs in the row's one value, unchanged.
- **Beat heads.** Every BEAT's first note is a chord tone of its slot (rule 5). The notes between walk by step through
  the slot's scale into the next beat's first note (`step_paths`, spare moves turned), as the slot paths walk now.
  The path's unit becomes the beat instead of the slot.
- **The dominant.** Over a slot whose third is raised (V in minor), the slot's first note is that third where the
  window holds it, so the dominant sounds whole: the inner parts leave the third to the runner.
- **An arch with a planned apex.** The beat heads aim at a contour:
  - it starts in the lower third of the window at the first beat;
  - it rises to the apex, at the drawn row's `runner_apex_at` share (mined: 911 0.44, 910 0.50), at the top of that
    beat's window;
  - it falls to the last window's middle, where the close is seated.

  Each beat head is the chord tone nearest the contour, and never the previous beat head (rounds 3-4: "wriggles in
  place").
- **Refused**, as now and now against every support part: a parallel fifth or octave with the bass, tenor or alto on
  any pair the checker reads; a false relation into the next strike.

**The close.** The final is drawn at the scoring's voice count, now four (`final_cadence_request`). `seat_close` seats
the inner parts toward their last heads beside the runner and the bass. The close stays an audition frame, and its
faults are the engine's (inherited).

**Not done here (named, not hidden):**
- **The hand-over stutter** (S6d.7 item 3) is in D/1004's own hand change, at b2-3: the right hand plays C♯4 B3 A3 and
  the left hand enters B3 C♯4 B3 A3. The operator keeps D/1004's line unchanged, and the fix moves it, so it waits on
  his word. **His ruling (2026-10-07): "keep it."** The stutter stays, and is no longer an open item.
- **The 913 row and "fast enough".** The three seeds he did not single out drew 913's broken-chord line in 16ths. At
  the genre's one tempo, that is half the note rate of 911's 32nds. Bach notates 913 in 16ths under its own tempo,
  which the corpus does not record. Whether the 913 row should run at the 32nd is his ear's call; the seeds drawing it
  are delivered as they are. **His ruling (2026-10-07): "speed up."** The drawn free line now runs at the fastest note
  value its pool witnesses (911's 32nd), keeping its note count over proportionally fewer bars
  (`planner/opening_draw._at_fastest`). 913's six bars of 16ths become three bars of 32nds. D/1004 and Dm/1002, which
  drew 911's row, do not move.
  - **His choice between two cures:** "(b) Bach's notes, 3 bars", over "6 bars, double notes".
  - **What it moved in the engine:** the 913 pieces' bodies are now 7 bars (3 + 4). That was below three sanity floors
    of 8 bars, and none had a stated reason:
    - `MIN_BODY_BARS` is now read per Form (`CompositionModel.body_floor`); the sectional Form's floor is its
      sections' own length;
    - `MIN_ARC_BARS` and `MIN_JOURNEY_BARS` go to 7;
    - the sectional registry rows go to 7 and (7, 8).
    Every other Form keeps its own floor of 8 or more, so no other genre can get shorter.
  - **Result (seeds composed one at a time; the machine was short of memory):**
    - Gm/1005 and Am/1008 compose with 0 errors. Am/1008 refused before (S6f.5): the shorter opening redrew its
      Adagio's walk.
    - D/1004 and Dm/1002 are unchanged.
    - Cm/1000 now refuses at the runner's hard checks; it was never deliverable (the Picardy ERROR). One seed, logged.
- **Also not here:** the figure vocabulary (S6d.7 item 3), T2's suspensions, and 3/2 (915's row stays refused by
  metre).

### 6e.3 Prediction (D/1004 first, then the other four seeds)

- **D/1004 bars 1-4 are identical to the delivered render,** note for note. The sweep's parts, compasses, band and draws
  are unchanged. The four-part final can change only the tail roots, the last two bars of the support.
- **The Adagio** is bars 5-8 on the 911 seeds and 7-10 on the 913 seeds:
  - the bass is as before, except where the four-part final changes the tail prep (traced);
  - the alto and the tenor strike with every bass strike, twice a bar, hold, and pass where a head moves a third;
  - inner attacks run about 4-6 a bar, and attacks under the top about 6-8 (Bach 5.8-11, by the `support --note`
    reading);
  - the runner sits above the alto, its lowest note at least alto + `gap_min`, so its register rises by about a sixth
    (D/1004: from A3-G♯4 to about E4-D6);
  - every beat head is a chord tone, with one apex near 0.44 of the span.
- **Checker errors 0.**
- **Must NOT appear:**
  - a parallel perfect between any two of the four parts in the Adagio;
  - voice crossing, or one key struck for two parts;
  - a hand-reach warning in the Adagio;
  - an inner seventh or an inner raised natural;
  - a runner note within a whole tone of the alto.
- **What moves:** the Adagio (about 80 notes a seed) and the close; on D/1004, nothing of the sweep. A listener named
  the fault, so E011's 2% bar does not apply.
- **Hard stops** (`way_of_working.md`): a surprise, a follow-on fault, a second recompose of the same change.

### 6e.4 The critique (one round, one critic: one FATAL, nine MAJORs), folded

Where this section and 6e.2 differ, this section governs.

**F1: the close seat does not exist at four parts.** `line_sources.yaml` renders a close of 3 or 4 lines per line
(`actuator_voices`: `seat: per_line`, `floor_walk: false`). `cadence_gesture_render.render_retrieved` seats each line
at the formation's drawn part HOME, and ignores `gather_target` (beyond requiring it to name every part) and
`body_floor`. Folded:
- At four parts the close is the engine's per-line close, seated at `keyboard_4_hands`'s homes as fugue4's is.
- `seat_close` keeps its two-part seat for a `landing_frame` close, and states every part's target for the per-line
  row.
- The INNER parts are aimed at the same homes: the first strike seats the tenor and the alto nearest the tenor and alto
  homes (56-61, 64-68), not in close position over the bass. The Adagio and the close then sit in one register, and the
  low cluster over a D3 bass is gone (critique minor 11).

**Majors, folded:**
1. **Parts by the formation, never by pitch or index order.**
   - The runner is the formation's first part.
   - The bass is its foundation (`Formation.foundation()`).
   - The inner parts are the rest of the body order.
   - Every `next(v for v in ... if v != upper)` and the two-part assert in `sectional_plan`, `sectional_close` and
     `realize_support` read these three roles.
   - The bass's reach stays its own hand's (10, `_hand_reach` on the left-hand-bound bass), so the bass ceiling and
     the landing target do not move.
2. **The sweep reads the outer parts only** (`sweep_contour.keyboard` and `realize_sweep`). This is required, not
   optional: a hand-free part's range is the union 29-89, which fits every run. The miner re-run must leave the
   `free_line` and `handover` rows byte-identical; it is diffed before use.
3. **The triad may be incomplete:** the root doubled and the fifth omitted, as 911 b5 doubles C. The heads must sound
   the third unless it is raised (V's third is the runner's). The fifth is optional, so the inner pair is not
   locked in thirds over a fifth.
4. **911's texture: the TENOR WALKS, the ALTO HOLDS.**
   - The alto holds its head through the slot. A common tone across a strike is TIED, not re-struck (round 3's
     re-struck D5).
   - The tenor moves at the row's `inner_value`. Each slot it plays `slot / inner_value` notes: the head, then a walk
     by step into the next head, which is the chord tone about that many steps away. This is the runner's rule at the
     tenor's rate: 911's tenor walks D♯3-E3-F3-G♯3 in eighths.
   - Where the inner value is the slot or longer (915's halves), the tenor holds like the alto.
   - *Corrected at the first compose (D/1004, 2026-10-07).* Built as "hold the head, pass at the slot's end", the
     walk was bounded by the bass and the alto, and on whole-bar slots it held for most of the bar. The alto, tying
     every common tone, sounded twice in four bars. The texture gave 4.25 attacks a bar under the runner, against the
     predicted 10-12. Two rules replace that:
     - **The tenor walks the whole slot.** It plays one note every inner value, by step and turning where it has notes
       to spare (`scale_ways`, the runner's own path rule), from its head into the next head. It never restates the
       previous slot's notes, which would be a literal repeat.
     - **A holding part ties a common tone inside a bar and re-strikes it at the bar line.** Bach re-strikes 915's
       pedal G2 every bar (4/4), and 910 re-strikes its inner C♯4.
   - Predicted attacks under the top: bass 2 + tenor 8 + alto up to 2 for the 911 row (Bach 11.0); bass 2 + tenor 4 +
     alto up to 2 for the 910 row (Bach 7.5).
   - The tenor's passing notes are never a raised natural (a doubled leading tone against the runner): where a step
     needs one, the tenor takes the next path.
5. **Beat heads only where a beat has two or more runner notes;** otherwise the slot heads stand (910's quarters
   would make every note a chord tone).
   - A beat head is a TRIAD tone, never the seventh. A running line leaves every head by step, so no seventh is left
     unresolved by a leap.
   - Over a raised third (V in minor), the third at the slot head is REQUIRED, not "where the window holds it". Every
     window is at least an octave wide (both rows' gap spans: 910's 2-10, 911's 3-18), so it holds one; an assert
     states it.
   - Each head is the chord tone nearest the arch's contour, and it is never the head before it nor the one before
     that (the sweep's anti-rocking rule, S6d.6). *Corrected at the first compose (D/1004, 2026-10-07):* the fold had
     let a head repeat where it was the nearest tone. The contour rises under a semitone a beat, so the same head
     stood for whole bars, and the runner looped one beat's figure three times a bar (`literal_repeat`, b6-8). S6e.2's
     original rule was right.
6. **The runner plans its heads by bounded backtracking** over the span's heads (candidates in contour order, a
   bounded number per head), so a dead end re-plans the head before it instead of asserting. The refusal, when every
   branch fails, names every support part it was tested against.
7. **One parallel authority.** The runner and the tenor test a candidate path with the checker's own predicates,
   `find_pair_parallels` (D013), `find_pair_beat_octaves` and `find_pair_metric_parallels`, against every other part's
   notes, never a private copy. `support_runner.parallel_perfect` stays for the two-part member certification it
   serves.
8. **One reach authority.** Every runner and tenor note is tested with the sounding support through
   `playability_body_reach.body_can_hold` at `body_reach(harpsichord, hand_span)`, the predicate the checker's
   `hand_reach` and the close seat read. The hand-written "alto + 12" ceiling and spacing limits are dropped. Order
   (bass < tenor < alto < runner) and "one key, one part" stay as rules.
9. **Additive.** The two-part path stays exactly as built:
   - a Form with no inner part plans members in the bass's voice;
   - they are certified (`certify`);
   - the window widens over a lone bass.
   So `struck_per_bar`, `struck_sizes` and `max_simultaneous` keep their reader. The inner-part path is NEW modules
   beside it (`planner/support_inner.py`, `realizer/support_beats.py`), within M008's caps. With inner parts the
   strikes carry no members, and nothing is planned to be dropped.

**Minors, folded:** the runner's window floor is the alto's highest pitch across the strike. The arch's start is
mined per row (`runner_start_height`, beside `runner_apex_at` and `inner_value`), never a literal. The inner parts rest
through the sweep (the engraver writes the rests). `toccata_sweep_test`'s two-part fixtures stay, and a four-part
fixture is added.

**The prediction (6e.3) stands,** with the fold's numbers: on D/1004 bars 5-8, attacks under the top about 10-12 a
bar. On the 910-row seeds about 6-8.

### 6e.5 Verification (2026-10-07): two composes of D/1004, and the hard stop

The build is in the worktree and uncommitted:
- the parts' roles (`planner/section_parts.py`);
- the inner parts (`planner/support_inner.py`, `support_inner_search.py`, `composition_model/sectional_inner.py`);
- the runner over them (`realizer/support_beats.py`, `support_beats_search.py`, `realize_support_inner.py`);
- the shared clean test (`realizer/support_clean.py`);
- the mined `inner_value`, `runner_apex_at` and `runner_start_height`;
- four parts in `toccata.yaml`.

**Compose 1** (0 surprises in the sweep, two in the Adagio):
- **The sweep is note-for-note the delivered D/1004.** The bass moved from part 1 to part 3, and its pitches and
  times are unchanged, as predicted.
- **The runner looped a beat** (3 `literal_repeat` errors, b6-8). The head rule let a head repeat; corrected in 6e.4
  item 5 (S6e.2's own rule restored).
- **The texture missed the prediction:** 4.25 attacks a bar under the runner against 10-12. The tenor held, then
  passed only at the slot's end. The alto tied every common tone into two-bar notes. Corrected in 6e.4 item 4: the
  tenor walks the whole slot, and a holding part re-strikes at the bar line.

**Compose 2: refused at the runner.** No runner fitted, after 6,032 segments against a budget of 6,000. Read off the
trace:
- **The tenor now walks** (25 notes in four bars, 54-64), and the inner search succeeded.
- **The alto leapt to buy a clean vertical.** It sounded 66 66 76 73. At b7 (V/V over E3) its near tones were both
  refused:
  - E4 (64) by the walking tenor, which reaches 64 there;
  - B4 (71) by parallel fifths with the bass (F♯4/B2 → B4/E3).
  The search took E5 (76), a leap of a seventh, because nothing bounds a holding part's move.
- **The runner had no room.** Its window over b7 became 79-84, five semitones under the planning ceiling, with the
  raised third (G♯5) required at the strike. The runner search ran out.

**The hard stop** (`way_of_working.md`): the second recompose of this change, and a follow-on fault (the walking tenor
crowded the alto upward). The attempt ends here; nothing was rendered or delivered.

**What the analysis now says** (for the next attempt, not built):
1. **Bound a holding part's move between heads,** measured from Bach's three openings. Their inner leaps are 12 of 47
   moves; their sizes are not yet read. Over the bound the search backtracks to an earlier strike rather than leap.
2. **Over a raised-third harmony, the inner parts have only the root and the fifth,** so the bass's root makes their
   fifths and octaves likely. Bach's 911 tenor carries chromatic steps (D♯3 E3 F3 G♯3). Two options:
   - let the walking part take the raised third as a passing note when the runner does not sound it then; or
   - let the runner's strike head be the third only when it is not already in an inner part.
3. **Keep the runner's window an octave or more:** the alto's register is bounded below the runner's ceiling less
   the row's gap span, so the planner cannot seat the alto where the runner has no room.

All three are design changes; none is a parameter.

## 6f. S6e under his 2026-10-07 rulings: costs, not vetoes

**Verdict.** S6e stopped because its searches treated warning-class faults as law: refused, the alto leapt a seventh
and the runner starved (S6e.5). His rulings of the same day (CLAUDE.md § *Out of the rut*) settle all three of
S6e.5's items without new rules: only checker ERRORS and playability are hard, and everything else is a COST the
search ranks. S6e's design (the parts, the heads, the walking tenor, the runner's beats and arch) stands unchanged.
What changes is how each search judges its candidates.

**One cost unit.** Every checker WARNING a candidate adds costs 1. The kinds are read from the checker's own severity
(`checker/fault_cost.py`: a kind in `PIECE_ERROR_KINDS` is hard, every other a cost), never from a module's list.
Three musical rarities cost 1 each, in the same unit:
- **an inner part leaping beyond a fourth.** Bach's inner parts in the three openings move within a fourth in 44 of
  47 moves; the others are a tritone and two tenths (`tools/research/toccata_t1_study.py`'s readings). That is S6e.5 item 1:
  the seventh the alto took now costs as much as the parallel fifth it fled, and the smaller motion wins the tie;
- **a head off its preferred tone:** a missing third, a raised natural or a seventh in an inner part; at a V strike,
  a runner head that is not the raised third. This is S6e.5 item 2: the inner parts may now take the raised third
  over V, at a cost;
- **a runner note above the planning ceiling (84).** The hard ceiling is the hand's range (89, the checker's
  `range`). That is S6e.5 item 3: the window has room.

**Hard** (an ERROR kind or playability): every note inside its range; two parts never on one key; every moment held by
the body's hands; no part restating its previous beat's or slot's notes (`literal_repeat`, an ERROR). Crossing and
the parts' order are costs (L004 as amended: *"cost and only for keyboards"*).

**The searches rank instead of refusing.** At each strike (inner parts) and each head (runner):
1. the candidates are scored;
2. they are tried cheapest first, ties broken by S6e's preferences (least motion, the walking distance, the homes;
   the runner's contour);
3. the first whose hard checks pass is kept;
4. backtracking happens only on a hard failure.

So the search never starves on a warning. Where the hard checks themselves exhaust the budget, the best-ranked
complete result found is returned, never one with an ERROR.

**Prediction (D/1004 first, then four more seeds in parallel):**
- The sweep is unchanged.
- No search refusal.
- The alto moves within a fourth at every strike, with no seventh.
- Attacks under the runner come to about 10-12 a bar on the 911 rows and 6-8 on the 910 rows.
- The runner sits above the alto with its apex near 0.44.
- Checker ERRORS are 0. Warnings may appear and are reported with their count. Bob grades them under the rulings.

**Hard stops** (`way_of_working.md`): a surprise; a follow-on fault; a second compose of the same change.

### 6f.1 The first batch (five seeds in parallel, 2026-10-07)

**D/1004: as predicted.**
- The sweep is note-for-note the delivered line.
- The alto strikes once a bar and moves within a fourth (F♯4 F♯4 E4 C♯4).
- The tenor walks in eighths (23 steps, 3 leaps).
- Attacks under the runner: 8.5 a bar (Bach 7.5-11).
- The runner sits at A4-A5 above the alto, its apex mid-span.
- 0 errors, 9 warnings (5 runner-tenor parallels, priced and not refused).

Dm/1002: 0 errors, 9 warnings.

**One cause, on 2 of 5 seeds (Gm/1005, Am/1008): the runner found no playable note.**
- The inner search checked hand reach on the bass, tenor and alto alone. Over a low bass (G2, A2) the tenor stands
  more than an octave up, so the right hand must take the tenor and the alto. With the runner always above the alto,
  three parts and the runner fall to one hand, which no hand can hold.
- **The fix, at its source:** the inner search's reach check includes the runner's lowest possible note at every
  strike (the alto + the row's `runner_gap_min`). A head set that leaves the runner no playable floor fails hard
  there, so the tenor is seated where the left hand can take it with the bass.
- This is a cause across seeds, fixed once under ruling (c), not a single instance.

**Inherited, not fixed here:** Cm/1000 has 1 ERROR (`unwarranted_chromatic`, b12) in the engine's retrieved
four-voice close. Its final chord sounds a Picardy third (E♮ over C) that the close's i slot does not declare. The
close is the engine's, shared with every genre that retrieves a final (S6d.7 item 4). Cm/1000 is not auditioned until
it is error-free.

### 6f.2 Bob, graded (D/1004 and Am/1008, 2026-10-07)

**D/1004: no BLOCKER, released.** *"Competent but thin."* His FLAWs:
- the free line circling B2 in bars 3-4: his reference line, kept by his ruling;
- the cadence's leading tones leaping away, and tenor and bass sharing D3 for two bars: the engine's close, inherited;
- the runner marking time inside A4-A5, each bar "a new shape, none carried into the next";
- local rubs from the tenor (bar 5: a leap onto C♯4, a G3 against the bass F♯3);
- tracks 1 and 2 never leading ("the normal idiom for figuration over chords").

**Am/1008: refused on one BLOCKER, bar 8.** The tenor's C4-F3-C3-F3 put an unresolved F3 against the held E5 on
beats 2 and 4 ("an oom-pah, not a line").
- **The cause:** on the 910 row the tenor plays two notes a half bar. Where its next head lies further than two
  steps, `scale_ways` widens the path to skips, so a non-chord tone lands on a beat and leaps away.
- **The same cause** gave D/1004's rubs (FLAWs there).
- **The fix, at the source:** every move of the walk is a step (`support_inner.walk`), so a non-chord tone is always a
  passing or neighbour note. This follows his walking-bass ruling (S8.13.17): beat consonance and passing-tone
  treatment stay hard. *(2026-10-09, `toccata_implement.md` S4h: a support no step-only walk can plan may skip a third
  once a slot between two tones of its chord -- Bach's, and inside the same ruling; every step-plannable support is
  unchanged.)*

**Logged, not chased (single-seed FLAWs, ruling c):** the tenor shadowing the runner in octaves (Am/1008 b7, b9),
and the static bars 9-10 of Am/1008.

**Part of the same fix:** a step-only walk of `n` notes reaches only heads within `n` steps and of the same parity
(910's two notes a half bar: 0 or 2 steps). The search ranked and truncated its head sets before knowing that, and
Am/1008 refused at strike 5 with every priced set unwalkable. The walking part's next head is now filtered to the
walkable before the ranking (`support_inner_search._steps_reach`).

### 6f.3 Am/1008 stopped (2026-10-07): the step walk and the hands' reach meet on the 910 row

With the walk step-only and its heads filtered to the walkable, Am/1008 still refuses at strike 5 of 6 (264 head
sets, every one failing a hard check). D/1004, Dm/1002 and Gm/1005 compose error-free, and Cm/1000 carries only the
inherited close error. **The attempt stops on this seed here; no further compose was run for it.**

**The reading, on paper, to be measured before any change:**
- On the 910 row the tenor plays two quarters a half bar, so it moves at most two steps between heads.
- The reach check, carrying the runner's floor above the alto (S6f.1), keeps the tenor in the left hand beside the
  bass, within the span.
- Where the bass drops a fifth or more between strikes, the tenor cannot step down fast enough to stay within a hand
  of it, and every set fails.

Bach's 910 inner part re-strikes a common tone (C♯4 C♯4 C♯4) and moves by step at the harmony change. The likely cure
is the TEMPO of the walk: on the 910 row the walking part re-strikes or holds where its next head is near, and walks
only where it is a third or more away, as 910's inner part does. That is a design question for the next attempt,
measured first. This is the "walk the whole slot" rule of S6e.4 meeting the quarter row.

### 6f.4 Released, rendered, and the octave shadow (2026-10-07)

**Bob, graded:** D/1004, Dm/1002 and Gm/1005 have no BLOCKER and are released, rendered to
`d:\downloads\serenda\toccata_{D_1004,Dm_1002,Gm_1005}_body`. D/1004 is the plain composed MIDI, because the engraver
refuses three voices native to its lower staff; the fix is a separate task. **His ear (2026-10-07):** *"toccata*_body
all rather good for first attempts. fix the octave shadowing and carry on."*

**The octave shadow** recurred as Bob's leading FLAW on all four reads: the walking tenor doubles the runner at the
octave, so it adds little body there. Measured per beat (an inner part sounding the top's pitch class; a shadow is two
such beats running, both parts moving):

| | doubling beats | shadows |
|---|---|---|
| Bach 911 / 910 / 915 | 3/16, 0/16, 3/12 | 0, 0, 0 |
| D/1004 | 11/16 | 7 |
| Gm/1005 | 9/16 | 5 |
| Dm/1002 | 3/16 | 0 |

**The cause is a lookahead gap, not a missing rule.** The runner priced each segment's path but not the candidate head
it lands on, which is the next segment's first note. An octave arriving on the beat (a `beat_octaves` or a parallel,
already a cost) was therefore priced only once that head was fixed. The fix is that a candidate head is priced with
its path (`support_beats_search`). **Prediction:** the shadows fall to about Bach's 0 and the doubling beats to about
3-5 a phrase; only the runner moves; the sweep and the inner parts are unchanged.

**Result:**
- **Shadows** fell from 7 to 1 (D/1004) and from 5 to 2 (Gm/1005).
- **Doubled beats** fell from 11 to 7 and from 9 to 8 of 16. A single doubled beat is no fault and is not priced.
- **Warnings** fell from 13 to 3 on D/1004.
- **Only the runner moved,** as predicted: 74, 2 and 32 lines; the sweep and the inner parts are byte-identical.

### 6f.5 Am/1008: the walk may re-strike its head (2026-10-07)

The refusal now names its cause, because `plan_inner` reports how the deepest strike's sets failed. At strike 5 of 6
(basses A2, B2) **no head set was walkable at all**. The cause is neither reach nor a repeat:
- On the 910 row the tenor plays two quarters a half bar.
- A step-only walk of two moves reaches only a common tone or a third (parity).
- This progression offers neither, and every walkable set upstream was spent.

**The cure is Bach's 910 inner part** (C♯4 C♯4 C♯4 | B3 A♯3 B3): the walk may RE-STRIKE its head once at a slot's
start, at one unit of cost, so motion is preferred. That frees the parity, and any head within `n` moves is walkable.
This is S6f.3's predicted cure.

**Result: a follow-on fault, so the change is REVERTED and Am/1008 is set aside.**
- The re-strike changed the tenor's lines on every row (its paths are chosen from a wider set).
- Cm/1000, Gm/1005 and Am/1008 then refused at the RUNNER: the re-struck tenor sits where the runner over it has no
  playable room.
- Gm/1005 composed before this change, so this is the hard stop of `way_of_working.md`. The code is reverted (the
  diagnostic refusal message stays), and the tree reproduces the S6f.4 notes.

**Analysis for the next attempt:** the walk's tempo on the 910 row (two notes a half bar) is the open question. Any
cure must leave the 911 rows' tenor untouched, so it must be scoped to a row whose inner value leaves fewer than four
notes a slot. It must also be measured against the runner's reach before it is built.

### 6f.6 Bob on the shadow-fixed pieces (2026-10-07)

**D/1004: no BLOCKER, released.** The octave shadow is gone from his list. What remains:
- the close's hollow landing and the tenor merging into the bass (the engine's);
- the runner changing its figure every bar;
- the opening run (his kept line).

**Dm/1002: one BLOCKER in bars 9-10, discounted as INHERITED.** The bass climbs over the tenor and shares its A3. That
is the engine's retrieved close: only two runner notes moved here, both in bars 5-8. The same close notes passed his
earlier read as a FLAW and are in the render he has heard. **It recurs across seeds** (D/1004's tenor is swallowed
in its close too), so the four-part close is the next cause to work (S6d.7 item 4).

**Gm/1005: one BLOCKER in bar 10, this change's to fix.** The tenor holds A2 for a whole bar UNDER the bass D3, so
the dominant is heard over the wrong bass. The notes are unchanged by the shadow fix; his earlier read called it a
FLAW.
- **The cause:** a crossing cost one unit however long it lasted, so a whole bar under the bass priced the same as a
  passing crossing.
- **The fix:** a head under the bass costs one unit for each beat it sounds there. Crossings between inner parts stay
  at one unit.
- **Measured first:** inside the support only Gm/1005 b10 has an inner part under the bass (a whole note). Dm/1002's
  b9-10 is the close. **Prediction:** only Gm/1005 moves, at b10 and what follows from it.

**Result:**
- Only Gm/1005 moved (64 lines). Its tenor sits on D4 above the D3 bass at b10.
- Bob: no BLOCKER on Gm/1005. His FLAWs are mostly the engine's close, plus some octave doubling.
- Rendered to `d:\downloads\serenda\toccata_{D_1004,Dm_1002,Gm_1005}_body2`.
- **His ear (2026-10-07):** *"body2 are all good, the gm_1005 final major chord is a nice touch. fix the four-part
  close and carry on."*
- **Landed on master** as T1's four-part Adagio. Am/1008 refuses on the 910 row (S6f.5); Cm/1000 carries the engine
  close's ERROR (S6f.1).
- **Next:** the four-part close (S6d.7 item 4), the cause recurring across every seed's read.

## 6g. The four-part close (2026-10-07; his "fix the four-part close and carry on")

**The fault, across every read:**

| seed | in the close |
|---|---|
| D/1004 | tenor and bass on one D3 for two bars; a two-octave hole; the leading tones left |
| Dm/1002 | the bass climbing over the tenor onto its A3 |
| Gm/1005 | the inner part diving onto the bass's D3 |
| Am/1008 | tracks 2 and 3 colliding |

**The cause is the close's SEAT, not the final.**
- A retrieved final of 3-4 lines is drawn by the `actuator_voices` row: `seat: per_line`. Each line takes its OWN
  whole-octave shift, centred on its part's drawn home (`cadence_gesture_render._seat_to_compass`).
- `final_seat.seats_in_order` keeps only each upper line's LAST note at or above the foundation's.
- Per-line seating suits separate players, each in their own instrument's band. On ONE keyboard it re-spaces Bach's
  voices independently: lines a tenth apart can land a third apart, on one key, or crossed.
- Bach's own final is keyboard writing, playable and spaced by him.

**The design: a close ONE player's hands carry is seated as ONE BODY.**
- **A new close row, `keyboard_voices`** (`data/cadences/line_sources.yaml`): the actuator voices' own walk (the
  same finals), `seat: shared` (one whole-octave shift, Bach's spacing) and `floor_walk: true` (floored at the
  body's register, as the two-voice frame is).
- **When it applies:** a close of 3-4 lines takes it where every close part is one hand-spanned body
  (`close_order.close_one_body`: keyboard_3, keyboard_4_hands; `FinalCadenceRequest.one_body`).
- **Consistency:** the drawn final carries its row, so the draw's seat filter (`seatable_in`), the floor walk
  (`refloor_final`) and the render all read the one convention (S1.0 C16).
- **The render** seats the shared gesture toward the plan's targets (`sectional_close`: the runner's last window,
  the support's bass, the inner parts' last notes) above the body's floor.
- **Reach:** no shipped genre but the toccata binds a one-body formation of 3+ parts, so no other piece can move.

**Prediction:**
- No other genre moves (screened byte-identical).
- On the toccata seeds only the close bars move: the same final if it seats as one body, else the next of its walk;
  a different span would move the tail roots, traced.
- In the close, no two parts on one key and no part under the bass.
- Bob's close faults from the earlier reads do not recur: the tangle, the swallowed tenor and the hollow two-octave
  arrival.
- Cm/1000's Picardy ERROR is the final's own chromatic and is unaffected.

### 6g.1 First batch, and the hold the design missed (2026-10-07)

**As predicted:**
- Only the close bars moved (D/1004 b9-10, Dm/1002 b9-10, Gm/1005 b11-12, Cm/1000 b12).
- The invention C/1003 and the duetto D/37 composed byte-identically.
- No two parts share a key and no part goes under the bass in the D/1004, Dm/1002 or Gm/1005 closes.
- All 339 cadence and final tests passed.

**Bob, graded:**
- D/1004 has no BLOCKER (*"a clean landing on a full D chord"*).
- Dm/1002 has no BLOCKER (the cadence is *"the best-written stretch... real counterpoint"*).
- **Gm/1005 is refused on one BLOCKER: its close is unplayable by one player.** At b11 the right hand would need
  A4-E♭6 and the left C3-A4.

**The cause, the design's omission:** a final reduced to four voices from a richer Bach texture can spread wider than
two hands, and the shared seat keeps its spacing exactly. Per-line seats had ranked their octaves by reach
(`lines_unheld`); the one-body seat had nothing.

**The fix (playability, hard by the ruling):** the draw takes only a final the body's hands can hold at every onset
(`cadence/final_hold.holdable`, the checker's own `body_can_hold`). It applies wherever a one-body request checks a
seat: the draw, the variety count (`widens`) and the floor walk (`refloor_final`). `FinalCadenceRequest.one_body`
carries the body's hands (`close_order.close_body_reach`) instead of a flag.

**Prediction:**
- D/1004's and Dm/1002's finals are holdable (Bob found nothing to play), so they are unchanged.
- Gm/1005 walks to the next holdable final. If that one's span differs, the tail roots move, traced.
- No other genre moves.

**Result:**
- Dm/1002 is unchanged.
- Gm/1005 took another final; only b11-12 moved.
- The screen is byte-identical.
- 333 tests pass (with `tests/final_hold_test.py`, its must-reject the Gm/1005 chord).
- **D/1004 also moved (b9-10), against the prediction.** Its final asks a right hand for F♯4 with A5 at b9. Bob had
  called that "playable by spreading", but it is past the body's 12-semitone span, so the hold refused it correctly,
  and the prediction had equated a spread chord with a held one.
- A `hand_reach` WARNING remains at b9 of both pieces, and it is the ONE-KEY rule, not the span:
  - D/1004: Bach's own soprano/alto unison F♯4 in the close;
  - Gm/1005: the tenor striking the alto's held A3 in the support.
  The one-key rule is a checker warning (demoted when as a veto it left minor fugue4 uncomposable), so it is a cost.

**Bob, graded, all three released:**
- D/1004: *"the liveliest bar"* is b9's cadential 6/4 with a prepared 4-3.
- Dm/1002: the cadence *"the best-written stretch"*.
- Gm/1005: the cadence *"the best writing in the piece ... each dissonance prepared and resolved"*.
The close faults of every earlier read (shared keys, a tenor under the bass, two-octave holes, an unplayable spread)
are gone. His remaining FLAWs are the body's: a runner that changes figure every bar, the inner parts never leading,
and the opening's low churn (his kept line on D/1004).

## 6h. T2: the rest of the Adagio (2026-10-07)

**Verdict.** After its opening bars, Bach's Adagio is a CHORDAL body. It tours the related keys and comes home.
Its four parts strike chords together three or four times a bar, under a slow top line. Suspensions resolve down by
step, in the top and the inner parts alike. The top breaks into a run before the home close, and the Adagio ends on
a held chord. T2 builds the body as ONE chordal plan, every part a voice, across its key areas, and the run into
the close as T1's runner. The first draft reused T1's runner texture; the critique refuted that (S6h.2).

### 6h.1 The study

Reproduce: `.venv\Scripts\python.exe tools\research\toccata_t2_study.py bars|summary --db <canonical.db>` (per bar, and per
Adagio). The witness rows: `tools\research\mine_toccata_adagios.py` -> `data/mined/toccata/t2.yaml` (`adagio_body`). The study
reads the corpus as fixed on 2026-10-06 (S8). It reads the seven S2.2 Adagios whole. The main checkout's
`canonical.db` is older than the 915 fix, so this was read from `serenda-wt\toccata\corpus\canonical.db`.

**A bar's TEXTURE**, from its measures:
- **CHORDAL:** two or more onsets strike three or more notes;
- **RUN:** otherwise, the top line has eight or more notes over a support (2.5 or more sounding on average);
- **ALONE:** the same, over less;
- **HELD:** anything else.

The TOP LINE is the attacked note that sounds highest at its onset.

| Adagio | bars | textures by bar | spans a bar | key areas (a bar or more) | suspensions a bar (top/inner/bass) | home close, then | ends on |
|---|---|---|---|---|---|---|---|
| 910/1 | 22 | CHCCCCCRCCCCRCCCHCCCCC | 2.64 | VII v i (and tonicised chords) | 0.91 (5/12/3) | b39 IAC, 1 bar | V, held |
| 911/1 | 29 | RRAAARRCCCCCCCCCCCCCCCCCCARRH | 2.17 | i v III v | 0.34 (4/6/0) | b30 IAC, 3 bars run | V, held 3 beats |
| 913/3 | 25 | CHACCCCCCCCCCCCCCCCCCAACH | 1.88 | iv III bVI iv i | 0.36 (1/7/1) | b22 IAC, 3 bars run | V |
| 914/3 | 29 | recitative: no CHORDAL bar | 1.34 | i VII iv i | 0 | b29 PAC | I (Picardy), held |
| 915/1 (3/2) | 13 | CRHRCHRCCCACC | 1.85 | i VII i | 0 | HC only | V, held |
| 915/2 | 16 | ACCCCCHRARCAACRH | 1.31 | v iv i | 0.31 (4/0/1) | b66 IAC | I (Picardy), held 5½ beats |
| 916/2 (in vi) | 24 | CCCCCRCHHRCCHCHHCCCCCCCH | 3.04 | III i | 1.38 (20/7/6) | b22 PAC, 2 bars | V, held 2 beats |

**The rules, n/n:**
1. **The Adagio is a chordal body** (5/7: CHORDAL bars are 7-20 of 13-29). In a chordal bar the struck chords number a
   median 2-4, and the top line 4-14 notes (`top_onsets`: 916 4, 910 6, 911 8, 913 11, 915/2 14). 914/3 is the
   recitative and strikes no chord bar. 915/1 is in 3/2.
2. **It changes harmony about twice a bar:** 1.9-3.0 spans a bar in the four chordal 4/4 Adagios with a body of chords.
   915/2 is 1.3.
3. **It tours the related keys and returns (7/7).** Each Adagio dwells a bar or more in 1-4 related keys: III in 3/7,
   v in 3/7, iv in 3/7, VII in 3/7, bVI in 1/7. It comes home before its close in 6/7 (915/1 states only a half close).
   The interior cadences it states number 0-8.
   Read per bar over the BODY only (after the 4 opening bars, to the home close; an away area under two bars is
   home's): 910 i4 VII2 i11; 911 i8 III3 v7 i4; 913 i1 III2 i1 bVI3 i2 iv2 i7; 915/2 iv2 i10; 916 III5 i13.
   Chords struck a bar, the median over the chordal bars: 910 3, 911 4, 913 4, 915/2 2, 916 3.
4. **Durezze: suspensions in 5/7** (none in the recitative 914/3, none in 915/1).
   - 0.3-1.4 a bar;
   - **every one resolves down by step (77/77);**
   - placed in the top in 34/77, an inner part in 32/77, the bass in 11/77;
   - 1-2 beats long, attacked off the strong beats in 47/77 (916: 31/33, the syncopated chain);
   - a CHAIN (three or more, each within half a bar of the last) in 2/7: 916 (12 and 4), 910 (3).
   The rest stand alone.
5. **Recitative runs: 7/7.** A run is six or more top-line notes at a 16th or faster, mixed values in 36/52. **The top
   runs into the home close in 4/6:** its two bars before the close carry more notes than its median bar (910 20 vs 6,
   911 24 vs 8, 913 14 vs 11, 916 10 vs 4).
6. **The close.** A home PAC or IAC is stated 0-3 bars before the end (6/7). Then comes a tail in 4/6, a run in 2. The
   Adagio ends on a HELD chord:
   - V in 5/7, a half close into the fugue;
   - the tonic made major in 2/7 (914/3, 915/2), held 2-6 beats.
7. **Sequences are rare:** two bars in a row restate a bar at a transposition in 2/7 (913/3 b4-6, 914/3 b24-25).

### 6h.2 The critique (one round, one critic: one FATAL, eleven MAJORs), folded

The first draft made the body T1's texture (a runner over a struck bass, a holding alto, a walking tenor) at the body
row's rates, in one span per key area. Its suspensions sat in the alto only, and it took Bach's key areas as weights
scaled to the body.

The critic refuted it on four counts, and S6h.3 replaces it.
- **The FATAL.** The inner parts were planned in the home key. `pos_sounding` asserts on any tone of v, iv, VII or bVI.
- **The wrong texture.** T1's model (911 b5-8) is RUN/ALONE, not CHORDAL. The body's defining fact is its 2-4 STRUCK
  CHORDS a bar, and the draft declared that field inert. On the 916 row the tenor would have walked in eighths under a
  top in quarters.
- **Seams everywhere** (MAJORs 2-4, 8):
  - the inner parts, the bass and the runner restarted at each span;
  - nothing across a seam was priced;
  - one arch a span made a sawtooth.
- **The walk wall at four times the size** (MAJOR 7). Two of the five rows have an inner value of a quarter: S6f.3's
  refusal.

Also folded:
- **Key areas** are read per bar over the BODY only (MAJOR 9). An area keeps Bach's own bars and order. A tonicised
  chord, or an away area under two bars, is home's.
- **Suspensions in the top as well as the inner parts, built together** (MAJOR 11). The quota is each place's own count.
- **The approach exists only where Bach's is faster than his body** (MAJOR 12): 910, 911, 913, 916. Its support holds.
- **The rest:**
  - suspension ties cross the bar line, and durations are made valid (13);
  - the grid reads the key journey, not `from_key` (14): asserted, and `tail_roots` reads the virtual journey;
  - an appended home area is three bars (15);
  - the runner's window keeps the population's 18 (16);
  - new modules, not grown ones (16).

### 6h.3 The design

**The shape:**

| sweep | opening | BODY: one chordal plan across its key areas | approach (where faster) | close |
|---|---|---|---|---|
| T1 | T1 | NEW: four parts struck together, all voices | T1's runner over a held support | the engine's final |

**The draw** (`planner/body_draw.py`). One `adagio_body` row (`data/mined/toccata/t2.yaml`, `tools/research/mine_toccata_adagios.py`)
is taken whole. It comes from the piece's metre only, on its own salt, and is independent of the opening's work. The pool
is the five chordal 4/4 Adagios: 910, 911, 913, 915/2 and 916.

**The layout** (`composition_model/sectional_body.py`):
- **The body's bars** are the row's `body_bars` (12-22): its Adagio to the home close, less T1's 4-bar opening.
- **The key areas** are the row's `key_areas`, read per bar over those bars. They come in Bach's order and whole bars
  and sum to the body:

  | row | key areas |
  |---|---|
  | 910 | i4 VII2 i11 |
  | 911 | i8 III3 v7 i4 |
  | 913 | i1 III2 i1 bVI3 i2 iv2 i7 |
  | 915/2 | iv2 i10 |
  | 916 | III5 i13 |

  - An area under 2 bars joins the area before it (the first joins the next), so every region holds a phrase.
  - A body not ending home gains a 3-bar home area.
- **A major home maps each area by its function:** III→vi, iv→IV, v→V, bVI→ii, VII→iii.
- **The approach** is the last 2 bars of the final home area. It exists where the row's `approach_onsets` mean gives a
  FASTER value than its `top_onsets` (910, 911 and 913: eighths into 16ths; 916: quarters into eighths). 915/2 slows
  into its close, so its body runs to the close.

**Keys and roots.**
- **The key journey:**
  - it is `(1, home)` and then each area's first bar;
  - `SectionalModel.plan_spine` returns it, beside the base spine's home-key final;
  - `build_spans` rebuilds it from the same draws (A005);
  - the grid keys every bar from it. Each span's `from_key` must equal its slots' local key, and that is asserted.
- **The phrased walk** runs over T1's virtual bars, with the journey shifted into them. It cuts one region per area
  (`plan_phrases`). The fixed roots are T1's, and `tail_roots` reads the virtual journey.
- **A key seam a fifth up is voiced:** the bar before the arrival sounds the incoming key's V, as a fixed root
  (`voices_seam`, the device schedule's rule: `_PIVOT_ROOT` in the outgoing key's frame), and the grid's
  `pivot_seams` spells it. Any other seam (to the relative, the subdominant) has no V/incoming among the outgoing
  key's degrees, so it is prepared only by the region's own close. A region's phrases close in its key: the interior
  cadences of rule 3.
- **Grid:** the half-bar clock (rule 2), as T1.

**The chordal plan** (`planner/chordal_*.py`, at plan time; one search across EVERY body bar and key area):
- **Strikes.**
  - Each harmony slot is cut into strikes of the row's STRIKE VALUE: the power of two nearest `bar / strikes_per_bar`.
    That is a quarter for 910, 911, 913 and 916 (3-4 chords a bar), and a half for 915/2 (2).
  - The bass strikes the slot's root at each strike, the first strike in the octave nearest the opening's last bass.
  - Where a strike would sound the bass's pitch a third time running, the bass takes its other octave: Bach's chordal
    bass moves by the octave inside a harmony, and this is no repeat loop.
- **Parts.** Every part is a VOICE with a HEAD at every strike: the top (the formation's lead), the alto and the
  tenor. A head is a tone of the slot's chord near its part's home, and no two parts share a key.
  - The top's home at a strike is a BODY-WIDE ARCH from the row (S6e's arch, over the whole body, never per area):
    - its start at `runner_start_height` of the top's band, its home ± 7;
    - its apex at `runner_apex_at`;
    - it ends at its home.
- **Costs (S6f, one unit each).** Everything is priced; nothing is vetoed but ERRORs and reach.
  - every checker warning the lines carry (`support_cost`: parallels, beat octaves, metric parallels);
  - a crossing; a beat a part sounds under the bass;
  - a missing third (any part may sound it, the raised one included: with no runner, the dominant's third is a part's);
  - an inner part's raised natural (the leading tone belongs to the top or the bass), a seventh in an inner part, or a
    false relation;
  - a leap beyond a fourth, the top's included;
  - a suspension whose resolution is already sounding in another part (the bass excepted: 9-8).
- **Hard:**
  - the hands' reach (`body_can_hold`);
  - an ERROR kind;
  - a `literal_repeat` in any part, checked by the checker's own `find_loops_in_notes`;
  - no part attacks one pitch three times running: a common tone is re-struck once, then tied.
- **The texture in the lines.**
  - Every part attacks at every strike: a struck chord (rule 1).
  - A common tone is re-struck once, then tied, the tie crossing the bar line.
  - The TOP passes where its next head is a third away: the head for the strike's first half, the scale step between for
    its second, in the slot's own key (the ladder of `key_pos_midi(slot.local_key)`).
- **Durezze: the suspension, in the top or an inner part.** At the FIRST strike of a slot, a part may HOLD its previous
  head when all of these hold:
  - that head is not a tone of the new chord;
  - a chord tone lies a scale step below it.
  The resolution then falls on that step below:
  - at the slot's next strike, whose head for that part is fixed to it;
  - or, where the strike is the whole slot (915/2's halves), one beat in.
  The held note is prepared (a chord tone before), dissonant at the strike, and resolves down by step (rule 4: 77/77).
- **The quota.** Suspensions are SOUGHT, never forced: a candidate set is ranked by cost first. Among equal costs, a set
  holding a suspension comes first, while that place is under its quota. The quota is the row's own count for the place
  a bar (top, inner) times the bars the strike has reached.
- **The search** ranks, backtracks only on a hard failure, and keeps a budget. Out of budget, it returns the cheapest
  complete plan found, never one with an ERROR.

**The seams.**
- **Opening → body:** the body's first strike ranks its heads against the opening's last ones:
  - the inner parts' last notes;
  - the bass's last note (the octave nearest);
  - the runner's planned last window's middle (the runner ends nearest it).
  The opening's last strikes are prepended to the cost lines, so a parallel across the seam is priced.
- **Body → approach:**
  - The approach's support takes the body's last bass and inner heads in the same way (`InnerRequest.before`, with
    `context` lines).
  - Its inner parts HOLD: their value is the strike, as in Bach's run bars.
  - Its runner's arch starts at the body top's last pitch (`SupportPlan.lead_from`).
  - The hands reserve the runner's ROOM, the row's median gap above the alto, with its floor (S6h.6 cause 3).

**The approach and the close.** The approach is T1's support span over the final prep's roots, in the home key, its
runner at the approach value. Then comes the engine's final, seated by `seat_close` from the LAST span's last notes,
whatever its kind, over the lowest bass any span sounded.

**Code.**
- New:
  - `planner/body_witnesses.py`, `planner/body_draw.py`;
  - `composition_model/sectional_body.py` (layout, journey);
  - `common/domain_chordal.py` (the plan);
  - `planner/chordal_strikes.py`, `chordal_heads.py`, `chordal_lines.py`, `chordal_search.py`;
  - `realizer/realize_chordal.py` (emits the plan inside a span);
  - the `FIGURE_FAMILY_CHORDAL` constant.
- Changed:
  - `sectional.py` (`body_bars`, `plan_spine`, the realizer row);
  - `sectional_plan.py` (the spans, split as it grows);
  - `sectional_close.py`;
  - `support_plan.py` (the opening-only tonic, `near`);
  - `support_inner*.py` (`before`, `context`, the key per span);
  - `support_beats.py` (`after`);
  - `formal_planner.py` (the sectional range);
  - `toccata.yaml`.
  Every module stays inside M008.

### 6h.4 What T2 does not address (named, not hidden)

- **The tail after the home close and the held V** (5/7). Heard alone, T2 ends on the tonic (2/7). The half close into
  the fugue is the seam, and the seam is T3's (S2.3).
- **Mixed values in a runner** (36/52 runs). The top's ornament in the body is the passing note only: no turns, and no
  32nd flourishes inside a chordal bar (910's 1/64s, 915/2's triplets).
- **Inner-part passing notes and bass suspensions** (11/77). The bass strikes roots and their octaves, with no inversion
  drawn.
- **Sequences** (2/7) and the recitative Adagio (914/3).
- **The runner's seam into the body** is ranked by a planned pitch (the window's middle), not the runner's actual last
  note, which is rendered later.
- **3/2** (915/1).
- **Suspensions over half-note strikes.** L006 caps a duration at a half note, so the tied note of a suspension (its
  preparation plus the held beat) holds at most a half; 915/2's row strikes in halves and never suspends.

### 6h.5 Prediction (five seeds at once: D/1004 `--affect Majestaet`, Dm/1002, Gm/1005, Cm/1000, Am/1008)

- **Length:** the sweep (3-4) + 4 + the row's `body_bars` (12-22) (+3 where appended) + the close. About 22-32 bars.
- **The sweep is unchanged** where its held harmonies are fixed. The opening's bars can move: the walk is longer.
- **The body:**
  - one region per key area, in the drawn row's order, each closing in its key;
  - the bar before each arrival a fifth up on the incoming V;
  - four parts struck together every strike (3-4 chords a bar on the quarter rows);
  - the top passing where a third;
  - suspensions in the top and the inner parts, each prepared, held, and resolved down by step, at or under the row's
    place rates (916: about 1 a bar in the top; 911: 0.15 a bar).
- **The texture,** read back by the study's own `bars` reading (`toccata_t2_study`'s `_texture` on the composed
  `.note`): the body's bars CHORDAL.
- **The approach:** 2 bars of the runner one value faster than the body (eighths into 16ths; quarters into eighths)
  over held inner parts. Then the close.
- **Checker errors 0** on every seed but Cm/1000, which carries the close's Picardy error (S6f.1).
- **Must NOT appear:**
  - `unwarranted_chromatic` (the areas are declared);
  - `literal_repeat`;
  - a D008 overlap;
  - a suspension resolving other than down by step;
  - a hand-reach failure;
  - a part attacking a pitch three times running.
- **Hard stops** (`way_of_working.md`): a surprise, a follow-on fault, a second compose of the same change.

### 6h.6 The build and the composes (2026-10-07)

**Built** as S6h.3 states it:
- **Plan:** `sectional_layout.py`, `sectional_body.py`, `sectional_sections.py`, `sectional_chordal.py`; the plan split
  out of `sectional_plan.py`.
- **The chordal planner:** `planner/chordal_strikes.py`, `chordal_heads.py`, `chordal_cost.py`, `chordal_lines.py`,
  `chordal_search.py`.
- **The rest:** the realizer `realizer/realize_chordal.py`, the draw `planner/body_draw.py` and
  `planner/body_witnesses.py`, and the seams in the T1 modules (`before`, `context`, `lead_from`, `landing`, `near`).
- **Tests:** `tests/toccata_body_test.py`, `tests/toccata_chordal_test.py`, each rule with its must-reject.

**Three causes found by composing, each fixed once:**
1. **A held note is a free escape.** D/1004's first compose held 27 suspensions in 15 bars against the row's 12. A held
   note dodges a parallel at no cost. *Fix:* a suspension past its part's quota costs one unit. The recompose held 12.
2. **A suspension across a key area's seam crosses a span's end.** That is R016's `span_boundary`, an ERROR: two on
   D/1004, b12-13. *Fix:* the request names the spans' seams, and no suspension is offered at one.
3. **The runner had no room.** D/1004's approach, and then Am/1008's opening, refused at the runner, with every head
   failing the hands' reach. The inner search reserved the runner's lowest note only. With a low bass, the right hand
   then held the tenor, the alto and that one note, and nothing above it was playable. *Fix:* every support span's
   hands reserve the runner's ROOM as well, the drawn row's MEDIAN gap above the alto (`InnerRequest.runner_room`,
   `planner.support_reserve.reserve`; since toccata_implement.md S4n the runner's ONE reserved note, never a second
   key beside its floor): Bach's usual place for his runner over the support. The cause recurred on
   two seeds and two span kinds, so it is fixed for all.

**A wall, recorded and not attempted again (`way_of_working.md`: one failed attempt at a wall).** Cm/1000, Dm/1002
and Gm/1005 refuse in the OPENING's inner parts. That is T1's step-walk wall (S6f.3-S6f.5):
- no tenor head is reachable by steps from the one before (Dm/1002 on the 910 row; Gm/1005 on the 911 row);
- or every step path restates the last slot (Cm/1000).
T2's longer walk drew new roots for the opening's bars, and these seeds met the wall there. S6f.5's re-strike was the
one attempt and was reverted, so the walk's tempo stays the open T1 design question named there. The piece is
refused, never patched.

**A limit, by law:** L006 caps a duration at a half note, so a suspension's tied note (its preparation plus the held
beat) is at most a half. 915/2's row strikes in halves and so never suspends (S6h.4).

**The prediction (S6h.5), checked on the two seeds that compose:**

| | D/1004 (`--affect Majestaet`) | Am/1008 |
|---|---|---|
| rows | opening 911, body 910 (D x4, F♯m x2, D x11), approach in 16ths | opening 910, body 916 (C x5, Am x13), approach in eighths |
| length | 27 bars | 27 bars |
| checker | 0 errors, 18 warnings | 0 errors, 12 warnings |
| suspensions | 12 (the row's quota) | 10 |
| chordal bars (`_texture` on the composed notes) | 15/15 body bars, 3-4 chords struck a bar | 16/16, 3-4 a bar |
| approach | 2 bars RUN | 2 bars RUN |

- **Held:**
  - every region is in its area's key (asserted);
  - suspensions resolve down by step (by construction, tested);
  - no `unwarranted_chromatic`, no `literal_repeat`, no D008 overlap;
  - no hand-reach failure inside the body. Both pieces' hand-reach warnings sit in the opening (b6) and the engine's
    close (D/1004 b26).
- **The body's warnings are costs the search paid:** parallel octaves and beat octaves between the top and an inner
  part or the bass, 3-5 a piece, and a chord whose fifth or third the parts leave out (`chord_not_stated`).

### 6h.7 Bob, graded, and the cause the two reads share (2026-10-07)

**D/1004 and Am/1008: no BLOCKER on either; both released.** They are rendered to
`d:\downloads\serenda\toccata_{D_1004,Am_1008}_t2` for his ear (the notes are byte-identical to those Bob read).
- *D/1004:* "competent, error-light music ... the middle is the problem".
- *Am/1008:* "competent but inert".

**Credited:**
- the opening runs, handed between the hands;
- bars 5-8's contrary motion;
- the prepared and resolved suspensions (D/1004 b11, 12, 18, 21; Am/1008's close);
- the approach's climb as the climax (D/1004 b24-25).

**The leading FLAW, on both seeds:** the chordal body stands still.
- The symptoms Bob names:
  - every harmony struck twice in all four parts;
  - the top re-striking its own note (D/1004 b13, 15, 23; Am/1008 b8, 13) or sawing a one-bar cell;
  - the inner parts never leading;
  - Am/1008 bar 23 = bar 12.
- **The cause is the design's reading of rule 1, not a parameter.** "Three or four chords struck a bar" was built as
  each harmony slot RE-STRUCK at the strike value: a quarter, so two strikes on one chord. Every part then attacks each
  strike, and the least-motion preference re-strikes the same heads. Bach's chordal bars strike as often, but his
  harmony changes 1.9-3.0 times a bar (rule 2). His inner parts move by step at the strikes (910 b27-30, 913 b4-7,
  916 b8-11 in the study's note dump), and his top ties across rather than re-striking.
- **The next design round** (one cause, so one change):
  - a strike re-strikes only the parts whose head MOVES; a part whose head stays TIES;
  - a re-strike of an unchanged head inside a slot costs one unit, as any rarity does;
  - this is measured first against Bach's share of re-struck heads inside one harmony, which is not yet read.
  It is not built here: the stage's composes are spent (`way_of_working.md`, the second recompose), and the two pieces
  go to his ear as they are.

**Single-seed FLAWs, logged, not chased (ruling c):**
- parallel octaves between the top and an inner part (D/1004 b15-16; Am/1008 b15-16, b20-21: the dominant's seventh
  doubled);
- tritone leaps in the top (Am/1008 b18-21);
- the augmented second into the F♯ minor arrival (D/1004 b13-14);
- a re-struck held key in the opening and the close (D/1004 b6, b26).

## 6i. T2 revised: a sequence of ideas, the parts moving one at a time (2026-10-07)

**His ear on the S6h renders:**
- *"far too much parallel rhythm in the adagio, plodding. a toccata should be bringing new ideas all the time,
  surprises"*;
- then the form: *"make an idea, develop it for maybe 10 bars. then a completely new idea. use memory to borrow snippets
  from previous ideas"*.

His sentence is the spec. Bob had graded the same stretch a FLAW (S6h.7).

### 6i.1 The study: what "parallel rhythm" is, measured

Reproduce: `tools\research\toccata_t2_study.py rhythm|figures --db <canonical.db>`, and `rhythm --note <piece.note> --bars lo-hi`
for a composed body. The readings, over each Adagio's body (after its opening bars, to its home close):

| | Bach, 7 Adagios | ours, S6h (D/1004, Am/1008) |
|---|---|---|
| TOGETHER: onsets where 3+ notes attack at once | **0.00-0.27** | **0.78-0.83** |
| ALONE: one note attacks while 2+ others hold | 0.28-0.62 | 0.16-0.19 |
| bars whose top-line rhythm differs from both bars before | 0.69-1.00 | 0.71-0.77 |
| texture changes across the body | 1-16 (in 5/7 every 2-4 bars) | 0 |
| who moves alone (top / inner / bass) | 24-77 / 3-36 / 8-51, all three in 7/7 | 13 / 0 / 1 |
| half bars with ONE place moving alone : with two | 11-31 : 3-14 | 12 : 0 |

**Rules, n/n:**
1. **Bach strikes a chord where the harmony changes, and between strikes ONE part moves while the others hold (7/7).**
   His "chordal" bars (S6h.1 rule 1, two or more struck onsets) are mostly lone moves: 0-27% of onsets struck. S6h read
   the struck count as re-strikes of one harmony, and that is the plod.
2. **The mover changes:** the top, an inner part and the bass all move alone in every Adagio (7/7).
3. **An idea persists.** A FIGURE is one half bar's lone mover, its rhythm and contour (`figures`). Three Adagios carry one
   figure through a stretch:
   - 913: one 16th figure fills 17 of its 30 figured half bars, b5-13;
   - 916: the off-beat syncope `1/8 3/8` fills 10 of 18, the durezze chain;
   - 914: a dotted figure fills 10.
   910 and 915 renew the figure nearly every half bar. So an idea held for a stretch is Bach's in 3/7, and his ruling
   picks it.

### 6i.2 The design (prediction and critique to follow)

**The body is a SEQUENCE OF IDEAS** (his ruling), over the same harmony, keys, phrases and close as S6h.3.

**What an idea is:** a FIGURE drawn whole from a mined vocabulary of Bach's lone-mover figures (`t2.yaml`, `figures`:
the toccata Adagios' body half bars in 4/4 with power-of-two onsets, each with its place, rhythm and semitone steps),
and a KIND:
- **FIGURE:** each half bar, one part plays the figure from its head into its next head. It is the figure's RHYTHM
  exactly and its CONTOUR as nearly as the step paths allow: the path among `scale_ways` whose step directions agree
  most with the figure's. The others hold. A dense figure (four or more notes in the top) is the RUN texture.
- **DUREZZE:** each half bar, one part SUSPENDS over the strike (S6h.3's rule, here sought at every strike rather than at
  the row's rate), the others hold. This is 916's syncope chain.

**Ideas a body:**
- `max(2, round(body bars / 10))` ideas, his "maybe 10 bars". Each boundary snaps to the key area's first bar within two
  bars of it, else stays.
- Each idea's figure is drawn on its own salt. A NEW idea differs completely from every one before it: another rhythm,
  another first mover, and the other kind where the ideas alternate.

**Development inside an idea** (never a literal restatement; `literal_repeat` stays hard):
- the harmony moves it, as a sequence does;
- the mover passes to another part every two bars (top, inner, bass, in the order of the row's own lone-mover shares,
  imitation by the parts);
- the contour inverts on every other bar.

**Memory** (his "borrow snippets from previous ideas"): inside every idea after the first, two half bars quote an earlier
idea's figure in the idea's current mover, the most recent idea first, then the first. They fall at the idea's third bar
and two bars before its end.

**The chordal plan, changed:**
- **One STRIKE per harmony slot.** All parts attack where the harmony changes (rule 1). S6h's re-strike at the row's
  strike value is retired, and with it `strikes_per_bar`'s reader.
- Each slot carries its ROLE from the idea plan: mover, figure, inverted, quoted.
- The search's heads are as S6h.3, with one more cost: a mover's next head its figure cannot reach by steps (the figure
  then holds, one unit). The lines realise the figure between heads.
- The bass may be the mover: its next bass is fixed (the strikes), so its figure is a walk.

**Unchanged:**
- T1's opening;
- S6h's key tour, phrases, suspension rule (prepared, resolving down a step, never across a span's seam, L006-legal);
- the approach run (T1's runner, where Bach's runs);
- the close.

### 6i.3 The critique (one round, one critic: two FATALs, seven MAJORs), folded

Where this section and 6i.2 differ, this one governs.

**F1: the figures were the miner's artefact.** The "lone mover" read kept a note only when it attacked alone. It
dropped the mover's notes that coincided with another attack, and it ranked places by the sounding stack. So 913's
commonest "figure" was a fragment Bach never wrote, and the parts around it do not hold. *Folded:*
- the vocabulary is now Bach's half bars taken WHOLE, as CELLS (`tools\research\toccata_t2_study.py cells`;
  `mine_toccata_adagios.py`, `cells` in `t2.yaml`);
- a cell holds the TOP line and the BASS line (each's onsets, and its semitone steps from its head through every note
  it attacks) and the onsets at which an INNER note attacks;
- the cells are kept where the top or the bass carries three or more notes, on the 16th grid, every step within an
  octave, and some part strikes at the half bar's start. A lone line is a run, not a cell.
- 67 cells, from the five chordal rows' bodies. The accompaniment's rhythm is Bach's own, by construction: it is the
  cell's.

The `cells` reading also settles rule 3: Bach keeps one cell's rhythm for 4-8 half bars at most (913 8, 914 7, 915/2
5, 911 4), then answers or changes it.

**F2: step paths erased the figure.** *Folded:* a line is realised by its EXACT intervals from its head, each semitone
step taken as the nearest diatonic interval of the slot's key. A 0 is a re-strike. The next head is ranked by how
nearly it continues the line: a head more than a third from the line's last note costs one.

**Majors, folded:**
- **The parts' rhythm is the cell's** (M3). Every part sounds its head at the half bar's start, the struck chord. Then:
  - the top and the bass play their cell lines;
  - the alto re-strikes at the cell's inner onsets;
  - the tenor holds.
  A strike is never longer than a half bar (L006). This replaces "one mover, the others hold".
- **DUREZZE is no idea kind** (M4, M5). The suspension stays S6h's: sought at its row's place rates and costed past
  them, in any part not carrying the cell's line in that half bar.
- **Out of budget, the search completes greedily** (M6): no backtracking, the cheapest choice that passes the hard
  checks. It refuses only where no choice passes them.
- **Range is hard for every line note** (an ERROR kind). A note reached or left by a skip that is no chord tone costs
  one, per note (M7, M11).
- **The answers** (M9). The cell plays on the idea's even half bars. Its ANSWER plays on the odd ones:
  - the top's line and the bass's swapped, imitation between the outer parts, as 913 hands its figure to the bass;
  - inverted on every other bar.
  - On the idea's last bar the cell is FRAGMENTED: each line cut to its first two notes, then held.
- **The bass's octave** (M10). At each strike the bass takes the root octave nearest its line's last note whose whole
  line stays in range. The bass line is planned before the search, from the strikes and the cells.
- **Dropped** (M11): the hard three-attack rule (Bach re-strikes 913's F four times) and the top's passing note (a
  second mover).
- **Memory** (M12): an earlier idea's WHOLE cell, its lines in their own parts, replaces the answer at two half bars of
  every later idea: its third bar and two bars before its end, the latest idea first, then the first.
- **New modules** (M008): `planner/cell_rows.py`, `planner/idea_plan.py`, `planner/chordal_bass.py`,
  `planner/chordal_figure.py`.

**What this does not address:**
- the inner parts' own lines (the alto only re-strikes; the tenor holds);
- mixed values beyond the cell's own;
- 32nd-grid and triplet cells (915's);
- 3/2.

**Prediction (the same five seeds, one compose):**
- **The opening, the approach and the close are as S6h's** where the walk's roots hold.
- **The body:** two ideas; each about half the body (the operator's ~10 bars).
- **The rhythm** (`rhythm --note`):
  - TOGETHER about 0.15-0.35 (Bach 0.00-0.27);
  - ALONE about 0.3-0.6;
  - new top rhythm a bar about 0.7-1.0;
  - the texture changes at the idea's seam and inside an idea (cell, answer).
- **Checker errors 0** where the opening composes; no `range`, no `literal_repeat`.
- **Must not appear:** a strike longer than a half bar; a part striking with all the others at more than the cell's
  own share of onsets.
- **Hard stops** (`way_of_working.md`).

### 6i.4 The build and the composes (2026-10-07)

**Built** as S6i.3 states it:
- **The vocabulary:** `planner/cell_rows.py`.
- **The ideas:** `planner/idea_plan.py`.
- **The parts:** a line realised by its exact intervals (`planner/chordal_figure.py`); the bass line planned first
  (`planner/chordal_bass.py`); the suspensions and choices (`planner/chordal_suspend.py`, split out of
  `chordal_heads.py`).
- **The search:** the half-bar strikes, the cell roles and the lines in the chordal planner.
- **Tests:** `tests/toccata_chordal_test.py`, `tests/toccata_body_test.py`.

**Found by composing, each fixed by its cause:**
1. **A suspension's preparation lost its first part:** the split overwrote the note instead of appending the re-struck
   preparation. Found by the test; the pieces composed with it were recomposed.
2. **The top's rhythm renewed in 0.46 of bars** (D/1004; Bach 0.69-1.00): the cell and its answer every bar is one bar
   rhythm restated. *Fix:* the development is a four-bar CYCLE (`idea_plan._cycle`) that reorders the cell, its answer,
   the inverted answer and the fragment, each bar anew.
3. **Crossings and unisons between a line and a held head** (16 on D/1004, and every hand-reach warning: two parts on
   one key). The heads were ordered against the strike, not the lines: the bass's cell line climbed into the tenor, the
   top's descended through the alto. *Fix:* an inner head not strictly between the bass line's highest note and the
   top line's lowest costs one (`chordal_cost._between_lines`).
4. **The opening refused on 6 of 8 seeds.** T2's longer walk drew new roots for the opening's last bars, and T1's
   walking tenor met bass moves it cannot step through (S6f.3). *Fix, T2's own, not the walk's:* the opening phrase
   ends on a HALF CLOSE, the final prep's V/V then V (910's HC at b23, 911's at b11). That is the harmony T1 built and
   verified its opening on, the V/V placed by the plan (`sectional_plan._secondaries`). Cm/1000, Dm/1002 and Gm/1005
   compose again. Am/1008, Gm/1006 (910 row) and Cm/1001 (911 row) still meet the wall in the opening, which is
   recorded and not attempted again (S6f.5).
5. **Dm/1003 refused in the body.** The answer handed 913's bass octave leaps (`0, 12, -12`) to the top, and the bass
   line kept them under a held chord: no head was playable. *Fixes:*
   - a bass line leaping a sixth or more is a bass idiom, so its answer stays in place, inverted (`CellRow.answered`);
   - where no choice at a strike passes the hard checks, that half bar falls back to its struck chord HELD, the bass
     too: the half bar's LAST-RANKED choice, a figure being a preference and the hands the law
     (`chordal_search.plan_chordal`).
   Dm/1003 then composes, but slowly (each fallback reruns the search).

**The prediction (S6i.3), checked on the bodies that compose** (`rhythm --note`):

| | TOGETHER | ALONE | new top rhythm | errors | warnings |
|---|---|---|---|---|---|
| Bach, 7 Adagios | 0.00-0.27 | 0.28-0.62 | 0.69-1.00 | -- | -- |
| S6h (D/1004, Am/1008) | 0.78-0.83 | 0.16-0.19 | 0.71-0.77 | 0 | 12-18 |
| D/1004 | 0.37 | 0.33 | 0.62 | 0 | 42 |
| Dm/1002 | 0.31 | 0.55 | 1.00 | 0 | 58 |
| Gm/1005 | 0.33 | 0.51 | 0.93 | 0 | 32 |
| Cm/1000 | 0.18 | 0.55 | 0.79 | 1 (the engine close's Picardy, S6f.1) | 51 |
| Dm/1003 | -- | -- | -- | 0 | 63 |

The parts now move one at a time at Bach's rates, and the top's rhythm renews as his does. The warnings rose with the
independence: exposed seconds against held notes, and crossings where a line passes a held head. They are costs, and
Bob grades them.

### 6i.5 Bob, graded, and the wrong-note rules (2026-10-07)

**Bob on the S6i pieces** (isolated reads):
- **Gm/1005: no BLOCKER, released.** FLAWs: the middle treads water; the top stammers (re-strikes its own note at the
  next head).
- **Dm/1002: BLOCKER, b18.** A wrong note: a cell's dissonance entered AND left by a skip, neither passing, neighbour
  nor suspension.
- **D/1004: BLOCKER, b12-13.** The bass line ended its half bar on the seventh G3 and left it by a tritone to C♯3.

**One cause under both BLOCKERs.** A cell line is realised by its EXACT intervals from a head (S6i.3, F2), over a
harmony the cell was not written on. Bach's skip lands on his chord; ours may land on a non-chord tone, and nothing
asked whether the line's last note could resolve into the next strike. S6f.2's ruling already governs this: beat
consonance and passing-tone treatment stay HARD (playability of the idiom, not a cost). So the fixes are hard, at the
source, in the three places a line is chosen:
1. **No wrong note inside a line** (`chordal_figure.unresolved`): a dissonance (no triad tone of its slot, the seventh
   included) both entered and left by a skip of a third or more refuses the head. Read by the top's options
   (`chordal_heads.options`) and the bass's octave (`chordal_bass.plan_bass`).
2. **A line's last note can resolve** (`chordal_figure.resolvable`): a dissonant last note needs a tone of the next
   slot's chord a step away. The top's head is then HELD to that step (`chordal_suspend._resolves`: the next head lies
   within a step of a dissonant last note).
3. **The bass lands** (`chordal_bass._lands`): a bass line ending on a dissonance must lie a step from the next
   strike's root; no octave that does keeps the root struck and held.

**The stammer is a cost** (`chordal_cost.head_cost`, the `moves` term): the top's next head ON its line's last note
costs one, as a head more than a third away does. A FLAW Bob named on two seeds (D/1004, Gm/1005), so a cause, and a
cost, never a veto (§ *Out of the rut*).

**Not addressed here:** the middle treading water and the inner parts' lack of lines (the alto re-strikes, the tenor
holds) -- a FLAW on 3/3 reads, the next design round.

### 6i.6 The recompose under E012, and Bob (2026-10-07)

**Composed at once** (one process a seed): D/1004 and C/1000 (`--affect Majestaet`), Dm/1002, Gm/1005. C/1000 is the
second major: seed 1000's opening composes (S6i.4 item 4), and in major it has no Picardy close (Cm/1000's inherited
error, S6f.1).

| | body | TOGETHER | ALONE | new top rhythm | errors | warnings | bass held | Bob |
|---|---|---|---|---|---|---|---|---|
| Bach, 7 Adagios | -- | 0.00-0.27 | 0.28-0.62 | 0.69-1.00 | -- | -- | -- | -- |
| C/1000 | b8-23 (913/3) | 0.18 | 0.61 | 0.93 | 0 | 47 | 4 | no BLOCKER |
| Gm/1005 | b8-23 (916/2) | 0.32 | 0.47 | 0.71 | 0 | 50 | 4 | no BLOCKER |
| Gm/1005, greedy fixed | b8-23 | 0.32 | 0.47 | 0.71 | 0 | 41 | 4 | no BLOCKER |
| Dm/1002 | b9-24 (916/2) | 0.31 | 0.56 | 1.00 | 0 | 52 | 0 | no BLOCKER |
| Dm/1002, greedy fixed | b9-24 | 0.32 | 0.55 | 1.00 | 0 | 59 | 0 | no BLOCKER |
| D/1004 | b9-23 (910/1) | 0.40 | 0.30 | 0.77 | 0 | 57 | 7 | **BLOCKER** b22-23 |

("bass held": strikes where no octave plays the bass's cell line, so it holds its root, `chordal_bass.plan_bass`.)

**Against the prediction (S6i.3):** errors 0 on all four; no `range`, no `literal_repeat`; the two BLOCKER kinds of
S6i.5 do not recur (Bob, Dm/1002: *"every dissonance moves on by step"*). D/1004's TOGETHER (0.40) is above the band:
its bass holds its root at 7 strikes and 5 half bars fall back to the held chord (S6i.4 item 5), and a held chord is
struck by every part. D/1004 is also slow, about 20 minutes, each fallback re-running the whole search
(`chordal_search.plan_chordal`). This is not a memory fault: the worker held 128 MB throughout, and the earlier pool
death beside other sessions was the machine's.

**D/1004's BLOCKER (b22 beat 4 to b23):** *"the top line slips beneath the pulsing second part"*. The top's inverted
answer dives from F♯5 to A4 under the alto's C♯5, then the cell from B4 rises through the alto's D5. The alto
re-strikes D5 at its inner onsets, so both parts strike D5 together for a bar, and the tune is swallowed. Bob grades
the same cause a FLAW at b18, 19, 22 and 26, and on the three other seeds (cause 3 below).

**The one attempt, and its result.** Past its budget the search took the FIRST ranked choice that passed the hard
checks, ranked by its own cost alone. So the checker's warnings never entered the choice, against S6i.3's own wording
(*"the cheapest choice that passes"*) and the best-ranked ruling. *Fix:* greedy keeps the cheapest by WHOLE cost of the
first `BRANCH` choices that pass (`chordal_search._priced`), and the trace names the strike it went greedy at and the
half bars held. *Prediction:* if D/1004 went greedy before b22, the crossing goes. *Result (`output\toccata\t2r`):*
- D/1004 never goes greedy, and is byte-identical.
- C/1000 never goes greedy, and is byte-identical.
- Dm/1002 goes greedy from strike 23 and moves 7.5% of its notes (warnings 52 to 59).
- Gm/1005 goes greedy from strike 15 and moves 9.9% (warnings 50 to 41).

The prediction is refuted for D/1004. The search CHOSE the crossing within its budget: one unit for a head off the
lines (`_between_lines`) weighed against an inner leap or a missing third. Re-weighting it is a knob (Hard stops). The
root is cause 3: the inner parts hold heads that the cell lines were never planned around. That wall is the next round's,
so D/1004 is recorded and NOT released. The greedy fix stays: it is the design's stated rule, and it moved Dm/1002 and
Gm/1005 by more than E011's 2%, so Bob read them again.

**Released and rendered** (`d:\downloads\serenda\toccata_<K>_<N>_t2i`, the `.note` byte-identical to the one read, from the greedy-fixed tree): C/1000 (`--affect Majestaet`), Dm/1002 and
Gm/1005. Bob's one open question on Dm/1002 is whether the render cuts a held note where another part strikes its key
(b17, b20-23). That is audio, outside his reading, so it is the operator's ear.

**Bob's FLAWs, grouped by cause:**
1. **The middle treads water** (3/3: C/1000 b8-23, Gm/1005 b8-23, Dm/1002 b17-24). The body's two ideas are not
   heard as two. *Cause, in `idea_plan._draw`:* an idea is NEW when its RHYTHM (top onsets, bass onsets) is no earlier
   idea's, and it prefers the OTHER figured line from the idea before. But every idea's cycle already plays its
   ANSWER, the lines swapped. So the second idea's draw prefers what is, to the ear, the first idea's answer:
   - Gm/1005: idea 2 is idea 1's cell with its lines swapped, onset for onset (911/1, `0 1/8 1/4 3/8`);
   - Dm/1002: the same four-eighth rhythm, moved from the bass to the top;
   - C/1000: five notes in the bass, then four in the top, both at the eighth.
   A new idea must be new under the answer too, and new in its surface rate. That is his spec (*"a completely new
   idea"*), so it is the next round's first item.
2. **The inner parts are filler** (3/3 reads): the alto re-strikes, the tenor holds (S6i.5), the next round.
3. **Two parts on one key** (4/4; D/1004's BLOCKER, a FLAW elsewhere): a line strikes the key a held part sounds -- the soprano onto the alto's note, the
   bass's octave hop onto the tenor's (`voice_unison`, `hand_reach`: warnings, priced). It shares item 2's cause: the
   inner parts hold heads the cell lines were never planned around.

Single-seed FLAWs logged, not chased: C/1000's opening arpeggio peaking on the leading note (b1); Gm/1005's dominant
let down into iv at b25-26 (the approach into the close); Dm/1002's chorale caving in at b6-7 (the opening).

## 6j. T2, the next round: ideas new in their rate, inner parts that walk (2026-10-07)

His word: *"yes commit, then start the next round"*, the round S6i.6 names: causes 1-3.

### 6j.1 The study

Reproduce: `tools\research\toccata_t2_study.py ideas|inner --db <canonical.db>`, and `ideas|inner --note <piece.note> --bars
lo-hi` for a composed body. The main checkout's `canonical.db` is older than the 915 fix, so this was read from
`serenda-wt\toccata\corpus\canonical.db` (S6h.1).

- **`ideas`:** runs of half bars whose FIGURED line (the busier of top and bass, three notes or more) keeps one rhythm,
  in whichever line, so an answer continues a run. Each run carries its note count and its SURFACE RATE (the figured
  line's fastest value).
- **`inner`:** each INNER attack (neither top nor bass at its onset), read as a move from the nearest inner note
  sounding just before it:
  - RE-STRIKE (the same pitch), STEP (one or two semitones) or LEAP;
  - half bars with an inner line (three or more inner attacks);
  - inner attacks on a pitch the top line attacks in the same half bar (KEY), and above the top line's lowest note
    there (OVER).

| | longest one-rhythm run (half bars) | rate changes between runs | inner: re-strike / step / leap | KEY | OVER |
|---|---|---|---|---|---|
| 910/1 | -- (none of 2+) | -- | 0.13 / 0.66 / 0.16 | 0.03 | 0.03 |
| 911/1 | 2 | 3/4 | 0.11 / 0.61 / 0.20 | 0.10 | 0.04 |
| 913/3 | 4 | 1/1 | 0.28 / 0.18 / 0.17 (0.37 new) | 0.18 | 0.25 |
| 914/3 | 7 | 0/4 (one rate; counts 5, 8, 8, 6, 6) | sparse (1.1 a half bar) | 0.12 | 0.49 |
| 915/2 | 5 | 1/2 | 0.15 / 0.41 / 0.18 | 0.21 | 0.12 |
| 916/2 | 2 | 2/2 | 0.02 / 0.66 / 0.25 | 0.01 | 0.01 |
| ours, C/1000 | 5 | 1/4 | **0.74** / 0.15 / 0.09 | 0.02 | 0.00 |
| ours, Dm/1002 | 7 | 2/4 | **0.63** / 0.18 / 0.17 | 0.13 | 0.00 |
| ours, Gm/1005 | **12** | 0/3 | **0.44** / 0.29 / 0.25 | 0.00 | 0.00 |
| ours, D/1004 | 5 | 0/5 | **0.47** / 0.37 / 0.14 | 0.14 | 0.00 |

The vocabulary (`t2.yaml`, 67 cells) holds two rates: 32 cells at the eighth, 35 at the sixteenth.

**Rules, n/n:**
1. **Bach's inner parts STEP** (the chordal rows 910, 911, 916: step 0.61-0.66, re-strike 0.02-0.13, 3/3). Ours
   re-strike: 0.44-0.74 of inner attacks. That is the alto pulsing a held key (S6i.3: *"the alto re-strikes at the
   cell's inner onsets"*).
2. **An inner note on a top-line key is Bach's too** (KEY 0.01-0.21 in 7/7; ours 0.00-0.14). So cause 3 is not that the
   keys meet. It is that ours meet by HAMMERING: a re-struck alto holds the key for a whole half bar while the top
   passes through it (D/1004 b23: D5 struck four times). A stepping inner part meets the top for an eighth.
3. **Bach's surface rate changes from one figured stretch to the next in 7/13** (5/7 Adagios hold two rates or more:
   911 eighths, sixteenths, 32nds; 913 eighths then sixteenths; 916 eighths, sixteenths, eighths), and the note count
   in 9/13. One of the two changes in 10/13. Ours keep the eighth across both ideas in 3/4 bodies.
4. **Bach holds one figured rhythm 2-7 half bars at most** (n/n where a run exists). Ours hold one for up to 12: the
   cycle's cell, answer and inverted answer share their onsets (the answer swaps the LINES, not the rhythm).

### 6j.2 The design

**Ideas** (`planner/idea_plan.py`, `planner/cell_rows.py`), rules 3-4:
- An idea is a cell and its RATE (the figured line's fastest value, `CellRow.rate`).
- **A NEW idea:**
  - its figured line's onsets are no earlier idea's, in EITHER line: new under the answer;
  - its RATE differs from the idea before's, where the vocabulary allows (two rates: always).
  - This replaces "the other figured line from the idea before", which the answer already plays.
- **Development: a VARIANT.** Each idea draws a second cell on its own salt, at the idea's rate and with other figured
  onsets: 914's one rate in counts 5, 8 and 6. The four-bar cycle becomes:
  - cell and answer;
  - inverted answer and cell;
  - variant and the variant's answer;
  - fragment and inverted answer.
  This bounds one rhythm to 5 half bars (rule 4), against 7 in a cycle now. The idea's last bar (fragments) and the
  memory quotes are unchanged.

**Inner parts walk** (`planner/chordal_lines.py`, `planner/chordal_suspend.py`, `planner/chordal_heads.py`), rules
1-2:
- **The WALKER.** In each half bar ONE inner part plays the cell's inner onsets: the alto on even half bars, the
  tenor on odd. The other inner part holds. Bach's inner parts are not separable in the corpus (S8: actuators are not
  voices), so which part walks is not measured. Alternation gives each inner part a line (Bob: *"tracks 1 and 2 never
  lead"*).
- **The walk** is a LINE from the walker's head, realised like any cell line (`chordal_figure.line_notes`). It takes
  one step (a diatonic second) at each inner onset, in one of three shapes:
  - UP;
  - DOWN;
  - NEIGHBOUR: away and back, alternately.

  The shape is a CHOICE at the strike, ranked by its cost, with the checker's warnings among them. So a walk that would
  pass through the top line's key, or cross it, ranks below one that keeps clear, never vetoed (§ *Out of the rut*).
- **The walk's hard rules** are the top line's (S6i.5):
  - no wrong note: steps never trip `unresolved`;
  - a dissonant LAST note must be `resolvable`, and the walker's next head is then held to a step from it (the top's
    `_resolves`, made general to the part that walked);
  - range, an ERROR, stays hard.
- **A walker is not `free`.** It suspends only in a half bar where it does not walk. The holding inner part may suspend
  as now.
- **Costs unchanged.** The next head continuing the walk is the existing inner `moves` cost: its previous pitch is the
  walk's last note.

**Unchanged:**
- T1's opening;
- the key tour, the bass line, the top's line and its rules;
- the suspension rule;
- the approach and the close;
- the search: greedy by whole cost past its budget (S6i.6).

### 6j.3 What this does not address (named, not hidden)

- Which inner part walks is an alternation, not a measurement.
- The walk is stepwise only: Bach's inner leaps (0.16-0.25) are left to the heads.
- 32nd-grid and triplet cells (915's 1/48), and 3/2.
- D/1004's held fallbacks (5 half bars) and its slowness: a fallback re-runs the whole search.

### 6j.4 Prediction (the same four, one compose: C/1000, D/1004 `--affect Majestaet`; Dm/1002, Gm/1005)

- **Inner moves** (`inner --note`): re-strike at most 0.20 (now 0.44-0.74), step at least 0.50 (Bach 0.61-0.66).
- **Ideas** (`ideas --note`):
  - every body's two ideas at different rates (1/8 and 1/16);
  - the longest one-rhythm run at most 7 half bars (Gm/1005 now 12);
  - a rate change between runs in at least a third of transitions (Bach 7/13).
- **The rhythm** (`rhythm --note`): TOGETHER and ALONE stay in S6i.4's bands; new top rhythm at least 0.7.
- **Checker errors 0.** Warnings may rise or fall (a walking part meets more neighbours than a held one); they are
  priced, and Bob grades what is heard.
- **D/1004 b22-23:** the alto no longer hammers D5. Whether the top still dips under a walker is the search's ranking,
  so this is not promised.
- **Must not appear:**
  - an inner note entered and left by skip as a dissonance;
  - a held note across a span seam;
  - a strike longer than a half bar.
- **Hard stops** (`way_of_working.md`).

### 6j.5 The critique (one round, one critic: two FATALs, six MAJORs), folded

Where this section and 6j.2-6j.4 differ, this one governs.

**The new readings it asked for** (`inner` now splits AT the strike from BETWEEN strikes, and reads each half bar's
INNER LINE: one inner attack an onset, chained by pitch, `_inner_line`):

| | between strikes: re-strike / step / leap | at the strike: re-strike | inner line between strikes: steps 0 / 1-2 / 3-4 / 5+ | span (median) |
|---|---|---|---|---|
| 910/1 | 0.08 / 0.44 / 0.12 | 0.04 | 0.05 / 0.65 / 0.14 / 0.17 | 4 |
| 911/1 | 0.09 / 0.41 / 0.17 | 0.02 | 0.14 / 0.49 / 0.09 / 0.29 | 5 |
| 916/2 | 0.02 / 0.38 / 0.21 | 0.01 | 0.06 / 0.56 / 0.21 / 0.17 | 4 |
| 913/3 | 0.05 / 0.02 / 0.14 | 0.23 | 0.43 / 0.15 / 0.28 / 0.13 | 1 |
| ours (4 bodies) | 0.31-0.65 / 0.00-0.12 / 0.00-0.02 | 0.09-0.18 | **0.71-0.99** / 0.00-0.12 / 0.00-0.15 / 0.00-0.07 | 0 |

The cell vocabulary's rate read over ALL its onsets (the critique's M4: the inner onsets count) is 19 cells at the
eighth and 48 at the sixteenth: still two rates.

**F1 (cause 3 was re-defined, not fixed).** KEY counts a pitch the top attacks anywhere in the half bar, not two notes
sounding at once, so it cannot see the fault. D/1004's BLOCKER is a CROSSING: the top's line dives under an inner part
the ranking never compared with it. `_between_lines` and `crossed` read inner HEADS only, and only `_price` saw the
lines, after the ranking had chosen which six to price. *Folded:*
- `_between_lines` reads the inner LINES: the walker's every note and the holder's head. Each costs one where it lies
  at or above the top line's lowest note in the half bar, or at or below the bass line's highest. A crossing is a
  WARNING kind, so this stays a cost.
- It is now in `head_cost`, so the RANKING sees a crossing before the six are priced.
- *Prediction:* D/1004 b22-23's crossing goes. Refuted if the top still sounds under an inner part there.

**F2 (alternation tied unprepared dissonances).** *Folded:*
- **A suspension is PREPARED:** `suspension_option` holds `prev` only where it is a triad tone of slot k-1. This also
  closes the latent case in the top, a `free` top after a line that ended on a dissonance.
- **WHICH inner part walks is a CHOICE** carried in `Step` (`walker`), ranked. The same walker as the half bar before
  costs one (*"every part gets its turn"*, Bob). Either inner part may then hold and suspend while the other walks.
  This replaces 6j.2's unmeasured alternation.
- *Prediction:* each seed's suspensions within ±2 of S6i.6's.

**M1 (the ranking cannot see a walk).** *Folded:*
- **Filtered before the ranking** in `head_sets`:
  - the walk stays inside its part's range (`ChordalRequest.inner_ranges`, new);
  - it holds no wrong note (`unresolved`);
  - its last note is `resolvable`;
  - the walker's next head is held to a step from a dissonant last note (`_resolves`, general to the part that walked).
- **Costed in `head_cost`:** the walk's own line price (a skip onto a non-chord tone, `line_notes`) and F1's
  line-aware crossing.
- There are no three shapes, so a head set branches only by its walker (2), never 3 ways.

**M2 (the shapes were invented).** *Folded:* the walk is BACH'S inner line, mined, not a shape.
- `t2.yaml`'s cells carry `inner_steps` (the inner line's steps, one an inner onset; `mine_toccata_adagios.py`
  re-run).
- The walker realises them by their exact intervals from its head (`line_notes`), as the top and the bass are.
- The answer keeps the inner line in place (only the outer lines swap). The inverted answer negates its steps, and
  the fragment cuts it to its first two notes.
- Re-mined: the rows are unchanged; 4 cells whose inner line leaps past an octave drop out, leaving 63.
- The vocabulary's inner steps after the downbeat (weighted): 0 in 0.13, 1-2 in 0.46, 3-4 in 0.13, 5+ in 0.28.

**M3 (rule 1 conflated two readings).** *Folded:* the prediction reads BETWEEN strikes, the walker's notes. The
at-strike re-strike (common tones kept by `_ranked`'s least-motion tie-break) is not this round's: predicted
unchanged.

**M4 (the rate excluded the inner onsets).** *Folded:* `CellRow.rate` is the fastest inter-onset value over ALL the
cell's onsets: top, bass and inner.

**M5 (filler is half answered).** *Named:* the walker moves but never carries the figure. Bob may still say *"tracks 1
and 2 never lead"*, and that is not a refutation. Handing an inner part the figure is a later round.

**M6, the minors, folded:**
- **The variant takes cycle bar 1**: (cell, answer), (variant, the variant's answer), (inverted answer, cell),
  (fragment, inverted answer). The quote at bar 2's second half then replaces a `cell`, never the variant.
- **The variant is new** against its own idea's cell and every earlier idea's.
- **The walk's onsets exclude 0**: the head is the walker's note at the strike.
- **Inner ranges** are in the request, filtered before the ranking.
- **Exactly two inner parts** is asserted (`ChordalRequest`), and `ALTO` gives way to `walker`.
- **The rate changing at every idea boundary** is the ruling's pick (*"a completely new idea"*), not Bach's ratio (his
  7/13).
- **Rule 4 against S6i.3's numbers:** S6i.3 counted a repeat in the top OR the bass (913: 8). 6j counts the FIGURED line
  in either part (913: 4). Both are kept, each named by its reading.

**The prediction, per seed (governs over 6j.4):**

| | construction checks (must hold) | the claims (refutable) |
|---|---|---|
| all four | errors 0; two ideas at different rates; longest one-rhythm run ≤5 half bars; no `unresolved` inner note; no tie across a seam | between-strike inner steps: 0 ≤0.20, 1-2 ≥0.40 (Bach 0.05-0.14 / 0.49-0.65); at-strike re-strike unchanged (±0.05) |
| C/1000 | -- | Bob: the middle no longer *"treads water"*; the alto's *"drumming"* (b15-23) gone |
| Dm/1002 | -- | Bob: the b17-24 *"treadmill"* gone; no soprano on the alto's held key (b17, b20-23) |
| Gm/1005 | the second idea new under the answer (no swapped cell) | Bob: no 12-half-bar plateau; the tenor no longer *"crowds the bass"* through held keys |
| D/1004 | -- | b22-23: the top no longer under the alto (F1); released if no other BLOCKER |

- **Counts:** fallbacks (half bars held) and `greedy_from` traced per seed; D/1004's 5 fallbacks may fall, since a
  walker that cannot walk holds as now.
- **Runtime:** each head set branches by walker (×2), so up to twice S6i.6's.
- **Warnings:** may rise (a walking part meets more neighbours); they are priced.
- **Bob may still say the inner parts never lead** (M5).

### 6j.6 Stopped by his ear (2026-10-07)

Two of the four S6j seeds composed (C/1000, Dm/1002: 0 errors, warnings 47 to 24 and 59 to 27). Then he stopped the
round. His ear on the `_t2i` renders (S6i.6), the pieces S6j only refines:
- *"nice dirges but poor toccatas, plodding after the intro. toccatas are for showing off. no really new ideas. rhythm
  should speed up and slow down at each idea (a slow for a few bars, faster for a few, a few sudden unexpected heavy
  chords, a light sprint, and so on)"*;
- *"the most important thing is variety"*;
- *"in a toccata, anything goes, let rip"*;
- *"some sections should be ferociously difficult to play"*.

S6j's build is kept: it becomes S6k's two chordal kinds. Its measured miss is recorded: between strikes the inner line
repeats a note 0.47-0.50 of the time against the predicted ≤0.20, because the cells actually drawn carry Bach's own
re-strikes (911/1's inner `[0, 0]`, 916/2's `[0]`), and suspension preparations add a few.

## 6k. T2 shows off: the body as a chain of short ideas, each a new speed and texture (2026-10-07)

His rulings above are the spec. Variety first; difficulty welcome; the floor is the checker's ERRORs and playability
(§ *Out of the rut*), nothing else.

### 6k.1 The study: what changes, and how often

Reproduce: `tools\research\toccata_t2_study.py textures --db <canonical.db>` (every non-fugue section of S2.2 and 903's
Fantasia, cut at metre changes), and `textures --note <piece.note> --bars lo-hi` for ours.

**The reading.** Each bar is assigned a TEXTURE:
- HEAVY: a strike of 5+ notes in a bar of 6 strikes or fewer;
- SPRINT: 8+ strikes over fewer than 2.5 notes sounding, a line alone;
- RUN: the same over a support;
- CHORDAL: two strikes of 3+;
- SLOW: anything else.

Each bar also gets a RATE: the commonest gap between its strikes (attacks within a 64th merge, so a rolled chord in a
played file is one strike). A RUN of bars is a stretch of one texture at one rate.

| | runs / bars | median run (bars) | rate changes between runs | rates heard |
|---|---|---|---|---|
| 910/1 Adagio | 16 / 22 | 1 | 14/15 | 1/4, 1/8, 1/16, 1/32, 1/64 |
| 911/1 Adagio | 14 / 29 | 2 | 10/13 | 1/8, 1/16, 1/32 |
| 915/1 Adagio | 12 / 13 | 1 | 10/11 | 1/8, 1/16, 1/32 |
| 916/2 Adagio | 12 / 24 | 1 | 10/11 | 1/8, 1/16 |
| 916/1 concerto | 22 / 56 | 1 | 12/21 | 1/8, 1/16, 1/32, 1 |
| 903/1 Fantasia | 26 / 80 | 2 | 20/25 | 1/16, 3/64, 1/32, 1/64 |
| 913/3 Adagio | 6 / 25 | 1 | 1/5 | 1/16, 1/32 (one 18-bar RUN) |
| ours, C/1000 (`_t2i`) | 5 / 27 | 4 | 3/4 | 1/32 (the sweep), then 1/16, 1/8 |
| ours, Gm/1005 (`_t2i`) | 13 / 27 | 1 | 6/12 | 1/32, then 1/8, 1/16 |

**Rules, n/n:**
1. **Bach changes speed from one stretch to the next almost every time:** 10/11 to 14/15 in the free Adagios (910,
   911, 915/1, 916/2), 20/25 in 903. 913/3 is the exception (one 18-bar run).
2. **A stretch lasts 1-2 bars (median), 6/7.**
3. **Four or five speeds per section,** from the quarter to the 64th. A flourish of one bar at 1/32 or 1/64 between
   slower bars is 910's and 911's.
4. **HEAVY chords are rare in his toccata sections** (one bar, 915/2's end). 903's chords are rolled, read as runs in
   a played file. His "sudden heavy chords" is the operator's ask; the study gives no vocabulary for it, so it is
   stage 2's design.

Ours plods because the body is ONE texture: C/1000 holds 13 bars at the sixteenth, and the rate never leaves the eighth
and sixteenth.

### 6k.2 The design (stage 1: the kinds the engine already plays)

**The body is a CHAIN OF IDEAS** after T1's opening, up to the approach and the close:
- Each idea is 1-3 bars (rule 2; his *"a few bars"*), cut inside the key areas: an idea never crosses an area's seam.
- Each idea is a KIND at its own SPEED.
- Five kinds, each played by a span family that exists:

| kind | family | speed | what it is |
|---|---|---|---|
| SLOW | CHORDAL (S6i, S6j) | cells at the 1/8 rate | chords, one part moving at a time, inner parts walking |
| FIGURE | CHORDAL | cells at the 1/16 rate | the same, busier |
| RUN | STRUCK_SUPPORT (T1, the approach's) | runner in 16ths | a line over struck chords |
| RACE | STRUCK_SUPPORT | runner in 32nds | the ferocious one: 32 notes a bar over the chords |
| SPRINT | SWEEP (T1's free line) | 32nds, 2+ bars | a line alone across the keyboard, landing in the next idea's bass |

**The draw** (on its own salt, A005):
- the next idea's kind differs from the last two kinds (variety);
- its speed differs from the last idea's (rule 1);
- lengths are drawn from 1-3 bars; a SPRINT takes 2+ (a sweep holds two harmonies or more);
- the kinds are weighted equal: no corpus share is the target (*"anything goes"*).

**The parts chain:** each idea's plan starts where the one before ends.
- The chordal plans read `before` and `context` from the idea before.
- The support plans read `near` and `before`/`context`, as the approach reads the body's end.
- A SPRINT's landing target is the next idea's first bass, as the opening's sweep lands on the support's.

**Unchanged:**
- T1's opening;
- the key tour (areas, journey, roots) and the harmony;
- the approach and the close;
- every hard rule of S6i.5, S6j.5 and the support's own.

### 6k.3 Stage 2 (named, not built here)

- **HEAVY:** sudden thick chords, both hands, 5-7 notes, struck with rests or held, on a surprising harmony.
- **Two-hand ferocity:** both hands running in 32nds, in tenths or contrary motion.
- **The 903 recitative:** a declamatory line with rests over sparse chords, chromatic harmony.

### 6k.4 Prediction (stage 1; C/1000, D/1004 `--affect Majestaet`; Dm/1002, Gm/1005)

- **`textures --note` on the body:**
  - runs of median 1-2 bars;
  - rate changes between runs ≥0.8;
  - 3+ speeds per body (1/8, 1/16, 1/32);
  - no run longer than 3 bars, a SPRINT's excepted.
- **Checker errors 0.** Warnings may rise: more seams between plans.
- **Bob:** no BLOCKER expected from the kinds themselves, each released before in its own place. The new risk is the
  SEAMS between ideas (a part jumping where one plan hands to the next); a seam fault Bob names is a BLOCKER to fix by
  its cause.
- **Hard stops** (`way_of_working.md`).

### 6k.5 The critique (one FATAL, eight MAJORs), his devices and rulings, and the design that governs

**The critique** read 6k.2's chain of SPANS (sweeps, struck supports and chordal plans handing over mid-body):
- **F1 (FATAL):** a mid-body SPRINT cannot land. The sweep's landing note must lie on its ladder a semitone under the
  next idea's first bass, which only the opening's fixed V-then-I roots guarantee; a support after it strikes the HOME
  tonic.
- **M1:** stage 1 plays nothing the piece has not played.
- **M2:** a 32nd runner over a support circles inside a sixth, and its search refuses past its budget.
- **M3:** ideas of 1-3 bars collapse into fragments.
- **M4:** seams into a sprint leave dissonances hanging.
- **M5:** the approach reads the body as a `ChordalPlan`.
- **M6:** his "borrow snippets" was dropped.
- **M7:** a sprint cannot be taken whole.
- **M8:** the prediction did not discriminate: Gm/1005 `_t2i` already passes most of it.

Each is the span chain's own cost. *Folded by changing the architecture:* every kind is played INSIDE the one chordal
plan, as a half bar's cell, so there are no seams, no mid-body landings, and the approach and the search stay as built.

**His devices** (2026-10-07: *"cross-rhythm, metric displacement, written-out broadening, phrase extension and
elision, dotted rhythms and notes inégales, Lombard rhythm"*) and **his rulings** the same day:
- **No tempo change.** *"just shorter notes instead of changing tempo?"*: Bach changes tempo only between sections,
  and inside one he writes speed out in note values (910's Adagio, five values).
- **No 64ths:** 32nds are the limit.
- **The dotted 16th (3/32):** *"hold off on 3/32 for now"*. It stays out of `VALID_DURATIONS`: admitted globally it
  would move other genres (invention diminutions, breath releases, tie splits), and nothing in the toccata writes one.
- **His figure:** *"bach often uses 1/16,1/32,1/32,1/16"*: SPLIT below.
- **Next stage, not this one:** *"or faster tempo and play the intro with longer notes"*. Double the one tempo and
  augment T1's opening, so the opening sounds as now and the body runs twice as fast.

**The vocabulary**, re-mined on the 32nd grid: 83 cells. By the speed the ear hears (the figured line's COMMONEST gap):
- 49 occurrences at the eighth;
- 28 at the sixteenth;
- 8 at the 32nd (910/1 and 911/1, top 3, bass 5).

**The design (governs over 6k.2):**
- **A chain of ideas, 1-3 bars each,** cut inside the key areas (`planner/idea_plan.py`, bounds drawn on its salt).
- **Five KINDS,** each a way of filling a half bar's cell (`CellRow.speed`: the figured line's commonest gap):

| kind | cells | speed |
|---|---|---|
| SLOW | cells at the eighth | 1/8 |
| FIGURE | cells at the sixteenth | 1/16 |
| RUN | Bach's 32nd cells, one line running | 1/32 |
| RACE | a 32nd cell with the OTHER line running too, its steps negated: both hands at once, in contrary motion (the ferocious kind) | 1/32 |
| HEAVY | every part struck on each beat, a block of chords (`_held`'s parts, re-struck at the quarter): his *"sudden heavy chords"*, at the quarter (910's slowest) | 1/4 |

- **The chain's draw:**
  - each idea's SPEED differs from the one before (6k.1 rule 1);
  - its kind is none of the last two;
  - the kinds weigh equal;
  - a kind's RETURN replays its first idea's cell (his *"borrow snippets"*, M6).
- **The DEVICE,** one per idea, drawn and never the previous idea's. It transforms the figured line's rhythm, keeping
  its pitches (`planner/rhythm_devices.py`):

| device | transform |
|---|---|
| PLAIN | as Bach wrote it |
| DOTTED (inégales) | each pair of eighths → 3/16 + 1/16 |
| LOMBARD | each pair of eighths → 1/16 + 3/16 |
| SPLIT (his 1/16, 1/32, 1/32, 1/16) | in a line of 16ths, every other 16th split into two 32nds, the second a step toward the next note |
| DISPLACED | every attack after the first a value later: the line straddles the beat |
| CROSSED (3 against 2) | an eighth line re-timed 3/16, 3/16, 1/8: groups of three across the beat |
| BROADENED | in the idea's last half bar, every value doubled: a written-out ritardando |

No device writes a 3/32 (his hold, above).

  A device applies only where every resulting value is valid and on the 32nd grid, never by snapping. Elsewhere that
  idea draws another device; PLAIN is always valid. Phrase extension and elision are the chain's own: an idea's length
  is drawn 1-3 bars, and BROADENED extends its close.
- **A short idea's cycle** (M3): cell and answer; variant and its answer; inverted answer and cell. Only the idea's
  last half bar fragments.

**Prediction (C/1000, D/1004 `--affect Majestaet`; Dm/1002, Gm/1005):**
- **Construction:** every seed composes; checker errors 0; each idea's kind, speed and device traced.
- **The claim that discriminates** (`textures --note`, over the body): rate changes between runs ≥0.8. Gm/1005
  `_t2i` has 0.50 and C/1000 0.75, against Bach's 0.80-0.93.
- **Speeds per body:** 1/4, 1/8, 1/16 and 1/32 all present in 4/4 seeds.
- **Bob:** RACE may draw *"unplayable"*; two hands at the 32nd in contrary motion is the operator's ask. The hard floor
  is the hand-reach check. HEAVY may draw *"static"* or *"block chords"*: TASTE, his ruling.
- **Ear-gated** (Bob cannot read it): whether it shows off. Delivered to him.

### 6k.6 The first compose, Bob, his ear, and the detached chord (2026-10-07)

**Composed** (`output\toccata\t2s6k`). C/1000 and Gm/1005 were still searching at 40 minutes and were stopped when his
ear arrived.

| | errors | warnings (S6i.6) | runs / body bars | rate changes | speeds | Bob |
|---|---|---|---|---|---|---|
| D/1004 | 0 | 31 (57) | 9 / 15 | 7/8 | 1/4, 1/8, 1/16, 1/32 | no BLOCKER (S6i.6's b22-23 BLOCKER gone) |
| Dm/1002 | 0 | 30 (59) | 14 / 16 | 13/13 | 1/4, 1/8, 1/16, 1/32 | no BLOCKER |

The prediction's discriminating claim held: rate changes ≥0.8, Bach 0.80-0.93.

**Bob's FLAWs, by cause:**
- *"stop-start patchwork ... chug, twiddle, chug"* (D/1004) and *"keeps tripping over its own chords"* (Dm/1002): the
  HEAVY idea, every chord struck twice in quarters for 2-3 bars.
- A 32nd figure re-striking its top note (D/1004 b15-18): 910/1's RUN cell, as mined.
- RACE's mirror axis between A and B♭ grinding in Dm/1002 b10: contrary motion about a semitone axis.

**His ear on D/1004 `_t2k`:** *"no the heavy chords in toccata_D_1004_t2k should be lighter, less plodding"*.

**Fixed by its cause:** HEAVY was a block of sustained quarter chords. It is now DETACHED (`CellRow.detached`):
- the upper parts strike on each beat, sound an eighth and fall silent while the bass sustains
  (`chordal_lines.part_line`);
- a HEAVY idea lasts one bar at most (`idea_plan._HEAVY_BARS`);
- nothing is tied out of a detached half bar (`chordal_suspend.free`).

**The dotted 16th leaked.** The 32nd-grid vocabulary carried Bach's own 3/32 notes: D/1004 sounded 15 in the
`t2s6k2` compose, stopped before Bob. The two delivered `_t2k` pieces had none. *Fixed at the source:* the miner
refuses a cell with a dotted 16th in any line (`mine_toccata_adagios._dotted_sixteenth`). That leaves 79 cells, 4 of
them 32nd runs, and `toccata_body_test` holds the vocabulary to it.

**Recomposed, all four at once** (`output\toccata\t2s6k3`, composed and rendered in one pass):
- **D/1004:** 0 errors, 51 warnings, rate changes 9/9, no dotted 16th. Bob: no BLOCKER. His recurring FLAW is the inner
  parts striking a key another part holds and crossing, the cause S6i.6 named.
- **His ear:** *"toccata_D_1004_t2k approved"*. It is the taste baseline for the body.

## 6l. The 903 recitative: a sixth kind (2026-10-07; his *"commit it, then do the 903 recitative"*)

### 6l.1 The study

Reproduce: `tools\research\toccata_t2_study.py recit --db <canonical.db>`.

The file is a played realisation: one stream, its key read C major from the MIDI (it is D minor), chords ROLLED, 17%
of the Recitativ's onsets off the 32nd grid. It is read on the 32nd grid (`recitative`), so a rolled chord strikes as
one. The Recitativ is bars 49-62 and 69-75; bars 63-68 are its 32nd arpeggios, another texture.

Over its 351 strikes:
- **A lone line:** 232 single notes (0.66), 68 dyads (0.19), 41 chords of 3-4 notes, and 10 of 5-8 notes (one every
  two bars). The thick chords are the "sudden heavy chords" of his ask.
- **The line's moves:** steps 209 (0.60), thirds 73, leaps 36, jumps beyond an octave 12.
- **Renewal:** 40 distinct rhythms in 51 figured half bars. The declamation hardly repeats.

### 6l.2 The design

**RECIT, a sixth kind** (`planner/idea_kinds.py`):
- Its vocabulary is 903/1's own Recitativ half bars (`recit_cells` in `t2.yaml`), kept by the Adagio cells' filters:
  the 32nd grid, steps within an octave, never a dotted 16th.
- The played file releases the chords Bach HOLDS under the line, so a lone declamation is read as the line over its
  held chord: the bass holds the half bar (`mine_toccata_adagios._over_held`).
- That leaves 15 cells (the dotted-16th hold and the octave cap take the rest).

**In the chain:**
- Its speed is FREE, unlike every measured speed, so it may follow any kind but itself.
- It draws a FRESH cell every half bar, never the same twice running, with no cycle and no fragment
  (`idea_plan._sequence`).
- A return replays its first half bars (memory).
- Devices apply as to every kind.

**Not here:** the rolled chord as a written arpeggio, and the Recitativ's chromatic harmony. The harmony stays the
key walk's.

### 6l.3 Prediction (the same four seeds)

- RECIT appears in most bodies; its half bars change rhythm every half bar.
- Errors 0. Rate changes ≥0.8 hold.
- **Bob:** the recitative half bars read as a declamation over held chords. Their leaps are capped at the octave, and
  wrong notes are hard (S6i.5). A dissonance the declamation leaves by leap is refused at the search, as in every
  kind.

### 6l.4 Bob on S6k3 and S6l, and the walker's doubling (2026-10-07)

**S6k3** (`output\toccata\t2s6k3`, the committed S6k):
- **C/1000: BLOCKER, b12.** A B♭ struck in two parts against a held A over F slides to B♮ instead of falling to A.
  *"track 2 is just track 0's skeleton doubled"*: four consecutive octave pairs.
- **Dm/1002:** no BLOCKER; released (`_t2k`). His FLAW: *"a mosaic of one- and two-bar cells"*, the variety he asked
  for, so TASTE.
- **Gm/1005:** still searching after 90 minutes; stopped.

**S6l, D/1004 (RECIT ideas at b14 and b21-22):** no BLOCKER. Its fault 6 is the same cause: the alto doubles the
treble an octave below on the main beats.

**The cause, on 2/3 reads.** A cell's mined inner line moves WITH the top (Bach's inner attacks coincide with an outer
line's in 41 of 67 cells). Realised from a head an octave below the top, it becomes a moving octave doubling. The
checker prices the parallel octaves, but only `_price` sees them, after the ranking has picked the six to price.
*Fix:* a walk note attacking with a top-line note on its pitch class costs one, in `head_cost`
(`chordal_cost._doubling`), so the ranking sees it. It moves 6.2% of D/1004's notes.

### 6l.5 The search bounded (2026-10-07)

C/1000, Dm/1002 and Gm/1005 searched for over an hour in S6k3 and S6l. Each fallback (a half bar no choice can play,
held instead) re-ran the whole search with a fresh 20,000-choice budget. A dead end past the budget also still
backtracked through every earlier strike's alternatives.

*Fix* (`chordal_search._search`, `plan_chordal`):
- the budget is the BODY's, shared across attempts;
- past it, a dead end ends the attempt at once, with no backtracking, as S6i.3's M6 states, and the dead strike falls
  back.

A plan that never falls back or goes greedy is unchanged: the approved D/1004 of S6k3 is one. Recomposed, all four:
`output\toccata\t2s6l3`.

### 6l.6 The bounded search's first batch, Bob, and three causes (2026-10-07)

**`output\toccata\t2s6l3`:**
- **D/1004:** identical to S6l2's, released (`_t2l`).
- **Dm/1002:** refused at first. Past the budget a dead end fell on a strike already held: the dead end lay in the
  greedy choices before it, which are no longer backtracked. *Fix:* the nearest earlier half bar still playing its
  cell falls back instead (`plan_chordal`).

**Bob's reads** (only the first is a BLOCKER):
- **C/1000: BLOCKER, b14-15.** The alto's E4, held as a 9-8 over D, sounds a tritone against the top's B♭4 for a beat
  and a half. The suspension rule never read the held note against the other parts. *Fix (a cost, by § Out of the
  rut):* each part a tritone from a suspended note costs one (`chordal_cost._tritone_held`).
- **Gm/1005:** no BLOCKER.
- **Dm/1002:** no BLOCKER.
- **The recurring FLAW (3/3): the stammer.** A 32nd landing on the next note's pitch, which is then struck again
  (about 13 in Dm/1002). It is SPLIT's own: its 32nd stepped TOWARD the next note, and where that note was a step away
  it WAS the next note. *Fix:* toward a step the 32nd turns away (the other neighbour); toward a skip it passes
  (`rhythm_devices._split`).
- **The other recurring FLAW (2/3):** the motion stops on a sustained chord (Gm b10, b19, b21; C/1000's *"static
  bars"*). These are the held fallbacks, more numerous now that the search is bounded (4-6 a body against 0-2). Logged
  for the next round: the price of the bound.

Recomposed, all four: `output\toccata\t2s6l5`.

### 6l.7 The release (2026-10-07)

**`output\toccata\t2s6l5`**, all four composed and rendered, 0 errors, no dotted 16th:

| | warnings | moved vs S6l3 | Bob | released |
|---|---|---|---|---|
| D/1004 | 58 | 4.8% | no BLOCKER | `_t2l` |
| Dm/1002 | 35 | yes | no BLOCKER | `_t2l` |
| Gm/1005 | 53 | byte-identical (read in S6l3) | no BLOCKER | `_t2l` |
| C/1000 | 32 | yes | **BLOCKER** b8 (F♯ against F♮ within an eighth) and b14-15 (B♭ against E, unresolved) | no |

**C/1000 is recorded, not released.** Its fallbacks spent the body's budget, so its last attempt ran GREEDY from the
first strike (S6l.5). Both clashes are faults the checker prices (cross relation; an unresolved tritone), which the
full search ranks away and the greedy one does not. S6l.6's tritone cost was the one attempt at b14-15, and it failed
there. The wall is the bounded search's quality. Recorded, and moved on (`way_of_working.md`, Hard stops).

**Recurring FLAWs carried to the next round:**
1. The inner parts strike keys the other holds and cross (every read since S6i.6).
2. The held fallbacks stall the motion (2/3 in S6l3).
3. The top line re-strikes its notes (Dm/1002 about 10). With SPLIT fixed, these come from the mined cells
   themselves: 911/1's repeat-and-leap figure, the Recitativ's repeated notes.
4. Consecutive fifths and octaves (priced warnings).

### 6l.8 Two search causes found by the bounded search (2026-10-07)

- **Fallbacks spent the budget.** In S6l5 three of four seeds held 4 half bars, and finding each by a failed full
  search spent the body's budget, so the last attempt ran greedy from strike 1 (C/1000's two BLOCKERs).
  *Fix:* a half bar NO head set can play even alone (its own range, wrong-note and walk rules, no context) is held
  BEFORE the search (`plan_chordal`); the trace names the held strikes. C/1000 then holds 3-4 up front and never goes
  greedy. D/1004 is unchanged (byte-identical).
- **Parallel twelfths in a doubled Recitativ run** (C/1000 BLOCKER b16-17, and b11, b23). Some of 903's half bars run
  in both hands; realised from heads a twelfth apart, they move in parallel perfects. The checker prices them, the
  ranking did not see them. *Fix:* a ranking-visible cost per consecutive parallel fifth or octave between the top
  line and the bass line (`chordal_cost._outer_parallels`).

**Released from `output\toccata\t2s6l9`:**
- C/1000: no BLOCKER (Bob), `_t2l`, the seed refused twice before;
- D/1004 and Gm/1005: byte-identical to their S6l5 releases;
- Dm/1002: moved (2 held, greedy from strike 23), superseded by S6l.9 before its read.

### 6l.9 The inner parts on each other's keys, made visible to the ranking (2026-10-07)

**The cause.** Bob's FLAW on every read since S6i.6: one part strikes a key another part is still holding. It is the
checker's unison (a warning), seen only by `_price` after the ranking had chosen the six choices to price.

**The fix**, the same visibility repair as S6l.4 and S6l.8: one unit for each attack after the strike on a key another
part is sounding at that moment (`chordal_cost._same_key`).

**`output\toccata\t2s6l10`:** the checker's unison and hand-reach warnings, against S6l9:

| | unison + hand reach | all warnings | moved |
|---|---|---|---|
| D/1004 | 28 → 15 | 58 → 41 | 13.1% |
| C/1000 | 29 → 13 | 50 → 30 | yes |
| Gm/1005 | 22 → 14 | 53 → 43 | yes |
| Dm/1002 | 18 → 4 | 35 → 21 | yes |

Errors 0 on all four. **Bob on D/1004:** no BLOCKER; his shared-key list fell from 12+ places to 6. The inner parts'
close seconds and doubling remain (FLAW). Released `_t2l`.

### 6l.10 The close: the body ends on the tonic (2026-10-07)

**The cause.** Bob's BLOCKER on Gm/1005 b25-26, and his earlier FLAWs on Gm/1005 and Dm/1002 at the same spot: the
dominant falls back to iv before the close. The plan joined two layers:
- the final prep's V/V then V (`tail_roots`, and the grid's prep pass);
- the close drawn from Bach's finals, which opens on its own PRE-DOMINANT (iv V V i).

Their join is V → iv, the retrogression #0053's guard prevents BY TEMPLATE NAME. A retrieved final has no template,
so the guard never fired.

*Fix, the toccata's own* (`sectional_plan._roots`):
- the body's last bar is the TONIC, unprepped, with its bars `authored` so the grid stamps no prep;
- the close then runs i → iv → V → i;
- the opening's half close (the same prep shape, S6i.4, approved by his ear) is untouched. Bars 1-7 are byte-identical
  (D/1004).

**Bob on D/1004:** no BLOCKER; *"closes properly: a cadential 6-4 over an A pedal, then V-I"*.

**Open for his word:** whether #0053's guard should read a retrieved final's first harmony engine-wide. The other
continuous-flow genres draw the same finals.

### 6l.11 The raised sixth only where it rises (2026-10-07)

**The cause.** Bob's BLOCKER on Dm/1002 b22: a B♮ diminished downbeat between two bars of B♭. His FLAWs at b14-15,
and earlier on Dm/1002 (*"the sixth degree flips between B♮ and B♭"*), have the same cause. Minor's palette unions its
scale forms (#0360), so a drawn quality may sound the melodic minor's raised sixth: the Dorian ii, the melodic IV,
♯vi°. Bach writes it rising to the leading tone; drawn anywhere it is a false relation.

*Fix* (`planner/raised_sixth.py`): a slot whose next slot is no dominant forbids every quality that would sound the
raised sixth.
- It is OPT-IN (`QualityContext.raised_sixth_rises`, moved to `planner/quality_context_type.py` at the M008 gate).
  Only the toccata turns it on, so every other genre is byte-identical; 259 harmonic and quality tests are green.
- **Open for his word:** whether to turn it on engine-wide.

**The first form failed at the gate.** Put into the draw's `forbid`, the guard is part of Q3's soft no-repeat. Where Q3
and the guard together emptied a palette, the draw dropped Q3 and repeated the quality: C/1000's Q3 invariant, VII
then VI both major. *Fix:* the guard is the draw's SOFTEST layer (`draw_quality(avoid=...)`), dropped before Q3 ever
is.

### 6l.12 The release (2026-10-07)

**`output\toccata\t2s6l13`, the final code** (S6l.8-S6l.11), all four composed and rendered:
- 0 errors; no dotted 16th; the close runs i → iv → V → i.

| | warnings | Bob | released `_t2l` |
|---|---|---|---|
| D/1004 | 42 | no BLOCKER (0.5% moved from the S6l11 read) | yes |
| C/1000 | 32 | no BLOCKER (b16's twelfths a FLAW: the cost ranks, it does not veto) | yes |
| Gm/1005 | 49 | no BLOCKER (its close fixed) | yes |
| Dm/1002 | 22 | no BLOCKER (the B♮ false relations gone) | yes |

**The FLAWs still recurring, carried:**
- the middle's one-figure-per-bar mosaic, and the top line's register leaps and spent peaks (his TASTE: variety is his
  ruling);
- the inner parts are filler and still collide in places (fewer: S6l.9);
- hollow doublings;
- consecutive perfects where the cost loses to others.

### 6l.13 Hollow strikes (2026-10-07)

**The cause.** Bob's recurring FLAW on 3/4 reads: a tripled third, F♯ in three octaves, the leading tone doubled in
the outer voices. The ranking costed a missing third but not a doubling.

**The reading** (`toccata_t2_study.py hollow`): struck chords holding one pitch class three times or more.
- Bach's Adagios: 0-3 of each body's 11-78 (at most 7%).
- Ours (S6l13): 3-6 of 34-42.

*Fix:* one unit for each pitch class struck three times or more, and one for a doubled leading tone
(`chordal_cost._hollow`).

*Result* (`output\toccata\t2s6l14`), inside Bach's band:
- D/1004: 6 → 2 of 36;
- Gm/1005: 3 → 1 of 33;
- C/1000: 4 → 2 of 40.

**Bob on D/1004:** no BLOCKER; released `_t2l`. The hollow chords have nearly left his list.

### 6l.14 A key is never struck while it is held (2026-10-07)

**Bob's BLOCKER on Gm/1005 b20** (`t2s6l14`): the top's 32nd run struck E5 twice while track 1 held it, the left hand
busy, so the player must drop the held note. As a cost (S6l.9) the collision grew rarer but still won a trade-off.

A key struck while held is PLAYABILITY, so it is HARD (§ Out of the rut):
- `planner/chordal_keys.struck_held`, a filter in `chordal_suspend.head_sets`;
- a half bar no choice can play falls back to its held chord, as any unplayable one does (S6l.8's pre-search hold
  included).

Recomposed, all four: `output\toccata\t2s6l15`.

**Bob:**
- D/1004: no BLOCKER; released `_t2l`. His one remaining same-key hit (b26) is in the close, Bach's drawn final seated
  as one body (S6g), outside the chordal body: a FLAW on one seed, logged and left.
- C/1000: no BLOCKER; but two same-key hits INSIDE the body (b9, b23). Cause below (S6l.15).

### 6l.15 The rule saw the strike, not the lines (2026-10-07)

**The cause.** `struck_held` modelled a held part as sounding its head the whole half bar. Its RESOLUTION, a beat after
the strike (`chordal_lines._suspend`), was invisible. At C/1000 b9 (a 4-3) and b23 (a 9-8) it landed on the key the
other inner part had struck and still held. The same model also ignored a detached cell's cut, so it saw notes still
sounding that had fallen silent.

**Fix at source:** one per-strike realisation, `chordal_lines.strike_notes`, read by both `part_line` and
`struck_held`. The rule now sees exactly the notes the lines play.

**Prediction** (`output\toccata\t2s6l16`):
- Only strikes carrying a suspension, or following a detached cell, can change. D/1004 may move little.
- C/1000 b9 and b23 no longer resolve onto a held key.
- No piece gains a held half bar.

**Result** (`t2s6l16`, three of four; Dm/1002 stopped for S6l.16):
- No same-key attack inside any body (a strict count over the `.note`). C/1000 b9 and b23 are gone. *As predicted.*
- D/1004 moved 2.7%, C/1000 10.5%.
- Gm/1005 gained one held half bar (strike 16). *Refuted*: the exact notes refuse more than the strike model did. A
  half bar no choice can play holds its chord (S6l.14), so this is the rule working, not a fault.

### 6l.16 The opening's walking tenor, the same rule (2026-10-07)

**The cause.** The same-key count over the `.note` left hits only in the OPENING (T1's struck support, S6e-S6f) and
the close:
- C/1000 b5-6 and D/1004 b6-7: the tenor's walk struck the key the alto held as a whole note. Bob named C/1000's.
- `support_inner.walk` PRICED a passing note outside the parts around it, one unit, so a note ON the held key could
  win.

**Tried:** the walk refused any path that strikes a key the other parts hold over its strike, the bass's included
(`walk(..., held=)`), as for the body (S6l.14).

**Refuted, and REVERTED** (`t2s6l17`): the opening REFUSED on D/1004 and C/1000. At strike 4 of 5, 186 sets had no
step path. A step-only walk (S6f.2, hard) cannot pass the alto without striking its key, so the rule forbade every
crossing walk outright, and these openings have no walk that stays under the alto.

**This is a structural wall at the first attempt, so it is abandoned (§ Hard stops):**
- Bob grades the opening's hit a FLAW (*"a held note re-attacked, not a mistake"*).
- Bach's keyboard voices meet on a held key.
- It stays a cost, as before: one unit, a passing note outside the parts around it.

The body's rule (S6l.14-15) stands: there a half bar no choice can play holds its chord, so it never refuses.

### 6l.17 903's "doubled runs" were its lone line, misread (2026-10-07)

**Bob's BLOCKER on C/1000 b16-17** (`t2s6l16`): a RECIT half bar's 32nd run in both hands, six parallel twelfths
landing on a fifth. It is the same spot as S6l.8, whose cost loses wherever the search runs greedy.

**The cause is the vocabulary, not the ranking.**
- A cell's bass is the lowest note sounding at each attack (`toccata_t2_study._line_in`).
- 903's played file releases the chords Bach holds under the Recitativ's line, so where the line sounds alone the
  lowest note IS the line.
- `_over_held` folded such a cell only where bass and top agree to the end. A legato overlap in the file sounds one
  line note under the next, so four cells agreed for their first 3-6 notes and then diverged.
- Kept as "doubled runs", their two hands realised from heads a twelfth apart. **Bach has no doubled run here.**

**Fix at source** (`tools/research/mine_toccata_adagios._over_held`): a bass following the top for its first `_FIGURED` attacks,
onsets and steps, is the lone line over its held chord.
- The four cells now hold their bass.
- Five more lone lines enter the vocabulary (15 → 20 recit cells). Their misread tails had broken the octave or grid
  filters.
- The 79 Adagio cells are unchanged.
- A check refuses any recit cell that reads its line as a bass (`toccata_body_test`).

**Prediction** (`output\toccata\t2s6l18`):
- No RECIT half bar runs in both hands.
- The RECIT draws move, so every seed moves where it plays a recitative.
- The same-key counts in the bodies stay at zero.

**First result** (`t2s6l18`, stopped):
- C/1000's body now NEVER went greedy, against "from strike 1" before.
- Its APPROACH refused: S6l.18.
- D/1004 holds three half bars where new recit cells cannot be played.

### 6l.18 The inner parts' search gave up after six failures (2026-10-07)

**The cause.** At each strike `support_inner_search` priced the first `BRANCH` (6) ranked head sets. At C/1000's
approach all six failed the hands check, so the search refused with 31 walkable sets untried.

**Fix:** ranked sets are priced in order until `BRANCH` PASS the hard checks, as `chordal_search` does past its budget.
Where the first six pass, the search is unchanged.

**Prediction** (`output\toccata\t2s6l19`):
- No support refuses.
- An opening or approach where one of the first six failed the hands can move. Elsewhere the inner parts are unchanged.

**Result** (`t2s6l19`, all four): errors 0, no support refuses. *As predicted.*

| | held half bars | greedy from | same-key in body |
|---|---|---|---|
| D/1004 | 3 (11, 25, 27) | never | 0 |
| C/1000 | 3 (3, 11, 29) | never (was strike 1) | 0 |
| Gm/1005 | 3 (2, 19, 31) | strike 1 | 0 |
| Dm/1002 | 8 (6 of them RECIT) | strike 1 | 0 |

- No RECIT half bar runs in both hands. C/1000 b16's bass holds. *S6l.17's prediction, as predicted.*
- The openings' and closes' same-key hits remain (S6l.16, refused).
- Dm/1002 holds 6 RECIT half bars. Some newly admitted lone lines cannot be played at their strikes alone. Bob does
  not hear them as a fault.

**Bob, all four: no BLOCKER.** All four are released `_t2l` in downloads, replacing the earlier ones. His FLAWs,
graded, logged and left:
- the middle circles (mosaic and tonic returns: TASTE, his variety ruling);
- the top's flourish dipping under a held inner part;
- parallel perfects at chord changes (the checker's warnings, priced);
- hollow doubled-third arrivals;
- the opening's and the close's re-struck keys.

None is a BLOCKER on any seed.

### 6l.19 The top's dive under a held inner part, priced by what it does (2026-10-07)

**The cause.** Bob named it on all four reads: the right hand's flourish drops under the held alto, so for a moment
the inner note is the top of the texture.
- Counted in the bodies (`t2s6l19`): D/1004 has 4 top notes under a sounding inner note (b14, b18, b20), and Gm/1005
  has 11 (b15, b17, b22). C/1000's and Dm/1002's dips are in the close.
- `chordal_cost._between_lines` charged one unit per inner note above the top's LOWEST note, wherever in the half bar
  that note fell. A three-note dive under a held alto cost what a grazing one did, and the timing was ignored.

**Fix:** one unit for each top note that attacks or sounds at or under an inner note sounding with it, read from the
lines' own notes (`chordal_lines.strike_notes`). An inner note at or under the bass still costs one.

**Prediction** (`output\toccata\t2s6l20`):
- The body dip counts fall on D/1004 and Gm/1005.
- C/1000 and Dm/1002 move little: they have none in the body.
- No BLOCKER appears.

**Result** (`t2s6l20`): errors 0 on all four.

| | top notes under an inner note | moved | warnings |
|---|---|---|---|
| D/1004 | 4 → 2 (b14) | 11.0% | 32 → 33 |
| Gm/1005 | 11 → 6 (b15, b17) | 4.6% | 31 → 31 |
| C/1000 | 0 → 0 | 10.1% | 38 → 42 |
| Dm/1002 | 0 → 0 | 0% (byte-identical) | 17 → 17 |

- The dips fell where they were, as predicted.
- *Refuted for C/1000:* it moved 10%. The per-pair reading no longer charges an inner note above a top note it never
  sounds with, so C's ranking changed elsewhere: one more crossing, exposed second and metric parallel.

**Bob:**
- D/1004: no BLOCKER. The body dip he names is b14 only, against four places before.
- Gm/1005: no BLOCKER. He names b15 and b17, against three bars before.
- C/1000: no BLOCKER. Its new FLAW is the RECIT turn figure stammering (b11, b16, b23): a repeated note, then an inner
  part re-striking its own held note. It recurs on one seed: logged.

D/1004, C/1000 and Gm/1005 are released `_t2l` from `t2s6l20`; Dm/1002's `t2s6l19` release is identical.

### 6l.20 Parallels at the chord change, made visible to the ranking (2026-10-07)

**The cause.** Bob named it on D/1004, Dm/1002 and Gm/1005: octaves and fifths where the chord changes. Examples are
the inner parts moving F♯→G in octaves into a strike, and the lower three parts shifting as one block.
- The ranking sees the top-bass parallels INSIDE a half bar (S6l.8, `_outer_parallels`).
- From each part's last note into its next head, only the checker's pricing of the six ranked choices sees them.
  Where the search runs greedy (Gm/1005 and Dm/1002 from strike 1), that pricing covers what the ranking chose.
- Counted (`t2s6l20`), the checker's `parallel_perfect` warnings inside the body: C/1000 7, D/1004 5, Dm/1002 5,
  Gm/1005 3.

**Fix:** the same visibility repair as S6l.4 and S6l.8 (`chordal_cost._joins`). One unit for each pair of parts, the
bass included, that moves from its last note into its head at strike *k*:
- the same way;
- from a perfect fifth or octave (any compound) into the same perfect interval.

A held part (a suspension) does not move.

**Prediction** (`output\toccata\t2s6l21`):
- The body counts fall on every seed.
- No BLOCKER appears.
- Moves are ≥ 2% where a count falls.

## 6m. The body faster than the opening: a tempo change at the body (design, 2026-10-07)

**His words:**
- *"Faster body tempo"* (his choice of the options: *"the body becomes a fast section (like Bach's toccatas:
  Adagio then Presto)"*);
- then *"does bach change tempo?"*: between sections yes, within one no;
- then *"or faster tempo and play the intro with longer notes"*.

The two forms sound the same. **The choice: a tempo change at the body's first bar**, because:
- it leaves T1's opening, approved by his ear, untouched note for note. The other form re-lays the opening at twice
  its length (sweep, support and harmony per bar);
- it is Bach's practice between sections.

**Where a tempo is read** (a survey, read before design), each default-inert so every other genre stays
byte-identical:
1. **Data.** `toccata.yaml` `body_tempo_ratio: 2`, a genre key (`brief_keys`). The sectional model writes the change
   at the body's first bar into `FormalPlan.tempo_changes` (onset in whole notes, bpm). Every other model writes none.
2. **The `.mid`** (`exordium_buildmid._build_mid`, `MidiWriter.write_mid`): a `set_tempo` at each change's tick on the
   conductor track.
3. **The `.human.mid`** (`humanisation.timing_offsets._seconds_to_whole`): fixed-millisecond offsets converted at the
   tempo AT the note, not the piece's. Rubato is unaffected; its tempo cancels.
4. **The FLAC** (`tools/reaper_render.py`): a tempo envelope from the `.mid`'s conductor track (`TEMPOENVEX`). Item
   length and the volume envelope are converted through the map. Today it reads the first `set_tempo` only, and a
   change would play SILENTLY at the opening's tempo.
5. **The engraving** (`ly_score_frame.global_spine`): a `\tempo` at the change's bar. MusicXML
   (`mx_measure.tempo_direction`) likewise.
6. **The breath report** (`theory.tempo_seconds.seconds_of`, trace only): seconds through the map.

**Prediction:**
- The `.note` files do not change: the composition is untouched, so the four seeds are byte-identical.
- The `.mid` gains one `set_tempo` at the body.
- The FLAC's body plays at twice the opening's tempo: D/1004 `_t2l`'s 32nds become 16 notes a second (now 8).
- The opening's duration in seconds is unchanged.
- Bob cannot judge a tempo; the operator's ear does.

**Not addressed:** the close plays at the body's tempo.

### 6m.1 The critique (no FATAL, seven MAJORs), and the stage PARKED for his word

The design is buildable. Its MAJORs:
- **M1:** carry a RATIO, not a bpm (`--tempo` overrides).
- **M2:** humanisation's rubato and final ritardando convert at the piece tempo, so a body at 2× would double them
  silently. Every seconds model must read the tempo at the note.
- **M3:** REAPER. Flatten the tempo map at the render edge (re-time the body's ticks to the opening tempo at a doubled
  ppq), with no `TEMPOENVEX` syntax risk.
- **M4:** `tools/midi_read` keeps the last `set_tempo`.
- **M5:** the `.brief` gains one line in every genre.
- **M6:** the breath clock is L028's one crossing and needs a positional form.
- **M7:** the RULING. S6k.5 records his *"just shorter notes instead of changing tempo?"* as NO tempo change, and his
  last word on speed is the single-tempo form (*"or faster tempo and play the intro with longer notes"*). This design
  picked the other.

**Parked.** Building against a recorded ruling is his call, not a session's. The two forms, costed:
- **(a) A tempo change at the body:** about ten modules of output plumbing (the `.mid`, humanisation, the render edge,
  LilyPond, MusicXML, the breath clock, the plan carrier), default-inert. T1's approved opening is untouched.
- **(b) His single-tempo form:** one doubled tempo, and T1's opening re-laid at twice its length (the sweep's and the
  support's per-bar draws, and the opening's harmony per bar). The output plumbing is untouched; the approved opening
  is recomposed.

## 6n. The body as intricate counterpoint (2026-10-07)

**His rulings**, on the `_t2l` renders:
- *"the t21 series are good but there are too many sedate sections, a toccata can have the odd slow passage but the
  majority must be intense, intricate counterpoint"*;
- *"intricate is the key idea"*;
- *"hard to play"*.

Asked where the counterpoint comes from, he chose **Bach's fast sections**, not animating the Adagio's cells.

### 6n.1 The study (`toccata_t2_study.py intricate`)

The unit is a half bar (a 3/4 bar is read whole). A PLACE (top, inner or bass, `_place`) **carries a figure** where
it attacks three times or more.

| span | half bars with 2+ figured places | one place attacking alone | speed |
|---|---|---|---|
| Bach's fast 4/4 sections (910/2, 911/2, 913/1-2, 914/2, 914/4, 915/2, 916/1) | 0.52-0.92, most 0.84-0.92 | 0.37-0.70 | the 16th |
| Bach's Adagios | 0.19-0.84 | 0.44-0.92 | mixed |
| **Ours** (`t2s6l20`, the four bodies) | **0.31-0.43** | 0.41-0.54 | the 16th, with quarter-note stretches |

**The gap:**
- In ours, SLOW, RECIT and HEAVY fill 6-8 of each body's 15-16 bars.
- Even the fast kinds move one line over held chords. Bob says so on every read: *"tracks 1 and 2 never lead"*.

### 6n.2 The design

1. **The vocabulary: `fast_cells`** (`tools/research/mine_toccata_adagios.fast_cell_rows`).
   - Read from the half bars of Bach's 4/4 IMIT, FUGUE and CONCERTO sections where two or more places carry a figure
     at once: his intricate texture, selected by its own measure.
   - Kept by the Adagio cells' rules: the 32nd grid, steps within an octave, no dotted 16th.
   - 529 cells, 180 of them moving all three lines. By weight, 456 run at the 16th, 137 at the eighth and 16 at the
     32nd.
   - A check refuses a fast cell that moves one line (`toccata_body_test`).
2. **The kind: COUNTER** (`planner.idea_kinds`).
   - It plays the fast cells at the 16th, through the development cycle.
   - The ANSWER swaps the top's and the bass's lines: invertible counterpoint, Bach's own technique.
3. **The proportion** (`idea_kinds.draw_kind`):
   - One SEDATE idea (SLOW, HEAVY or RECIT) a body at most: *"the odd slow passage"*.
   - COUNTER weighs `_COUNTER_WEIGHT` (6). It is exempt from the no-recent-kind rule, but not from the speed change.
   - So COUNTER (2-3 bars) alternates with one-bar 32nd sprints (RUN, RACE) or a 16th FIGURE. *"Hard to play"*: RACE
     is both hands at the 32nd.
   - A unit test refused the first weights (3, then 6 and 10 with 1-2 bar sprints). COUNTER held the bars' majority in
     6, 11 and 13 of 20 bodies. With one-bar sprints and weight 6, the check holds, at 15 or more of 20.

**What this does not address:**
- The fast cells are realised by the chordal body's search, as the Adagio's are. Bach's lines are moulded onto our
  harmony half bar by half bar (each line's steps, diatonic, from its head). Their imitation across half bars, which
  is what makes a fugue a fugue, survives only through the development cycle (cell, answer, variant).
- Lines that clash with each other but are each correct over the chord are priced, not refused (the checker's
  warnings). A half bar no choice can play holds its chord, which is sedate. The held count is the risk to watch.

**Landing with it:** S6l.20 (parallels into a strike), uncommitted when his ruling came. Its own counts are read
beside S6n's.

### 6n.3 Prediction (`output\toccata\t2s6l21`, the four seeds)

- **Intricacy rises:** two or more figured places in 0.55 or more of each body's half bars, inside Bach's fast band.
- **Sedate bars:** at most 2 a body.
- **Held half bars:** at most the current 3-8. Fast cells in three moving parts may hold more. If they hold over 8,
  the realisation is the wall, recorded.
- **Bob:** no BLOCKER. New FLAWs are likely where lines collide.

**Result** (`t2s6l21`): errors 0 on all four. **Refuted.**

| | 2+ figured places | held half bars | bass held its line |
|---|---|---|---|
| D/1004 | 0.43 (was 0.43) | 5 | 17 of 30 strikes |
| C/1000 | 0.41 (was 0.41) | 6 | 12 |
| Dm/1002 | 0.56 (was 0.31) | 0 | 8 |
| Gm/1005 | 0.38 (was 0.34) | 9 | 8 |

- The plan drew COUNTER for most bars (D/1004: 9 of 15).
- The realisation refused Bach's lines:
  - The bass planner kept a fast cell's bass line in only 13-24 of 30-32 strikes.
  - The heads' searches held up to 9 half bars.
- Not released.

### 6n.4 Why, and the transplant (2026-10-07)

**The cause.**
- A fugal half bar moves through Bach's own harmony, often a chord a beat. Ours carries one chord a half bar.
- Each line was realised alone from a head drawn among our chord's tones, whatever its role.
- So a line Bach starts on his third, realised from our root, puts its chord tones on our non-chord tones. The
  wrong-note guards (`unresolved`, `_lands`, both sound, S6i.5) refuse it.

**The measurement** (`toccata_t2_study.py transplant`):
- Of the fast 4/4 sections' 1,179 figured half bars, Bach writes 292 over ONE chord. In 134 of those, the bass's head
  is the root.

**The design: transplant whole.**
1. **The vocabulary** (`fast_cell_rows`): only a half bar over one chord (`tHarmony`), its bass's head on the root (the
   body's strikes sound the slot's root), and its top's and inner line's heads on a triad tone. Each line's head ROLE
   is recorded (0 the root, 2 the third, 4 the fifth; `CellRow.roles`).
   - 30 cells survive Bach's own filters, 25 of them at the 16th.
2. **The heads** (`ChordalRequest.in_role`): a fast cell's top, and its walker, take only a head of the same role in
   our chord. The lines then keep their places in the harmony, as Bach wrote them.
3. **The development** (`idea_plan._cycle`): the ANSWER's line swap would put the top's role in the bass. COUNTER
   develops by SEQUENCE instead, as Bach's fugal episodes do: the cell twice, the variant twice, the cell and the
   variant.
4. **The memory:** a COUNTER return keeps the cell (the subject) and draws a fresh variant. Otherwise the majority kind
   is two cells all through, which matters more with 25.

**Prediction** (`output\toccata\t2s6l22`):
- The bass keeps its line at 24 or more of 30-32 strikes.
- Held half bars 5 or fewer.
- Two or more figured places in 0.55 or more of the half bars.
- No BLOCKER.

**Result, D/1004 (diagnostic composes `t2s6n_diag*`), and the wall.** A new trace (`planner.chordal_why`) names why
each half bar holds: the top's candidates filter by filter, then the head sets and those the held-key rule keeps.

| step | bass held its line | held half bars | why |
|---|---|---|---|
| transplant (30 cells) | 6 of 30 (was 17) | 15 | 4 cells have no top head; the rest have playable choices alone, so the search's dead ends held them |
| + lines ending on a chord tone (22 cells) | 5 | 9 | 3 intrinsic: a wrong note or an unresolvable end in OUR chord |
| + a one-strike LOOKAHEAD past the budget (`chordal_search._open`) | 5 | 7 | the same 3, and dead ends |
| + only triad chords (7 cells) | 6 | 12 | the wrong notes are gone: Bach's line takes the SEVENTH as a chord tone (dom7 and minor7 are the corpus's commonest qualities), our triad calls it wrong. The dead ends remain, and fragments end on passing notes |

- Intricacy fell to 0.27 on the 7 cells. The transplant cannot hold the body's majority.
- **Abandoned at the wall (§ Hard stops).** The chordal body's realisation cannot carry Bach's fugal half bars whole:
  - one chord a half bar against his chord a beat, sevenths included;
  - heads chosen independently;
  - a ranked search whose budget is spent by the first strike.
- **Reverted:** the roles, the transplant filters, the sequence cycle.
- **Kept:**
  - the why-trace;
  - the greedy LOOKAHEAD: a dead end it avoids is a held bar saved anywhere;
  - a COUNTER return draws a fresh variant;
  - the study's `transplant` report, the measurement.

**What would carry it** (his decision, a design of its own): COUNTER stretches rendered by the project's COUNTERPOINT
engine, not the chordal search. The invention's and the sinfonia's machinery composes two or three lines against each
other over a harmonic plan, which is what *"intense, intricate counterpoint"* is. It means a span realizer inside the
body (the `sectional` Form's own seam contract, S6d), not a cell vocabulary.

### 6n.5 The reverted form, and a cell that yields (2026-10-08)

**`t2s6l23`** (S6n's first form, with the lookahead and the fresh COUNTER variant):

| | 2+ figured places | units standing still | bass held its line |
|---|---|---|---|
| D/1004 | 0.53 (was 0.43) | 7 | 15 |
| C/1000 | 0.31 (was 0.41) | 10 | 14 |
| Dm/1002 | **0.59** (was 0.31) | 2 | 7 |
| Gm/1005 | 0.38 (was 0.34) | 10 | 10 |

- Dm/1002 sits inside Bach's fast band, with no half bar held, so the right cells work.
- C/1000's holds are intrinsic: the drawn COUNTER cell's top, or its answer, has a wrong note in our chord from every
  head (`chordal_why`: "no wrong note 0").

**Fix: a cell that cannot be played YIELDS** (`sectional_chordal._playable`), before the bass is planned.
- Where a half bar's top line has a wrong note or an unresolvable end from every chord tone (`chordal_figure.playable_top`,
  octave-free), it takes the first of its kind's cells, by Bach's counts, that has none (`Role.alternates`).
- The held chord stays the last resort (S6i.4).
- Traced as role `yielded` (`y`).

**Prediction** (`output\toccata\t2s6l24`):
- C/1000's intrinsic holds go: 0.45 or more there.
- No seed falls below its `t2s6l23` figure.
- No BLOCKER.

**Result** (`t2s6l24`, three seeds, Gm/1005 stopped):
- C/1000: 0.47 (was 0.31), 1 held half bar (was 6), 5 units standing still (was 10). *As predicted.*
- Dm/1002: 0.62, nothing held.
- **Bob on C/1000: one BLOCKER, b17-18.** The top holds E5 over a B♭ chord, then leaps to B4.
  - The cause is older than S6n. A top line that attacks at the strike sounds `head + its first step`
    (`chordal_figure.line_notes`), never the head.
  - The resolution rule (`chordal_suspend._resolves`) checked the head: E5 "resolved" the held E5 while B4 sounded.
  - Fast cells, read where a held note is the highest at the half bar's start, often step at once, which is why it
    surfaced here.
  - *Fix:* the rule reads the part's first SOUNDED note. A fixture refuses the leap.
  - **Refuted as THIS BLOCKER's cause:** `t2s6l25` composed C/1000 byte-identically. There B4 is the head itself. The
    rule judged E5 CONSONANT over B♭: `chordal_figure.dissonant` read a quality-blind interval set (root, third,
    fifth of any quality), so a tritone above a major root passed as a diminished fifth. That is an S6i.4 error.
  - *Fix at source:* `dissonant` reads the slot's own chord, its seventh still a dissonance. Every wrong-note,
    resolution and landing rule of the body reads it. A fixture: E over B♭ major is dissonant, F in B diminished is
    not. The first-sounded-note fix stays: it is right, only rarer.

**`t2s6l26`, all four** (S6n, S6n.5's yield, both resolution fixes, S6l.20): errors 0.

| | 2+ figured places (`t2s6l20` → now) | held half bars | yielded | bass held its line | body parallels (`t2s6l20` → now) |
|---|---|---|---|---|---|
| D/1004 | 0.43 → **0.60** | 2 | 5 | 13 | 5 → 5 |
| C/1000 | 0.41 → 0.38 | 1 | 7 | 14 | 7 → 3 |
| Dm/1002 | 0.31 → **0.56** | 0 | 1 | 13 | 5 → 4 |
| Gm/1005 | 0.34 → 0.44 | 5 (dead ends) | 2 | 11 | 3 → 4 |

- Two seeds are inside Bach's fast band (0.52-0.92), two below it. The mean went from 0.37 to 0.50.
- C/1000 b17-18 now resolves E5 to D5.
- S6l.20's parallels: 20 → 16 over the four bodies.
- **What remains:** the bass keeps a fast cell's line at only 17-19 of 30-32 strikes. COUNTER's realisation is the
  chordal search's, which is the wall S6n.4 recorded. The counterpoint engine is the lever (S6n.4, his decision).

## 6o. T3: the fugue (study, 2026-10-08)

**His ruling** (2026-10-08), in three steps:
- *"bach's famous toccata and fugue in d minor is 2 pieces, usually played one after the other"*;
- then *"i think the confusion is between harpsichord and organ"*;
- asked which, he chose ***"Harpsichord, fugue inside"***.

So T3 is the manualiter form (910-916): ONE work, free opening, Adagio, then the fugue as its last section, played
straight through. The two-piece "Toccata and Fugue" (565, 538, 540) is the organ form.

**His choice** (2026-10-08): asked where the intense, intricate counterpoint should come from, he chose *"Add the
fugue (T3)"* over counterpoint inside the Adagio. Then he asked *"why do you want to join toccata and fugue?"*.

**The study, Bach** (`tools/research/toccata_measure.py`, S2.2-S2.5):
- **The fugue is most of the work.** After the Adagio, the 4/4 fugues run 65 (914/4), 88 (910/2) and 143 (911/2)
  bars, against Adagios of 22-29.
- **The seam is a tonic close, or none stated:**
  - 910/1 IAC, 914/3 PAC, 915/1 the one HC;
  - 911/1 and 913/3 none stated.
  - The fugue then opens with its subject alone (S2.2).
- **Three voices, not four.** The fugues sound 4 notes at 0-16% of their onsets, and 3 at 23-69%.
- **The close after the fugue** is a free line and chords in 3 of 6 works (7-9 bars). 911 and 913 end with the
  fugue.

**The study, the engine** (a survey of `src/`):
- `fugue4` and the sinfonia are `ImitativeModel` (`composition_model/imitative.py`). The weave (`weave_realise`)
  renders them only for an `imitative` brief.
- No mechanism renders one section of a piece with another Form's engine. The `sectional` Form's realizers take
  `(spec, grid, scoring, metre)`; a fugue needs a subject pair, entries, episodes and cadences.
- One piece has one metre and one tempo (`ResolvedBrief.metre`, `FormalPlan.bar_length`). A key journey is supported.
- `fugue4` draws 30-40 body bars (32-41 in practice), from the `4-4_1bar_bar_3v` subject frame.

**The probe** (`fugue4`, consort `harpsichord4_hands`, one player):
- Dm/1002 composes: 38 bars, errors 0.
- D/1004 refuses: the planner rejected the first 8 subjects for that seed.

**The forms T3 can take (his word first):**
1. **One piece, the chain by assembly (shape A):**
   - the toccata as now (FREE, then ADAGIO with its tonic close);
   - then a `fugue4` in the same key and formation, its own tempo, spliced after it;
   - the fugue then about 60% of the piece.
   - The seam needs no plan authority, because both sides already do what Bach's do. One `.note`, one render.
2. **One piece, one plan (shape B, S5):** the `sectional` Form owns a FUGUE span rendered by the weave. This is
   several sessions of engine surgery: an imitative span inside a non-imitative brief, and a tempo change in one
   score (S6m).
3. **Two pieces:** the toccata and a fugue in its key, delivered side by side. No join at all.

**Not addressed by any of them yet:** a second fugue in triple time (T4); the fugue's length (Bach's 65-143 against
our 32-41); a fugue subject drawn from the toccata's own material.

The organ form (a 565-style pair) comes later, his word.

### 6o.1 T3a: the fugue inside, by assembly (design, 2026-10-08)

**Shape (A), not (B).** S5 recommended one plan (B) because the chain might need the Adagio to close on 5 into the
fugue. The study refutes the need:
- Bach's Adagios close on the tonic, or leave the close unstated; 915's half close is the one exception.
- His fugues open with the subject alone in the tonic.
- Ours already does both: the toccata ends on its four-part tonic close (S6g), and `fugue4`'s four-part exposition
  opens with the subject alone.

So no plan has a seam to decide. (B) stays the route for what (A) cannot do: a half close into the fugue, a subject
drawn from the toccata, one score's engraving.

**The build:**
1. **`src/assembly/section_join.py`** (pure, tested):
   - `join_notes(first, second, *, bars)`: the second section's `.note` rows after the first's, offsets moved by
     the first's length and bars renumbered.
   - `join_midi(first, second, *, ticks)`: the second's events moved by the first's length in ticks, track by
     track. Its tempo (and its other track-0 metas) enter at the seam, so each section keeps its own tempo. The
     Adagio's 62 and the fugue's 93 are Bach's practice: an Adagio and an Allegro, two sections. S6m's recorded
     ruling is on tempo INSIDE the body; this is between sections.
   - Refused unless both use the same ticks per beat and track count, and the first ends on a bar line.
2. **`tools/toccata_fugue.py`** (the CLI, now `tools/capriccio_fugue.py`), one key and seed:
   - compose the toccata (genre `toccata`);
   - compose a `fugue4` in the same key for the same one-player formation (consort `harpsichord4_hands`, tracks in
     the same order), at the suite's salted seed or `--fugue-seed` outright (a refused seed fails the run, M4);
   - **under the MACHINE LOCK** (`tools/machine_lock.py run`, his word): a fugue's weave opens a worker pool, and four
     at once crashed his app;
   - join the `.note`, `.mid` and `.human.mid`;
   - run `check_piece_cli` over the joined `.note`, so the seam is checked too;
   - render the joined `.human.mid` (`reaper_render.py --consort harpsichord --consort-layout four_hands`);
   - trace both sources and the seam into one `.trace`.

**Prediction** (four pieces, E012: C/1000, D/1004, Dm/1002, Gm/1005):
- About 64-69 bars each: the toccata's 27-28 and the fugue's 37-42.
- The fugue is about 60% of the piece: his *"the majority must be intense, intricate counterpoint"* met by Bach's own
  form.
- Errors 0 over the joined `.note`.
- Bob hears the seam as a section break: a full close, then the subject alone. No BLOCKER there.
- The fugue's own faults are `fugue4`'s known ones (S38, the CS head's step; the last third replaying the opening),
  not T3's.

**The critique** (one round, one critic: one FATAL, five MAJORs), folded:
- **F1, FATAL, confirmed:** REAPER reads one tempo (`reaper_render._tempo_bpm`). The first join rendered the fugue at
  the Adagio's 59: Dm/1002's FLAC lasted 272 s against the 212 s of its two tempos.
  - *Fold:* the rendered `.human.mid` carries ONE tempo, the fugue's ticks rescaled by its tempo over the toccata's
    (`join_midi(one_tempo=True)`, S6m.1's flattening).
  - The grid `.mid` keeps both tempos.
- **M1:** the humanised toccata releases past its bar line (Dm/1002: ticks 54076-54146 against 53760). *Fold:* the
  rendered fugue enters after the toccata's last event.
- **M2:** the seam evidence was overstated. §2.3 reads 911/1 and 913/3 as UNREAD, not open, and 910/1's tonic seam is
  an IAC where ours is an emphatic final close. *Fold:* the claim now rests on 910/1, 914/3 and 915/1 as read.
  Bob judges whether our close sounds like a section break or an end. The cadence pass over the two unread seams
  stays owed (S2.3).
- **M3:** a new CLI would duplicate `assembly.suite_composer`. *Fold:* the pair is DATA, `toccata_fugue` in
  `data/taxonomy/suites.yaml` (one consort, the toccata then `fugue4`), composed by `compose_suite`. The tool keeps
  only the join, the check and the render.
- **M4:** no seed retry behind his back. *Fold:* the fugue's seed is the suite's (`seed + 1009`). A fugue the planner
  refuses fails the run, naming it.
- **M5:** the join refused too little. *Fold:* one tempo per section is asserted, and the second section must start
  at offset 0, bar 1. The metre is the genres' own (both 4/4 only).
- **Minor, folded:**
  - The joined trace is the two traces, labelled, the fugue's bar offset stated.
  - The checker run over the joined `.note` is a smoke test only: each movement was gated by its own compose.
  - Engraving one score waits for shape (B).
- **Minor, not addressed:**
  - The CLOSE after the fugue, which Bach writes in 3 of 6 works.
  - Pairing the affects: the toccata draws its own; the fugue is `fugue4`'s Freude at 93.

### 6o.2 The first works, and Bob (2026-10-08)

`output\t3b`, `tools/toccata_fugue.py`. All errors 0, each rendered at about 215 s (the fugue at its own tempo):

| work | fugue seed | Bob | the seam |
|---|---|---|---|
| Gm/1005 | 1005 | **no BLOCKER: RELEASED** `toccata_fugue_Gm_1005_t3` | "works" |
| Dm/1002 | 1002 | BLOCKER b63 (fugue): a stretto minor ninth over B♮, unresolved | "properly made" |
| Dm/1002 | 1003 | -- (the fugue planner refuses the seed) | -- |
| Dm/1002 | 1001 | BLOCKER b30-32 (fugue): the exposition a tangle, four voices in an octave and a half | FLAW: no breath |
| C/1000 | 1000 | BLOCKER b31 (fugue): CS1 and CS2 a third apart share keys | FLAW: "stumbles" |
| D/1004 | 1006 | BLOCKER b38 (fugue): the tenor on the bass's subject head, then a struck semitone | "works and is clean" |

- **The seam holds** (S6o.1's prediction): no BLOCKER at any join. Two of five reads want a breath before the subject
  re-strikes the toccata's last note.
- **Four of five fugues are refused, and in the fugue.** The faults differ, but they share a likely cause: the
  ONE-PLAYER `fugue4`. `harpsichord4_hands` squeezes four voices into one player's register (Bob: *"two manuals would
  separate t1 from t0"*). `fugue4.yaml`'s own consort is `harpsichord4_woven`, and the one-harpsichordist fugue4 is
  recorded dark.
- *Next:* measure the same fugues on `harpsichord4_woven`.
- By bars, the work is about half intricate counterpoint (Bob on Dm/1002), against a sedate third before.
- The fugue is *"busy, not fierce"*: an eighth-note motor where Bach's toccata fugues run 16ths.

### 6o.3 The woven fugue (2026-10-08)

**The measurement** (`output\t3woven`): the four refused fugues composed on `fugue4`'s own consort,
`harpsichord4_woven` (four one-part players on one harpsichord; Bach's WTC homes; no one-player reach veto).
- All compose, errors 0, with fewer warnings (Dm/1002: 10 against 24 one-player). 45-58% of their notes move.
- **Bob, C/1000: no BLOCKER.** The b31 collision is now a FLAW (two inner parts tangle for half a bar). His recurring
  causes are fugue4's own: dissonances checked against moving notes, never held ones; unisons; register hops.
- **Bob, Dm/1002: BLOCKER at fugue b35**, the stretto's landing (a B-C-D cluster, unresolved). It is the SAME spot as
  the one-player b63 (63 - 28). That fault is the stretto's, not the consort's.
- **So the one-player squeeze accounts for some of the BLOCKERs, not all.**

**Built:** `compose_suite(consorts=)` and `tools/toccata_fugue.py --fugue-consort`: the fugue for four players on the
one harpsichord, the toccata kept the one player's. Delivered for his ear, labelled. Whether one player must play
the fugue is his call; the toccata's own formation stays one player.

**The woven works** (`output\t3c`, all errors 0):

| work | woven fugue seed | Bob on the fugue | released |
|---|---|---|---|
| C/1000 | 1000 | no BLOCKER | `toccata_fugue_C_1000_t3w` |
| Dm/1002 | 1001 | no BLOCKER (b34's stretto "close to a BLOCKER" at a slow tempo) | `toccata_fugue_Dm_1002_t3w` |
| D/1004 | 1006 | BLOCKER b28: the bass's E♯ against the tenor's held F♯ for a beat | -- |

With Gm/1005 (`_t3`, the one-player fugue), three of the four keys are delivered.

**His ear on `toccata_fugue_Gm_1005_t3`** (2026-10-08, relayed by the session he started):
- *"stutter at end of bar 9, bars 9-13 don't work, bars 14-27 are a dirge"*;
- then *"the intro is ok-ish but the rest isn't anything like bach's bwv910,11,12, etc"*.

That judges the toccata's BODY (T2, bars 9-27), not the fugue. He asked for a study of all Bach's keyboard toccatas
(what the sections after the opening are, musically), taken in its own worktree (`serenda-wt\toccata-study`,
`s/toccata-study`). It will land here as its own section. T2's body stands refused by his ear until then.

**Owed to `fugue4`'s lane** (the cause, not T3's): the stretto landing (Dm/1002 b35); dissonances against held notes;
unison collisions; the one-player squeeze.

## 6p. The study over every keyboard toccata: what comes after the opening (2026-10-08)

**His ear** on `toccata_fugue_Gm_1005_t3` (2026-10-08):
- *"stutter at end of bar 9, bars 9-13 don't work. bars 14-27 are a dirge"*;
- then *"the intro is ok-ish but the rest isn't anything like bach's bwv910,11,12, etc"*;
- then *"take the study from a fresh worktree. include all keyboard works"*.

**Why a new kind of study.** S6h-S6n each matched a SURFACE statistic of Bach's sections (struck onsets, texture
changes, speed changes, figured places) and closed its gap, and he still hears nothing like Bach. A statistic can be
met by music that is not made the way his is. This study reads what each section IS: its material, what is done with
it, its bass, its harmony, its joins.

**The slice:** every keyboard toccata `canonical.db` holds, and their nearest kin.
- Harpsichord: BWV 910-916 (912 at last: the corpus holds 111 of its bars), the Toccata of Partita 6 (830/1), the
  "toccatinas" 844, 969, 970 (doubtful attributions, read as such).
- The fantasias with fugue whose fantasias are free sections: 903, 904, 906, 944.
- Organ (the later lane, read now so the forms are compared once): 538/1, 540/1, 564, 565, 566.

**The method.**
1. `tools/research/toccata_digest.py`: a bar-by-bar view of a movement off `canonical.db` (each part's attacks, the stated
   chords, key areas, cadences and themes), and of one of OUR `.note` files in the same format (`--note`, the plan's
   harmony from its `.trace`). Digests in `output\toccata_study\digest\` and `ours\`.
2. Seven readers, one prompt (`output\toccata_study\reader_prompt.md`): six over Bach's works, one over ours (the four
   T2 toccata halves of `output\t3b`, and two `fugue4`s), BLIND to whose it is. Each cuts its movements into sections
   and answers, per section: speed, material (quoted), process, bass, harmony, texture, joins, what a listener
   remembers.
3. Not the analysis engine: it ran green over the 31 harpsichord movements, but its section layer is the template S2.1
   records (26 of 31 movements "through-composed", no invariant cell), so it cannot cut a toccata, and its output was
   not kept.

The readings, kept whole: `docs/Tier3_Design/toccata/study_2026-10-08/` (R1-R6 Bach, R7 ours, and the prompt).

### 6p.1 What Bach's sections are

Counted over 17 works: the seven harpsichord toccatas (912 as stored), 830/1, the fantasias 903, 904, 906 and 944,
and the organ's 538, 540, 564, 565 and 566. The "toccatinas" 844, 969 and 970 read unlike all of them (one tempo, no
fugue, literal da capo or AABB repeats, galant) and are left out, as their doubtful attribution suggests.

**Rules, n/n:**
1. **A section is ONE idea, stated in its first bars and carried through the section by one process: 17/17.**
   - The idea fills about 60-100% of the section's bars (R3: 75-100%; R1: 910's arioso and both 910/2 links 100%,
     911's Adagio 60% plus lines derived from it).
   - Every reader names the idea in a few notes:
     - 910/1's arioso: a repeated note broken by a chromatic step down, `F♯4 F♯4 F♯4 | E♯4 E4`, in every bar;
     - 911/1's Adagio: three rising eighths, two 16ths falling back, a long note, `G4 A♭4 B♭4 A♭4 G4 A♭4`, imitated in
       every part about once a bar;
     - 912/1's allegro: two rising sixths a step apart, tossed between the hands;
     - 913/3: one sighing repeated-note motif;
     - 916/2: a third up, steps down, in a suspension sequence.
2. **The process is SEQUENCE, then IMITATION: 17/17.** A model of one or two bars is transposed through a key path,
   often with the hands exchanged (invertible counterpoint), or a motif enters in each part in turn. Examples:
   - 910/2 b61-82: ONE bar, sequenced through a dozen keys, then turned upside down (b68: the arpeggio to the bass,
     the dotted figure to the top in thirds). 100% that bar.
   - 911/1 b5: a turning fall in three-voice stretto at one beat over a tonic pedal.
   - 538, 540: canons over pedal points, and falling chains of suspensions one step a bar.
   - Literal repetition is rare. Where an idea returns, it returns in another key or another part.
3. **A fast section that is not a fugue follows the opening in 6/7 harpsichord toccatas**, and it too is one idea:
   - 911/1 b5-11: imitative figuration over pedals;
   - 912/1 b11-63: a concerto allegro;
   - 913/1 b7-14: chords over a pedal;
   - 914/1-2: a sequence, then an imitative andante;
   - 915/2: a concerto allegro;
   - 916/1: the concerto.
   - 910 goes from its run straight to the arioso.
4. **The slow section is short (12-29 bars), its chords move a beat, and each of its parts has ONE character: 7/7
   harpsichord toccatas.** (A slow section holds one part or two: 914/3 is 21 bars of recitative, then 8 of arioso.)
   The characters:
   - a chordal arioso on one sighing figure (910/1, 913/1 b15-32, 916/2);
   - a motif imitated in four parts (911/1);
   - one bar sequenced, then inverted (910/2);
   - recitative: snaps, tremolos, runs over diminished chords (912/2, 914/3, 903 b50-80).
   - Its harmony moves far, through sharp keys (910's arioso: C♯, F♯, G♯m, B, E, C♯m), with suspension chains,
     chromatic bass lines, and diminished sevenths at the turns.
5. **The fugue carries the work:** 910 112/193 bars, 911 133/176, 913 239/296, 916 98/178, 566 185/229. Its subject
   is a small cell, sequenced. It runs in eighths and 16ths at a fast tempo (911/2, 913/4, 916/3), or 16ths
   throughout (914/4, 944); a moderate fugue in eighths is the exception (913/2).
6. **The opening plants the material the later sections use: 7 works.**
   - 910's flourish holds fugue I's head (`C♯ D C♯ B A G♯`), and its arioso's repeated-note chromatic sigh becomes
     fugue II's subject.
   - 911's neighbour cell returns in the fugue's interlude and its close.
   - A lower-neighbour cell runs through each of 913, 914 and 915; 913's last subject is the tail of its first.
   - 830's fugue episodes reuse the toccata's figure; 566's second fugue is its first subject in 3/4.
7. **Free runs break into the fugue and close it:** 910/3 b57, 911/2 b49 and b139, 944, 564/3, 566/4.
   - Sections join on a half close or an open dominant, by overlapping a chord, or by a run landing on the next chord.
   - The next section often begins with one voice alone.

### 6p.2 What ours are (R7, read blind)

- **One plan, four times.** Every toccata runs: a 3-4 bar run in 32nds; 4 bars at half the speed; a slow ornamented
  body of about 15 bars at two chords a bar; a 4-5 bar climb; a fixed cadence formula.
  - Whole sections are shared between works: D/1004's run is Dm/1002's in major, D's figuration is C's a step up,
    C and D end alike. Body bars recur across works (C b11 = D b19).
- **The bodies are mosaics, not developments.**
  - A run of one-bar cells over a planned progression (shake, snap, dotted descent, pickup cell, Lombard tenths).
  - The commonest cell covers a third to half the bars. Ideas return by REPETITION (Gm b14 = b20), never by
    sequence or imitation.
  - The inner parts sustain, and the soprano leads throughout: in R7's words, *"no idea governs the section"*.
- **The 4-bar fast section has no idea either:** *"a new 16th line each bar, no sequence"*.
- **The harmony stays near:** two chords a bar, near keys, no suspension chain, imperfect cadences inside.
  - The planned natural VI and VII sound on the RAISED degree in three works (Gm F♯ under VII, Dm B♮ under iv and VI,
    C's F♯ under VI in A minor).
- **The fugues are one design twice.**
  - 37-39 bars in eighths: a one-bar subject, five entries in five bars from the top down, an inversion, a middle in
    F, a stretto over a held tonic.
  - Each ends on the toccata's cadence formula dropped one or two octaves, and nothing but that formula binds the
    toccata to its fugue.

### 6p.3 The cause

**Ours is built bottom-up; Bach's sections are built top-down.**
- Ours: the body draws a CELL (an "idea kind" and a mined half-bar cell) for each bar or two, and realises it over a
  progression by a chordal search. The commonest cell and the variety of rates were the targets (S6i-S6k).
- Bach: a section has ONE idea, and a PROCESS (sequence, imitation, ritornello) carries it from its first bar to its
  close, through keys.

**S6k read the right numbers and took the wrong half as the spec.** Bach's Adagios do change speed every 1-2 bars
(S6k.1), but the change is the SURFACE of one idea in one process. 910's arioso varies its rhythm while every bar
sighs on the same repeated note. Building the variety and drawing a fresh cell per bar reproduced the surface and
discarded the idea. No later round could recover it, because each round measured the surface again: S6i struck
onsets, S6k speed changes, S6n figured places.

**This is not the chordal search's wall (S6n.4) alone.** A perfect realisation of the same plan would still be a
mosaic, because the plan holds no idea to carry.

### 6p.4 What a redesign must do (for his word; not a design yet)

1. **A section is planned as ONE idea plus ONE process,** over a key path, at Bach's grain: a chord a beat in the
   slow section. The processes, in order of reach:
   - (a) SEQUENCE of a one- or two-bar model, with the hands exchanged at a turn (910/2 b61-82, 916/2, the concerto
     episodes);
   - (b) IMITATION of a motif among the parts over a slow harmony or a pedal (911/1 b5-18);
   - (c) RITORNELLO: a theme returning in keys between figuration (912/1, 916/1, 540).
2. **The chain is Bach's:** the free opening (kept: his *"ok-ish"*); a fast section that is not a fugue (6/7); a short
   slow section of one character; the fugue as the work's weight; free runs into and out of it.
3. **The opening's cell is the work's material:** the fugue's subject and the slow section's idea derive from it
   (7 works, 6p.1 rule 6).
4. **What exists to build on:**
   - the imitative engine (invention, sinfonia, `fugue4`): imitation and episodes, with sequence devices
     (`D.sequence.up/down`);
   - the walk;
   - the `sectional` Form's spans (S6d).
   - Missing: a slow section realised as a sequence of a four-part model at a chord a beat, and shape (B)'s seam (S5):
     a span of the toccata rendered by another engine.
5. **Not addressed by this list:**
   - the fugue's length and speed, which is `fugue4`'s lane (S6o.3);
   - the organ form;
   - the S6m tempo question, which (2) may dissolve: the fast section is fast by its notes.

**SOURCE notes** (the readers', against their memory of the scores; carried, not acted on):
- **915's first stored movement holds 915/2 in its bars 22-82.** The main checkout's `canonical.db` dates from
  2026-09-29. The 2026-10-06 segmentation fix (S8) is not in it: its rebuild is owed.
- **Key headers:** 538/565 read "A minor" (both D minor, Dorian notation); 903/1 reads C major and 906/2 E♭ major (both
  minor).
- **Metres:** 916/3 and 906/1 group in compound time against their stated 3/4 and 4/4; 564/3 (6/8) is barred 4/4.
- **906/2 breaks off at b48:** the fugue is unfinished, as published.

## 6q. The slow section as ONE idea carried by SEQUENCE (design, 2026-10-08; his *"1. yes"* to S6p.4)

*Superseded 2026-10-09: the sequence body was retired on his ear and its code deleted (`toccata/toccata_implement.md`
S4i); the capriccio's idioms are `chordal`, `imitation`, `arioso` and `fast_arioso` (`data/taxonomy/legality.yaml`).
This section is the record.*

**His word** (2026-10-08, on S6p.4's three asks): *"1. yes"* to the redesign, *"2. yes"* to the commit, *"3. give me
the cli"* for the corpus rebuild. The rebuild ran GREEN at 11:45 (certify, 0 violations): 915's preferred first
movement is now `bwv0915_01.mid` alone, 16 bars of 3/2, its second and third their own movements, so S6p's SOURCE note
on 915 is closed.

**The stage.** S6p.4 names three processes in order of reach and a chain to restore. This stage builds the first: the
body after the opening becomes ONE model carried by SEQUENCE through a path of local keys, with the hands exchanged at
a turn -- Bach's 910/2 b61-82, the one four-part slow sequence among the 17 works. The opening (his *"ok-ish"*), the
approach and the close stand; the fugue stays T3a's assembly. The chain's reorder (a fast section before the slow one;
the fugue as the work's weight), imitation (b), ritornello (c) and the opening's cell as the work's material (S6p.4
item 3) are later stages, named in 6q.3.

### 6q.1 The study: what a sequence section is, measured

`tools/research/toccata_seq_study.py` reads every section S6p's readers called a sequence (24, `SECTIONS`) bar by bar off
`canonical.db`. A bar RESTATES an earlier bar when, pairing its parts with the earlier bar's, at least 0.6 of its
attacks lie in pairs of the same rhythm and the same intervals diatonically (each within a semitone, in the same
direction; one interval in eight free, because the figure's last two notes turn into the NEXT link: 910/2 b62's `A G`
against b63's `A G♯`). The step is the pairs' median move; an EXCHANGE is a restatement whose pairs cross parts. The
corpus's `tHarmony` withholds its chords over 20 of the 24 sections, so the harmony is read off the notes: the bass's
first attack (the FRAME), its last (the ARRIVAL) and the pitch classes attacked in the second half.

| section | bars | parts | links | model | steps (semitones) | runs | exchange |
|---|---|---|---|---|---|---|---|
| 910/2 b61-82 sequential Adagio | 22 | 4, then 3 | 18 | 1 bar | -2 -4 +2 +2 +5 -2 / -3 -2 -5 -2 +5 / +2 +2 +1 +2 +2 | -2 +3 -5 +6 | b67: the figure to the bass, the climb to the top in thirds, the tenor silent from b68; the layout back at b80 |
| 912/1 b11-17 concerto (a) | 7 | 2-3 | 4 | 1 | +7 -2 -2 | +1 -2 | b15: the theme swaps hands |
| 912/1 b18-32 concerto (b) | 15 | 2 | 8 | 2 | +8 0 -3 +7 +7 | | b20-22: eighths and 16ths change hands |
| 913/2 b18-21 episode in thirds | 4 | 2 | 2 | 1 | +2 | | |
| 913/2 b63-66 tenor scale sequence | 4 | 3 | 2 | 1 | -4 | | |
| 913/4 b63-67 suspension sequence (3/4) | 5 | 3 | 5 | 1 | -2 -2 -2 -1 | -4 | |
| 914/1 b1-5 solo run (3/4) | 5 | 1 | 3 | 1-2 | +5 +3 | +2 | |
| 904/1 b20-29 (m) alternating (2/2) | 10 | 3-4 | 7 | 1 | 0 +1 +1 +1 -1 | +3 | b24-27: the motif alternates between two parts every bar |
| 904/1 b13-19 (m) passed down (2/2) | 7 | 3-4 | 3 | 1-2 | -5 -6 | -2 | b14, b16 |
| 916/2 b7-21 suspension chain | 15 | 4 | 2 | | | | the motif passes part to part, never a bar transposed whole: IMITATION (b), not sequence |
| 944/2 b46-52, 911/2 b95-119, 916/1's episodes | | | 0 | | | | restated over two bars or by key, not bar for bar: two-bar links and ritornello episodes the one-bar read misses |

**Rules (n/n over the sections that sequence bar for bar):**
1. **The model is ONE bar** (7/8; 912/1's (b) is two), and its restatements fill the section: 910/2 18 of 22 bars,
   913/4 5/5, 904/1 7/10.
2. **The step is a second, mostly.** In degrees of the home key 910/2's nineteen steps read
   `-1 -2 +1 +1 +3 +1 | -1 -1 -2 -1 +3 -1 | +3 +1 +1 +1 +1 +1 | -3`: twelve seconds, three thirds, four fourths. The
   fourths and the last third are the TURNS: a run of seconds in one direction (2-6 links) ends with a leap the other
   way. 913/4 falls by seconds four times, 904/1 rises by seconds three times.
3. **A link is V7 -> x, a chord a half bar, x its local tonic** (910/2, all 18 links: the bass climbs 5-6-7-1 of x
   under the alto's 7-1-2-1 in tenths, the tenor holds 5, the top holds V7's seventh then breaks x's chord in 16ths;
   944/2's four links are the same V7-I over two bars). x takes the mode of its degree's diatonic triad in the home
   key: F♯ minor's VI and VII are D and E major, its iv B minor, its v the natural minor's C♯ MINOR (b67:
   `{C♯ E G♯ B}`); ii, the one diminished degree, is G♯ MINOR (b61), so a diminished degree sounds as a minor key.
4. **Every link's leading tone is chromatic to the home key** where x's dominant needs it (S6p.1's "every bar has a
   chromatic leading note": F𝄪, E♯, B♯), and the bass's climb takes x's raised 6 and 7, the ascending melodic minor:
   `C♯ D♯ E♯ F♯` under F♯ minor.
5. **The join.** The figure's last two 32nds turn into the next link's first note: its upper neighbour, then the
   semitone below it (b61-62 `B A♯ | B`, b63-64 `A G♯ | A`, b64-65 `B A♯ | B`, b66-67 `F♯ F | F♯`; b62-63 and
   b65-66 take the note itself for the second). One interval of the model is therefore the link's, not the model's.
6. **The hands exchange at a turn** (910/2 b67 after six links; 912/1 and 904/1 every bar): the figure goes to the
   bass an octave down, the dotted climb to the top doubled a third below, the tenor's held fifth to the alto an
   octave up, and the tenor falls silent: four parts become three for the twelve exchanged links. The plain layout
   returns for the last three (b80-82).
7. **The section is 22 bars in three groups, 6 plain, 12 exchanged, 3 plain.** It starts on ii (G♯ minor, after a
   close in the tonic major) and ends by a third down onto the tonic.

**What the one-bar read misses** (carried, not acted on): 916/2's chain is imitation over a bass falling in fifths
(process b); 944/2's suspension sequence is a two-bar link; 916/1's episodes restate by KEY (D, E minor, B minor), six
bars each, the ritornello's (c). None is this stage's.

### 6q.2 The design

**The witness** (`data/mined/toccata/seq.yaml`, `tools/mine_toccata_sequences.py`, loaded by
`planner.sequence_witnesses`): one `sequence` row per section that sequences bar for bar in a one-bar model with three
or more links, measured by `toccata_seq_study`'s own functions (A007): its work, metre, home key and bars; its
`start_degree` (the first link's tonic as a degree of the home key); its `steps` in degrees, in order; its `groups`
(`[layout, links]` in order; 910/2: plain 6, exchanged 12, plain 3); and its MODELS, the first bar of each layout's
group, one line per part in register order (highest first attack first), each a list of attacks `[onset, [[pos,
raise], ...]]`: the onset inside the bar, and each note as its diatonic POSITION in the link's key
(`theory.harmony_scale.diatonic_pos_of_midi` on the key's natural scale) with `raise` 1 where the pitch is the natural
a semitone below, raised (the sharp-only reading, #0360: E♯ is E raised, D♯ is D raised). The figure's JOIN, its
attacks in the bar's last 16th, is counted (`join`) and never stored: it is the next link's (rule 5). A row of another
metre is never drawn (S6d.2's F1). The 4/4 pool is 910/2, and the design says so rather than pad it: the two- and
three-part sequences (912/1, 913/2, 911/2) are the fast music's, and join the pool when that stage reads them.

**The draw** (`planner.sequence_draw`, its own salt, A005): one row, taken whole, from the piece's metre.

**The layout** (`composition_model.sectional_layout`, `sectional_sequence`): the sectional Form's IDIOM names the
body's process (`legality.yaml` `forms: sectional`, `legal_idioms: [chordal, sequence]`), and the toccata genre
pins `idiom: sequence` (until 2026-10-09: `chordal` since, toccata_implement.md S4i); `--idiom chordal` composes S6h-S6n's body (6q.5 M0: the brief may not grow a field). Under it the body is ONE home area, the key journey the home key
alone: the sequence IS the journey. Its length and the approach are the drawn `adagio_body` row's, as before. The
body's bars before the approach are the LINKS: `n` = `chordal_end - body_start`, 10-20 on the five rows.

**The path** (`planner.sequence_path`): the links' tonics as degrees of the home key. Link 1 is HOME (6q.5 M5);
link `i` adds the row's step `i-1`, in order, taken whole; the LAST link is the tonic whatever the
row's step would give (Bach's own last step is the one that lands home). The groups are the row's, the last stretched
or cut so the plain layout plays the last links: plain 6, exchanged `n - 9`, plain 3 for `n` of 10 or more; plain
throughout under that. A row shorter than `n - 1` steps refuses, naming the row and the body (910/2's 19 steps cover
20 links, the longest body).

**The link's harmony** (`planner.sequence_keys`): a link's key is `key_planner.degree_key(home, degree)`, and MINOR
where that is None (the diminished degree, rule 3). After the grid is planned (`plan_harmonic_grid`, the link bars
passed as `authored` and `walked`, so no prep, pivot or clock touches them), each link bar's slots are REPLACED by
two (the precedent: `_hold_groups`, S6d.2 M4): `[bar, half)` the dominant seventh of x -- `local_key` x's key,
numeral `V7`, function `D`, the root a fifth above x, `chord_pcs` the four, `raised_natural_pcs` the chord's pcs
outside x's natural scale read as raised naturals (a minor x's leading tone); `[half, bar)` x's triad, numeral `I`
or `i`, function `T`. The spelling then follows the link's key (`output.spelling` reads each note's own degree and
key), so D major's link carries F♯ and C♯ and F♯ minor's dominant E♯, as Bach writes them. `_keys_agree` checks a
SEQUENCE span's slots against its links' keys, not one `from_key`.

**The lines** (`planner.sequence_lines`, `planner.sequence_pitch`): for each link, each part's attacks from its
layout's model: pitch = `diatonic_pos_to_midi(pos, root of x, natural scale of x's mode)` plus the raise. The
register: one OCTAVE SHIFT for the whole section, the one that keeps most of the first link's notes inside their hands'
ranges (the model's voicing kept whole); then, per link, a part whose line would leave its hand's range (`hand_range`)
is folded an octave toward it, traced. Every attack's sounding stack must be holdable (`body_can_hold` over the
formation's reach bodies); where a fold breaks that the other fold is taken, and a link neither fold holds refuses,
naming the bar (playability is the one hard floor, § *Out of the rut*). The JOIN (rule 5, as folded in 6q.5 M2): the figure line's
last two 32nds are the next link's first figure note itself, then the semitone below it, written once the links are
seated and only where the next figure lies in the same part. A part with no line in its layout
(the exchanged tenor) is silent. A two-note attack (the exchanged top's thirds) is two notes at one onset in one part,
as the struck support's members are.

**The plan** (`planner.sequence_plan.plan_sequence_body`, `common.domain_sequence.SequencePlan`): the whole body's
lines per part and the links' keys, planned once at plan time and emitted span by span (`realizer.realize_sequence`,
one SEQUENCE span per group, the new family `FIGURE_FAMILY_SEQUENCE` in `sectional.py`'s realizer registry). The
approach reads the body's last pitches as it reads the chordal plan's (`last`, `lines`), so `plan_approach` takes
either plan.

**Unchanged:** T1's opening and its half close; the approach; the close; the chordal body (`body_process: chordal`
composes it as before, and the Form's other spans are byte-identical); T3a's assembly.

**Code.** New: `common/domain_sequence.py`, `planner/sequence_witnesses.py`, `sequence_draw.py`, `sequence_path.py`,
`sequence_keys.py`, `sequence_pitch.py`, `sequence_lines.py`, `sequence_plan.py`, `realizer/realize_sequence.py`,
`tools/mine_toccata_sequences.py`, `data/mined/toccata/seq.yaml`, `tests/toccata_sequence_test.py`. Changed:
`constants_sweep.py` and `constants.py` (the family), `sectional.py`, `sectional_layout.py`, `sectional_body.py`,
`sectional_sections.py`, `sectional_plan.py`, `sectional_chordal.py` (the approach's plan type), `brief_keys.py`,
`domain_brief.py`, `brief_resolver.py`, `toccata.yaml`. Each new module under M008.

### 6q.3 What this stage does not address (named, not hidden)

- The chain's ORDER (S6p.4 item 2): a fast section before the slow one, and the fugue's weight. The toccata still
  runs opening -> slow body -> approach -> close (-> fugue by assembly).
- Imitation (b) and ritornello (c); the two- and three-part sequences of the fast music (912/1, 913/2, 911/2) stay
  unread by the composer.
- The opening's cell as the work's material (item 3).
- The pool of one 4/4 row: every piece carries 910/2's model, varied by key, by path length and by the register
  folds. More models come with the fast section's study.
- A chord a BEAT (6p.1 rule 4): a link is a chord a half bar, the bass's climb making the beats.
- The seam into the first link: the opening's half close (V) into V7 of ii. Bach's 910 enters its sequence from a
  tonic close; Bob reads whether V -> V7/ii -> ii sounds as an entry or a jolt.
- 2/2 and 3/4 rows (904/1, 913/4, 914/1): measured, never drawn.

### 6q.4 Prediction (the four seeds, E012: C/1000, D/1004 `--affect Majestaet`, Dm/1002, Gm/1005; `output\toccata\s6q`)

The BEFORE pieces are composed in this checkout (`output\toccata\s6q_before`: E011's patch recipe, the same seeds
before and after).
- The body bars move entirely: every body note differs, above 95% of the body's notes and above 60% of the piece's.
  The opening (bars 1-8), the approach and the close are byte-identical.
- One figure in every link bar: the top (plain links) or the bass (exchanged links) attacks 11 times a bar in 16ths,
  the other parts 4-5 times, the tenor silent in the exchanged links. `toccata_seq_study` on our `.note` reads 14 or
  more of 16 links as restatements of the bar before (the first link of each layout and the last are not).
- Errors 0: no `literal_repeat` (no two links are identical), `range` kept by the folds, `hand_reach` by the hold
  check. Warnings: `unwarranted_chromatic` on a join's lower neighbour where the figural warrant does not reach it
  (expected 0), parallels at the folds (a few).
- Bob, blind, on Gm/1005 and C/1000: hears ONE idea carried through the body by sequence, names the hand exchange,
  and no BLOCKER in the body. His likely faults: the seam from the opening's V into V7/ii (6q.3), and the register
  where a run of six rising links lifts the figure.
- Hard stops: a follow-on fault, a second recompose, a surprise.

### 6q.5 The critique (one round, one critic: no FATAL, six MAJORs), folded, and two causes the first compose found

The critique, folded (6q.2 above is amended where it disagreed; each line names the build):
- **M0 (the build's own, at M008):** `ResolvedBrief` sits at its statement cap, so the body's process is the Form's
  IDIOM, the taxonomy's own surface axis (`legality.yaml`, `VALID_IDIOMS` gains `sequence`), not a new brief field.
- **M1, the row:** the miner reads `groups` from the figure's part (the busiest line, the top in plain links, the bass
  in exchanged), and the models from the first LINKED bar of each layout (b61, b68): 910/2 is plain 6, exchanged 13,
  plain 2 over b61-81, 20 steps; b82 is the close (both thirds), no link. A link is a bar whose first half spells one
  dominant seventh whole and whose second half sounds one third of x (`mine_toccata_sequences.link_tonic`).
- **M2, the join:** the next figure's first note, then the semitone below (11 of Bach's 19), never its upper neighbour
  (the step chromatic at iv -> v: an `unwarranted_chromatic`, an ERROR kind, not the warning 6q.4 named).
- **M3, the close:** `sectional_close` reads a SEQUENCE plan's last pitches and its bass for the floor.
- **M4, a major home:** its diminished vii is no key, so a step landing there goes one degree further the same way
  (`sequence_path._next`); a minor home's diminished ii sounds minor, as 910/2's G# minor.
- **M5, the entry:** link 1 is the TONIC, so the opening's half close (V) is answered by V7 -> i: an entry, not two
  dominants a tone apart.
- **M6, the register:** one shift over EVERY link's notes, and a link that leaves a hand folds WHOLE; a part alone
  last. The exchanged bass figure climbs past the left hand (to F#4 and its join), so a three-line model fills the
  parts from the TOP: the foundation rests, the figure rides the last inner part (either hand).
- **Minor, folded:** the study reads our `.note` (`toccata_seq_study.py --note --range`); the walk never covers the
  link bars (their roots are the path's, spliced after the walk: walking them as one home area refused C/1000); a
  path whose next-to-last link would already be home takes the row's next step (D/1004 ended `A D D`).

**The first compose (Dm/1002) and its two causes.** 10 errors, all `unwarranted_chromatic`: the witness's raise was
applied in MAJOR links (C major's A# and G#). The raise is the ascending melodic minor's sixth and seventh, so it
sounds in a minor link only, and the loader refuses a raise off those degrees. And the links jumped an octave where a
key's root lies above the previous one's (positions count from each key's own root): each link now follows the one
before by the path's SIGNED step (`sequence_pitch.link_offsets`). The second compose: errors 0, and 18 `voice_unison`
with 18 `hand_reach` where the alto HELD a half under the top's 16ths: values were read as the gap, where Bach's alto
ends on a quarter. The witness now states each attack's WRITTEN value (the gap to the next attack; a line's last
attack, its gate rounded up to a plain value), as Bach notates b61-81.

### 6q.6 The composes (`output\toccata\s6q`, the four seeds; before: `output\toccata\s6q_before`)

| piece | links (from bar) | path | errors | warnings | moved | links restating the bar before |
|---|---|---|---|---|---|---|
| C/1000 | 16 (8) | C Am F G Am Dm Em Am G Em Dm Am G C Dm C | 0 | 34 | 0.77 | 12/16 |
| D/1004 Majestaet | 15 (9) | D Bm G A Bm Em F#m Bm A F#m Em Bm A Bm D | 0 | 33 | 0.61 | 11/15 |
| Dm/1002 | 16 (9) | Dm C Am Bb C F Gm C Bb Gm F C Bb Em F Dm | 0 | 28 | 0.69 | 12/16 |
| Gm/1005 | 16 (8) | Gm F Dm Eb F Bb Cm F Eb Cm Bb F Eb Am Bb Gm | 0 | 31 | 0.84 | 12/16 |

- Every link inside a layout restates the bar before. The chain breaks only where the design breaks it: at each
  layout seam the figure changes hands without a join, and each layout's first link starts it again (6q.4 predicted
  14 of 16 before the seam rule was folded).
- The warnings are the model's own: `voice_unison` and `hand_reach` where the top's 16th touches the alto's eighth
  (910/2 b62 beat 2.75 writes the same: a2 G#4 at 2.5, a1 G#4 at 2.75), `parallel_perfect` in the climb's tenths
  with the tenor's held fifth at the half bar.

**Bob, blind** (Gm/1005, C/1000; `output\toccata\s6q\bob`): **no BLOCKER on either: RELEASED**, delivered for his ear
as `toccata_Gm_1005_s6q` and `toccata_C_1000_s6q`.
- Both hear ONE idea carried from bar 8, the thing S6p found missing. Gm: *"a held seventh, two parts rising in
  parallel tenths in a dotted rhythm, a resolution on beat 3, then a broken-chord 16th-note tail ... each bar a
  dominant-to-tonic cadence in a new key"*; both name the exchange at bar 14 (*"genuine invertible counterpoint,
  entered and left as a marked event"*).
- **Their shared main FLAW:** sixteen one-bar cadences through a key order with no pattern they can hear, and links
  returning verbatim where the path revisits a key (C: b12 = b9; Gm: b12 = b9, b19 = b15). It is the cause both reads
  share. The path is 910/2's own degree path, and Bach's 910/2 revisits F# minor the same way (b62, b64-65), so the
  fault is Bach's (the override, way_of_working.md): logged, not fixed. What Bach has that ours lacks may be the
  LENGTH: his 22 bars sit between a fugue and a close, ours is the whole body after the opening. That is the chain's
  order (6q.3, S6p.4 item 2), the next stage.
- **Other FLAWs, each once:** the key-change jolts at the turns (Gm b20-22: Eb to E7 over D, A minor to F7); the alto
  never leads (Bach's alto does not either); the top's 16th strikes the alto's held key at beat 2.75 (910/2 b62 the
  same); the exchanged links float, with no root position for eight bars (Bach's 4/2 -> 6 chain, the same).

## 6r. The fragment study implemented: the gap measured, the engine mapped, a staged plan (2026-10-08; for his word)

The record is `toccata/toccata_implement.md`. In brief:
- **Measured with Bach's own rulers** (the study tools given a `.note` reader, `tools/research/note_movement.py`,
  `tools/research/note_plan.py`), our toccata's fugue is closest to Bach's in its filler share.
- **It is farthest in five places:**
  - its motor is slow (5.4-7.6 top-line strikes a bar against 7.0-13.1; Bob's *"eighth-note motor"*, S6o.2);
  - its episodes are no sequences (Bach's detector labels 11-71% of his fugues' bars, 0-8% of ours: the march hands
    a half-bar cell from part to part over held tones);
  - its exposition strikes chords (1.7 a bar against 0.25: the three certified lines share one downbeat and grid);
  - its planned key order is the inventions' (relative first in 1 of 4, against 8/9);
  - its restatements are literal (pitch-varied 17% against 32%).
- **The toccata half** (S6q) now repeats more than Bach's free sections and Adagios (76-87% against 28-69%); that is
  this section's chain-order stage, not 6r's.
- **Staged, smallest reach first, each keyed to the toccata's fugue alone** (a `suites.yaml` per-movement override and
  a brief field, so `fugue4` stays byte-identical):
  - D1, light the walk (his approved episode texture, built and dark);
  - E0, measure the library's coincident attacks and 16th share;
  - R0, room in `ResolvedBrief`;
  - E1, rank the toccata's subject draw (complementary rhythm, a 16th motor);
  - C1, relative first and the flat side after, as a rank over the existing route draw.
- **Not staged until he decides:**
  - a restated BAR in the walk (its node is a half bar; holding it is Bob's "one machine");
  - a varied entry (after a measurement of where Bach's variation lives);
  - the fugue's length and voice count;
  - the subject's route.
- Nothing is built (`toccata_implement.md` S6).
- **Bob, blind, on six of Bach's harpsichord toccatas** (`toccata/toccata_bob_bach.md`, his request the same day):
  all six "competent", one BLOCKER in about 1,180 bars, which is Bach's own (911's suspension chain struck through by
  the soprano, verified in the stored gates). The FLAWs he names in Bach are the kinds he names in ours:
  - a key struck while another part holds it;
  - brief crossings;
  - one cell repeated over one harmony.

  They are the override's precedent, site by site.
- **Since built** (`toccata_implement.md` S4a-S4c): the walk lit (D1), the middle statements varied (V), and the
  omissions (S4c): ranked variants, countersubjects LOCKED or NOT KEPT, entries paired, episodes that modulate, varied
  laps, the walk's material varied, a returning sequence, the opening's cell ranking the fugue's subject draw, and
  **S6q's body as short chains of changing models** (`planner.sequence_link_variation`, `sequence_figure`, S4d: the
  figure turned, thinned or varied every 1-3 links at the toccatas' mined odds; the suite's toccata movement names the
  slice, `toccata.yaml` keeps S6q's unvaried body). Measured weak (S4d): the accompaniment's V7 -> I engine still
  restates every bar.

## 6s. The chain's order: a FAST section, then the slow section, then the fugue (2026-10-09; S6p.4 item 2)

**Numbering.** The brief for this stage named it S6r; S6r was taken the same day by the fragment study's pointer (above),
so the chain's order is S6s.

**What changed under the brief** (read in `workflow/completed/` before designing, as the brief asked): his ear retired
the SEQUENCE body (2026-10-09, `toccata/toccata_implement.md` S4i: *"retire sequence"*), so the S6q body is not the
slow section here and does not shrink; the ARIOSO (S4f, *"both arioso2 are excellent"*) is the approved slow section,
the CHORDAL body (S6n, *"both approved"*, S4i) the approved fast counterpoint; the genre is the CAPRICCIO (S4h's rename);
`capriccio_work` draws `arioso` or `fast` per seed (S4g, S4i). What does not exist is Bach's ORDER: every capriccio has
ONE body after its opening, slow or fast, never a fast section and THEN the slow one (6/7 of his harpsichord toccatas).

### 6s.1 The study: Bach's fast sections that are not fugues

Measured off `canonical.db` (`tools/research/toccata_seq_study.py --section`, `tools/research/toccata_digest.py --bars`), each section the
S6p readers' (R1-R3).

| section | bars | keys | restated bars (S6q ruler) | parts | speed | bass | ends | then |
|---|---|---|---|---|---|---|---|---|
| 911/1 b5-11 | 7 | C minor throughout (IAC b10) | **0/7** | 3-4 | 16ths, 32nds | struck tonic C3 (b5 whole), pedal figures on G2 | **HC**, G2 whole (b11) | Adagio, 18 bars, opening on a deceptive cadence |
| 913/1 b7-14 | 8 | D minor throughout | **0/8** | 3 | 8ths, 16ths | `D3+D2` struck on beats 1 and 3 (b9-11) | **on V** (A, b15 beat 1) | suspensions, 18 bars, opening on a rolled A chord |
| 914/1 b6-13 (3/4) | 8 | E minor -> E major | 2/8 | 1-3 | 16ths | B pedal (b9) | PAC, E major held | the imitative andante (28) |
| 912/1 b11-63 | 53 | D Bm A E Bm A D F#m Bm D | 19/53 | 2 | 8ths, 16ths | struck under the theme, walking under (b) | PAC + a 4-bar close | the Adagio recitative (12) |
| 915/2 b1-50 | 50 | Bb F Bb Gm Dm Gm Bb | 8/50 | 2-4 | 8ths, 16ths | the dactyls or the leaps | turned aside onto D7 | the Adagio recitative (16) |
| 916/1 b1-39 (+ b40-56) | 56 | G D G Em Bm (circle) G | 2/39 | 3 | 16ths | struck in the tutti | a bare tonic | the Adagio (24) |

Rules, n/n:
1. **Two kinds, by length.** SHORT (911, 913, 914: 7-8 bars, inside the first movement) and the CONCERTO allegro
   (912, 915, 916: 50-56 bars, a ritornello through 5-10 keys, a movement's weight of its own).
2. **The short kind stays in the home key (3/3), over the tonic struck as a pedal (2/2 4/4), and ends on V or the tonic
   with a close (911 HC, 913 on V, 914 PAC)**; the slow section then starts, often off the key (911's deceptive
   cadence) and with a thick chord (913/1 b15's rolled A).
3. **It is not a sequence: 0 of 7 and 0 of 8 bars restate by the ruler that finds 910/2's sequence (21 of 22).** It is
   one figure developed among the parts: 911's falling turn (a) in three-voice stretto at a beat, then its pedal figure
   (b) imitated bass -> tenor -> top (b8-9); 913's inner cell under a treble climbing in eighths. Every bar differs.
4. **The first movement's proportions** (run, fast, slow, close): 911/1 4 + 7 + 18 + 4 = 33 bars; 913/1 6 + 8 + 18 =
   32. Ours (the `arioso` capriccio, BEFORE below) is 27-28: the sweep and opening 7-8, the arioso 15-16, the close.
   Adding a short fast section of 7-8 bars gives 34-36, Bach's first movement.

The CONCERTO kind is S6p.4's process (c), ritornello: not this stage (named below).

### 6s.2 The design

A new sectional idiom, **`fast_arioso`**: the capriccio's body is TWO sections in Bach's order, one chordal plan
across both (one search, one bass walk, so the join is a seam of the plan, not of two engines).
1. **The layout** (`composition_model.sectional_layout`): the body's key areas are a FAST area, the home key for
   `FAST_BARS` drawn on its own salt from Bach's three short fast sections (7, 8, 8: 911/1 b5-11, 913/1 b7-14, 914/1
   b6-13), then the arioso's areas exactly as the `arioso` idiom draws them (`body_areas` of the seed's `t2` row),
   starting after it. `Layout.slow_start` names the arioso's first bar (None on every other idiom).
2. **The fast section is ONE COUNTER idea** (`planner.fast_plan`, `composition_model.sectional_fast`): the chordal body's
   approved kind (S6n, the fast sections' counterpoint at the 16th, `fast_cells`), but ONE idea over the whole section,
   not the chain's mosaic: its SUBJECT (a fast cell) developed by `idea_plan`'s cycle -- the subject, then its ANSWER
   (the top's and the bass's lines exchanged: the figure in the bass, Bach's invertible counterpoint, 912/1 and 916/1
   swap their figures between the hands); the VARIANT and its answer; the inverted answer and the subject -- three
   bars a turn, so no bar restates the one before or the one before that (rule 3); one rhythmic device for the
   idea; its last half bar fragmented onto the half close. The subject and the variant are drawn in Bach's-count order
   (weighted, on the section's own salt), the first whose half bars all PLAY over this section's harmony
   (`chordal_figure.playable_top`, the test `_playable` realises them by), else the one playing the most; a half bar
   that cannot play yields as every chordal body's does (S6n.5), traced.
   *Superseded by the critique's F1, M1 and M2 (S6s.3): the fold below rules.*
3. **The half close** (`composition_model.sectional_plan._roots`): the fast section's last two bars are fixed as the
   opening's are (`tail_roots`: the final prep's V/V then V where the close takes one, its applied V/V placed by
   `_secondaries`), so the fast section ends on V as 911 and 913 do. Bars elsewhere are walked as now. *Folded (M3):*
   its first bar is fixed on the TONIC, which the opening's half close resolves to (911/1 b5, 913/1 b7-9).
4. **The join** (`composition_model.sectional_arioso.arioso_entry`): the arioso's struck entry (its bass in octaves
   where the hands hold it, S4f item 5) moves from the body's first strike to the arioso's first, the slow section's
   join (913/1 b15, 911/1 b30): on the `arioso` idiom the two are the same bar, so it is unchanged there.
5. **The arioso** is S4f's, over its own bars (`arioso_ideas` takes its start and bars, not the body's).
6. **The work.** `suites.yaml`: a fixed occasion `capriccio_fast_arioso_fugue` (the capriccio `fast_arioso`, then the
   fugue as in `capriccio_fugue`), and a third chain `fast_arioso` in `capriccio_work` (911's, 913's and 914's order),
   each chain still weighed equal (his *"different seeds should produce toccatas with different structures"*).
   `arioso`, `chordal`, `sequence`, `imitation` and every suite stand unchanged.

**What the goal requires that this does not address (named, not hidden):**
- the PEDAL: Bach's short fast sections strike the tonic under changing chords (913/1 b9-11, 911/1 b5); our bass
  strikes each half bar's root (the chordal plan's contract), so the fast section walks its bass;
- 911's STRETTO at one beat: the cycle passes the figure at the half bar, top and bass only (the inner parts walk);
- the CONCERTO allegro (912, 915, 916): ritornello, process (c);
- the fugue as the work's WEIGHT: ours is 31-42 bars against a first movement of 34-36 (Bach's 911: 143 against 33),
  the fugue's length being `fugue4`'s lane and his decision (`toccata_implement.md` S6 item 3);
- the opening's cell as the fast section's material (S6p.4 item 3): the fugue's draw already ranks against it
  (`head_from: opening`); the fast subject is drawn by Bach's counts;
- free runs into and out of the fugue (6p.1 rule 7).

### 6s.3 The critique (one round, one critic, build and music): 1 FATAL, 5 MAJOR, 4 MINOR, folded; where it and S6s.2 differ, THIS RULES

- **F1 (the cycle wraps).** `idea_plan._cycle` is three bars (`order[bar % 3]`); COUNTER ideas were 2-3 bars, so in an
  approved body it never wrapped. Over 7-8 bars bars 3-5 replay bars 0-2 role for role -- the A-B-A-B Bob heard in
  S4i -- and the S6q ruler (lags 1-2) would pass it by construction. *Fold* (`planner.fast_plan`): TWO TURNS and a
  LIQUIDATION. Turn 1 is the cycle (S|AS, I|AI, AI|S); turn 2, under another device where one applies, three OTHER
  pairings (S|AI, AS|S, AI|I), so no bar repeats a pairing of the three bars before it, nor that pairing with the hands
  exchanged (the ruler pairs parts across); the last 1-2 bars hand the forms' fragments bass to top into the half close
  (fAS|fS, fAI|fI: 911/1 b8-10's figure climbing through the parts). A test refuses a lag-1-3 repeat.
- **M1 (the variant is no variation).** A second cell of another rhythm is a second idea. *Fold:* ONE subject, its four
  forms: S, I (S inverted in place, `CellRow.mirrored`), and their answers AS, AI (the figure in the bass).
- **M2 (the answer often exchanges nothing).** `CellRow.answered` keeps a leaping bass in its part: 162 of the 413
  COUNTER cells. *Fold:* the subjects are the cells whose answer exchanges (`CellRow.exchanges`, the rule `answered`
  already used, now one property).
- **M3 (no tonic arrival; two identical half closes).** *Fold:* the fast section's first bar fixed on the tonic (S6s.2
  item 3).
- **M4 (fast against slow at one tempo).** The capriccio is one tempo (59); the arioso carries 32nd ornaments in about
  half its stretches. *Folded as a prediction:* the fast section's attacks a beat at least 1.5 times the arioso's. The
  tempo change (S6m) stays unaddressed, named.
- **M5 (the prediction's refuting measures).** *Folded* into S6s.4: the bass's line kept, yields, no cell but the
  subject's forms, lags 1-3, the first bar's tonic, the arioso's held half bars against BEFORE's.
- **Minor, folded:** (m1) the yield rule stated as built -- a half bar that cannot play yields to another form of the
  subject, never to another cell (`sectional_fast`); (m2) the arioso's plan fields that must match BEFORE are the
  sigh, its stretch cuts, devices and ornament flags, shifted; its CARRIERS and register may move (`_carried` and the
  arch read the new harmony and length); (m3) the subject's last half bar is tested against the arioso's first slot;
  (m4) the third chain moves four seeds of 1000-1011 -- **1003 and 1010 from `arioso`, 1005 and 1009 from `fast`** --
  every other keeps its chain.
- **Build checks that pass (the critic's):** prepending the home area leaves `merged_areas`, the journey, `_keys_agree`
  and the approach intact; the arioso's first bar becomes a seam (no note held across the join); `_pivots` skips the
  fixed half close; neither `plan_bass` nor the search branches on the idea kind. Where the close takes no dominant
  prep, `tail_roots` gives the terminal contract and the fast section ends on I, not 911's half close (per seed, below).

### 6s.4 Prediction (`output\s6s\after`, the four E012 seeds, the capriccio movement alone, `--idiom fast_arioso`; BEFORE `output\s6s\before`, the same seeds `--idiom arioso`)

**This rules over the first prediction kept below it** (S6s.3's folds), additions marked:
- the fast section: ONE subject (trace), its forms in the order S6s.3 F1 gives, no other cell; its first bar on the
  tonic; held half bars 0-2 and yields at most 2 a piece; the bass's line kept at 9 or more of its 14-16 strikes
  (the chordal search's bass, S6n.5: 13-19 of 30); its attacks a beat at least 1.5 times the arioso's;
- the ruler (`toccata_seq_study.py --note --range`, lags 1-2) 0 restated bars in the fast section, and by eye no bar a
  repeat of one of the three before;
- the arioso: sigh, cuts, devices, ornament flags BEFORE's shifted; held half bars no more than BEFORE's (C/1000 1,
  the others 0) plus one.

### 6s.4a The first prediction (S6s.2 as first written)

BEFORE (composed first, 0 errors): C/1000 27 bars (sweep 1-3, opening, arioso b8-23 on 913/3's areas), D/1004 27
(`--affect Majestaet`; arioso b9-23, 910/1), Dm/1002 28 (arioso b9-24, 916/2), Gm/1005 27 (arioso b8-23, 916/2).
- **Lengths:** each 7 or 8 bars longer (34-36), the fast section in the body's first bars (C and Gm from b8, D and Dm
  from b9), the arioso after it with the same areas, stretches, devices and ornaments as BEFORE, shifted (the same
  sigh: `plan_arioso`'s draw reads only its seed and its seams).
- **The fast section:** one subject and one variant (trace), the cycle's roles `c a v a a c` per three bars, the bass
  carrying the figure every other half bar; two or more figured places in 0.5 or more of its half bars
  (`toccata_t2_study`'s measure, Bach's fast band 0.52-0.92); held half bars 0-2 a piece; its last bar on V (or the
  terminal contract, as the opening's).
- **The ruler** (`toccata_seq_study.py --note --range` over the fast section): 0-1 restated bars (Bach 0/7, 0/8).
- **The join:** the arioso's first strike struck in octaves where the hands hold it (BEFORE: only Dm/1002 held it).
- **Moved notes:** everything after the opening moves by construction (a new section; the walk's later bars); the
  sweep and the opening may move only where their roots are walked, not fixed. The E011 screen cannot refute an added
  section, so it is reported, not used.
- **Errors 0** on all four. Warnings about BEFORE's plus the fast section's (the chordal body's costs).
- **Must NOT appear:** a body bar restating the one before in the fast section; a key other than home in the fast
  section; an arioso that differs from BEFORE's plan (sigh, stretches) other than by its shift.
- **Hard stops:** a refusal, a surprise, a second compose of the set.

Then the work: one major and one minor seed that DRAW `fast_arioso` in `capriccio_work`, composed with their fugues
(`--fugue-consort harpsichord4_woven`), Bob blind on both (`tools/bob_sheet.py`), delivered to `d:\downloads\serenda\`.

### 6s.5 The confirming compose: a refusal and a surprise; the stage STOPS (2026-10-09)

Composed once (`output\s6s\after`, the four at once; BEFORE `output\s6s\before`).

| | bars (BEFORE) | errors / warnings | fast section | subject (top onsets; bass; inner) | held / yields in it | restated (ruler) | onsets a beat, fast : arioso |
|---|---|---|---|---|---|---|---|
| D/1004 `Majestaet` | 35 (27) | 0 / 14 (11) | b9-16 | 911/2: `1/8 3/16 1/4`; held; 5 | 2 / 0 | 0/8 | 2.53 : 2.23 (1.13) |
| Dm/1002 | 36 (28) | 0 / 18 (14) | b9-16 | 914/2: `0 3/8 7/16`; held; 3 | 0 / 0 | 0/8 | 1.81 : 2.31 (0.78) |
| Gm/1005 | 34 (27) | 0 / 27 (23) | b8-14 | 913/2: `1/4 5/16 3/8 7/16`; held; 4 | 0 / 0 | 0/7 | 1.82 : 2.91 (0.63) |
| C/1000 | **REFUSED** in the root walk | | | | | | |

**As predicted:** the lengths (+8, +8, +7); one subject a piece, every half bar playing (16/16, 16/16, 14/14); the
role order folded in S6s.3 (`c a v a a c | c a a c a v | f f ...`); held half bars 0-2; no bar restating by the ruler
(Bach 0/7, 0/8); the fast section's first bar on the tonic; each arioso's sigh, stretch cuts, devices and ornament
flags BEFORE's exactly, shifted; errors 0 on three; D's and Dm's sweep and opening byte-identical, Gm's moved 41% in
its walked roots (allowed). The arioso's struck entry: D yes, Dm and Gm not holdable (traced).

**Missed, partly:** the last bar is V on its first half only; the half-bar clock draws a second chord (D iii, Dm i,
Gm i), so the section closes V -> I inside the bar (914/1's PAC) where 911/1 b11 holds V. Inherited from the tail the
opening shares; recorded, not pursued.

**SURPRISE 1 -- the fast section is not fast** (the critique's M4 prediction, 1.5 times the arioso, refuted on all
three). Bach's own ruler (onsets a beat, every part, `toccata_digest` read whole): his short fast sections run **5.29**
(911/1 b5-11) and **4.09** (913/1 b7-14), his ariosos 2.91 (910/1 b19-40) and 2.45 (916/2 b1-21), 911's Adagio 2.93.
Ours: ariosos 2.23-2.91, in his band; fast sections 1.81-2.53, half his fast rate. **The cause, read off the subjects:**
all three have a HELD bass (one attack) and their figure in the INNER line (3-5 attacks), the top sparse (3-4). The
subject is the first in the draw order whose every half bar PLAYS, and a sparse top plays easily (m3's warning); the
answer exchanges top and bass, so it passed a sparse top and a held note back and forth while the figure stayed inside,
in the walker the chordal search moulds. `subjects` asked only that the answer exchange, not that what it exchanges be
the figure. **The correction (a design fact, not a knob):** a fast subject's figure is an OUTER line running at the
16th (`CellRow.figured`, the busier outer line, attacking 6 or more times a half bar: Bach's 911/1 b7 a1 and 913/1
b13 run 16ths through the half bar). The pool holds 194 such subjects (weight 209; 120 run all eight 16ths).

**SURPRISE 2 -- C/1000 refused in the root walk** (*"no root of C may stand on body bar 1"*), a registered hard stop.
Measured (the walk's inputs dumped, then the pure walk re-run): the walk is feasible with these fixed roots under
another draw, and REFUSES under C/1000's own `content_rng` even with the fast section's tonic and half close removed.
The phrase plan cuts the now-long home region (virtual bars 1-15) 6 + 9 and draws the first phrase's close (I, V) on
bars 5-6; the opening's fixed V/V overrides bar 6, its I stands on bar 5 after the opening's fixed I on bar 4 -- a
repeated root under `max_root_run` 1, which no walk can undo. **The cause is latent, not S6s's:**
`phrase_close_fit.fitting_closes` checks the roots stated before a close only when the close fills its phrase
(*"otherwise the walk's lookahead owns that junction"*), but here the bar before the close is FIXED, not free. The fix
at source: check the stated run ending on the bar before the close's first sounding bar whenever that bar is stated.
It filters only closes no walk could complete, so every piece that composes today composes byte-identically (its
draw is reached only where the walk would have refused). A home region this long first exists with the fast section.

**Stopped** (`way_of_working.md`, Hard stops: a surprise, a refusal; a second compose would be the change's second).
Nothing delivered, nothing auditioned. For his word: (1) the subject pool corrected to a running OUTER figure, (2) the
phrase-close fit fixed at source, then ONE recompose of the four with this stage's prediction re-registered (the fast
section's onsets a beat inside Bach's 4.1-5.3 or at least 1.5 times the arioso's).

### 6s.6 The two fixes, and the recompose (2026-10-09; his *"apply both fixes, then recompose the four seeds"*)

**Built.**
1. **The fast subject's figure runs in an OUTER line** (`planner.fast_plan.subjects`: `_RUNNING`, six or more attacks a
   half bar in the top or the bass, beside `exchanges`): 194 subjects of 251. A test refuses S6s.5's inner-figure
   shape and admits the same figure in the top.
2. **The close after a fixed root** (`planner.phrase_close_fit.fitting_closes`): the stated run ending on the bar
   before the close's first SOUNDING bar is read whenever that bar is stated -- the bar before a zero-free phrase, as
   before, or a fixed root inside a longer phrase (new). `tests/phrase_close_fit_test.py`: such a close repeating the
   fixed I is dropped; the same root a free bar earlier drops nothing (the existing free-bar check stands).

**Prediction** (`output\s6s\after2`, the four at once; against `output\s6s\after`):
- **C/1000 composes:** its first phrase draws another close than (I, V) on bars 5-6; 0 errors; 35-36 bars.
- **D, Dm, Gm:** the phrase plans and every root identical to `after` (fix 2 drops only closes no walk completes, and
  these walked), so the sweep, the opening and the harmony are unmoved; a new subject in each fast section (its figure
  in an outer line, the trace's top or bass onsets 6-8); the arioso's plan unchanged (sigh, cuts, devices, ornaments),
  its notes free to move where the one search carries the new fast section's last strikes into it.
- **The fast section's onsets a beat at least 1.5 times its arioso's** (D 3.35+, Dm 3.47+, Gm 4.37+) or inside Bach's
  4.1-5.3; still 0 restated bars by the ruler; held half bars 0-3 and yields 0-2 in it (a running figure plays less
  easily than a sparse one); the role order as before.
- **Errors 0** on all four. **Hard stops:** a refusal, a surprise, a third compose.

**Composed** (`output\s6s\after2`): D, Dm, Gm 0 errors; the harmony, the sweep and the opening byte-identical to
`after` (fix 2 moved nothing that walked, as predicted); new subjects whose figure runs in an outer line (8, 6, 8
attacks). **Refuted twice:** fast : arioso onsets a beat D 2.34 : 2.23, Dm 2.66 : 2.31, Gm 2.71 : 2.91; and **C/1000
refused again**, now at the close draw (*"a weighted draw was offered no reachable option"*). His word: *"this is
whack-a-mole. do root cause and then continue"*.

### 6s.7 The root causes (2026-10-09)

**The fast section, measured on the notes already composed** (the carrier's attacks a half bar as realised: the top
for S and I, the bass for AS and AI; `output\s6s\after2`):

| | turn 1 | turn 2 | liquidation | onsets a beat |
|---|---|---|---|---|
| D/1004 (devices DISPLACED, PLAIN) | c7 **a1** v7 **a1** **a1** c7 | c1 **a1** **a1** c8 **a1** v8 | f2 f2 f2 f2 | 2.34 |
| Dm/1002 (DOTTED, DISPLACED) | c6 a1 v6 a6 a6 c6 | c5 a1 a5 c5 a5 v5 | f3 f2 f3 f2 | 2.66 |
| Gm/1005 (PLAIN, **BROADENED**) | c8 a8 v8 a8 a1 c8 | **c4 a4 a4 c4 a4 v4** | f2 f2 | **4.00 in b8-9**, 2.00 in b11-13, 1.00 in b14 |

Where every carrier runs (Gm b8-9) the section is at **4.00 onsets a beat, inside Bach's fast band** (913/1 4.09). The
rate is lost in three places, each a rule the ARIOSO already carries and the fast plan, built beside the arioso's
carrier machinery instead of on it, left out:
1. **Devices that drop attacks.** The arioso draws only devices that keep every attack of its idea in both carriers
   (`arioso_plan._keeps`) and broadens only its last half bar; `fast_plan.devices` drew any device that applies:
   BROADENED doubled Gm's turn-2 gaps (8 -> 4), DISPLACED pushes attacks past the half bar.
2. **The bass handed a figure it cannot play.** The arioso hands its idea to the bass only where `chordal_bass.
   bass_plays` passes at every half bar, else the top carries it (`sectional_arioso._carried`, S4f.1, his *"fix the
   bass carrier"*); `sectional_fast` scored the TOP's playability alone, so D's every answer held its root (a1).
3. **A liquidation that fragments.** `CellRow.fragment` (two notes, the last held) is the chordal body's idea-END
   gesture; the arioso never fragments its idea. 911/1 b8-10 hands its figure up the parts still in 16ths.
The subject (S6s.5's fix 1) and the vocabulary were never the cause: every subject drawn after them was halved by the
same three rules.

**The limit that stays** (S6n.4's wall, not reached for): the chordal search moves the inner parts as walkers at
about half a note a beat, where Bach's fast sections move three or four parts at once (911/1 b5's stretto: 5.29). With
the figure running in its carrier every half bar the section sits near 4 onsets a beat, the bottom of his band; more
needs the counterpoint engine for the fast section, a design of its own.

**C/1000's refusal, one root.** The phrase LENGTH draw (`phrase_plan._fit_lengths`) is blind to the fixed roots: it
cut the home region 6 + 9, so the first phrase ends ON the opening's fixed V/V, splitting V/V -> V. Its close's first
bar then needs a root the V/V's approach admits (iii or vi) and that is not the fixed I before it -- no close in the
menu starts there. Before S6s the home region was one phrase ending on that V. S6s.6's fix 2 was right (a close after a
fixed root is now read) but only moved the refusal from the walk to the close draw. **The fix at the cause:** a
region's phrase lengths are drawn on the condition that every phrase has a legal close (`fitting_closes` non-empty),
drawn again on the same stream where one has none -- S4g.2's conditioned draw (his *"go ahead with C"*): the first
draw is today's, so every piece that plans today plans byte-identically, and only a tiling no close can end is
redrawn; past `WALK_ATTEMPTS_MAX` draws it refuses naming the phrase.

**The fast section rebuilt ON the arioso's rules** (`planner.fast_plan`, `composition_model.sectional_fast`):
- the turns' devices are the arioso's keepers (`arioso_plan.keeps`) in both carriers, never BROADENED; the section's
  LAST half bar alone broadens onto the half close where BROADENED applies (911/1 b11's eighths), as the arioso's
  stretch does;
- every half bar is judged, and yields, by the arioso's own test (`sectional_arioso.plays`): S and I in the top, AS and
  AI in the bass by `bass_plays`; a bass half bar that cannot play yields to a top form of the same subject; the
  subject is the first in the draw order whose half bars all play IN THEIR CARRIERS, else the most;
- the liquidation keeps the forms whole: AI|S then AS|I (the figure handed from the bass up, 911/1 b8-10), the two
  pairings no bar of the three before it uses, exchanged or not.

**Prediction** (`output\s6s\after3`, the four at once; against `after2`; registered before the code):
- **C/1000 composes**, its first region drawn again once or more (traced); 0 errors.
- **D, Dm, Gm:** harmony, sweep and opening byte-identical to `after2` (the length draw's first tiling planned); the
  fast section's carrier attacks 5-8 in every half bar of the turns and the liquidation (no a1, no c4 from a device,
  no f2), the last half bar broadened; fast onsets a beat **3.6-4.5** on every seed (4.00 where the carriers run,
  SPLIT's 32nds above it), so at least 1.25 times the arioso (2.2-2.9); 0 restated bars; held half bars 0-2; the
  arioso's plan unchanged.
- **Errors 0.** A seed missing the band is reported against this table, not tuned. **Hard stops:** a refusal, a
  surprise.

**Composed** (`output\s6s\after3`, the four at once):

| | C/1000 | D/1004 | Dm/1002 | Gm/1005 |
|---|---|---|---|---|
| bars, errors / warnings (BEFORE's warnings) | 35, 0 / 31 (19) | 35, 0 / 24 (11) | 36, 0 / 34 (14) | 34, 0 / 38 (23) |
| subject (outer attacks), plays in carriers | 911/2 (6), 16/16 | 911/2 (6), 16/16 | 910/2 (6), 16/16 | 910/2 (6), 12/14 (2 yielded to the top) |
| carrier attacks a half bar | 6 throughout, last a1 (broadened) | 6, last a3 | 6 (one a1: held strike 2), last a1 | 6, last a1 |
| fast : arioso onsets a beat | 3.34 : 2.50 (1.34) | 3.38 : 2.23 (1.52) | 3.25 : 2.31 (1.41) | 3.43 : 2.91 (1.18) |
| restated bars (ruler) | 0/8 | 0/8 | 0/8 | 0/7 |

- **As predicted:** C/1000 composes (its home region drawn again: 8 + 7); D, Dm, Gm harmony, sweep and opening
  byte-identical to `after2`; every carrier plays its figure (no a1 from a held bass but Dm's one held strike, no c4
  from a device, no fragment); 0 restated bars; held half bars 0-2; the arioso's plan unchanged; errors 0.
- **Missed: the rate, 3.25-3.43 against the predicted 3.6-4.5** (Bach 4.1-5.3). Understood, not tuned: every subject
  chosen runs SIX attacks a half bar, not eight -- the carrier test admits the fewest notes `_RUNNING` allows, and the
  prediction extrapolated Gm b8-9's eight-attack subject (4.00). The rate doubled from S6s.5 (1.81-2.53) and the fast
  section now runs 1.2-1.5 times its arioso; raising `_RUNNING` to eight would be a knob reached for a number, so the
  gap to Bach's band is recorded with the limit above (the inner parts' walkers) and left to his ear.
- **Warnings rose** (11-23 -> 24-38): the fast section's figure against the walked inner parts, the chordal body's
  WARNING kinds (parallels, crossings), costs in its search; not gates.

### 6s.8 The audition (one major, one minor, `capriccio_work`, his rule: different seeds)

`capriccio_work` draws `fast_arioso` for 1003, 1005, 1009 and 1010 (S6s.3 m4). **D/1010** (major; fugue seed 2000, a
D seed the S4g.2 census planned) and **Gm/1005** (minor; fugue seed 1005, S4f's), `--fugue-consort
harpsichord4_woven`, at once. **Prediction:** each prints the chain `fast_arioso`; the capriccio 34-36 bars (sweep,
opening, fast section, arioso, approach, close), Gm/1005's capriccio byte-identical to `after3`'s; the fugue after it
(31-42 bars), its subject ranked against the opening cell; errors 0 on each whole work. **Hard stops:** a refusal
(a fugue the planner refuses fails the run, never re-seeded), a surprise.

**Composed** (`output\s6s\works`, at once, rendered): both drew `fast_arioso`; errors 0 on both whole works.
- **D/1010:** 78 bars, the capriccio b1-41 (fast section b8-14, 14/14 half bars in their carriers), the fugue from b42
  (`fugue4_D_2000`). The capriccio is longer than predicted (34-36): this seed's `t2` row is 911/1's, whose arioso is
  25 bars (D 8, Bm 3, A 11, D 3), inside Bach's 12-29 -- the prediction read only the four E012 seeds' rows.
- **Gm/1005:** 73 bars, the capriccio b1-34 byte-identical to `after3`'s, the fugue from b35.

**Bob, blind** (`tools/bob_sheet.py`, both):
- **D/1010: no BLOCKER.** His most serious FLAW is the ARIOSO, b15-37: *"a single four-note trill-turn cell turns over
  about thirty times on top of inert half-note chords ... the section treads water"*; then the fugue's close (b75-78),
  collisions between players in the fugue, crossings within the one player. **Delivered:**
  `d:\downloads\serenda\capriccio_work_D_1010_s6s\`.
- **Gm/1005: one BLOCKER,** b16 beat 4: tenor E-flat3 and bass D3 struck together for a quarter, the E-flat leaving by a
  tritone (the checker's `exposed_second`, a WARNING the chordal search priced and took). His FLAWs: the arioso's
  middle, b17-31, *"goes round in circles"*; the fugue's collisions. Of the new section: *"the sequence in bars 8-14
  moves"*. **Not delivered.**
- **The arioso FLAW recurs on both seeds** (one cell restated over half-note chords): the S4f arioso's own (his
  *"excellent"*), not this stage's, logged as a cause for the arioso's lane.
- **The BLOCKER's cause.** `exposed_second` across the four E012 capriccios: 3 before S6s (all Gm/1005's arioso, b17,
  b19, b23: tenor against bass), 15 after (C 6, D 5, Dm 2 in the FAST sections, b8-16; Gm 2 in its arioso, b16, b24).
  Gm's is the arioso's own kind on this seed, its notes moved by the re-walked harmony; the fast sections' thirteen are
  new, S6s's figure running against the walked inner parts, none named by Bob. The search prices the kind as a WARNING
  (CLAUDE.md: a cost, never a veto); raising its price to remove this instance is the knob the hard stops forbid, and
  a Bach precedent must be SHOWN from the corpus (actuators are not voices, so not by a quick query). For his word:
  the minor audition (another minor seed that draws `fast_arioso`, Em/1009; or Gm/1005 heard despite Bob; or the
  precedent measured first).

**His word** (2026-10-09): *"capriccio_work_D_1010 'treads water' is correct, it's ugly. audition Gm/1005"*.
- **D/1010's arioso refused by his ear**, agreeing with Bob's FLAW: b15-37, one four-note trill-turn cell over
  half-note chords for 23 bars. It is the ARIOSO's (S4f) on a row it had not been heard on: 911/1's, the longest (25
  bars), its cell turning in the bass in 10 of the bars. His approval of the arioso (C/1000, Gm/1005: 16 bars) did not
  cover this length. Recorded; not acted on without his word (the arioso's lane, S4f).
- **Gm/1005 delivered** for his ear over Bob's one BLOCKER (b16):
  `d:\downloads\serenda\capriccio_work_Gm_1005_s6s\`.

### 6s.9 Gm/1005 bar 16: the root cause (his *"the dissonance at bar 16 is very audible. root cause it"*)

**What sounds.** Bar 16, beat 4, over ii of B-flat (C E-flat G), next bar iii (D F A): the bass strikes D3 (C3 -> D3)
and the tenor E-flat3 (G3 -> E-flat3) together, a minor second for a quarter, low in the left hand; the E-flat leaves by
a tritone to A3, the D3 is struck again on bar 17's downbeat.

**The chain, each link measured:**
1. **The cell moves two lines together at the beat.** Gm/1005's arioso plays 916/2's sigh (`t2.yaml`: top
   `1/8 1/4 3/8` steps `3 -1 -2`; bass `0 1/4` steps `0 +1`; inner `0 1/4` steps `0 -3`): at the half bar's midpoint
   the bass rises a semitone and the inner line falls three. In 916/2 that is a CHORD CHANGE at the beat (6p.1 rule 4:
   the slow section's chords move a beat): wherever 916/2's bass steps a semitone at that onset the other parts land
   consonant with it (b20: C-sharp3 under F-sharp3 and A4; b21: D-sharp3 under B3, F-sharp4, B4, B major over its
   third).
2. **Ours carries one chord a HALF bar** (the arioso's half-bar strike, the wall S4f named: *"a chord a BEAT ... the
   arioso keeps the half-bar strike"*), so both moves land inside ONE chord, ii.
3. **Each line is moulded and admitted alone against that chord** (`chordal_figure.line_notes`, diatonic from its own
   head): the bass's +1 becomes C -> D (+2), the inner's -3 becomes G -> E-flat (-4); the fifth they started from closes
   by six semitones, to a second. The bass's D is a non-chord tone ADMITTED as an anticipation of bar 17's root (S4f.2's
   rule: a dissonance resolves *"AT a tone of"* the next chord); the tenor's E-flat is a chord tone. Their interval to
   EACH OTHER is never a condition -- only `exposed_second`'s WARNING cost, which the search paid.
4. **The ERROR check excuses it.** `checker.piece_checker_struck_second` (`unresolved_struck_second`, landed
   2026-10-09) passes a struck second where either voice "continues within a step", and a REPEATED note (D3 -> D3, 0
   semitones) counts: the anticipation's re-strike reads as a resolution while the tenor leaps away.

**It is systematic on this sigh, and the arioso's, not S6s's.** Tenor and bass struck together INSIDE a half bar, and
how many at a second or seventh (`output\s6s`): Gm/1005's arioso **8 of 8** before S6s (b10, 11, 13, 17, 18, 19, 21,
23), 4 of 5 after (b16, 17, 24, 29); C/1000, D/1004, Dm/1002, whose sighs keep the bass through the half bar (911/1's
cells: bass `0` or none), 0-1 of 1-5. S6s's re-walked harmony moved one onto bar 16, where IV -> ii put a fifth
under the step. His earlier *"excellent"* on Gm/1005's arioso heard the same mechanism at other bars.

**Where the fix belongs (for his word; nothing changed):**
- (a) **The harmony at the beat where the cell moves at the beat:** an arioso half bar whose cell moves its bass
  inside the half bar takes a second chord at that onset (Bach's chord a beat) -- the root, and the wall S4f named; a
  design of its own (the strikes, the grid's half-bar clock, the search).
- (b) **The lines' joint move judged together:** a cell's half bar plays (`sectional_arioso.plays`) only where the
  lines it moves at one onset land consonant WITH EACH OTHER over the slot (an interval check on the cell's own steps
  from the chord's heads, the test the arioso already runs per line); where not, it yields to the sigh plain (its bass
  held, as the other seeds' sighs are). Within reach; keeps the half-bar strike.
- (c) **The checker's gap:** a repeated note is no resolution of a struck second; `unresolved_struck_second` should
  require the dissonant voice to step (1-2 semitones) -- measured first on Bach (the inventions and sinfonias: 0
  today) so the ERROR still refuses none of his, and on the toccata ariosos, where anticipations are his.
(b) removes the cause on this sigh at the level the arioso already judges; (c) makes the checker see it everywhere;
(a) is Bach's own answer and the larger stage.

**His word:** *"surely the error checker should catch it and force something else?"* -- yes, and it could do neither:
- **The checker missed it** (link 4): a repeated note counted as the resolving step.
- **The search could not have been forced by it anyway.** The chordal search prices a choice by `realizer.support_cost`,
  which runs three of the checker's predicates (parallels, beat octaves, metric parallels), the hands and loops; its
  docstring promises "an ERROR kind" is hard, but `unresolved_struck_second` (an ERROR kind since 2026-10-09) is never
  run there. Every capriccio search (the body, the opening's inner parts, the struck beats) was blind to it.

**Measured before building:**
- **Bach, the strict rule** (a voice treats the second only by MOVING 1-2 semitones; the engine's reading,
  `analysis.proof.corpus_check`): the inventions and sinfonias 0 -> 0 (28 movements), the toccatas' readable movements
  (913/2, 914/2, 916/3) 0 -> 0. The ariosos double-stop, so the engine's reader refuses them whole (unmeasured).
- **Collateral, the strict rule over today's Q1 set** (`D:\q1\g3d_b1_after`, 160 pieces, every genre, re-checked
  without composing): ONE piece gains the fault, a capriccio (C/1001, chordal); no invention, sinfonia, duetto,
  prelude, canon or sonata moves. The checker change reaches only this lane's search.

**The fix, at both causes:**
1. `checker.piece_checker_struck_second`: a voice treats the struck second only by MOVING a step (1-2 semitones); a
   repeated or held note does not. A test must reject bar 16's shape (one voice re-struck, the other leaping).
2. `realizer.support_cost` runs the predicate too, read hard by its kind (`fault_cost.is_hard_kind`), as the ERROR the
   docstring promised -- judged only once DECIDED: a clash whose voices both have their next note in the lines priced,
   at the strike whose notes settle it (`decided_from`), so a note at the search's frontier is never misread as
   unresolved. The body's search, the opening's inner parts and the struck beats all read it (one authority).

**Prediction** (`output\s6s\after4`, the four capriccios alone at once; against `after3`; then the Gm/1005 work):
- **No `unresolved_struck_second`** in any capriccio; Gm/1005's b16 beat 4 and b24 (tenor against bass, both literal
  seconds) take another choice -- the tenor stepping on, or another head -- and the harmony, the sweep's plan and every
  root are unchanged (the search chooses heads, not roots).
- Notes move only where a choice carried such a clash and the search's path after it: Gm/1005 from b16; C, D, Dm where
  their fast sections struck one (their 13 `exposed_second`s, a wider kind, mostly not this one), else byte-identical.
- Errors 0; no refusal (a strike no choice passes holds its chord, traced, as before). **Hard stops:** a refusal, a
  surprise.

**Composed** (`output\s6s\after4`, the four at once): errors 0 on all four; no `unresolved_struck_second`; the harmony
identical to `after3` on all four (the search chooses heads, not roots); no new held half bar.
- **Gm/1005: 3 of 783 notes moved, all in b16** -- the tenor holds G3 through the half bar, so beat 4 sounds D3 under
  G3 (a fourth) where it struck D3 against E-flat3. Nothing after it moved.
- **C/1000: 52 of 756 notes moved, b14-23** (its fast section's end and the arioso's entry carried such a clash and the
  search's path after it); **D/1004 and Dm/1002 byte-identical** (none).
- **Missed, understood:** Gm's b24 did not move. Its tenor E3 and bass D3 are a double neighbour (G-E-G over C-D-C), the
  bass STEPPING back to C3 -- treated, not this ERROR kind; the prediction read it off `exposed_second`, a wider WARNING.
- Tests: the struck-second, inner-support, weave and every checker test file (252 + 34) green.

**The Gm/1005 work recomposed** (`output\s6s\works2`): its capriccio `after4`'s, its fugue byte-identical to the one
first delivered; 0 errors; redelivered `d:\downloads\serenda\capriccio_work_Gm_1005_s6s\`. **His ear** (2026-10-09):
*"capriccio_work_Gm_1005 approved, land it"*. Landed: the `fast_arioso` chain, the fast section on the arioso's rules,
the conditioned phrase-length draw, the struck-second fix in the checker and the capriccio searches. Open, his: D/1010's
arioso on 911/1's 25-bar row ("ugly", S6s.8); the fast section's rate below Bach's band (S6s.7).

## 6t. The arioso treading water: its rate renewed (2026-10-09; his choice of S6s's open item 1)

**The brief:** D/1010's arioso, b15-37 on 911/1's 25-bar row, is *"ugly"* (his ear, agreeing with Bob's FLAW: *"a single
four-note trill-turn cell turns over about thirty times on top of inert half-note chords ... the section treads
water"*); Bob named Gm/1005's b17-31 *"goes round in circles"*. His rule: root cause first, no whack-a-mole.

### 6t.1 The root causes, measured

**The rulers** (`tools/research/toccata_arioso_study.py`, extended: one `figure:` line a span). For each half bar, its busiest part
(the CARRIER) is read as its rhythm and the steps of its top notes. The rulers count:
- the half bars restating a figure the span already played, at any pitch, and literally at the same pitch;
- the carrier's attacks per half bar (its surface RATE), as a histogram;
- the accompaniment: the attacks a beat of every other part;
- the parts struck together on beats 1 and 3.

Bach's are read off `canonical.db`. Ours are the two delivered works, recomposed byte-identically in this worktree
(`output\s6t\before`) for their traces.

| span | restated (literal) / half bars | distinct | carrier's rates (attacks x half bars) | accompaniment a beat | struck on beat 1 / 3 |
|---|---|---|---|---|---|
| 910/1 b19-40, arioso | 4 (0) / 44 | 40 | 1x1 2x9 3x7 4x7 5x2 6x6 7x4 8x4 9x1 11x1 12x2 | 0.92 | 2.59 / 2.73 |
| 913/1 b15-32, trilled suspensions | 4 (1) / 36 | 32 | 3x2 4x6 5x4 6x6 7x8 8x5 9x4 12x1 | 1.08 | 2.44 / 2.61 |
| 916/2 b1-21, suspension sequence | 17 (3) / 42 | 25 | 2x1 3x5 4x26 5x7 6x2 8x1 | 0.79 | 2.62 / 2.62 |
| 911/1 b12-29, imitative Adagio | 9 (1) / 36 | 27 | 2x2 3x2 4x9 5x14 6x3 8x2 9x2 10x2 | 1.24 | 2.89 / 3.33 |
| 910/2 b61-82, one bar sequenced | 27 (7) / 44 | 17 | 4x9 5x13 8x1 9x21 | 1.26 | 2.45 / 3.36 |
| **ours D/1010 b15-37** (911/1's row) | **26 (12) / 46** | 20 | **4x19 7x8 8x19** | **0.53** | **3.87 / 3.83** |
| **ours Gm/1005 b15-30** (916/2's row) | **16 (9) / 32** | 16 | **4x14 7x14 8x4** | **0.70** | **3.88 / 4.00** |

**What separates ours from every Bach slow section, and what does not.**
- **Restatement at another pitch does not.** 910/2's sequence restates 61% of its half bars and 916/2's 40%; ours
  restate 50-57%. Bach restates a figure through a moving progression; restating is not the fault.
- **(A) The surface rate never renews.** Bach's chordal ariosos play 8-11 carrier rates, from 1 to 12 attacks a half
  bar, in about equal thirds slow (1-3), middle (4-5) and fast (6+) (910/1: 17, 9, 18 of 44). Even his sequences play
  4-6. Ours play the sigh's own four eighths, or its 32nd ornament (7-8). Nothing else.
  - **The cause is S4f's critique fold F1.** It kept only devices that keep EVERY attack of the sigh (PLAIN, DOTTED,
    LOMBARD: `arioso_plan.keeps`), because a dropped attack was often the fall itself.
  - Each of those devices re-times the same four eighths. The arioso's own design (*"the rate renews, the sigh stays"*,
    910/1's 14 rate changes in 15 stretches) is therefore not built: the device changes every stretch, the rate never
    does.
  - This is his and Bob's *"one cell turns over thirty times"*. It is audible at 16 bars (Bob's Gm/1005 b17-31 FLAW)
    and ugly at 23 (D/1010).
- **(B) Literal returns.** Ours restate 9-12 half bars at the same pitch. Bach's ariosos restate 0-3 (910/2's one-bar
  sequence 7, returning through a dozen keys). Two mechanisms, read off the notes (`output\s6t\before`):
  - **Within a bar (Gm/1005: 7 of 9).** Where one chord, or a common tone, spans both half bars (b18 V, b20 VII, b22 iv,
    b28 VII, b29 III; b16 IV -> ii, b21 III -> i), the search ranks heads by least motion. 916/2's sigh ends on its
    first note, so the second half bar restarts on that note and plays the half bar again.
  - **Across stretches (D/1010: 8 of 12).** The bass carrier's sigh on a recurring root plays the same notes (b20 =
    b18, b24 = b18, b37 = b18). The same figure at the same rate over the same root sounds the same pitches.
  - The cross-stretch returns are cause A's consequence: a stretch at another rate cannot restate one at the first
    rate. The within-bar returns are the head ranking's, and are measured again after A (S6t.4).
- **(C) The accompaniment is inert.** Ours strike all four parts together at every half bar and hold them: 3.9 parts
  struck, 0.53-0.70 attacks a beat a part. Bach's other parts move at 0.79-1.26 attacks a beat, about 2.6 of them struck
  at each half bar's beat, staggered. This is the half-bar strike, the wall S4f named (*"a chord a BEAT ... the arioso
  keeps the half-bar strike"*), S6s's open item 3. It is not this stage's, and stays named.
- **The harmony is not the cause on this row.** D/1010's A area, b26-36, is 11 bars of two phrases, each closing V-I in
  A. Bach's 911/1 Adagio, the row it was drawn from, holds G minor (its v) for 10 bars, b20-29. It is just as near, and
  it carries cadences inside. What differs there is the surface: a motif imitated in four parts at 1.24 attacks a beat.

### 6t.2 The design: the sigh at three rates (cause A)

**The corpus fact** (910/1 b19-40, `tools/research/toccata_digest.py --bwv 910 --ordinal 1 --bars 19-40`). The arioso's sigh, a
repeated note broken by a falling step, sounds:
- at the QUARTER: b19 `F#4 F#4 F#4` in quarters, b20 `F4 E4`, b21 `G#4 | F#4 E4`;
- at the EIGHTH: b22 `F#4 F4`;
- DIVIDED in 16ths around it: b20 `G4 F#4` into the held F#, b29's and b35's turning 16ths;
- ornamented in 32nds and 64ths: b23, b26.

The figure is constant and its speed is not. The rates fall about equally slow, middle and fast.

**The change** (`planner.arioso_plan`; a new `planner.sigh_rates`; nothing outside the arioso's plan):
1. **Each stretch draws a RATE, never the stretch before's.** So the rate changes at every stretch, Bach's 14 in 15. The
   draw is uniform over the other two, his equal thirds.
   - `QUARTER`: the sigh's FALL alone at the quarter, two attacks. The note it falls from is the head (a chord tone, the
     search's choice), then the fall a quarter later. This is the Seufzer, Bach's two-note sigh (910/1 b20-21).
   - `EIGHTH`: the sigh as mined, under the stretch's device (PLAIN, DOTTED, LOMBARD; BROADENED on the last half bar),
     as today.
   - `SIXTEENTH`: the sigh DIVIDED. Every note of an eighth but the last becomes two 16ths, the second a scale step
     from the first:
     - TOWARD the next note where that is a skip (a passing tone);
     - AWAY from it where it is a step or a repeat (a turn, never the next note struck early: S6l.6's stammer).

     The fall's arrival keeps its value. This is rhythm_devices' SPLIT rule one level slower.
2. **The ornament as today**, on the rated line. QUARTER's fall takes its trill (the quarter held an eighth, then four
   32nds: six attacks). EIGHTH's sigh takes its trill or turn (7-8). SIXTEENTH's has no note of an eighth that moves on,
   so it is never ornamented.
3. **The rates' carrier attacks a half bar.** 911/1's sigh (`0 -2 -1 -2`): QUARTER 2 or 6, EIGHTH 4 or 7, SIXTEENTH 7.
   916/2's (`3 -1 -2`, after the head): 2 or 6, 4 or 7, 6. Five or six rates where there were two.
4. **One idea when a half bar cannot play, as today.** The alternates are the rated sigh unornamented, then the sigh
   PLAIN at the eighth in its carrier. Never another cell; the held chord stays the last resort. A rate that does not
   apply to the sigh (SIXTEENTH on a line with no eighth before its fall) is never drawn.
5. **The carrier rule, the bass test, the struck entry, the stretches and their seams are unchanged.**
   `fast_plan`'s use of `arioso_plan.keeps` is unchanged.

**What this does not address (named):**
- (C) the inert accompaniment and the chord a beat (the wall; S6s.9 option a, S6s open item 3);
- (B)'s within-bar returns under one chord, until S6t.4 measures them after A;
- the sigh passing to an inner part;
- far keys.

### 6t.2a The critique (one round, one critic, build and music): no FATAL, 5 MAJOR, folded; where it and S6t.2 differ, THIS RULES

- **M1, the bass carrier at QUARTER.** In the bass, the quarter fall lands where the next root lies a step below. That
  is about 38% of strikes (17/45 on D/1010, 12/31 on Gm/1005). `_carried` passed a bass stretch through its PLAIN
  alternate, so most bass QUARTER half bars would have sounded the eighth, often beside an eighth stretch.
  *Fold:* a stretch keeps the sigh in the bass only where every half bar plays there AT ITS RATE (the rated cell and
  its unornamented form; the plain eighth is not tested). Otherwise it carries the top, traced `(drawn bass)`. This
  binds the eighth stretches' devices too: a dotted bass stretch that played only plain now moves to the top.
- **M2, M4, the counts.**
  - Both sighs' rates are {2, 4, 6, 7}, four values. An eighth stretch under DOTTED or LOMBARD, ornamented, adds 8.
  - QUARTER takes a third of the stretches, half of them ornamented (6 attacks).
  - So 2-attack half bars are about 10-20%, not 20-40%. The prediction is restated below.
- **M3, the approach moves.** Its runner's arch starts at the body top's last pitch (`SupportPlan.lead_from`), so the
  approach's two bars and the close move with the arioso's last note.
- **M5, augmented seconds in the 16ths.** `ornament_devices.clean` read only 32nds. It now takes `quick`, and the
  arioso passes 16ths (`sectional_arioso.plays`); the fast section keeps 32nds, so it is unchanged.
- **Minor, folded:**
  - SPLIT's step rule is now one function (`rhythm_devices.dividing_step`), used by SPLIT and SIXTEENTH alike;
  - `_rate` has no fallback; a sigh taking fewer than two rates is refused.
- **Minor, named, not folded:**
  - the rulers key on rhythm and steps, so any rate change lowers "restated" by construction. The literal count and
    the rates histogram are the discriminating measures;
  - every sigh's QUARTER is the same fall (0, -1), so 916/2's rising third is lost at the quarter;
  - BROADENED never applies in the arioso (`keeps` refuses it: it drops attacks). This is S4f's, and is unchanged.

### 6t.3 Prediction (registered before code; restated by the critique)

**The composes,** at once under `tools/machine_lock.py`; E012, two major and two minor; BEFORE `output\s6t\before`:
- the two audition works, D/1010 and Gm/1005 (`capriccio_work`, `--fugue-consort harpsichord4_woven`, fugue seeds 2000
  and 1005), to `output\s6t\after`;
- C/1000 and Dm/1002, the capriccio movement alone (`--idiom arioso`).

**What moves:**
- The arioso's bars, and the approach and close after it (M3). The sweep, the opening and D's and Gm's fast sections
  stay byte-identical, since the arioso's plan draws on its own salt and nothing before it reads it. The harmony is
  unchanged on all four.
- Every fugue is byte-identical, since the opening cell its subject is ranked against does not move.
- Notes move from the arioso's first bar to its end on every seed (the stretch draw is renewed): far above E011's 2%.

**On the notes** (the rulers, D/1010 b15-37, Gm/1005 b15-30):
- the carrier's rates: 4 or more distinct values on each seed (from 3), with 2-3 attacks in 10-20% of half bars
  (from 0);
- restated half bars down from 26/46 and 16/32 to under 40%;
- literal returns down from 12 and 9. The cross-stretch ones go; the within-bar ones under one chord may stay
  (predicted 2-7 on Gm, 0-4 on D);
- the accompaniment and the struck counts unchanged (C).

**Gates:**
- Errors 0, warnings about as before (the chordal search's costs).
- No refusal, and held half bars 0-2 as before. A QUARTER sigh's fall may not play over its slot; it then yields to
  the plain sigh, traced as `yielded`.
- **Must NOT appear:** another cell than the sigh; a 3/32 or a 5/32; a 32nd in a SIXTEENTH stretch; an unresolved
  struck second.
- **Hard stops:** a refusal; a surprise; a follow-on fault Bob names in the arioso that the BEFORE does not carry.

### 6t.4 The confirming compose: two surprises, the stage STOPS, root-caused (`output\s6t\after`)

**As predicted:**
- errors 0 on all four;
- the sweep, the opening and the fast sections byte-identical;
- notes move from the arioso's first bar (D b15, Gm b15, C b8, Dm b9) to the approach;
- the fugues byte-identical, and the harmony identical on all four.

**Missed:**

| | rates (attacks x half bars) | restated (literal) | held half bars | stretches kept in the bass |
|---|---|---|---|---|
| D/1010 b15-37 | 1x2 2x10 4x23 6x6 8x5 | 27 (10) / 46 | **6** (was 2) | 1 of 8 |
| Gm/1005 b15-30 | 2x10 4x16 6x4 8x2 | 21 (10) / 32 | 0 | 3 of 7 |
| C/1000 b8-23 | 1x2 2x6 4x19 6x2 7x1 8x2 | 20 (4) / 32 | 2 (was 1) | 3 of 5 |
| Dm/1002 b9-24 | 1x1 2x4 4x23 6x4 | 18 (6) / 32 | 1 (was 0) | 2 of 6 |

**Surprise 1: SIXTEENTH never sounds.** No 7-attack half bar on three seeds, one on C. Every sixteenth stretch's half
bars read `y` (yielded to the plain eighth sigh): the rate drawn a third of the time is lost, so the eighth fills 50-72%
of the half bars again.
- **The cause is the critique's M5 fold.** `ornament_devices.clean` reads an augmented second as ANY move of three
  semitones. That proxy holds for its 32nds, whose figures move by steps only.
- The divided sigh turns, and moves by thirds: 911/1's runs `0 +1 -1 0 -2 -1 -3`, three falling thirds. `clean` refuses
  a line where ANY chord tone's head sounds one as a minor third, and some head always does.
- **The fix at the cause:** an augmented second is a move of ONE scale step over three semitones (the line's own steps
  read by `generic`). A minor third, two steps, is none. Over 32nds every figure moves by a step, so the reading there
  is unchanged except where a third sits beside a 32nd: that was a false refusal, and is now admitted.

**Surprise 2: held half bars rose** (D 2 -> 6, C 1 -> 2, Dm 0 -> 1). D's held strikes, 22-23 (b18.2-b19.1), 29 (b22.1)
and 56 (b35.2), each lie within three strikes of a TOP QUARTER stretch (b20-21, b36). The search unwinds up to three
strikes from a dead end.
- **The cause is the QUARTER form in the top.** It strikes the head (a chord tone) and falls to a DISSONANCE held a
  quarter, to the next strike.
- The next head must resolve it by a step (`chordal_suspend._resolves`, hard), so each QUARTER half bar binds the next
  head a step lower. A two-bar QUARTER stretch walks the top down about an octave, past its window, into a dead end.
- **This is the inverse of Bach's sigh.** The Seufzer strikes the DISSONANCE on the beat and resolves it down onto the
  consonance: 910/1 b21 `G#4` over F# (a ninth) falling to `F#4`; b23 `F#4` trilled onto `F4` (E#4, the third of C#).
- **The fix:** in the top, QUARTER is the APPOGGIATURA. The note a scale step above the head is struck on the beat and
  falls onto the head, a chord tone, a quarter later. The line ends consonant, so nothing binds the next head; the trill
  takes the appoggiatura where the stretch is ornamented.
- In the bass, QUARTER stays as it was: the root struck (the bass sounds its strike's root, `chordal_bass`), the fall a
  passing step into the next root, kept only where every half bar lands (M1).

**Not a cause, read:**
- the literal returns did not fall (10 on D and Gm). Most come from the stretches the yields made eighth again, and from
  QUARTER's two notes on a whole-bar chord. They are measured again after the fixes;
- the bass now carries 1-3 stretches of 5-8. M1's fold is doing its work: a bass stretch at a rate its half bars cannot
  land on moves to the top. The SIXTEENTH bass was refused by surprise 1 as well, so this too is measured again.

### 6t.5 Prediction, the fixed forms (`output\s6t\after2`, the same four at once; against `output\s6t\after`)

- **As before:**
  - outside the arioso and its approach, byte-identical;
  - the fugues byte-identical, the harmony identical;
  - the stretch PLAN identical to `after`'s: the same draws, rates, devices and ornament flags (the fixes change the
    forms and their tests, not the draw). The carriers may differ: a bass stretch's test reads the new forms.
- **SIXTEENTH sounds:** 7-attack half bars (5-6 on 916/2's sigh, with the head) on every seed, about a third of the
  plan's sixteenth stretches' half bars or more.
- **The rates:** at least 4 distinct values, the eighth (4 attacks) in under half the half bars.
- **Held half bars back to the BEFORE's** (D 2, Gm 0, C 1, Dm 0), plus or minus one.
- **Literal returns:** below the BEFORE's on D (12) and C (5), at most the BEFORE's on Gm (9) and Dm (5).
- **Errors 0.** Hard stops: a refusal; a surprise; a third compose on this stage.

### 6t.6 The fixed forms composed (`output\s6t\after2`), and the fast section kept as approved

**The arioso, as predicted:**

| | rates (attacks x half bars) | eighth share | restated (literal) | held | bass stretches kept |
|---|---|---|---|---|---|
| D/1010 b15-37 | 2x8 4x15 6x6 7x11 8x6 | 33% (BEFORE 41%) | 29 (10) / 46; BEFORE 26 (12) | 2 (2) | 3 of 8 |
| Gm/1005 b15-30 | 2x10 4x10 6x10 8x2 | 31% (44%) | 17 (6) / 32; BEFORE 16 (9) | 0 (0) | 4 of 6 |
| C/1000 b8-23 | 2x6 4x12 6x2 7x10 8x2 | 38% (63%) | 16 (4) / 32; BEFORE 15 (5) | 0 (1) | 4 of 6 |
| Dm/1002 b9-24 | 2x4 4x14 6x14 | 44% (84%) | 14 (6) / 32; BEFORE 18 (5) | 0 (0) | 2 of 6 |

- SIXTEENTH sounds on every seed: 7 attacks on 911/1's sigh, 6 on 916/2's.
- The quarter's appoggiatura holds no strike: held half bars at or below the BEFORE's.
- Literal returns fall on D, Gm and C.
- **Missed by one, understood:**
  - Dm's literal returns, 6 against at most 5;
  - Dm's distinct rates, 3 against 4: on 916/2's sigh the divided form and the ornamented quarter both make 6.
- Errors 0, the harmony identical, the fugues byte-identical on all four.

**Surprise 3, and the stage's last change: Gm/1005's FAST section moved** (b8-14, predicted byte-identical). The fast
section reads its subjects' half bars through the arioso's own test (`sectional_arioso.plays`, S6s.7), so the
corrected reading of the augmented second reached it. A subject the three-semitone reading refused (910/2's, with a
leap of a fifth and SPLIT's 32nds) now passed, and it was drawn. His ear approved that fast section (*"capriccio_work_Gm_1005
approved"*). The way of working's standing constraint (*implement the ruling, not its generalisation; split the shared
seam rather than accept the collateral*) decides it: `clean` reads by the interval only where the arioso asks
(`by_step`), and the fast section keeps its three-semitone reading.
- **Named, not acted on:** that reading refuses a minor third beside a 32nd in the fast section, which is no augmented
  second. Removing it moves approved fast sections: his word.

**Prediction** (`output\s6t\after3`, D/1010 and Gm/1005 at once; the hard stop's "third compose" is spent on restoring
the stage's scope, not on tuning):
- **Gm/1005:** b1-14 byte-identical to the BEFORE. The arioso's plan is `after2`'s; its notes may differ from `after2`'s
  because the fast section's last notes are the search's context. Its rulers in `after2`'s band.
- **D/1010:** byte-identical to `after2` (its fast section never moved).
- **C/1000 and Dm/1002 are not recomposed:** they have no fast section, and the arioso's reading is `after2`'s.
- Errors 0. **Hard stops:** a refusal; a surprise.

**Composed** (`output\s6t\after3`): as predicted.
- D/1010 is byte-identical to `after2`.
- Gm/1005's b1-14 and its fugue are byte-identical to the BEFORE. Its arioso's plan is `after2`'s and its rulers equal
  `after2`'s (rates 2x10 4x10 6x10 8x2; 17 (6) / 32 restated; 0 held).
- Errors 0 on both whole works.
- Tests: `capriccio_arioso_test` (20), `capriccio_chordal_test`, `capriccio_fast_test`, the surface tests: 89 green.
- Lawcheck clean on every changed file. The treading rulers sit in their own `tools/research/toccata_arioso_tread.py`, under
  M008, and `dividing_step` lives in `sigh_rates`, keeping `rhythm_devices` at its size. Both moves are pure.

### 6t.7 Bob, blind, and the delivery

**D/1010 (piece_A): no BLOCKER.**
- His most serious FLAW is still the arioso, b19-41: *"about twenty bars of tune over three lower parts striking in
  half notes, with the top line going round the B4-E5 fifth and repeating itself literally"*. He names b36 = b29, and
  b26, b30 and b35 each repeating their first half note for note.
- BEFORE he read *"a single four-note trill-turn cell turns over about thirty times"*. The single cell is gone from his
  sentence. What he names now is (C), the inert half-note accompaniment, and (B), the literal returns. Both are the
  causes S6t.1 named and this stage did not take.
- The rest is inherited: the inner parts swapping order (one player), the fugue's collisions and the tired cadence
  formula.

**Gm/1005 (piece_B): no BLOCKER.**
- Of the arioso: *"the top line rocks back and forth on two notes, bar after bar (A G A G, A B-flat A B-flat, E-flat F
  E-flat F ...) ... marking time"*, in b16, 18, 22, 26 and 28; also the bass moving before the upper parts.
- The rocking is the QUARTER appoggiatura played in both half bars of a bar on the same head. That is (B)'s within-bar
  return in the new form: one chord, or a common tone, across the bar, and the least-motion head chosen twice.
- The fugue's faults (the subject's F-natural against F-sharp, b40, 60, 65, 70; collisions, b51, 69) are inherited:
  the fugue is byte-identical.

**Cause (B) now recurs on both seeds.** That is the rule's test for a FLAW to be fixed: a cause across seeds. It is the
next stage, S6u. (C), the chord a beat, stays the wall S4f named (S6s open item 3).

**Delivered for his ear** (errors 0, no BLOCKER):
- `d:\downloads\serenda\capriccio_work_D_1010_s6t\`
- `d:\downloads\serenda\capriccio_work_Gm_1005_s6t\`

Both are byte-identical to `output\s6t\after3`. After the first rebase (master `cc9c39b5a`) they were rendered again,
since master's fugue changes (S4j, S4l) moved the fugues: D b43-75, Gm b37-69, capriccios identical, errors 0.

### 6t.8 The second rebase: Gm/1005 refuses in its approach (master `5aef8f0ef`, S4n)

**What happened.** On master + this stage, the Gm/1005 work refuses: *"support BWV 916/2 approach: no runner over the
inner parts passes the HARD checks"*. Master alone composes it, and so did this stage before S4n (`f34b7b39d`). It is
not a fault of this stage's notes. It is the interaction of S4n's runner reserve with the arioso's new last notes,
which are the approach's context.

**Measured** (`support_cost` wrapped over the run): all 1976 refused segments fail on the HANDS (reach), none on an ERROR
kind.
- The approach's inner parts, b31-32: v1 62 63 62, v2 50 55 58, bass 46 48 43.
- At the last strike, B-flat3 (58) cannot go with the G2 bass, so it goes to the right hand with D4 (62).
- The runner starts at 70 and climbs (72-79). No climb fits in one hand above B-flat3.

**The cause** (S4n's lane, `planner.support_inner_search.reserve`):
- The reserve now holds ONE note at the alto + max(gap, room). {58, 62, 62 + room} passes reach, so the inner search
  takes 58.
- The approach's runner does not stay near the alto + room: it climbs from the body top's last pitch toward its apex.
- Before S4n the second reserved key refused that set (by the key count), and the cost then chose 46. On master alone
  it still chooses 46, so the defect is latent there and this stage's context exposes it.

**Handed to the S4n lane** (the capriccio cleanup session, which took it) with the repro. This stage holds its
fast-forward until the work composes on the merged tree.

**Resolved there** (`c7eb8e116`, toccata_implement.md S4n.1): the reserve reaches the triad tones the runner's heads
need. On master + this stage both works compose, errors 0. D/1010 moves only S4n's b4-5; Gm/1005's capriccio is
byte-identical to the delivered one. **Landed:** `0f931aa52`.

## 6u. The arioso's literal returns (2026-10-09; S6t.1 cause B, recurring on both auditions)

**Measured** (`output\s6t\after3` and `after2`; the half bars restating the half bar before them at the same pitch):

| | within the bar | carrier | Bob's words |
|---|---|---|---|
| D/1010 | b26, b30, b35 | bass, bass, top | *"repeating itself literally"* (b26, b30, b35) |
| Gm/1005 | b16, b18, b22, b28 | top, bass, bass, bass | *"rocks back and forth on two notes"* (b16, 18, 22, 26, 28) |
| C/1000 | b9, b14 | bass, top | - |
| Dm/1002 | b20, b21 | top, top | - |

Bach's ariosos restate 0-3 half bars in 36-44 at the same pitch, and 910/1 none.

**Two mechanisms, one shape:** one chord, or a common tone, across the bar, and the half bar played again from the same
note.
- **The bass** (`chordal_bass.plan_bass`) takes the root's octave nearest its last note. A sigh falling from the root
  ends below it, so the nearest octave is the same root, and the figure plays again.
- **The top** (`chordal_search`) ranks by cost, then least motion. The quarter appoggiatura ends ON its head, so the same
  head is nearest. Its re-strike cost (S6i.5) is paid by every head the line ends near, and does not separate them.

**The change** (the arioso's strikes only: `vary_from`, the arioso's first strike, after the fast section where one
comes first; the approved chordal body and fast section are untouched):
1. `plan_bass`: an octave whose FIGURE (two notes or more) sounds the half bar before it again, at the same pitches in
   the same rhythm, ranks after every octave that does not. This is a stable sort, a preference and never a veto. A
   struck root is no figure, and is held as it lies.
2. `chordal_cost._returns`: one unit where the top's line sounds the half bar before it again (a cost, CLAUDE.md: a
   rule a listener named). Under it, another chord tone, or the line continuing down, ranks first.

**Prediction** (`output\s6u\after`, the four at once: the two works and C/1000, Dm/1002 alone; against `output\s6t`):
- **Within-bar literal returns:** 0-1 per seed (from 2-4). Cross-stretch returns unchanged or lower.
- **Moves:** from each seed's first within-bar return, or the first strike the cost re-ranks, to the approach. Before the
  arioso, byte-identical; the fugues byte-identical; the harmony identical.
- **The bass** takes the other octave where the return was: Gm b18, b22, b28; D b26, b30; C b9. The leap of an octave
  in a held chord's bass is Bach's own (the root struck again an octave lower).
- **Held half bars** within one of `after2`'s and `after3`'s. Errors 0.
- **Gm/1005:** on this branch, rebased onto S4n, it may still refuse in its approach (S6t.8, the S4n lane's). Its
  arioso is then read off the trace and the partial plan, not as a whole work.
- **Hard stops:** a refusal other than S6t.8's; a surprise.

**Composed** (`output\s6u\after`, the four at once).
- **First read: a misread, not a surprise.** D and Dm moved from b4 and b6, before the arioso. The BEFOREs were S6t's,
  composed before S4n, which moves openings by itself (S4n's own screen: C/1002 b6-9).
- **The fair BEFORE** is this branch without S6u (`output\s6u\before`, the patch recipe). Against it:
  - the moves start inside the arioso (D b35, C b9, Dm b12), and run to the approach;
  - the openings, the fast sections and the fugues are byte-identical, and the harmony identical;
  - held half bars unchanged (D 2, C 0, Dm 0); errors 0.
- Gm/1005's fair BEFORE refuses (S6t.8). Against `after3`, its arioso moves from b16.

| | within-bar returns, BEFORE -> AFTER | all literal returns | where the return stayed |
|---|---|---|---|
| D/1010 | 3 -> 2 | 10 -> 8 | b26, b30: bass |
| Gm/1005 | 4 -> 1 | 10 -> 4 | b22: bass |
| C/1000 | 2 -> 0 | 4 -> 1 | - |
| Dm/1002 | 2 -> 0 | 7 -> 6 | - |

- **Missed on D, understood:** b26 and b30 are bass figures on E (E3 D3 C#3 B2), over a slot one bar long. The bass's
  window holds one octave of E for that figure (E2's falls under its compass, E4 is over its ceiling). The ranking has
  nothing else to choose, and a preference never refuses. The rest of D's literal returns, and Dm's, are across
  stretches: the same figure at the same rate on a recurring root.
- **The works on master** (`0f931aa52`) + S6u (`output\s6u\works`): both compose, errors 0. The arioso readings equal
  `after`'s, and D's and Gm's capriccios differ from the landed S6t only from b35 and b16.

**Bob, blind** (both works):
- **Gm/1005: no BLOCKER in the capriccio.** The rocking he named on S6t (*"rocks back and forth on two notes"*, b16,
  18, 22, 26, 28) is gone from his read. He still hears b15-34 as inert, a FLAW: *"all four parts stamped bar after bar
  from one rhythmic template"*, an A-B-flat oscillation at b18 and b28, and low seconds in the left hand (b16, 19, 24,
  25: the 916/2 sigh's bass moving inside its chord, S6s.9's mechanism).
- **D/1010: no BLOCKER in the capriccio.** The arioso is a FLAW: *"competent and inert"*, half-note block chords, and
  b26 and b30's bass restating (the two returns with no other octave, above).
- **One BLOCKER on each, in the FUGUES, inherited:** D b46 and b71, the subject's D-D# head against a held D; Gm b60,
  a bare D-E-flat struck between the countersubject and the subject. Both fugues are byte-identical to master's
  (`0f931aa52`), so these are the fugue's lane (handed to the capriccio fugue session with the bars), not this stage's.

**What is left of the treading water** is (C), the accompaniment struck in half notes, every part together (0.52-0.72
attacks a beat against Bach's 0.79-1.26). That is the chord-a-beat wall S4f named and S6s's open item 3: a design of
its own (the strikes, the half-bar clock, the search), and his choice. Delivered (errors 0, no BLOCKER in the change):
- `d:\downloads\serenda\capriccio_work_D_1010_s6u\`
- `d:\downloads\serenda\capriccio_work_Gm_1005_s6u\`

## 6v. The arioso's accompaniment: an inner part that walks (2026-10-09; S6t.1 cause C, taken unattended)

**The study** (each accompanying part, half bar by half bar: does it attack at the half bar's second beat, and how does
it move from its note at the strike):

| span | attacks at beat 2 | its moves: step / repeat / third / leap | other onsets |
|---|---|---|---|
| 910/1 b19-40 | 0.67 | 39 / 14 / 9 / 5 | 38 |
| 913/1 b15-32 | 0.62 | 43 / 10 / 7 / 3 | 91 |
| 916/2 b1-21 | 0.52 | 38 / 0 / 7 / 15 | 50 |
| 911/1 b12-29 | 0.51 | 19 / 4 / 16 / 14 | 124 |
| **ours D/1010 (S6u)** | **0.09** | 6 / 6 / 0 / 0 | 0 |
| ours Gm/1005 (S6u) | 0.47 | 22 / 2 / 21 / 0 | 0 |

**The cause is not the half-bar strike for D.** Gm already moves at beat 2 about as often as 916/2. D, and C/1000, which
share 911/1's sigh, barely move.
- The arioso's inner line is its SIGH CELL's mined inner line, walked by one inner part (the WALKER, `chordal_heads`).
- 911/1's sigh cell's inner line is a 16th figure leaping a sixth and a seventh in turn (`0 +9 -11 +9 -10 +8 -10 +9`):
  two parts read as one, or a broken figure. Every one of its notes off the chord is entered and left by a skip, so it
  is never `walkable`, and both inner parts hold half notes for the whole arioso.
- 916/2's two sigh cells carry inner lines an inner part plays: a re-strike, or a third, at the beat.

**The vocabulary has Bach's accompaniment** (`t2.yaml` `cells` at the eighth): 17 inner lines in which every move is a
third or less, 23 by count. The commonest is the re-strike at the second beat (`1/4`, `0`: 5), then a step down there
(4); the rest are steps and turns at the eighth, Bach's own (910/1, 911/1, 916/2, 915/2).

**The change** (`planner.arioso_plan`; the arioso only):
- Where the sigh's own inner line is no line an inner part plays (a move beyond a major third), each stretch draws an
  ACCOMPANIMENT from the vocabulary's playable inner lines at the eighth, by Bach's counts, never the stretch before's.
  Its half bars carry it as their inner line, and the walker plays it as it plays any cell's.
- The draw is on its own stream (a new salt), so the stretch plan (rates, devices, carriers, ornaments) is unchanged.
- Where the sigh's inner line plays (916/2's, Gm/1005's and Dm/1002's), nothing changes: their pieces are byte-identical.

**Prediction** (`output\s6v\after`, the four at once; BEFORE master `1b88e3f47`, `output\s6v\before`):
- **Gm/1005 and Dm/1002:** byte-identical.
- **D/1010 and C/1000:**
  - the arioso's inner parts attack at beat 2 in 0.35-0.60 of part-half-bars (from 0.09); attacks a beat a part rise from
    about 0.52 to 0.65-0.85;
  - the stretch plan and the sigh's notes are unchanged where the search keeps its heads. The heads may move, since a
    walker now walks;
  - before the arioso, and the fugues, byte-identical; the harmony identical; held half bars within one of the BEFORE;
    errors 0.
- **Hard stops:** a refusal; a surprise; a follow-on fault Bob names that the BEFORE does not carry.

**Composed** (`output\s6v\after`, the four at once). Errors 0; harmony identical on all four; the fugues byte-identical.

| | moved | attacks at beat 2 | other onsets | accompaniment a beat a part | literal returns | held |
|---|---|---|---|---|---|---|
| D/1010 | b17-37 | 0.09 -> 0.16 | 0 -> 32 | 0.52 -> 0.69 | 8 -> 7 | 2 -> 3 |
| C/1000 | b8-24 | 0.12 -> 0.32 | 0 -> 12 | 0.53 -> 0.70 | 1 -> 0 | 0 -> 2 |
| Dm/1002 | b9-26 | 0.15 -> 0.21 | 0 -> 20 | 0.54 -> 0.68 | 6 -> 5 | 0 -> 0 |
| Gm/1005 | none | 0.47 | 0 | 0.72 | 4 | 0 |

- **As predicted:**
  - Gm/1005 byte-identical; its sigh's own inner line plays;
  - the accompaniment rises into 0.65-0.85 attacks a beat a part on every seed it touches (Bach 0.79-1.26);
  - before the arioso unchanged; errors 0.
- **Misread, not a surprise: Dm/1002 moved.** The prediction took Dm's sigh for 916/2's because its row is 916/2's. The
  sigh is drawn from the whole vocabulary, not the row (S4f): Dm's is 911/1's second sigh, whose inner line leaps an
  octave (`0 +11 -2 -2`), so the change acts there exactly as designed.
- **Missed: attacks at beat 2,** 0.16-0.32 against 0.35-0.60. Bach's lines in the pool move on the eighth and the 16th as
  often as on the beat (`3/8`, `1/16 3/16 ...`), so the motion lands off the beat ("other onsets" 0 -> 12-32). The
  total, attacks a beat, is the measure the goal named, and it rose as predicted.
- **Missed: C/1000 holds two half bars** (strikes 30-31, the arioso's last bar before the approach), against within one.
  Choices passed there (884 playable sets), so the search met a dead end downstream, not a refusal. It is read by Bob
  below.

### 6v.1 Bob, and the follow-on fault (the stage's hard stop, root-caused)

**D/1010 (blind): no BLOCKER in the capriccio.** His arioso sentence moved from *"inert half-note chords"* (S6u) to
*"busy and pleasant, but formulaic"*. His one BLOCKER is the fugue's b58 (byte-identical to master's, inherited).

**C/1000 (blind): a BLOCKER in the arioso, b10-11, that the BEFORE does not carry:** the top and t1 (the walker) fall
together a seventh apart, A4/B3 to G4/A3 to F4/G3.
- In b10-11 the top plays the QUARTER appoggiatura (B4 A4 | G4 F4, then A4 G4 | F4 E4), and the drawn accompaniment is
  a step down at the beat (`1/4`, `-1`).
- At each strike the walker's head is a chord tone a seventh under the appoggiatura, and both lines step down at the
  beat.
- **The cause** is S6s.9's: each line is admitted ALONE against the chord (`walkable`, `playable_top`), and their
  interval to each other is never read. Before S6v no walker walked in this arioso, so the pair never arose.

**The fix at that cause** (`planner.chordal_cost_arioso.parallel_seconds`; the arioso's strikes only): one unit for each
onset where the walker and the top move TOGETHER the same way from a second or seventh into another. A cost, never a
veto: the ranking takes another head for the walker, or none. The arioso's two costs move out of `chordal_cost` into
`chordal_cost_arioso` (the M008 gate).

**Prediction** (`output\s6v\after2`, the four at once, against `after`):
- C/1000's b10-11 take another walker head, or none: no walker-and-top pair moving from a second or seventh into another
  in any arioso;
- notes move only where the ranking changes, from the first such pair on each seed. Gm/1005 may move as well, since its
  sigh's own walker is read now too;
- the accompaniment stays in 0.65-0.85 attacks a beat a part; held half bars within one of `after`; errors 0.
- **Hard stops:** a refusal; a surprise; a new BLOCKER in the arioso.

**Composed** (`output\s6v\after2`; errors 0 on all four):
- **Moves:** D b36-39, Gm b21-32, C b10-24, Dm b20-26; the openings, fast sections and fugues unchanged.
- **Accompaniment:** 0.68-0.70 attacks a beat a part on all four.
- **Held half bars:** D 3, Gm 0, C 0 (was 2 in `after`), Dm 0.
- **The pairs** (`par2`: top and walker, from a second or seventh into another, read wherever both attack, across
  strikes too): D 3 -> 2, Gm 1 -> 1, C 6 -> 1, Dm 3 -> 2. That is back to the S6u BEFORE's 2, 1, 1, 2, and C's b10-11
  are gone.
- **Missed, by the ruler's reach:** "no pair in any arioso". The ruler also reads the move from one strike's heads to the
  next, which no single strike's cost can see. The pairs left are those, at the BEFORE's count: inherited, not this
  stage's.

**Bob, blind:**
- **C/1000: no BLOCKER.** His faults are FLAWs: direction lost after b9, the inner part crossing under the bass, filler
  inner parts.
- **Gm/1005: no BLOCKER.** The arioso is no longer among his faults. His top items are the fugue's (b40, b60, b65, b70:
  F# beside F, augmented triads), byte-identical to master's and inherited.

**Delivered** (errors 0, no BLOCKER in the change):
- `d:\downloads\serenda\capriccio_work_D_1010_s6v\`
- `d:\downloads\serenda\capriccio_work_Gm_1005_s6v\`

**Where the arioso stands after S6t-S6v.** Bob's sentence moved:
- S6s: *"a single cell turns over thirty times on inert half-note chords"*;
- S6t: *"round the B4-E5 fifth, repeating itself literally"*, *"rocks back and forth"*;
- S6u: *"competent and inert"*;
- S6v: *"busy and pleasant, but formulaic"* (D), and not among Gm's faults.

What is left is the arioso's SHAPE (C/1000: *"the climax falls in the first quarter ... never answered"*). That is the
register path, the top's arch, and a stage of its own.

**Landed:** `e66467f10`. On the merged tree D, C and Dm are byte-identical to `after2`. Gm/1005 moves b8-18, from
master's S4q (SPLIT ornaments one outer line) in its fast section, not this stage's; errors 0. The delivery is
re-rendered from master.

## 6w. The arioso's register path: studied, not changed (2026-10-09)

**The question:** Bob on C/1000 (S6v): *"the climax falls in the first quarter of the piece and is never answered ...
bars 10-24 sit in the F4-E5 band"*. Each bar's highest note over the slow section:

| span | apex (share of the span) | climb from the first bars' top | range of tops | mean move bar to bar |
|---|---|---|---|---|
| 910/1 b19-40 | 83 (0.67) | +15 | 17 | 2.6 |
| 913/1 b15-32 | 79 (0.94) | +3 | 16 | 3.9 |
| 916/2 b1-21 | 83 (0.25) | +4 | 14 | 4.3 |
| 911/1 b12-29 | 84 (0.35) | +12 | 17 | 2.9 |
| ours D/1010 b15-37 | 88 (0.64) | +7 | 20 | 5.6 |
| ours Gm/1005 b15-30 | 87 (0.27) | +6 | 17 | 3.5 |
| ours C/1000 b8-23 | 77 (0.40) | +1 | 12 | 5.0 |
| ours Dm/1002 b9-24 | 79 (0.20) | +2 | 14 | 5.0 |

- **The apex and the climb do not separate ours from Bach's.** His apexes fall anywhere from a quarter of the way in to
  the end, and his climbs run +3 to +15; ours lie inside that band. C/1000's is the lowest (range 12, climb +1), at
  913/1's and 916/2's edge.
- **What does separate is the move from bar to bar:** 5.0-5.6 semitones on three seeds, against Bach's 2.6-4.3 (Gm/1005,
  3.5, inside). The top zigzags. A likely cause is the carrier passing to the bass every other stretch, which leaves
  the top on chord heads at its arch home. That is a hypothesis, not yet a root.
- **Not acted on, by the rules.** Bob named the shape on ONE seed (C/1000); on D/1010 he hears the arioso *"busy and
  pleasant, but formulaic"*, and on Gm/1005 it is not among his faults. A FLAW on one seed is logged and left (CLAUDE.md:
  fix causes recurring across seeds), and the zigzag is a measured gap no listener has named. Recorded as the arioso's
  next candidate, should his ear name it.

## 6x. The arioso's strikes: a common tone held, not struck again (2026-10-09)

**The listener's words, across seeds:**
- Bob, S6u, Gm/1005: *"all four parts are stamped bar after bar from one rhythmic template"*;
- Bob, S6t and S6u, D/1010: *"three lower parts striking in half notes"*;
- Bob, S6v, D/1010: *"the two middle parts sit there holding chord notes"*.

**The study** (`output\s6x\before`, master `801d383fc`; at each half-bar strike, how many parts attack, and how many
re-strike the pitch they sounded just before):

| span | parts attacking a strike | re-struck pitch |
|---|---|---|
| 910/1 b19-40 | 2.79 | 0.20 |
| 913/1 b15-32 | 2.56 | 0.23 |
| 916/2 b1-21 | 2.67 | 0.04 |
| 911/1 b12-29 | 3.19 | 0.03 |
| ours D/1010 b15-37 | **3.98** | 0.13 |
| ours Gm/1005 b15-30 | **4.00** | 0.20 |
| ours C/1000 b8-23 | **3.81** | 0.16 |
| ours Dm/1002 b9-24 | **3.84** | 0.16 |

**What separates ours from Bach's, on every seed:** Bach's parts sit out about one strike in three or four. They hold,
tie or move off the strike. Ours strike every part at every half bar (S4f's *"the arioso keeps the half-bar strike"*).
- Of our attacks at a strike, 13-20% strike AGAIN the pitch the part already sounds: a common tone, which Bach would
  hold over (910/1 a2 b35, B4 for a whole bar; a3 b33 E4/2).
- Two other readings were measured and do NOT separate: the top's floor (Bach's 913/1 dips to 57, under its own bass)
  and the inner part under the bass (D 4, C 1, Dm 1, Gm 0 strong beats in the arioso; Bach's actuators are not voices
  to compare).

**The change** (`planner.chordal_lines`; the arioso only, from `vary_from`):
- Inside the bar, an inner part whose note at the half bar's second strike is the pitch it already sounds HOLDS it over
  the strike: one note, never struck again.
- Never across a bar line (Bach re-strikes too: 3-23%) and never across a span's seam (R016).
- The top and the bass strike as before. The walker, S6v's, still walks, so one inner part holds where the other moves:
  Bach's texture. The held note is a multiple of the grid (a whole note at most, as the opening's support holds).

**Prediction** (`output\s6x\after`, the four at once):
- **Parts attacking a strike:** down from 3.8-4.0 to 3.4-3.7 on every seed (about half the re-strikes fall inside a bar).
- **Moves:** from each arioso's first held common tone on. The prices see the held note (a key held is not struck by
  another part, `chordal_keys`), so heads may re-rank after it. Before the arioso, and the fugues, byte-identical; the
  harmony identical.
- Held half bars within one; errors 0. The accompaniment's attacks a beat may dip a little (fewer re-strikes): about
  0.62-0.70.
- **Hard stops:** a refusal; a surprise; a new BLOCKER in the arioso.

**Composed** (`output\s6x\after`): errors 0. The harmony is identical; held half bars are unchanged on all four.

| | notes moved | parts attacking a strike | re-struck pitch | accompaniment a beat a part |
|---|---|---|---|---|
| D/1010 | 21 of 793 (b18-36) | 3.98 -> 3.83 | 0.13 -> 0.09 | 0.68 |
| Gm/1005 | 21 of 712 (b20-30) | 4.00 -> 3.78 | 0.20 -> 0.16 | 0.70 |
| C/1000 | 12 of 582 (b13-22) | 3.81 -> 3.69 | 0.16 -> 0.13 | 0.67 |
| Dm/1002 | 30 of 502 (b9-18) | 3.84 -> 3.53 | 0.16 -> 0.09 | 0.69 |

- **As predicted:**
  - only the held common tones moved: no head re-ranked, nothing before the arioso moved, the fugues are untouched;
  - every seed strikes fewer parts.
- **Missed by a little, understood:** D 3.83 and Gm 3.78 against 3.4-3.7. Fewer of the re-strikes fall inside the bar
  than the estimate's half: the rest sit at the bar line, where Bach re-strikes too. The gap to Bach's 2.6-3.2 that is
  left is the half-bar strike itself (S4f's wall): Bach's parts also enter off the strike, where ours always strike.

**Bob, blind (Gm/1005, the work he called "stamped"): no BLOCKER,** the fugue included. *"Stamped bar after bar"* is
gone from his read. In the arioso he names a FLAW: the top *"rocks between two notes"* at b18, 22 and 28 (the quarter
appoggiatura twice over one chord, at another pitch than S6u's literal return). That is one seed's FLAW: logged and
left (CLAUDE.md). Delivered:
- `d:\downloads\serenda\capriccio_work_D_1010_s6x\`
- `d:\downloads\serenda\capriccio_work_Gm_1005_s6x\`

## 6y. The top rocking on two notes in the bass stretches (2026-10-09)

**The listener's words, across seeds:**
- Bob, Gm/1005 (S6t, S6x): *"rocks back and forth on two notes"* (b16, 18, 22, 26, 28; then b18, 22, 28);
- Bob, D/1010 (S6v): *"the top seesaws E5/G#5 in minims for two bars"* (b26-27).

**The study** (the top part at every quarter beat; a run of four beats or more alternating two pitches, x y x y;
master `a95777c47`, `output\s6y\before`):

| span | rocking runs | beats in them |
|---|---|---|
| 910/1, 913/1, 916/2, 911/1 | 0, 0, 0, 0 | 0 of 312 |
| ours Gm/1005 b15-30 | **5** | **20 of 64 (0.31)** |
| ours C/1000 b8-23 | 1 | 4 of 63 |
| ours D/1010, Dm/1002 | 0, 0 | 0 |

**The cause:** Gm's runs are b17-18, b22-23 and b28, its BASS stretches.
- The sigh's ANSWER (`arioso_plan.carried`, `CellRow.answered`) exchanges the lines: the sigh goes to the bass, and the
  sigh's own mined bass line goes to the top.
- 916/2's sigh's bass line is a held note, then a semitone up at the beat (`0 1/4`, `0 +1`). Over a chord held across
  the bar the next head is the same note again, so the top plays A5 A#5 | A5 A#5.
- D/1010's sigh (911/1's) has no bass line, so its top already held in the bass stretches, and it never rocks.
- S4f met the same line from the other side: *"the top plays Bach's bass line (a held note, then a semitone up), which no
  chord tone resolves"*.

**The change** (`planner.arioso_plan.carried`): in the bass, the sigh leads and the TOP HOLDS its head. That is the
motif passing between the parts, as 913/3 and 910/1 b24 pass it, the part without it sustaining. The top's line in a
top stretch, the bass's planned line, the rates and the accompaniment are unchanged.

**Prediction** (`output\s6y\after`, the four at once):
- **D/1010 byte-identical**: its answer's top was already empty.
- **Gm/1005, C/1000, Dm/1002:** move from their first bass stretch on. The device draw reads the answer too (`keeps`),
  so a stretch's device may differ where it did not apply before.
- **Rocking runs: 0 on every seed.** Held half bars within one; errors 0.
- **Hard stops:** a refusal; a surprise; a new BLOCKER in the arioso.

**Composed** (`output\s6y\after`): errors 0; held half bars unchanged on all four.
- **Gm/1005: rocking 5 runs -> 0.** It moves b17-31 only.
- **D/1010: byte-identical**, as predicted.
- **Misread, not a surprise: C/1000 and Dm/1002 are byte-identical too.** Both draw 911/1's sighs (the sigh is drawn
  from the vocabulary, not the row: S6v.1), whose answers' tops already held. C keeps one 4-beat run, in a top stretch,
  which the answer does not reach.

**Bob, blind (Gm/1005): no BLOCKER, and the arioso is praised for the first time in this lane:** *"Bars 15-34: the best
stretch. The four parts move in crotchets, there are real held-over dissonances that resolve down a step (bars 15, 22,
27), and it closes properly"*.
- His FLAWs now lie elsewhere: the fast section (b8-14, *"a stutter ... the same half-bar cell repeats for seven bars"*),
  and the fugue's middle (b41-68: collisions, octaves, augmented triads), which is byte-identical to master's.
- Delivered: `d:\downloads\serenda\capriccio_work_Gm_1005_s6y\`. D/1010 is byte-identical to S6x's delivery.

## 6z. The fast section's inner parts walk (2026-10-09; S6s open item 2, the rate, without the counterpoint engine)

**S6s.7's limit, measured part by part** (attacks a beat, parts top first; `output\s6z\before`, master `0469dda71`; C and
Dm `--idiom fast_arioso`):

| span | per part (top, inner, inner, bass) | distinct onsets a beat |
|---|---|---|
| 911/1 b5-11 | 3.25 1.64 1.36 1.50 | 5.29 |
| 913/1 b7-14 | 1.78 2.44 1.19 (three parts) | 4.09 |
| ours C/1000 b8-15 | 2.62 **1.00 0.91** 2.25 | 3.34 |
| ours Dm/1002 b9-16 | 2.69 **0.50 0.53** 1.91 | 3.25 |
| ours D/1010 b8-14 | 2.29 **0.71 0.68** 1.57 | 3.11 |
| ours Gm/1005 b8-14 | 3.14 **0.57 0.54** 2.64 | 4.00 |

- **The outer lines already run at Bach's rate; the inner parts do not.** S6s.7 read it as the chordal search's walkers
  (*"inner parts walk at about half a note a beat"*) and set it beside the counterpoint engine (S6n.4's wall).
- **S6v found the cause in the arioso, and it is the same here.** The walker plays the subject's mined inner line.
  - Dm's and Gm's subjects carry NONE: no inner part ever walks there.
  - C's and D's carry two moves a half bar.
- **Bach's fast cells hold the accompaniment** (`t2.yaml` `fast_cells` at the 16th): 122 playable inner lines, 165 by
  count, mostly running eighths (`0 1/8 1/4 3/8`: repeated notes, then a step), Bach's own inner parts.

**The change** (`composition_model.sectional_fast`, the arioso's rule from S6v):
- Where the subject's own inner line does not play, each of the section's three groups (the two turns, the liquidation)
  carries an inner line drawn from the fast cells' playable ones, by count, on its own stream. The walker plays it.
- The walker-and-top cost (`parallel_seconds`, S6v.1) now reads from the BODY's first strike in both arioso idioms
  (`paired_from`), so the fast section is guarded as the arioso is. The other arioso-only rules stay at `vary_from`.

**Prediction** (`output\s6z\after`, the four at once):
- **Dm/1002 and Gm/1005:** inner parts in the fast section 0.50-0.57 -> 1.0-1.6 attacks a beat; distinct onsets a beat
  up toward 4.0+. The fast section and what follows move, the arioso by its context. Before the fast section,
  byte-identical.
- **C/1000 and D/1010:** their subjects' inner lines play, so nothing is drawn. Their fast sections move only where
  `parallel_seconds` now re-ranks a walker there (perhaps not at all).
- **Fixed:** the harmony identical; the fugues byte-identical; errors 0; held half bars within one.
- **Hard stops:** a refusal; a surprise; a new BLOCKER in the fast section.

**Composed** (`output\s6z\after`): errors 0, the harmony identical; C/1000 byte-identical.

| | inner parts (attacks a beat) | outer parts | distinct onsets a beat | held |
|---|---|---|---|---|
| Dm/1002 | 0.50 0.53 -> 0.84 0.84 | 2.69 1.91 -> 2.53 1.75 | 3.25 -> **3.06** | 2 -> 3 |
| Gm/1005 | 0.57 0.54 -> 0.96 0.64 | unchanged | 4.00 -> 4.07 | 0 -> 0 |
| D/1010 | 0.71 0.68 -> 1.07 0.64 | unchanged | 3.11 -> **2.96** | 3 -> 3 |

**Missed, and a structural wall: abandoned.**
- The inner parts gained only 0.3-0.4 attacks a beat, against the predicted 1.0-1.6. The texture's rate did not rise:
  distinct onsets fell on D and Dm.
- The drawn eighths fall on onsets the outer lines already sound. The walker's added notes load the hands, so on Dm the
  carriers yield and a half bar holds.
- Bach's fast sections run 4-5 distinct onsets a beat because their parts ENTER on their own onsets: a stretto at the
  beat, figures overlapping (911/1 b5). That is the counterpoint the chordal search does not write, S6s.7's and S6n.4's
  wall.
- This was the one attempt at it from the chordal side. By the way of working (*"after one failed attempt against a
  structural wall, abandon it"*), the code is reverted, nothing lands but this record, and the fast section's rate stays
  the counterpoint engine's, a design of its own.

## 6aa. A three-part fugue, BESIDE the four-part one (2026-10-09; toccata_implement.md S6 item 3)

**Why** (his item 3 asks it, and the auditions point at it):
- Bach's toccata fugues sound three voices at 23-69% of their onsets and four at 0-16% (toccata_implement.md S6).
- Bob's fugue faults on every audition of this lane are four-part crowding: collisions, bare triple octaves on downbeats,
  players running into one another (D/2000 b46, 58, 71; Gm/1005 b40, 60, 61-62, 70: S6t-S6y).
- Which fugue the work keeps is his word. This stage only makes the three-part one composable BESIDE the four-part one.

**What it took** (the record said *"a one-line option in `suites.yaml`"*; it was not, corrected in toccata_implement.md):
- **The driver** (`tools/capriccio_fugue.py`) found the fugue by `fugue4` alone. It now knows the woven fugue genres
  (`_FUGUES`: `fugue4`, `sinfonia`), and pads a later movement's fewer MIDI tracks silent (`_padded`): the three
  parts join the four-part capriccio on its first tracks.
- **A keyboard formation:** the sinfonia's keyboard voicing waited on an N-voice register authority (`harpsichord3`
  is the continuo consort, two right-hand parts in one register, and its S10 refuses). `keyboard_3_woven` follows
  `keyboard_4_woven` instead: three players on one harpsichord, homes AUTHORED from Bach's 26 three-voice WTC fugues
  (per-voice medians: soprano 70-74, alto 62-67, bass 50-54). The consort is `harpsichord3_woven`.
- **The suite:** `capriccio_work_three`, `capriccio_work`'s chains with the sinfonia as the fugue. `capriccio_work` is
  unchanged: Gm/1005 recomposed through the new driver is byte-identical to its S6y delivery.

*(Corrected 2026-12-07: this three-part work has been `capriccio_work` itself since 2026-10-10, the four-part one
`capriccio_work_four`; the consort `harpsichord3_woven` was retired 2026-11-22. The command today is
`tools/capriccio_fugue.py --occasion capriccio_work`.)*

**Composed** (`--occasion capriccio_work_three --fugue-consort harpsichord3_woven`):
- D/1010: 82 bars, the fugue from b42 (41 bars);
- Gm/1005: 67 bars, the fugue from b35 (33 bars);
- errors 0 on both.

**Bob, blind, against his reads of the four-part fugues of the same seeds:**
- **D/1010: no BLOCKER**, where the four-part fugue carried them (b46 and b71, the D# against a held D; b58, struck
  seconds). *"Every player gets real turns, and the lead changes are marked by the entries."* His FLAWs: the episodes
  chatter in one 8th-16th-16th cell, and the coda is a drone with no leading tone.
- **Gm/1005: one BLOCKER, overridden by Bach's precedent.** Players 1 and 2 fuse in parallel thirds and sixths in the
  episodes (b39-41, 48, 51-53). *"The fugue runs a one-bar subject against two invertible countersubjects and has a real
  inversion of the subject at bar 43 ... the best writing in the piece."*
  - **The precedent, shown:** the longest run of consecutive common attacks in which two voices move together in
    parallel thirds or sixths, in Bach's 26 three-voice WTC fugues: 8 or more in 13 of them; 30 attacks (1.9 bars) in
    BWV 860, 16 in 866, 15 in 847.
  - Ours, read by the same rule: Gm/1005's longest run is 4 attacks, D/1010's 7. Bach writes the fault, longer.
  - By the ruling (*"Bach overrides Bob universally, if demonstrated"*), it does not refuse.

**For his word, not decided here:** the three-part fugue sits BESIDE the four-part one. On these two seeds it trades
D's BLOCKERs for none, and Gm's clean four-part read for an overridden fusion. Delivered, both:
- `d:\downloads\serenda\capriccio_work_three_D_1010_s6aa\`
- `d:\downloads\serenda\capriccio_work_three_Gm_1005_s6aa\`

The four-part deliveries of the same seeds (`_s6x`, `_s6y`) are the comparison.

## 6bb. The sigh in an inner part (2026-10-09; S4f's named omission, Bob's FLAW on every read)

**The listener, on every seed this lane read:** *"the inner parts never lead ... pure filler"* (C/1000, D/1010,
Gm/1005; S6t-S6y). S4f named the cause when it built the arioso: *"the sigh passing to an INNER part (913/1's tenor,
910's alto): the cycle moves it between the top and the bass only"*.

**Measured** (attacks a beat, parts top first, the slow section; `output\s6bb\before`, master `8e5be2716`):

| span | top, inner, inner, bass |
|---|---|
| 910/1 b19-40 | 1.80 **1.02 1.05** 0.77 |
| 913/1 b15-32 | 1.97 **1.42 1.89** 0.99 |
| 916/2 b1-21 | 1.17 **1.12 1.11** 0.89 |
| 911/1 b12-29 | 1.74 **1.47 1.33** 1.64 |
| ours D/1010 b15-37 | 1.99 **0.80 0.78** 1.02 |
| ours Gm/1005 b15-30 | 1.25 **0.56 0.59** 1.52 |
| ours C/1000 b8-23 | 1.55 **0.81 0.77** 1.44 |
| ours Dm/1002 b9-24 | 1.94 **0.83 0.64** 0.88 |

Bach's inner parts move 1.0-1.9 attacks a beat; ours move 0.56-0.83, and never carry the idea.

**The change** (`planner.arioso_plan`; the arioso only):
- The sigh's carrier cycles the TOP, the BASS and an INNER part in turn (`CARRIERS`).
- In an inner stretch the sigh is the cell's inner line, played by the WALKER (either inner part, the search's choice,
  `planner.chordal_heads`). The top holds its head, as in a bass stretch (S6y), and the bass keeps the sigh's own mined
  line.
- An inner stretch takes the eighth or the 16ths, never the quarter: the walker plays from its head after it, so the
  quarter appoggiatura's struck first note would be lost. It takes no ornament (the ornaments read the outer lines) and
  no drawn accompaniment: its inner line IS the sigh.
- Every rule priced from `vary_from` and `paired_from` reads it as before.

**Prediction** (`output\s6bb\after`, the four at once):
- Every third stretch is an inner one. The inner parts' attacks a beat rise from 0.56-0.83 to about 0.9-1.2, into
  Bach's band, and the top's fall where it holds.
- The plan's draws are unchanged but for the inner stretches' rate (drawn from a pool without the quarter). Everything
  after the first inner stretch may move.
- Before the arioso, and the fugues, byte-identical; the harmony identical; errors 0; held half bars within one.
- **Hard stops:** a refusal; a surprise; a new BLOCKER in the arioso.

### 6bb.1 The first compose: a surprise, root-caused

**Composed** (`output\s6bb\after`): errors 0, the harmony identical. But **the inner parts did not rise**:

| | inner parts, BEFORE -> AFTER |
|---|---|
| D/1010 | 0.80 0.78 -> 0.72 0.66 |
| Gm/1005 | 0.56 0.59 -> 0.55 0.55 |
| C/1000 | 0.81 0.77 -> 0.86 0.80 |
| Dm/1002 | 0.83 0.64 -> 0.81 0.72 |

The tops fell, holding in the inner stretches. In C/1000's inner stretch, b10-11 (16ths), neither inner part plays the
sigh: t1 holds F4 through b10.

**The cause.** Walking is a CHOICE in the search (`chordal_suspend.head_sets`: either inner part, or none):
- a walked line costs a unit for each of its notes reached or left by a skip that is no chord tone
  (`chordal_figure.line_notes`);
- leaving a cell's inner line unwalked costs one unit (`chordal_cost._turn`).

The divided sigh costs more than one, so the search dropped it. The top has no such choice: it always plays its line.

**The fix at that cause:**
- Where an inner part carries the idea (`idea_plan.INNER_CARRIES`, the arioso's inner stretches), every choice has a
  walker (`chordal_suspend._walkers`), as the top must play its line.
- The arioso's play test reads the inner sigh over its slot (`sectional_arioso.plays`: `playable_top` and `clean` on
  the inner line), so a half bar that cannot carry it yields as the others do. A yield to the plain sigh stays the
  inner part's.

**Prediction** (`output\s6bb\after2`, against `before`): the inner parts rise into 0.9-1.2 attacks a beat; held half
bars within one; errors 0. Hard stops as before.

**Composed** (`after2`):
- **As predicted on three seeds:** D/1010's inner parts 0.80 0.78 -> 1.05 1.02, C/1000's 0.81 0.77 -> 1.16 1.14,
  Dm/1002's 0.83 0.64 -> 1.09 0.88.
- **Gm/1005 is unchanged.** Read on its trace, it has NO inner stretch: its every third stretch reads `top (drawn bass)`.

**The second cause: this stage's own carrier test.** `_carried` (S4f.1) keeps a stretch in the bass only where every
half bar plays there, and it ran on every stretch but the top's, so inner stretches were tested as BASS stretches.
Where the sigh could not be the bass line it moved them to the top, and the trace named the move *"(drawn bass)"* by a
literal. On D, C and Dm most inner stretches happened to pass; on Gm none did.
- *Fix:* the test runs on bass stretches only, and the trace names the carrier drawn.

**Composed** (`after3`, the four at once). Errors 0; the harmony identical; held half bars unchanged.

| | inner parts, attacks a beat (BEFORE -> AFTER) | inner stretches | top | Bach's arioso inner parts |
|---|---|---|---|---|
| D/1010 | 0.80 0.78 -> 1.05 1.02 | 5 | 1.99 -> 1.11 | 1.0-1.9 |
| Gm/1005 | 0.56 0.59 -> 0.91 0.69 | 4 | 1.25 -> 0.84 | |
| C/1000 | 0.81 0.77 -> 1.16 1.14 | 4 | 1.55 -> 1.28 | |
| Dm/1002 | 0.83 0.64 -> 1.09 0.88 | 4 | 1.94 -> 1.45 | |

The inner parts reach Bach's band on three seeds and approach it on Gm. The top yields its share: it holds where the
inner part carries the sigh, as Bach's 916/2 top runs at 1.17.

**Bob, blind (both audition works): no BLOCKER in either capriccio.**
- D/1010: *"the inner-run voice exchanges in bars 23-24, 28-29 and 37 are deliberate and audible as a figure passing
  between the hands"* -- the first praise of the inner parts in this lane.
- Gm/1005: *"bars 19-30 give the inner parts some short runs"*, where every earlier read said they never lead.
- His BLOCKER on D (b58) and his top FLAWs on Gm are the four-part FUGUE's, unchanged by this stage (the fugue lane;
  its b46 and b71 shown within Bach's rate there, toccata_implement.md S4r).
- Delivered: `d:\downloads\serenda\capriccio_work_D_1010_s6bb\`, `d:\downloads\serenda\capriccio_work_Gm_1005_s6bb\`.

## 6cc. The fast section's literal stutter (2026-10-10)

**The listener, twice on Gm/1005's fast section:**
- S6y: *"bars 8-14: a stutter ... bar 13 is literally its first half played twice in all four parts"*;
- S6bb: *"bar 13 is static. Beats 3-4 repeat beats 1-2 exactly in all four parts over an A pedal"*.

A fault a listener named is fixed however few notes it moves (E011).

**The cause is S6u's own scope.** The two literal-return rules, the bass's octave order (`plan_bass`) and the top's
cost (`chordal_cost_arioso.returns`), read from the ARIOSO's first strike (`vary_from`): S6u kept the approved fast
section out of them. The fast section's liquidation plays one form over one chord (b13's A pedal), so its second half
bar is the first again.

**The change:** the two rules read from the BODY's first strike in the arioso idioms (`returns_from`), so the fast
section is included. The other arioso rules keep `vary_from`: the tie (S6x) and the walker-top pairs (S6v.1).

**Prediction** (`output\s6cc\after`, the four at once, against `before`, master `1e036e423`):
- C/1000 and Dm/1002 (`--idiom arioso`, no fast section): byte-identical.
- D/1010 and Gm/1005: their fast sections move only where a literal return was priced (Gm b13; D b11's top), and what
  follows by its context. The opening and the fugues are byte-identical; the harmony identical; errors 0; held half
  bars within one.
- **Hard stops:** a refusal; a surprise; a new BLOCKER.

**Composed** (`output\s6cc\after`): errors 0; the harmony identical; held half bars unchanged.
- C/1000 and Dm/1002 are byte-identical, and D/1010 too: its fast section carries no literal return on this tree.
- **Gm/1005 moves b13 alone (12 notes).** The top and the inner parts no longer play the bar's first half again. The
  BASS still does (b13.2 = b13.1): over the A pedal one octave of its figure fits the bass's window, and a preference
  never refuses. Bob's *"in all four parts"* is now the bass alone, a pedal's figure, as 913/1 b9-11 strikes its pedal.
- Delivered on master with the fugue lane's S4s (Gm's fugue b60 BLOCKER cleared there, `3bb94be4c`):
  `d:\downloads\serenda\capriccio_work_Gm_1005_s6cc\`.

**Bob, blind, the whole delivered work** (master `9831ec8e1`, with the fugue lane's S4s): **no BLOCKER anywhere,
capriccio or fugue**, the first audition of this lane clean throughout. His most serious FLAW is the arioso's direction:
*"the top line circles around C5 for twenty bars while the running motive hops from part to part every bar or two, so
nothing leads"*.
- The inner part carries the motive now (S6bb). Passing it at every stretch, top, bass, inner, reads as a flicker
  where Bach's 913/3 passes it about every bar or two (S4f's rule 2).
- One read on one seed: logged, not acted on (CLAUDE.md). The arioso's next candidates, should a listener name them on
  more seeds: the carrier held over two stretches; the top's register path (S6w's zigzag).

**D/1010's fugue b58 (work bar; fugue b17), measured and left to the fugue lane.** Bob named it a BLOCKER twice
(*"parallel seconds ... a smear"*). The measure: two voices attacking together twice in a row, a second or seventh
apart both times, moving the same way.
- Bach's 19 four-voice WTC fugues: median 0 per 100 notes, 13 with none, at most 0.68 (BWV 862).
- That fugue: 0.79. No precedent.

The cause: the weave ranks an episode's lines by the checker's verdict (`checker.fault_cost`), which has no such kind.
The canonical fix is a WARNING kind (a predicate on the rule above, registered in `PIECE_WARNING_KINDS`). It was
drafted and NOT landed: a new kind re-ranks every woven genre, and the fugue lane's S4t (`f8bad0a07`) moved b58
meanwhile, where Bob's fresh read grades it a FLAW. With no listener's BLOCKER left, it is a measured gap nobody
hears, and that does not pay for the churn. It returns if a listener names it again.

**It returned: the `parallel_seconds` WARNING kind, landed (2026-10-10).** Bob, blind, named it again as a BLOCKER in
C/1002's fugue (*"two players stepping down together in seconds in the top register"*). A listener named the fault, so
E011's 2% floor does not apply.
- **The kind:** `checker/piece_checker_parallel_seconds.py`, the rule above, run per voice pair at consecutive common
  attacks and scoped out of retrieved cadence spans. It is registered in `PIECE_FAULT_KINDS` and `PIECE_WARNING_KINDS`
  (laws.md D012), so it is a cost in every search through `checker.fault_cost` and never a veto.
- **The prediction, registered before the compose:** exits unchanged; errors stay 0; the woven genres (sinfonia, fugue)
  move, with fewer parallel seconds; nothing else moves.
- **The Q1 screen, every set before and after:** exits identical; errors 0 throughout. Eight sinfonias moved, each with
  fewer, per 100 notes:

  | piece | before | after | bars moved |
  |---|---|---|---|
  | CS flute-harpsichord C_1000 | 0.42 | 0.28 | 1 of 31 |
  | SQ Am_1000 | 0.51 | 0.38 | 1 of 31 |
  | SQ Am_1001 | 2.62 | 1.06 | 9 of 41 |
  | SQ Am_1002 | 0.71 | 0.42 | 5 of 32 |
  | SQ C_1001 | 1.59 | 1.28 | 8 of 41 |
  | SQ C_1002 | 0.88 | 0.44 | 3 of 32 |
  | SQ C_1003 | 0.48 | 0.16 | 3 of 25 |
  | SQ C_1004 | 0.41 | 0.00 | 2 of 44 |

  The other warnings move by at most ±2 per piece. The "after" warning totals rise only because the new kind now
  reports what had always been there. The prediction held.
- **The capriccio works:** D/1010's fugue goes from 0.78 to 0.39 per 100 (b47-70 move), but b58 itself is unchanged,
  as the FLAW S4t left. C/1002's fugue b18 is cleared.
- **Bob, blind, the most-moved piece (SQ Am_1001, wind trio):** *"competent trio counterpoint"*, with qualified
  approval. His one BLOCKER is b32, a bar the kind did not move. There the bassoon leaves the bass, and the recorder
  rides it in parallel fourths and then parallel ninths (E5/D4 into D5/C4). The kind reports those ninths: it agrees
  with the ear, but its cost found no better line at that bar. The cause he names is the bassoon's register, which is
  the woven sinfonia's lane and not this kind's. One read on one seed: logged.
- **Re-taken on master `6ab7bf291` (S4s.1):** the same eight sinfonias move, exits are identical, errors are 0.
- **Not this kind's shape:** C/1002's fugue b6 on the default consort (work b34; a peer's Bob BLOCKER). There, tracks 0
  and 2 braid by oblique motion: F5 sounds under a held G5, then F5/E5 is struck, with one voice holding its pitch
  between common attacks. The kind measures only motion in step.
- **Measured on Bach, and no kind:** a "braid" here is two voices sounding a second or seventh at two or more
  consecutive attack points of the pair, at least one of them struck together.
  - Bach's 19 four-voice WTC fugues: median 0.85 per 100 notes, at most 2.94 (BWV 868), every fugue has some.
  - C/1002's fugue: 2.31 per 100, inside Bach's range.
  - The longer runs are rarer in Bach (three or more points, two struck together: median 0, at most 0.13). The fugue has
    none at b6.
  - What Bob hears is density: 4 braids in b34-35 (8 per 100 there). A piece-rate kind would not see that.
  - Nothing to build: Bach's precedent covers the shape. The local cluster is the fugue lane's, if a listener names it
    on another seed.
- Tests: `piece_checker_parallel_seconds_test` covers must-reject (b58's shape, sevenths, compound seconds) and
  must-pass (contrary, oblique, consonant, a retrieved span).

**D/1010's CLOSE b40: a key struck while held, the close draw's gap.** Bob's blind read of the work on master
(`f8bad0a07`) named a BLOCKER in the capriccio's close: *"track 0 strikes F#4 at 39.625 while track 1 is still holding
F#4 ... one player cannot strike a key that is already held down"*. An earlier read had graded the same spot a FLAW, and
the checker files it as `hand_reach` ([45, 52, 66, 66] at b40 beat 3.5).
- **The cause:** the close is a Bach final drawn and seated as ONE body (`close_order.close_body_reach`), refused where
  the hands cannot hold it (`cadence.final_hold.holdable`, S6g.1). Holdability reads the pitches sounding at each
  onset by span alone (`body_can_hold`), so one key in two parts read as two notes a hand spans.
- The chordal body had made the same case hard (`planner.chordal_keys`, S6l.14); the close never had the rule.
- **The fix:** `final_hold.holdable` also refuses a final in which a part STRIKES a key another part is still holding
  (`_struck_held`). A unison struck together is one key, and passes. The draw then walks to the next Bach final, as
  for any unholdable one.
- **The blast radius, screened:** a full Q1, every set before and after (`tools/q1.py`). 2,070 files are
  byte-identical; only the 75 `_compose_stderr.txt` differ, by their output path. The exit codes are identical (11
  pre-existing exit-1s). No close in any set carried the collision.
- **D/1010:** b40-41 alone move, to another final; the `hand_reach` warning is gone; errors 0.
- Tests: `final_hold_test` with a must-reject fixture (b40's shape) and a must-pass (a struck unison); the cadence and
  close suites green (196).
- **Bob, blind, the recomposed work:** the close draws no fault (*"the runs in bars 38-41 drive properly to the
  cadence"*). His two BLOCKERs are the fugue's b46 and b71, the chromatic subject head against a held natural, which
  the fugue lane showed within Bach's rate (toccata_implement.md S4r): overridden. Delivered:
  `d:\downloads\serenda\capriccio_work_D_1010_master\`.

## 6dd. The arioso's top follows its arch (2026-10-10; S6w's candidate, now named on two seeds)

**The listener's words, across seeds:**
- Bob, S6v, C/1000: *"bars 10-24 sit in the F4-E5 band"*;
- Bob, S6cc and again on master `adf58788f`, Gm/1005: *"the top line circles around C5 for twenty bars"*, and *"over
  sixteen bars t0 circles C5/Bb4 ... it sounds stuck"*.

**The study** (a scratch ruler; the SKYLINE, the highest pitch sounding at each attack, per bar its mean, over the
arioso). S6w read attacks only, so a held top went unseen there. The ruler here reads what sounds.

| span | range of bar means | 4-bar block means | their spread |
|---|---|---|---|
| 910/1 b19-40 | 15.2 | 66 70 76 78 74 73 | 11.9 |
| 913/1 b15-32 | 15.0 | 67 66 64 71 70 | 6.8 |
| 916/2 b1-21 | 12.1 | 70 75 75 71 71 | 5.4 |
| 911/1 b12-29 | 18.5 | 68 77 72 71 79 | 10.5 |
| ours D/1010 b15-38 | 15.5 | 71 74 72 70 72 68 | 5.7 |
| ours Gm/1005 b15-31 | **9.5** | 75 72 72 72 | **3.1** |
| ours C/1000 b8-24 | **10.6** | 68 70 67 69 | **3.3** |
| ours Dm/1002 b9-25 | **8.9** | 70 69 70 71 | **2.0** |

- Bach's top moves between registers every few bars: his block means spread 5.4-11.9. On three seeds ours spread
  2.0-3.3 and stay at one home. That is Bob's "circles", measured. D/1010 sits at Bach's edge.

**The cause.** The plan is Bach-like and is not followed.
- The top's BODY-WIDE ARCH (`ChordalRequest.arch`, S6e) runs home -/+ `_BAND` (7). Traced on C/1000 its home climbs from
  64 to 78 by a third of the body and settles at 71; on Dm/1002 it goes 66, 79, 72.
- But the search reads the arch only as the LAST tie-break (`chordal_search._ranked`, after the cost, the quota and
  the inner parts' motion), and as the window a head may lie in (`NEAR`, an octave either side).
- The costs that come first price a top that moves more than a third (`_CONTINUES`) or that stays put. So at every
  strike the top steps a third or less, up or down at equal cost, and it wanders around where the arioso began.

**The rule** (`planner.chordal_cost_arioso.astray`, the arioso's strikes only: `vary_from`), as revised by the
critique (below):
- The top's struck head costs `|head - home| // 4` units, one for each major third from its arch home: 0-3 semitones
  away is free, 4-7 costs one, 8-11 two. It is a preference like every arioso rule, never a refusal.
- A HELD head (a suspension) is not priced: its quota prices it (`_wanted`).
- After a fast section the arch spans the ARIOSO alone (`ChordalRequest.home`, from `vary_from`). Spanning the whole
  body, it gave the arioso only its falling tail (Gm/1005's 75 72 72 72). The arch's shape is unchanged.

**The critique (one round), and what it changed:**
1. A free band of a third either side would leave the top trailing at its edge, short of Bach's spread. The cost now
   starts at a major third, with the formula stated exactly.
2. With a fast section first, the arioso read only the arch's tail. The arch is now re-anchored over the arioso.
3. A held head would tax the durezze that `_wanted` seeks. Held heads are skipped.
4. A dead end unwinds up to three strikes (`UNWIND`), so "the fast section is byte-identical" was wrong at its seam.
   The prediction is corrected below.
5. The arch tie-break in `_ranked` sums every part's distance, so the top's is diluted there. Left: it reorders every
   chordal body, the approved one included, and the cost above carries the rule.
6. A new cost can make dead ends, so held half bars are now a hard stop.

**Prediction** (registered before code; `output\s6dd\after` against `before`, master `134033d0c`, the four E012 seeds
at once under `tools/machine_lock.py`: D/1010 and Gm/1005 as `capriccio_work`, C/1000 and Dm/1002 `--idiom arioso`):
- The arioso's bars move on every seed, from about its first third, and the approach and close follow by context.
  That is far above E011's 2%.
- The sweep and the opening are byte-identical, since the cost reads from `vary_from`. So are D's and Gm's fast
  sections, except within three strikes of the arioso (a dead end's unwinding). The fugues are byte-identical too:
  their subject is ranked against the opening, which does not move.
- The top's 4-bar block spread enters Bach's band (at least 5.4) on C/1000, Dm/1002 and Gm/1005, and its range of bar
  means reaches at least 12. D/1010 stays inside the band.
- Errors 0; the harmony identical.
- **Hard stops:** a refusal; a surprise; held half bars more than one above before on any seed; a new BLOCKER in
  Bob's blind reads of one major and one minor seed.

### 6dd.1 The first compose: a surprise, root-caused

On Dm/1002 the top's block spread did not move (2.0 before and after), although 14 bars changed.
- **The cause:** the cost priced the top's HEAD, but Dm's top plays the bass's drawn cell every other stretch: a
  sixteenth run falling more than an octave (b14: G4 down to A#3).
- The resolution law then holds the next head within a third of the run's last note (`options`, `toward`): b15's head
  is A3, 21 semitones under its arch.
- **The fix:** `astray` prices the mean of the top's LINE at the strike, which is what the ruler reads, and a single
  struck note is its own line (the critique's point 3, taken now).
- A probe with the unit at one semitone moved Dm from b10.2 on, so the cost reaches it. The ceiling is the drawn-bass
  plunge itself.

### 6dd.2 Composed (`output\s6dd\after`, against master `134033d0c`)

| seed | block spread before | after | range of bar means after | bars moved |
|---|---|---|---|---|
| C/1000 | 3.3 | **6.6** | 11.2 | 8-23 |
| Gm/1005 | 3.1 | **5.9** | 11.2 | 15-30 |
| D/1010 | 5.7 | **6.6** | 17.4 | 15-39 |
| Dm/1002 | 2.0 | 2.0 | **14.4** (was 8.9) | 9-22 |

- **Errors** 0 on all four. **Held half bars** none, before and after. **The bass** is note for note identical on all
  four, so the harmony is unchanged.
- **Unchanged as predicted:** the sweep, the opening, D's and Gm's fast sections and every fugue are byte-identical.
  The bars moved begin at the arioso's first bar.
- **The prediction held on three seeds.** C/1000 and Gm/1005 enter Bach's block band, and D/1010 stays in it. Their
  ranges, at 11.2, fall just short of the 12 predicted.
- **Dm/1002 missed the block measure.** Its range entered Bach's band, but its blocks average a high-low alternation:
  the drawn-bass plunge every other stretch, which shows as a mean bar-to-bar move of 4.39 against Bach's 1.8-3.2.
  That is S6w's zigzag, a shape no listener has named on Dm. It is logged as Dm's residual and left.
- **Q1, every set before and after:** 2,070 files byte-identical; only the 75 `_compose_stderr.txt` differ, by their
  output path. The exits are identical. No Q1 set carries an arioso.
- **Bob, blind, the two works** (one major, one minor):
  - **No new BLOCKER in either capriccio.** The fugues' BLOCKERs are the ones already read (D b68, Gm b46/b68), in
    the fugue lane, which has put the fugue's texture to the operator (toccata_implement.md S6 item 9).
  - **Gm/1005:** the static top falls from his 4th fault to his 11th of 12, and he now hears its arch: *"climbs to
    Bb5 in bar 25, then sinks to a cadence in bar 34"*. He still hears *"the tune circles D5/C5 for about 15 bars"*
    before the climb. It is improved, not gone.
  - **D/1010:** the top is not named. One new arioso FLAW: b23 beat 4, track 1's A#4 to G4, an augmented second
    leaving V of B minor unresolved. One read on one seed: logged.
- Tests: `capriccio_chordal_test` covers the cost (free within a third, one unit a third beyond, a held head free,
  outside the arioso free, a line's mean) and the arch re-anchored over the arioso.

### 6dd.3 A leap bought the arch: Bob's BLOCKER on C/1000, root-caused

**The read:** Bob, blind, on the other two seeds on master `1981a6877`.
- **C/1000:** a BLOCKER at b13-14. *"Track 0 leaps a seventh from C-sharp 5 to B5 and then hits C-natural 6 ... the
  leading note is contradicted."* Also a near-BLOCKER at b7-8, where the top drops a major seventh, A5 to B-flat 4.
- **Dm/1002:** no BLOCKER. Its top's one fault is a 14th, A3 to G5, at b15.

**Both C leaps are S6dd's.** On master `134033d0c`, b14 stepped C#5 to B4 and b8 fell a fifth, A5 to D5.
- **The cause:** `astray` priced the distance from the arch at one unit a third, but a LEAP cost one unit whatever
  its size (`head_cost`'s `moves`).
- So the search bought the arch with a leap. b14's run an octave up sat on the arch's apex (2 units saved for 1
  paid), and b8's head fell a seventh to the arch's low start.
- **The fix:** inside the arioso, `astray` adds one unit for each third the top's head leaps from its last note. A
  leap toward the arch pays what it saves, so the arch is followed by step.

**Composed** (`output\s6dd3\after`, the four seeds at once):

| seed | block spread | mean move bar to bar | top leaps of a 7th or more (master `134033d0c` / now) |
|---|---|---|---|
| C/1000 | 6.4 | 3.03 | 1 / 1 |
| Dm/1002 | **5.4** | 3.10 | 2 / 2 |
| D/1010 | 10.5 | 2.21 | 3 / 1 |
| Gm/1005 | 6.3 | 2.18 | 0 / 0 |

- **All four seeds are now in Bach's block band** (5.4-11.9), and their moves bar to bar are in his band too
  (1.8-3.2). Dm/1002 enters it: its zigzag was partly the arch bought by leaps.
- **C's b8 and b14 are back to their master notes.** Dm's b15 is a ninth, A3 to B4.
- Errors 0, and no half bars held on any seed.
- **Q1 not re-taken:** the change is inside `astray`, which reads only from `vary_from`, and S6dd.2's screen showed
  that no Q1 set carries an arioso.
- **Bob, blind, again:**
  - **C/1000:** *"nothing in it is a BLOCKER"*. The top is not named. Of b4-8 he says *"the line has a real arch"*, and
    calls it *"the best-shaped thing in the piece"*. His first fault is harmonic: V7 to IV twice (b9, b19).
  - **Gm/1005:** the capriccio draws no BLOCKER, and the top is not named among its faults: *"slow tune on top ...
    closes cleanly in G minor at bar 34"*. His three BLOCKERs are the fugue's already-read b46, b67 and b68, in the
    fugue lane.
  - So Bob's static-top FLAW is gone on both seeds he named it on.
- Tests: `capriccio_chordal_test` adds a must-price fixture: C5 to A5 onto the arch costs more than C5 to D5 stepping
  toward it.

## 6ee. The inner part resolving under the bass (2026-10-10; named on every seed)

**The listener's words, across seeds** (Bob, blind, master `1981a6877` and `1bf903a8a`):
- C/1000: *"the 'either hand' middle part (track 2) runs below the left-hand bass ... 6/4 chords on strong beats"*
  (b11, b12), in two reads;
- Dm/1002: *"track 2 dropping below track 3"*, giving *"a hollow F-over-C downbeat"* (b13) and *"a similar 6/4"*
  (b19);
- D/1010: *"track 2 lies under the bass"* (b16, b23, b29), in two reads.

**The study** (a scratch ruler, at each attack: whether an inner track sounds under the bass track):

| arioso | attacks under | of them on beats 1 or 3 | bars |
|---|---|---|---|
| C/1000 b8-23 | 13 | 2 | 11, 12 |
| Dm/1002 b9-24 | 16 | 3 | 9, 13, 19 |
| D/1010 b15-37 | 8 | 2 | 16, 23 |
| Gm/1005 b15-30 | 0 | 0 | - |

- C's opening (b4-7) and D's fast section (b8-14) cross too. They are other generators, and are left out here.

**The cause, read at the bars.** C b11 and Dm b13 have the same shape:
- At the half bar before, the lower inner part carries the sigh as a run, and its last note is a DISSONANCE over the
  bass: C b10.2 ends E3 over D3; Dm b12.2 ends D3 over C3.
- The resolution law (`chordal_suspend._per_part`, `toward` and `_resolves`, hard) holds the next head to a step from
  it, so the head is D3 (C) or C3 (Dm).
- The next strike's bass rises a fourth to its root (G3; F3), and the resolved head lies a fourth or fifth under it.
- `crossed` and `_between_lines` price that, but only at the NEXT strike, where the law leaves no other head. The
  depth-first search backtracks on dead ends, never on cost (S6h.3), so the walk that forced it was chosen blind.

**The rule** (`planner.chordal_cost_arioso.resolves_under`, the arioso's strikes only):
- (As first registered; the landed rule is S6ee.1's third.) At strike *k*, where an inner part's last note over the
  strike is a dissonance and EVERY tone of the next slot's chord within a step of it lies at or under the next
  strike's bass, the choice costs now what the crossing will cost there: the next strike's beats, plus one (`crossed`
  and `_between_lines`).
- The resolution law and the walk are unchanged. Only the ranking sees one strike further.

**Prediction** (registered before code; `output\s6ee\after` against master `1bf903a8a`'s S6dd.3 composes, the four
seeds at once):
- C b11 and Dm b13 lose their crossing on the beat, and the strong-beat crossings fall on C, Dm and D (to zero on at
  least two). Gm stays at 0.
- The top's block spread stays in Bach's band (S6dd) on all four.
- Errors 0; no held half bars; the bass identical (it is planned before the heads); the sweep, the opening, the fast
  sections and the fugues byte-identical, except within three strikes of the arioso's start.
- **Hard stops:** a refusal; a surprise; held half bars; a new BLOCKER in Bob's blind reads of C/1000 and Dm/1002.

**The critique (one round), and what it changed:**
1. Restating the law as "every tone within a step" would drift from it at the edges: the range clamp, the bass's
   key, the top's first sounded note. The rule now reads the law's own functions. For each part whose last note is a
   dissonance, it takes `options` toward it, through `_resolves`, without the bass's key. It charges the cheapest of
   those heads, or nothing where none is left.
2. The anticipation (the resolution AT the dissonance) lies inside `_resolves`'s step, so it is counted.
3. Two bass readings: `crossed` reads the strike's bass and `_between_lines` the bass line's highest note. Both are
   read.
4. Every part is read, the top and a non-walking inner part on a seventh included.
5. "The bass identical" holds only without fallbacks (`give_way` rewrites the bass of a held half bar). None
   occurred.

### 6ee.1 Three composes (`output\s6ee\after`, against S6dd.3's composes on master `1bf903a8a`)

**First, at the crossing's own weight** (the next strike's beats, plus one):

| arioso | attacks under the bass, before / after | on beats 1 or 3 | bars moved |
|---|---|---|---|
| C/1000 | 13 / **0** | 2 / **0** | 10-12 |
| Dm/1002 | 16 / 10 | 3 / 2 | 12-28 |
| D/1010 | 8 / 4 | 2 / 1 | 23-28 |
| Gm/1005 | 0 / 0 | 0 / 0 | none: byte-identical |

- Errors 0; no half bars held; the body's bass identical. Dm's close (b27-28) drew its own bass: the retrieved final is
  seated toward the parts' last pitches, which moved.
- **A surprise, root-caused: Dm's top block spread fell from 5.4 to 3.5.** Dm's top heads were nearly unchanged; the
  ruler's SKYLINE counts any part above the top, and S6dd.3's 5.4 owed its dip to the very crossings removed here. So
  S6dd.3's "Dm enters the band" was an artifact at the band's edge, and is corrected. Dm's heads lie at 61-73 under an
  arch at 75-79, held down by its drawn-bass stretches (S6dd.2). No listener names Dm's top static: Dm's residual,
  logged.
- **Bob, blind:** C/1000 draws no BLOCKER, and the arioso's crossings under the bass are no longer among his faults.
  Those he names are in the opening (b4-7) and between the inner parts. **Dm/1002: a new BLOCKER at b12-13,** *"outer
  voices move in parallel octaves at a V-I cadence into F"* (C5/C3 into F5/F3).
- **The cause, a trade:** the crossing at b13 was priced at three units. To avoid it, the walk at b12.2 passed to the
  other inner part, and the top re-struck C5 over C3 and leapt with the bass into F. Those octaves cost one unit
  (`_joins`) plus the checker's warning, which is cheaper than the crossing, yet Bob grades them a BLOCKER and the
  crossing a FLAW. A hard stop.

**Second, with the outer voices' joins raised to the strike's beats** (`outer_joins`, so octaves could never be cheaper
than the crossing):
- Dm/1002 held a half bar (strike 12), a hard stop. Its crossings went back to 16, and D's moved bars grew to 23-33.
- Raising the weights reorders the six choices the search prices at a strike (`BRANCH`), and the viable path fell out
  of them. Weighting both faults up only moves the myopia: the search sees one strike ahead at most.

**Third, landed: `resolves_under` as a NUDGE, one unit a part,** charged where every lawful resolution lies at or under
the next strike's bass line. `outer_joins` is removed.
- C/1000: 13 crossings to **0**, the notes byte-identical to the first compose, which Bob read with no BLOCKER.
- Dm/1002, D/1010 and Gm/1005: byte-identical to S6dd.3, so there is no new fault and no gain.
- Errors 0; no half bars held.
- **Open:** Dm's crossings (b9, b13, b19) and D's (b16, b23). Their walks' alternatives cost more than one unit, and
  the weight that would move them trades the crossing for worse. The cure is the search seeing further, which is
  structural (its one-strike horizon, S6h.3), not a weight. Logged for the chordal search, not attempted here.
- Tests: `capriccio_chordal_test` adds a must-price fixture. An alto on D3 over C E G, whose only lawful head over
  G B D is D3, costs one unit under a G3 bass and nothing over a G2 bass, nothing when consonant, outside the arioso
  or at the last strike.

## 6ff. The arioso's search looks one strike ahead: REFUTED, not landed (2026-10-10; S6ee.1's open item)

**Why:** S6ee showed the arioso's remaining crossings under the bass (Dm/1002 b9, b13, b19; D/1010 b16, b23; Bob's
6/4s) are a HORIZON fault, not a weight.
- The depth-first search (`planner.chordal_search`) ranks a strike's choices by their own cost and the warnings of the
  lines so far. It backtracks only on dead ends.
- So a choice whose consequence at the next strike is forced (a dissonance's lawful resolution under a rising bass) is
  chosen blind.
- Pricing that one consequence by hand (`resolves_under`) either traded it for worse (octaves in the outer voices,
  Bob's BLOCKER) or, as a one-unit nudge, moved only C/1000.

**The rule** (`chordal_search._ahead`, the arioso's strikes only: `vary_from`):
- Each of the `BRANCH` choices priced at strike *k* also pays the cheapest OWN cost (`head_cost`, as `_ranked` orders
  it) of the choices it leaves at strike *k* + 1 that the hands can hold. Nothing where none is left: a dead end is the
  search's own, found when it gets there.
- `resolves_under`, a hand-made case of the same look, is removed.
- The look is one strike, own costs only: the checker's warnings at *k* + 1 are not priced ahead, which keeps it to the
  cost of ranking one strike, not pricing it.

**Prediction** (registered before code; `output\s6ff\after` against S6ee's composes on master `e47094bac`, the four
seeds at once):
- The arioso moves on Dm/1002 and D/1010 and may move on C/1000 and Gm/1005. The crossings under the bass on beats 1
  and 3 fall to at most one on every seed, and the attacks under the bass fall on Dm and D.
- The top's block spread stays in Bach's band on C, D and Gm (S6dd.3). The crossings are measured on the ruler of
  S6ee.
- Errors 0; no half bars held; the body's bass identical; the sweep, the opening and the fast sections byte-identical
  (bar moves only from the arioso's first bar); the fugues byte-identical.
- The compose time of the four rises by less than half.
- **Hard stops:** a refusal; a surprise; a held half bar; a new BLOCKER in Bob's blind reads of Dm/1002 and D/1010.

**The critique (one round), and what it changed.**
- Looking ahead at OWN cost alone would price the crossing at full weight and the outer octaves at one unit: S6ee's
  trade, worse. So the look-ahead prices each next choice in FULL (`_price`, its warnings).
- It walks the next strike's first `BRANCH` holding choices in rank order, as that strike's own search would, and
  stops once no cheaper total is possible.
- A choice that leaves the next strike nothing ranks after every other (`_NO_WAY`), not first.
- The gate is the arioso at *k*. The byte-identity claims regain S6ee's caveats: within three strikes of the
  arioso's start, and the close's reseated final.

**Composed** (`output\s6ff\after` against `before`, master `e47094bac`, the four seeds at once):

| seed | attacks under the bass, before / after | on beats 1 or 3 | bars moved |
|---|---|---|---|
| C/1000 | 0 / **7** | 0 / 1 | 8-25 |
| Dm/1002 | 16 / - | 3 / - | **refused** |
| D/1010 | 8 / **0** | 2 / **0** | 15-39 |
| Gm/1005 | 0 / 0 | 0 / 0 | 15-25 |

- **Dm/1002 refused** (hard stop): *"support BWV 916/2 approach: no runner over the inner parts passes the HARD
  checks (the hand's range, the hands' reach)"*. The arioso's last heads moved, and the APPROACH, whose runner plays
  over the inner parts held from them, found no line the hands can reach. That is a latent fragility of the approach:
  any change to where the arioso ends can trip it. It is logged as its own item.
- **C/1000 regressed:** S6ee's nudge had cleared it, but looking one strike ahead re-ranks the whole arioso, and b11
  crosses again.
- **Time:** 306 s against 202 s, 51% more, beyond the "less than half" predicted.
- D/1010 is cleared, the one gain.
- **Verdict:** a refusal, a regression on a seed a listener had passed, and the time. The code is discarded and master
  keeps S6ee's nudge.
- **What it teaches:** the horizon is real (D's crossings went to zero), but one strike of look-ahead is not monotone.
  It re-ranks the whole body, and the approach downstream is not robust to where the body ends.
- **Before another attempt:** the approach must be robust to the body's end (its runner over held inner parts may
  need to re-seat them, or the body must price the approach's reach at its last strike). A look-ahead must also be
  measured on more seeds than four.

## 6gg. The top's tendency tone left by leap (2026-10-10; named on two seeds)

**The listener's words** (Bob, blind, masters `1981a6877` to `e47094bac`):
- C/1000, three reads: *"the exposed seventh B-flat4 in the top leaps up a tritone to E5"* (b12-13); *"F4 (the
  seventh of G7) leaps up a major seventh to E5"* (b14); *"it keeps abandoning its own tendency tones at the joins"*.
- D/1010: *"track 1 drops A#4 to G4 ... the leading tone never resolves"* (b23).

**The cause, read at the bars:**
- C b12.2's slot is E G B-flat and b14.1's is B D F: leading-tone triads.
- The top ends the half bar on the triad's FIFTH (B-flat4, F4), a tritone above the root. `chordal_figure.dissonant`
  counts a non-chord tone or the chord's seventh above the root as dissonant, but the diminished fifth is a chord
  tone, so the resolution law never binds it, and the next head leaps.
- In Bach's harmony that tone is the dominant seventh's own seventh: the leading-tone triad is V7 without its root.
  Both tones of a chord's tritone are TENDENCY tones and resolve by step.

**The study** (a scratch ruler: the top's last note in a half bar sounding a tritone above the bass, and the top's
next note more than a whole step away): C/1000 2 such tritones, both left by leap (b12.2, b14.1); Dm/1002 2, none;
Gm/1005 2, one (b23.2). The D/1010 row first read here came off S6ee.1's first compose, not master. On master, D's
top leaves none by leap: Bob's b23 is track 1's, an inner part.

**The rule** (`planner.chordal_cost_arioso.tendency`, the arioso's strikes only):
- One unit where the top's last note before strike *k* is a tendency tone (`chordal_figure.leans`: a tritone with
  another tone of the chord of the slot it sounded over, *k* - 1). The unit is charged where the top's first sounded
  note at *k* (as `chordal_suspend._resolves` reads it) lies more than a whole step from it. A held top is skipped.
- A NUDGE at one unit, not the law: S6ee showed a weight at a crossing's size trading one fault for worse, and the
  hard law, widened, could leave a strike no head.
- Direction is not read: a step the wrong way passes. That is accepted for a nudge.

**The critique (one round), and what it changed:**
1. A tendency tone counts as consonant, so the heads that would resolve it by step may never be OFFERED, and a cost
   cannot choose a head it never sees. In the arioso the top on a tendency tone is now offered the heads within
   reach of it (`_per_part`'s `toward`), without being bound to them.
2. The slot is the one the last note sounded over (*k* - 1), and the first sounded note is read as `_resolves`
   reads it. A leading-tone triad's root and fifth, and V7's third and seventh, qualify; an augmented triad holds no
   tritone.
3. The byte-identity caveats return (S6ee, S6ff), and C's crossings under the bass staying at 0 is a hard stop.

**Prediction** (registered before code; the four seeds at once, against master `5b71bb46f`'s composes, which are
S6ee's C and S6dd.3's others):
- C b12.2 and b14.1 resolve by step, and the tritones left by leap fall to zero on C and to at most one per seed.
- Errors 0; no half bars held; the body's bass identical; C's crossings stay at 0; the top's block spread kept.
- **Hard stops:** a refusal; a surprise; a held half bar; a new BLOCKER in Bob's blind read of C/1000.

### 6gg.1 Composed (`output\s6gg\after`)

| arioso | top tritones ending a half bar, left by leap, before / after | bars moved |
|---|---|---|
| C/1000 | 2 / **1** (b12.2 resolved; b14.1 still leaps) | 12-25 |
| Dm/1002 | 0 / 0 | none: byte-identical |
| D/1010 | 0 / 0 | none: byte-identical |
| Gm/1005 | 1 / 1 (b23.2) | none: byte-identical |

- Errors 0; no half bars held; C's crossings under the bass stay 0.
- **The rule moved one seed, as S6ee's nudge did.** C's b12.2 is the case Bob named in three reads. b14.1 (F4 over G7
  into E5) keeps its leap, because its step-resolving heads cost more elsewhere than the one unit. Gm's b23.2 does
  not move.
- **Bob, blind, C/1000:** no BLOCKER (*"nothing refuses the piece"*), and the b12-13 leap (B-flat4 to E5) is no longer
  among his faults. He still names b14's *"F4 to E5 ... to restart its sequence"*, the residual above. His first
  fault is form: *"a patchwork of short textures"*. He also again names the opening's crossings (b4-7, another
  generator's).
- Tests: `capriccio_chordal_test` covers `leans` (the leading-tone triad's tritone; a major triad free) and
  `tendency` (B-flat4 to A4 free, to E5 one unit, a held top free, outside the arioso free).

## 6hh. A suspension resolved out of its part's compass (2026-10-10; a twelve-seed robustness screen)

**The screen:** twelve fresh arioso seeds on master `62fa67d8d` (`--idiom arioso`; C, G, F, D, B-flat, A, Am, Em, Dm,
Gm, Cm, Fm; seeds 1100-1111), at once under the machine lock. Eleven compose. **B-flat/1104 refuses**: *"voice 0
(harpsichord_rh) note at 41/4 is MIDI 52, OUT OF its instrument range [53, 89] -- born-in-compass bug"*.

**Bisected:** it composes on `134033d0c` and on S6dd (`1981a6877`), and refuses from S6dd.3 (`1bf903a8a`) on.

**The cause, read at the notes:**
- The top falls to F3 (53, the right hand's lowest key) at b10.2 and HOLDS it over b11's strike as a suspension,
  resolving down a step to E3 (52), under the compass.
- `chordal_suspend.suspension_option` chose the resolution as the step below without reading the part's range, while
  every head and line is range-checked (`options`, `walkable`).
- S6dd.3 did not make the bug; it exposed it. A leap back up now costs a unit a third, so the top stayed low after a
  falling run and reached its floor.

**The fix, at the source:** `suspension_option` takes the part and refuses a resolution outside its range
(`top_range`, `inner_ranges`). The suspension is then not offered there, as at a seam.

**Composed:** all twelve seeds of the screen compose, errors 0, B-flat/1104 included. The four audition seeds
(C/1000, Dm/1002, D/1010, Gm/1005) are byte-identical to master: they held no suspension at a compass edge.
Tests: `capriccio_chordal_test` adds a must-reject fixture: C5 held with the top's range starting at C5, so its
resolution B4 lies under the compass.

### 6hh.1 The fast_arioso screen, and S6dd on fresh seeds

**Twelve more seeds,** `--idiom fast_arioso` (the same twelve keys, seeds 1200-1211), on master `f41739eeb`: all
twelve compose, errors 0.

**S6dd's arch on them** (S6dd's ruler, the top's 4-bar block spread over each arioso; Bach's four 5.4-11.9; ours
2.0-3.3 on three of four seeds before S6dd):

| seed | spread | seed | spread | seed | spread |
|---|---|---|---|---|---|
| C/1200 | 11.0 | G/1201 | 8.5 | F/1202 | 5.4 |
| D/1203 | 5.8 | B-flat/1204 | 5.2 | A/1205 | 6.6 |
| Am/1206 | **3.1** | Em/1207 | 10.1 | Dm/1208 | 7.6 |
| Gm/1209 | 4.6 | Cm/1210 | **2.3** | Fm/1211 | 5.4 |

- Eight of twelve sit in Bach's band, two just under it, and two below (Am/1206, Cm/1210).
- The arch generalises on most fresh seeds, not all. Two of the three low ones are minor, like Dm/1002 (S6dd.2): a
  candidate for a listener's read, not acted on without one.

## 6ii. The top holds its head over a strike it does not carry (2026-10-10)

**The listener's words** (Bob, blind, on master `2d9a7404c`):
- Cm/1210, his first fault: *"the top line ... pecks at repeated C5 and Eb5 inside a minor third for six bars"*, with
  *"restrikes in bars 27, 30 and 32"*.
- Am/1206: *"the lead keeps returning to A5 (A5 A5 | A5 G5 A5 A5)"*.
- Gm/1005 and C/1000 before S6dd: the static top (S6dd).

**The cause, read at the bars:**
- Cm/1210 b27-32 follows its arch (the tail, 75 down to 72: S6dd works there). But the TOP carries the sigh in one bar
  of the six; bass and inner stretches carry the rest.
- In those stretches the top's cell line is empty and it sounds its head alone. A head on the same pitch as the one
  before is STRUCK AGAIN at every half bar (C5 C5 C5).
- S6x ties an inner part's common tone over a strike inside the bar (`chordal_lines._holds_over`), but the top is
  excluded.
- S6x's own ruler on Cm/1210's arioso: parts struck on beat 1 3.69 and on beat 3 3.44, against Bach's 2.44-2.62 on
  beat 1 and about 2.6 on beat 3 (910/1, 913/1, 916/2).

**The rule** (`chordal_lines._holds_over`): the top too holds its note over a strike inside the bar where its notes
there are its head ALONE (it does not carry the half bar) on the pitch it sounds up to the strike. S6x's other
conditions are unchanged: in the arioso, never across a bar line or a span's seam.

**Prediction** (the four E012 seeds and Am/1206 and Cm/1210, at once, against master `2d9a7404c`'s composes):
- The top's same-pitch re-strikes at the half bar's second strike are gone, and parts struck on beat 3 fall on every
  seed. Beat 1 is unchanged by construction.
- The arioso moves on every seed. The search prices the tied line (`build_lines`), so its choices after a tie may
  change. Everything before the arioso is byte-identical.
- Errors 0; no half bars held; the bass identical; the top's block spread kept within its S6dd values +/-1.
- **Hard stops:** a refusal; a surprise; a held half bar; a new BLOCKER in Bob's blind read of Cm/1210.

**The critique (one round), and what it changed:**
1. "Its head alone" is read off the cell (`not r.roles[k].cell.top.onsets`), not the note count. A one-note top line
   at onset 0 is the head plus a step, not the head.
2. `moves`'s unit on a top head equal to its last pitch is KEPT (S6i.5's stammer charge): it is what keeps the top
   off a static line. So the heads rank as before, and only the tied notes move.
3. The tie is refused where the note is a dissonance over the slot it sounded in: it would hold a dissonance in an
   outer voice.
4. Am/1206's repeats mostly cross the bar line, so it is predicted unchanged.

### 6ii.1 Composed (`output\s6ii\after` against `before`)

| seed | notes moved | parts struck on beat 3, before / after |
|---|---|---|
| C/1000 | 6 (b10-22) | 3.56 / 3.44 |
| Dm/1002 | 0 | 3.50 / 3.50 |
| D/1010 | 6 (b22-26) | 3.48 / 3.39 |
| Gm/1005 | 0 | 3.25 / 3.25 |
| Am/1206 | 0 | 3.75 / 3.75 |
| Cm/1210 | 9 (b27-32) | 3.44 / 3.25 |

- Errors 0; no half bars held; beat 1 unchanged on all (3.69-3.94).
- **Cm/1210's top, b27-32:** C5 struck three times in b27 is now two strikes; E-flat5 three times in b30 is two; D5
  twice in b32 is one whole note. The repeats left come from cells whose lines are detached, not from held heads.
- Under E011's 2% on every seed, but a listener named the fault, which E011 exempts.
- **What is left is S6x's wall:** our arioso strikes 3.7-3.9 parts at the bar line against Bach's 2.4-2.6. That is
  the half-bar strike itself (S4f): Bach's parts enter off the strike. Not a tie's to mend.
- **Bob, blind, Cm/1210:** no BLOCKER (*"nothing in it is a BLOCKER"*). The pecking at b27-32 is gone from his
  faults: he now hears *"a half-note top line, with a one-beat turn figure and trills passed between the other three
  parts ... the only genuine back-and-forth in the piece"*. His first fault is the opening's (b5, a key struck while
  held).
- Tests: `capriccio_chordal_test` adds the top that does not carry holding C5 through the bar, struck again where its
  note is a dissonance or outside the arioso.

## 6jj. A key struck while another part holds it, in the support: REFUTED, S6l.16's wall again (2026-10-10)

**The listener's words** (Bob, blind): the opening's inner parts strike a key another part holds. C/1000 b4 and b7,
Am/1206 b5, and Cm/1210 b5 in two reads (*"one player cannot restrike a key that is held down"*, *"borderline
unplayable ... the operator should decide"*).

**The cause:** the support's searches (`planner.support_inner_search`, `realizer.support_beats_search`) read playability
through `realizer.support_cost` alone. That asks `body_can_hold` of the pitches sounding at each onset, and one key in
two parts reads there as two notes. It is the close's blind spot (S6cc) and the chordal body's (S6l.14).

**Tried, one level above S6l.16's walk:** `support_cost` refused a part of one player's body striking a key another
part of it holds. The rule had one home (`playability_body_reach.struck_while_held`, the close's own reading, moved).
It was scoped to the frontier (`since`), and after the critique to collisions involving the part a search prices
(`against`).

**Composed:**
- C/1000, Am/1206 and Cm/1210 lost every struck-held key in their openings (2, 1, 1 to 0), errors 0. Dm/1002, D/1010
  and Gm/1005 were byte-identical. Their remaining hits (D b61, b71, b78; Gm b67, Bob's fugue BLOCKER) are the
  fugue's, which the weave realises without `support_cost`.
- Q1, every set before and after: byte-identical, no set's support struck a held key.
- **The stress screen refused** (hard stop). Of 27 composes (S6l.16's D/1004 and C/1000 in their drawn idiom and D/1004
  as arioso; the 24 seeds of S6hh's two screens), FIVE refused: Am/1106, Em/1107, F/1102 and Fm/1111 (arioso) and
  Fm/1211 (fast_arioso). All of them compose on master. *"support BWV 911/1: no runner over the inner parts passes the
  HARD checks ... (6089 segments priced, budget 6000)"*: the runner's search exhausts itself once a key may not be
  struck while held.

**Verdict:** the same structural wall S6l.16 met in the walk, now met in the runner. The code is discarded, and the
hit stays a cost, as S6l.16 left it (Bob: a FLAW). The fugue lane reports the same wall for the weave
(`playability_hand_reach.reach_faults`: *"the one-key rule left no minor fugue4 composable"*). A cure would need the
support's searches to move a held part off the key (re-voice the holder), not only to refuse the striker: a design
of its own, and the operator's to order.

## 6kk. The walker's line priced against its home: REFUTED, not landed (2026-10-10; named on three seeds)

**The listener's words** (Bob, blind):
- C/1000: *"tracks 1 and 2 swap places by leaps ... track 2 leaps A3 to G4, a 7th"* (b10-11, b15-16);
- Am/1206: *"middle parts lurch and cross ... register leaps"* (b9-10, b21-22);
- D/1010: *"tracks 1 and 2 behave like chord-tone pools reassigned bar by bar"*.

**The study** (a scratch ruler: leaps of a minor seventh or more per 100 notes of the two inner voices). In Bach's 19
four-voice WTC fugues the median is 1.42 and the maximum 2.53 (BWV 857). In our ariosos on master `611984cda`: C/1000
4.20, D/1010 4.23, Dm/1002 1.61, Gm/1005 0.95, Cm/1210 0.97. Two seeds are beyond Bach's most.

**The cause, read at the notes:** every one of C/1000's six leaps comes at a strike, an inner part rising 10-12
semitones from 50-57 back to 62-67. The walk (the inner sigh at a sixteenth, the accompaniment) FALLS about an octave
from its head, and the next head returns to the part's drawn home. S6t's record named it: *"the inner parts hold
heads that the cell lines were never planned around"*. Re-weighting the inner leap's unit is a knob (S6t, Hard
stops), and is not done.

**The rule** (`planner.chordal_cost_arioso.walk_astray`, the arioso's strikes only): the walker's line at a strike, its
notes' mean with its head, costs one unit for each major third it lies from the part's drawn home (`r.home`). That is
S6dd's reading of the top, now for the walker. A falling walk is started higher, so it centres on its home and the
return is small.

**Prediction** (registered before code; the six seeds at once against master `611984cda`'s composes, then the
24-seed stress screen):
- Inner leaps of a seventh or more fall on C/1000 and D/1010 to Bach's band (2.53 or fewer per 100), and stay within
  it on the others.
- The crossings under the bass (S6ee's ruler) no more than before; errors 0; no half bars held; no compose refuses on
  the 24-seed screen.
- **Hard stops:** a refusal; a surprise; a held half bar; a new BLOCKER in Bob's blind read of C/1000.

**Composed** (`output\s6kk\after` against `before`, master `611984cda`):

| seed | inner leaps of a 7th+ per 100, before / after | attacks under the bass, before / after | half bars held |
|---|---|---|---|
| C/1000 | 4.20 / **1.54** | 0 / 0 | **[16]** |
| Dm/1002 | 1.61 / 0.88 | 16 / **4** | none |
| D/1010 | 4.23 / 3.45 | 8 / 8 | none |
| Gm/1005 | 0.95 / 0.96 | 0 / 0 | none |
| Am/1206 | 4.04 / 3.30 | 7 / **0** | none |
| Cm/1210 | 0.97 / 0.95 | 0 / 0 | none |

- **A hard stop: C/1000 HOLDS a half bar** (strike 16, b15.2). *"strike 16 (yielded) top: tones 7 > in range 7 > no
  wrong note 7 > resolvable 7; sets 576, playable 438"*: playable sets exist, but none passes the search's hard
  checks within its cut once the walker sits elsewhere upstream.
- The same held half bar comes at one unit (a nudge, `1 if a third or more from home`), so it is not the weight. It is
  the search's fragility to re-ranking (as S6ee's second compose and S6ff).
- **The prediction also missed** on D/1010 (3.45) and Am/1206 (3.30), still beyond Bach's 2.53.
- **Refuted; the code is discarded.**
- **What it shows, for a later design:** centring the walk on its home also emptied the crossings under the bass on
  Dm/1002 (16 to 4) and Am/1206 (7 to 0), which S6ee's nudge could not move. The walker's register and the 6/4s are one
  cause. A design that re-voices the walk (where it starts, which inner part walks) must first make the chordal
  search robust to a re-ranking, so that a cut never strands a playable strike. That is S6ff's lesson too, and the
  next structural item for this body.

### 6kk.1 The held half bar's cause, probed; a proposal for the operator (2026-10-10)

**Probed** (S6kk's code re-applied in a scratch tree, never landed): at C/1000's dead strike 16, choices DO pass the
hard checks on some paths. The dead end is the path's, decided four strikes back, beyond `UNWIND` = 3.
- With `UNWIND` = 4 the held half bar is gone (1,052 choices priced, the capriccio in 49 s). With 5, the same.

**The proposal (not done: `UNWIND` = 3 is the operator's own number, toccata_implement.md S4f.2: *"unwinding 2-3
strikes shouldn't be a problem?"*):**
- On a dead end, before a half bar gives way, the search tries again unwinding 4, then 5 strikes. The held chord is the
  last-ranked choice (S4k.2), and searching deeper first honours that. A search that meets no dead end is unchanged.
- With it, S6kk could land again. Its gains: C/1000's inner leaps 4.2 to 1.5 per 100, and Dm/1002's and Am/1206's
  crossings under the bass emptied (16 to 4, 7 to 0). Those are Bob's "inner parts lurch" (three seeds) and his 6/4s
  (four seeds).
- It would also give the S6ff look-ahead and S6ee's full weight a search that a re-ranking does not strand. Their
  other faults (Dm's approach refusal, the octaves trade) stand on their own.

## 6ll. A dead end searched deeper before its chord is held: NOT LANDED (2026-10-10; S6kk.1's proposal)

**The decision.** S6kk.1 left this to the operator, since `UNWIND` = 3 is his number. Under the standing instruction to
continue unattended and decide sensibly, it is taken here as an EXTENSION of his ruling, not a change of it:
- `UNWIND` stays 3 for every search.
- His question (*"unwinding 2-3 strikes shouldn't be a problem?"*) widened the backtrack so that a held chord stays the
  last-ranked choice. This goes further only where a chord would otherwise be held.
- It is one constant to revert (`UNWIND_DEEPEST` = `UNWIND`).

**The rule** (`planner.chordal_search._deeper`, `chordal_give_way.giver` and `yields`):
- Where a dead end would HOLD a half bar's chord, the search runs again unwinding 4, then 5 strikes, before the chord
  is held.
- Where the half bar would pass to another cell of its kind (a yield, a preference's own step), nothing changes.

**First version, refuted:** deeper before EVERY give-way. D/1004 (its drawn idiom) went from 37 s and 1,888 choices to
about 11 minutes and 57,419 choices, for the same plan (a yield at strike 13): the S4f.2 pathology. Hence the scope.

**Composed:**
- The six seeds (C/1000, Dm/1002, D/1010, Gm/1005, Am/1206, Cm/1210): five are byte-identical to master. D/1010's fast
  section moves (b9-12): its yields come at strikes 4 and 9 instead of 5 and 8, and its plan cost falls from 202 to
  179. This first measure was taken with the first version.
- The 27-compose stress screen (S6jj's), branch against master: all compose on both; the held half bars are
  identical (B-flat/1104's strike 4, on both); the most choices priced is 1,437 (master's most 1,888).
- With S6kk on top (S6kk.2): C/1000's strike 16 is no longer held (1,358 choices).

### 6kk.2 S6kk again, on S6ll's search

**The six seeds:** no half bar held on any. C/1000's inner leaps 4.20 -> 1.48 per 100; Dm/1002's crossings under the
bass 16 -> 4; Am/1206's 7 -> 0; D/1010 3.45, Gm/1005 0.96, Cm/1210 0.95; errors 0.

**The 24 fresh ariosos** (S6hh's screen seeds; master against branch, over each arioso):

| | master | S6kk |
|---|---|---|
| inner leaps of a 7th+ per 100, mean | 2.42 | 2.15 |
| seeds beyond Bach's most (2.53) | 13 | 11 |
| attacks under the bass, total | 54 | 44 |

- A modest net gain with spread both ways: A/1105 4.95 -> 1.10 and C/1100 5.36 -> 2.88, but Gm/1209 2.63 -> 4.64,
  and Cm/1110 gains 8 crossings where it had none.

**Bob, blind:**
- **Dm/1002:** no BLOCKER (*"nothing in it is a mistake a listener would hear; the faults above are tidying"*). The
  6/4s under the bass are down to one passing spot (b15).
- **C/1000:** no BLOCKER, but his FIRST fault is the static top: *"the top line idles in half notes around C5-D5 while
  a semiquaver figure is passed between parts every half bar, so for fifteen bars no one line can be followed"*
  (b9-23). The ruler agrees: C's top block spread is 1.9 under S6kk, against 3.0 on master.

**Verdict: neither lands.**
- S6kk regresses a fault a listener named and S6dd had cleared on this very seed.
- S6ll alone moves no note on any seed tested (it acts only where a chord would be held, and with S6kk's code
  removed none is), so by E011 it does not land without a cause it serves. Both are recorded here, and the code is
  discarded.

**A regression found on the way: S6gg lowered C/1000's arch.** C's top block spread was 6.4 after S6dd.3 and is 3.0
on master since S6gg (`62fa67d8d`), which moved b12-25 (the tendency cost, and the step-resolving heads it OFFERS the
top, pull the top toward the tones it resolves to). Bob's S6gg read named it, *"the top line treads water, bars
19-23"*, a FLAW that S6gg.1 did not record. Open: S6gg's offered heads against S6dd's arch, on C/1000.

## 6mm. The arch priced a unit a whole step, no free band: REFUTED (2026-10-10; S6ll.1's open item)

**The cause probed first.**
- C/1000's top block spread reads 6.4 at S6dd.3 and S6ee and 3.0 from S6gg on: the last block falls 75 -> 71.
- With S6gg's offered heads disabled (a scratch run), it stays 3.0, so the cause is the tendency cost's path: b12.2
  resolved by step, the top goes on lower.
- At b20-23 the top sits 2-3 semitones under its arch home, inside `astray`'s free band (`// 4`). That is the
  S6dd critique's first objection (*"the top will sit at the band's edge"*), not taken then.

**Tried:** `astray`'s arch term at one unit a whole step (`// 2`), with no free band.

**Composed** (the six seeds and the 27-compose stress screen, branch against master; all 27 compose on both):
- C/1000's spread 3.0 -> 6.1, but **C/1000 holds a half bar (strike 16) and D/1010 another (strike 18)**: a hard stop.
- Elsewhere the spread moves both ways: Gm/1005 6.3 -> 9.3, C/1100 2.4 -> 8.5, A/1105 5.0 -> 6.4, but Dm/1002 5.4 ->
  1.7, Am/1206 3.1 -> 0.9, F/1202 5.4 -> 2.8, Em/1207 10.1 -> 6.7.
- Refuted; the code is discarded. A finer weight re-ranks the whole arioso and strands strikes, as S6ee's second
  compose, S6ff and S6kk did.

**What this round of S6ee-S6mm shows:** every cost added to the arioso's chordal search trades one listener's fault
for another somewhere among 30 seeds, or strands a strike, at its one-strike horizon and `BRANCH` cut. The arioso is at
the search's equilibrium. The gains left need the structural items recorded above, not another weight:
- a search a re-ranking cannot strand (S6kk.1, S6ll);
- the walk re-voiced at its source (S6kk);
- a held key the support can re-voice (S6jj).

## 6nn. S6ll, S6kk and S6mm together: REFUTED (2026-10-10)

**Tried:** the three at once: S6ll's deeper search before a held chord, S6kk's walker line against its home, and
S6mm's arch at a unit a whole step. The test was whether the deeper search frees the strikes the two costs strand.

**Composed** (the six seeds and the 27-compose stress screen, branch against master; all 27 compose on both):
- **C/1000 still holds strike 16**, the deeper search included: a hard stop.
- The top's block spread moves both ways, as in S6mm: A/1105 5.0 -> 8.8, C/1100 2.4 -> 9.9, Gm/1005 6.3 -> 9.3; but
  F/1202 5.4 -> 1.3, Fm/1211 5.4 -> 1.7, Am/1206 3.1 -> 1.9, Dm/1002 5.4 -> 3.4.

**Refuted; the code is discarded.** This confirms S6mm's reading: the arioso's chordal search is at its equilibrium,
and a sum of costs does not move it. Not tried again without a structural change to the search or to the walk's
source.

### 6nn.1 The audition works on master `fbe174917`, read blind

Rendered: `d:\downloads\serenda\capriccio_work_{D_1010,Gm_1005}_fbe174917\`, errors 0, the fugues three-part (the
fugue lane's default since S6 item 9).

**Bob on Gm/1005: one BLOCKER, in this lane's arioso, b25** (medium confidence): *"a chain of clashes ... bass A2
enters under the held B-flat2 in t2, a minor second in the low register ... the B-flat2 then leaps to E-flat3"*.
- Read at the notes: t2, the inner walker, walks C3 A2 B-flat2 (48-46), more than an octave under its home (56) and a
  second above a bass moving F#2 G2 A2.
- The checker reports it (`exposed_second_over_sustain`, a warning), so the search priced it and chose it anyway.
- `_between_lines` counts only inner notes at or under the bass's highest note, so a second just ABOVE the bass in the
  low register costs nothing there.
- It is the walker's register (S6kk's cause) and the arioso's equilibrium (S6mm, S6nn) again: logged, with the
  structural items.
- It was a FLAW in two earlier reads of Gm/1005.

**Bob on D/1010:** the work's one BLOCKER is in the fugue (b106, a silence across all three players: the fugue
lane's). In the capriccio, FLAWs only: the fast section's crossings (b8-16) and a patchwork second half (b17-41).

The fugue findings went to the fugue lane.

## 6oo. The inner parts clear the bass, at the source (2026-10-10; S6nn.1's BLOCKER, S6ee's 6/4s)

**The listener's words:**
- Bob on Gm/1005 b25, a BLOCKER: *"bass A2 enters under the held B-flat2 in t2, a minor second in the low register"*,
  graded a FLAW in two earlier reads.
- Bob's 6/4 chords on every seed (S6ee), where an inner part ran under the bass.

**The cause** (S6nn.1, S6kk): the inner parts' heads and the walker's notes are admitted (`chordal_suspend._per_part`,
`ChordalRequest.walkable`) with no reading of where the bass LINE moves under them. The costs that read it
(`crossed`, `_between_lines`) price a crossing at the strike only, and a second just above the bass not at all. Six
re-weightings (S6ee-S6nn) traded these faults for others at the search's equilibrium.

**The rule, at the source** (not a cost): in the arioso, an inner part's notes must lie MORE THAN A WHOLE STEP above
every bass note sounding with them (`_CLEAR` = 2). This is the lower-voice spacing of Bach's chordal writing: the
tenor a third or more clear of the bass, never under it.
- `walkable`: a walk is offered only if every note clears.
- `head_clear`: a non-walking inner part's head is offered only if it clears the bass line over its strike.
- The top is never read. Outside the arioso nothing changes.

**Composed** (the six seeds and the 27-compose stress screen, branch against master):
- **The six seeds:** inner notes within a step of the bass (or under it) 36 -> 0 (C 5, Dm 7, D 8, Gm 7, Am 4, Cm 5 to
  0). Gm's b25 is clean. No half bar held; errors 0.
- **The 24 fresh ariosos:** those notes 88 -> 1; inner attacks under the bass 54 -> 0.
- **The stress screen:** all 27 compose on both. Held half bars are unchanged (B-flat/1104's strike 4 alone, on
  both).
- **The top's block spread** mostly within a point of master. Cm/1210 falls 2.3 -> 1.1 (already below Bach's band on
  master), D/1010 10.5 -> 9.0, Gm/1005 6.3 -> 5.6.
- Tests: `capriccio_chordal_test` adds `head_clear`: E3 over a passing D3 and A2 over G2 refused, F3 over D3 clear,
  outside the arioso free.

**Bob, blind:**
- **C/1000:** no BLOCKER; *"a right-hand line that genuinely goes somewhere"*. The crossings he names (b4-7) are the
  opening's, outside this rule.
- **Gm/1005:** b25 is still his BLOCKER (medium confidence), but its inner half is gone: no tenor grind. What he
  names now is the OUTER voices: the top's appoggiatura figure G F# A G over the bass figure F#2 G2 G2 A2, a major
  seventh and then a minor ninth (*"four sour chords in a row"*).
- His master read cited that same outer rub (*"F#5 on top, a seventh over the bass"*), so it is b25's
  remainder, not a new BLOCKER.
- **Open:** the bass figure's passing notes against the top's line. The bass is planned before the heads
  (`plan_bass`), and no rule reads the top's notes against the bass's moving ones.

## 6pp. The top's resolution consonant with the bass that sounds under it (2026-10-10; S6oo's open item)

**The fault:** Gm/1005 b25's outer voices, Bob's BLOCKER after S6oo. The top's appoggiatura G5 resolves to F#5 just as
the bass figure steps up F#2 to G2, so the resolution lands a major seventh over the bass. Then G5 sits over A2 with
B-flat held: *"four sour chords in a row"*. It was named in five reads of this bar, as a FLAW or a BLOCKER.

**The rule, at the source** (`planner.chordal_clear.resolves_over_bass`, read in `chordal_heads.options` for the top;
the arioso only): every STEP the top's line takes out of a dissonance with the bass lands on a consonance (an
interval class of 0, 3, 4, 7, 8 or 9 above it) with the bass sounding at that moment. The bass is planned before the
heads (`plan_bass`), so the top reads the bass's moving notes and an appoggiatura resolves against the bass it hears.
The readings of S6oo and S6pp now live in `planner.chordal_clear` (`chordal_heads` reached the M008 cap).

**Composed** (the six seeds and the 27-compose stress screen, branch against master `a1779e726`):
- Gm b25's top is now D5 C5 E-flat5 D5 over the same bass: no seventh or ninth against it; fourths at most.
- All 27 compose on both; held half bars unchanged (B-flat/1104's strike 4 alone).
- **The cost: the top's block spread on three seeds**: Gm/1005 5.6 -> 3.9, D/1010 9.0 -> 5.4, Dm/1002 4.5 -> 2.9.
  On the 24 fresh ariosos it is mostly unchanged (C/1100 2.9 -> 1.5, B-flat/1204 5.9 -> 8.4, the rest within a point).

**Bob, blind, Gm/1005:** **no BLOCKER** (*"nothing a listener would hear as a plain mistake"*), the first clean read
of this work's capriccio since S6cc. His first fault is the fugue's blocks, the fugue lane's. In the capriccio he
notes the top in the A4-D5 band over b15-34 and rocking A-G in b15-16, as minor FLAWs (*"static stretches"*). That is
the spread's cost, heard, and smaller than the BLOCKER it replaces.

## 6qq. The opening's walk clears the bass (2026-10-10; named on three seeds)

**The listener's words:** the opening's tenor scale runs under the left-hand bass, giving 6/4 chords on the downbeats.
- C/1000 b4-5 and b7, in every read: *"track 2's falling scale goes under track 3 ... E minor over B at bar 5, G
  over D at bar 7"*.
- Am/1206 b5.
- Cm/1210 b8: *"the arrival on the dominant is therefore heard over D"*.

**The cause:** the support's walking part (`planner.support_inner.walk`, 911's tenor) prices a passing note outside its
band (*below*..*above*, the bass to the alto) at one unit. Against the other costs, a scale through and under the bass
won.

**Not S6l.16's wall:** S6l.16 refused a walk striking a key the alto HOLDS. A step-only walk could not pass the alto,
and the openings refused. This reads the bass, below the walk. A walk that must pass near it leaves its head another
way, or the search takes other heads; the stress screen shows no refusal.

**The rule** (`support_inner.walk`, `_CLEAR` = 2, every support): a path whose passing notes come within a whole step
of the strike's bass, or under it, is not taken. This is S6oo's spacing, for the opening's tenor.

**Composed:**
- The 27-compose stress screen: all 27 compose, branch and master. The inner notes under the bass or within a step of
  it, in the openings (b4-8), fall 101 -> 2.
- C/1000 16 -> 0, Am/1206 5 -> 0, Cm/1210 2 -> 0, D/1010 2 -> 0, Dm/1002 1 -> 0. Gm/1005 is byte-identical.
- **Q1, every set before and after:** 2,070 files byte-identical; only the 75 `_compose_stderr.txt` differ, by their
  output path. The exits are identical, so no Q1 set's support walked against its bass.
- Tests: `capriccio_inner_test` adds the walk over a D3 bass (every passing note above E3; F#3 into D3 has no path).
  The literal-repeat test's fixture moves its bass to G2 so that it tests the repeat alone. The capriccio, toccata,
  support, inner and prelude suites pass (1,584).

**Bob, blind, C/1000:** no BLOCKER. The opening's crossings, named in every earlier read, are gone. Of b4-8 he says
*"the best-shaped span in the piece"*, over *"a steady four-part bed"*.

## 6rr. The fast section's inner parts clear the bass too (2026-10-10)

**The listener's words:** D/1010's fast section, in every read of that work. *"Track 2 lies under the bass in bars
11-12"*, *"the inner (track 2) sinks below the bass ... B2 and A2 under E3 and F#3"*, *"tracks 1 and 2 swap order
repeatedly in bars 10-16"*.

**The cause:** S6oo's clearance (`planner.chordal_clear`) was gated on the arioso (`vary_from`). In the arioso idioms the
fast section is the same chordal body, planned by the same search before the arioso starts, and it was left out.

**The rule:** the inner parts' clearance (`clear` in `walkable`, and `head_clear`) reads from the body's first strike
in the arioso idioms (`chordal_clear.in_body`, `returns_from`), the fast section included. S6pp's top resolution keeps
the arioso's gate.

**Composed** (the six seeds and the 27-compose stress screen, branch against master `4dd7a362a`):
- All 27 compose on both; no half bar held on any of the six or the 27 (B-flat/1104's strike 4 aside, on both).
- **The fast sections** (b8 to the arioso), inner notes within a step of the bass or under it: D/1010 5 -> 0,
  Gm/1005 3 -> 0, and the twelve `fast_arioso` stress seeds 62 -> 2.
- Tests: `head_clear`'s fixture now sets the body's gate (`returns_from`); outside the body is free.
- **Bob, blind, D/1010:** no BLOCKER, and the fast section's inner parts under the bass are no longer among his
  faults. There he now names the top dipping under the inner parts (b9, b11, b16) and the two inner parts crossing
  EACH OTHER (b12-14): crossings above the bass, which this rule does not read. His borderline item is the fugue's
  (b64, an F natural), the fugue lane's.

## 6ss. The two inner parts keep their order (2026-10-10; named on four seeds)

**The listener's words:** D/1010, *"tracks 1 and 2 behave like chord-tone pools reassigned bar by bar"*. C/1000,
*"really one shared stream of figures, not two lines you can follow"*. Am/1206, *"middle parts lurch and cross"*.
Dm/1002, *"track 2 rises above track 1"*.

**The cause:** the inner parts' order is only priced (`crossed`, a unit a pair out of order), and in the body a
crossing won wherever another unit cost more. S6oo-S6rr showed that a rule at the source moves what a weight cannot.

**The rule** (`planner.chordal_clear.inner_order`, read in `chordal_suspend.head_sets`; the body of the arioso idioms,
`returns_from`): the upper inner part's head lies above the lower's, and a walk never crosses the other inner part's
head (the upper's walk stays above the lower's head, the lower's under the upper's).

**Composed** (every compose under a timeout, stdin from /dev/null: the operator's law of 2026-10-10; the six seeds and
the 27-compose stress screen, branch against master `6ff84dcc6`):
- The inner parts crossed (the lower sounding above the upper) over the body: on the six seeds Am 30, C 45, Cm 17,
  D 58, Dm 10, Gm 14, all to 0. Over all 33 composes, 722 -> 116.
- No failure. Four held lists differ, all four in the branch's favour: master holds a late strike on
  a_Dm/1108 (32), a_F/1102 (32), f_Em/1207 (48) and f_G/1201 (46), and the branch holds none.
- Tests: `capriccio_chordal_test` adds `inner_order` (E4 over G3 in order, G3 over E4 crossed, a tenor walk up through
  the alto's head crossed, outside the body free).
- **Bob, blind:**
  - **C/1000:** no BLOCKER. The middle parts *"sit close at times ... but alternating rhythm keeps them distinct, so
    they don't fuse"*. The one inner crossing he names is b7, the opening's, outside this rule.
  - **D/1010:** in the capriccio *"the voices keep their order except at bars 9 and 17"*, the top dipping under the
    inner parts. The pools are gone. His one BLOCKER is the fugue's b64 F natural, unchanged and the fugue lane's.

## 6tt. The top kept above the upper inner part: REFUTED (2026-10-10)

**The fault:** the top dipping under the inner parts. Bob names it on D/1010 (b9, b11, b16-17, in every read) and
C/1000 (b8-9). Gm/1005's fast-section octave drops he hears as a deliberate figure.

**Tried:** S6ss's order extended to the top. In the body, every note of the top's line at a strike lies above the
upper inner part's head (`chordal_clear.inner_order`).

**Composed** (every compose under a timeout; the six seeds and the 27-compose stress screen against master
`a37e55f9f`):
- The top under an inner part over the body: 210 -> 11 over all 33 composes, 0 on the six seeds.
- **But half bars HELD where master holds none:** Gm/1005 strikes 11-12 (its fast section), G/1101 strikes 18-19 (its
  arioso), Fm/1211 strike 4. A hard stop.
- The top's figures (the fast section's octave drop, the arioso's falling runs) leave a strike no choice once the
  upper inner part must stay under all of them.

**Refuted; the code is discarded.** Unlike S6oo-S6ss, the constraint binds the line that carries the music. A future
attempt would have to let the INNER part move out of the top's way (re-voice the alto under a falling run), not
forbid the top's figure.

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
