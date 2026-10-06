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
keyboard, and anything built of **chords**. The engine has never struck a chord: every generator writes
one note per part at a time. The harpsichord's `max_simultaneous: 3` per hand is carried as the "Phase-3
seam" (`common/domain_instrument.py`, `VoiceCapability`), and nothing reads it. The fugue already
exists (`fugue4`, the sinfonia).

So the build starts where the genre's identity and the engine's gap coincide: **the opening (T1)**, a
running line punctuated by full chords, ending on the dominant. It needs no subject, so the resweep does not
block it, and it is a self-contained 8-20 bars that can be heard alone.

This settles the operator's 2026-09-29 rename (`data/genres/praeludium.yaml`): *"nothing in it is a
toccata's -- no sections, no free passagework, no fugue"*. The toccata is exactly those three things.

## 1. The slice

- **Core: the seven manualiter toccatas BWV 910-916** (harpsichord; 24 stored movements). The stored
  movements do not match the sections one for one, so sections are hand-cut from the profile (S2.2).
- **Excluded from the counts:**
  - **912**: its two stored movements hold 111 bars, a fraction of the work.
  - **915/2**: a note-for-note duplicate of 915/1 from bar 22. It is the overlap of the work's two
    source files, a corpus defect (S8).
- **Wider, for T1's line study only:** the free passages of the fantasias (903, 904, 906), the organ
  toccatas' manual passaggi (538, 540, 564, 565, 566), and the Pachelbel toccatas (5, legacy DB). Not
  counted below.

Reproduce: `.venv\Scripts\python.exe tools\toccata_measure.py profile | sections | chords`.

## 2. What Bach's toccatas do

### 2.1 Per-bar texture (the `profile` report)

The profile gives one letter per bar:

| letter | meaning |
|---|---|
| S | a line running alone |
| R | a running line over sparse support |
| P | several busy lines |
| C | struck chords |
| h | slow |

A row of active-part counts and an entry row sit under the letters. The section kinds read straight off it:

| kind | profile signature |
|---|---|
| FREE | `SSSS…`, one part, 16ths and 32nds |
| ADAGIO | 3-4 parts; `C`, `P` and `h` mixed |
| IMIT | a short imitative build, without a fugue's length |
| FUGUE | staggered entries (`E` at bars 1, 3-5, 7-12); parts build 1 → 2 → 3(→4) |
| CLOSE | `SSS`, one part, then the final chords |
| CONCERTO | `SS CC SS CC`: solo runs against struck tutti chords (916 only) |

### 2.2 The section chains (hand-cut, `SECTIONS` in the tool)

| BWV | chain |
|---|---|
| 910 | FREE(18) · ADAGIO(22) · FUGUE(88) · FUGUE 3/4 (56) · CLOSE(9) |
| 911 | FREE(4) · ADAGIO(29) · FREE(5) · FUGUE(138) |
| 913 | FREE(6) · IMIT(26) · FUGUE(88) · ADAGIO(25) · FUGUE 3/4 (151) |
| 914 | FREE(5) · IMIT(8) · IMIT(28) · ADAGIO(29) · FUGUE(65) · CLOSE(7) |
| 915 | FREE(8) · ADAGIO 3/2 (13) · FUGUE(50) · ADAGIO 3/2 (11) · FUGUE 12/16 (111) · CLOSE(4) |
| 916 | CONCERTO(56) · ADAGIO(24) · FUGUE 3/4 (98) |

The cuts inside a stored movement (910/1 at bar 19, 911/1 at bar 5, 913/1 at bar 7, 914/4 at bar 66,
915/1 at bars 9, 22 and 72, 915/3 at bar 112) were read off the texture and entry rows. They are
not yet checked against a score (S8).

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
| FREE | 4-18 | 5-6 | 6 |
| ADAGIO | 11-29 | 24 | 7 |
| FUGUE | 50-151 | 88 | 8 |
| CLOSE | 4-9 | 7 | 3 |

### 2.3 How sections join (the `sections` report: the bass of each section's closing onset)

- **FREE closes on dominant harmony:** 4/5 on a tone of V (5, 7, 7, 2). 913 closes on 4, possibly V7's
  seventh, unverified.
- **ADAGIO closes on the dominant:** 5/7 (5, 5, 5, 7, 7). The two that close on 1 lead into the final fugue
  (914, and 915's second).
- **A fugue followed by a CLOSE does not close on the tonic:** 2/3 (910/3 on 5, 915/3 on 2; 914/4 on 1).
  The free run carries the final cadence.
- **The sections run on without a break.** A half close hands to the next section's tonic opening.

### 2.4 The free line (FREE and CLOSE; the running part)

| measure | value |
|---|---|
| compass | 31-46 semitones: 2½ to almost 4 octaves, the whole keyboard |
| steps | 0.40-0.70 of moves (913: 0.21, an arpeggio sweep) |
| leaps of a fourth or more | 0.13-0.53 |

It is a sweep of scale and broken chord, carried by one stored part even where the hands alternate. Its
gestures (sweep shapes, turning figures, pedal oscillation, where it lands) are T1's study (S6).

### 2.5 Chords (the `chords` report)

Measured two ways:

- **hand chord:** the share of onsets where one stored part strikes two or more notes together.
- **≥3 struck:** the share of strike points with three or more notes.

The MIDI often splits a chord across parts, so the first measure undercounts. The second is the fuller one.

| kind | hand chord | ≥3 struck | largest strike |
|---|---|---|---|
| FREE | 0.00-0.05 | 0.00-0.01 | 4 |
| ADAGIO | 0.01-0.10 | 0.11-0.24 | 5-6 |
| FUGUE | 0.00-0.13 | 0.06-0.38 (915's two: 0.38) | 4-5 |
| CLOSE | 0.00-0.26 | 0.00-0.31 | 4 |
| CONCERTO (916) | **0.36** | 0.23 | **6** (38 times) |

- The chords live in the ADAGIO, in the CONCERTO's tutti blocks, in the final cadences and in 915's
  hammered fugue episodes. The free line has none.
- A strike reaches 6 notes, three per hand. That is exactly the harpsichord actuator's
  `max_simultaneous: 3`.
- The chords are stacked into the hands. This is Bach's free-voiced keyboard texture (freistimmig): the
  number of sounding notes changes from chord to chord. It is not more counterpoint.

## 3. What the build needs, against what exists

| section | needs | exists | gap |
|---|---|---|---|
| FREE / CLOSE | a sweeping keyboard line carrying its own harmony, landing on V (or on I with final chords) | `solo_line` (the violin/cello `passage` engine: one line carrying its harmony, but placed by open strings and a string compass, with a string-corpus slice); `device_schedule` running lines (patterned cells, not free) | a keyboard passaggio: slice, gestures, compass, hand alternation |
| chord punctuation, tutti, final chords | 3-6 note strikes, ≤3 per hand, voiced and voice-led | **nothing.** `max_simultaneous` is carried and unread; continuo is "a three-voice texture" (`continuo_realization.md` S0), lines again | **the chord technique** (S4) |
| ADAGIO | free-voiced chords and durezze (chains of dissonant suspensions), recitative runs, a half close | nothing | built on the chord technique |
| FUGUE | 3-4 voice fugue in the home key, ending where the seam says | `fugue4` (4 voices, keyboard), the sinfonia (3 voices) | the seam (closing off the tonic); the triple-time second fugue on a transformed subject (T4); subjects after the resweep |
| the chain | sections in one piece, attacca, seam contracts, metre changes inside one score | `assembly/suite_composer.py`: movements under one home key, but as separate pieces | the join (S5) |

**What the T1→T3 approach does not address:**

- The concerto opening (916, one case).
- Motivic links between sections (913's second fugue on a variant of the first subject).
- Organ toccatas (pedal; the organ formation exists). All three wait for T4 or a ruling.

## 4. The chord technique (the new capability)

- **A technique, not a genre (M009).** It is usable wherever a keyboard strikes: the toccata, a prelude's
  fermata chord, any final cadence. It belongs in its own module family, not under a genre's name.
- **The seam is the one the domain was given for it.** A part may sound up to its actuator's
  `max_simultaneous` notes at once. Chord tones are voiced within the hand's `reach` (`method: span`), and
  both hands are seated from the harmonic grid the section already plans.
- **What T1 must settle before any code:** how the rest of the engine reads a part that is not a line,
  with a ruling against each. The places to check:
  - the piece checker (crossing, parallels, spacing per pair),
  - the `.note` format and the `bob_sheet`,
  - engraving (LilyPond chords),
  - the humaniser.

  Each must either read a chord or refuse one by name. Nothing may silently take the top note.
- **Bach precedent for the checker:** inside a struck keyboard chord, Bach doubles freely and moves the
  chords in parallels (S2.5's free-voiced texture). Before the rule is written, `chords` will be extended
  to read the motion between successive chords. Bach overrides Bob only where shown (way_of_working.md
  item 4).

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
| **T1 Opening** | keyboard passaggio + the chord technique: a free run across the keyboard, punctuated by struck chords, landing on V | nothing | a standalone 8-20 bar opening |
| T2 Adagio | free-voiced chordal / durezze section, recitative runs, half close | T1's chords | a standalone Adagio |
| T3 First toccata | the chain (S5 B) · FREE → ADAGIO → FUGUE → CLOSE (the 911/914 shape), fugue on `fugue4`/sinfonia | the resweep's promotion | one piece |
| T4 | second fugue in triple time on a transformed subject (910/913/915 shape); concerto opening; organ | T3 | — |

**T1's study, before its design:**

- the free line's gestures over the widened slice (S1): sweep shapes, turning points, where it lands;
- the run-to-chord junction (where a run lands, how many notes the chord takes, which hand);
- chord spacing and doubling per hand;
- the motion between successive chords (S4).

Its written prediction comes with its design, per `way_of_working.md` § *Process weight*.

## 7. Operator rulings (2026-10-06: *"yes to all three"*)

1. **Instrument: harpsichord**, as BWV 910-916 are. Organ toccatas later (T4).
2. **T1 first: the opening, a run with struck chords**, heard alone before anything else is built.
3. **The concerto opening (916's solo runs against tutti chords): T4.**

## 8. Outstanding list (to clear at the next clean state)

- **Corpus: 915's two source files overlap.** 915/2 duplicates 915/1 from bar 22 (16 opening pitches
  identical). A `tMovement.preferred` / work-ordinal fault in the canonical build; main checkout only.
- **Corpus: 912 is stored incomplete** (111 bars).
- **The hand cuts in S2.2 are unchecked against a score.** Confirm them, or replace them with a
  segmentation the tool computes, before T3 leans on the section lengths.
