# Canonical Corpus — Entity Model (rework)

Start with the movement and its actuators. Those entities own the preferred selection, the score clock and the note stream. Bach uses `canonical.db`; the Scarlatti profile uses the same schema. This document gives the meanings of the tables and the build rulings.

*Operator-driven rework of the corpus schema, 2026-07-30. It starts from the world
entities rather than from the tables that exist, and it reverses one load-bearing ruling
of `canonical_corpus_spec.md` §2. Every rule below cites the measurement that grounds it;
measurements are live queries against `corpus/canonical.db` on the date above, not
estimates. This rework has since been IMPLEMENTED — `canonical.db` was rebuilt against it
and promoted, and the mined artefacts carry its provenance; the measurements below were
taken at design time.*

---

## Ownership

This document (**ENT**) owns the *entity model*: what the corpus is about, what identifies
each thing, and what the loader must therefore keep or discard. `canonical_corpus_spec.md`
(**SPEC**) keeps everything else — the given/derived split, junk, quantisation, invariants,
tests. `canonical_corpus_population.md` (**POP**) keeps the population passes.

Where ENT and SPEC disagree, **ENT wins and SPEC is corrected in the same commit**. §6
registers exactly what has to change, because a topic with two homes is doc drift, which is
a defect.

---

## 0. Why

The current schema has fourteen tables and one structural defect that produces the rest: a
note's movement is expressed by a **range predicate**, not by a key. A reader joins
`tNote` to `tTrack` to `tSource` to `tEncoding` and then filters
`tick_lo <= onset_tick < tick_hi`. Every consumer reimplements it; `CLAUDE.md` has to
explain it in prose.

Two consequences follow, and both are live defects:

- `tTrack` and `tEncoding` are **orthogonal parents of `tNote`** — a note reaches its file
  by two different paths. That is the track/channel mess in schema form.
- `tMovement` is keyed `(work, ordinal)`, so two files encoding the same suite must be
  fused by ordinal. Finding **#0217** is that fusion failing: two MIDI collections of the
  English Suites disagree on how many movements a suite has, they were merged
  positionally, and four movements now carry a title describing different music.

The rework is not a tidy-up of those. It restates the corpus in terms of things that exist
in the world, and the defects turn out to have no place to live.

---

## 1. The entities

| entity | what it is in the world | identity |
|---|---|---|
| **work** | a composition Bach wrote | catalog + catalog_number |
| **file** | one MIDI file somebody made | path |
| **movement** | a movement **as it appears in that file** | file + ordinal |
| **actuator** | one producer of sound within a movement — a hand, a manual, a pedalboard, a player | movement + ordinal |
| **note** | one sounding note | — |
| **instrument** | what the file's author decided an actuator plays | name |

Five tables plus the instrument lookup. `note → actuator → movement → file → work` is the
only path; each arrow is a foreign key and each is one sentence about the world.

**A movement belongs to its file, not to its work.** This is the reversal (E2). SPEC §2
made `tMovement` a property of the work and introduced `tEncoding` so that "the same
movement encoded twice" would be representable rather than resolved by deleting one. The
concern was right; the answer was not. Two files that encode the Allemande of BWV 807 hold
**two movements**, each its own row, neither deleted and neither fused. Nothing is lost
except the claim that they are the same music — which nothing consumes, and whose
enforcement attempt produced #0217.

This also restores the operator's original wording of 2026-07-28, recorded in SPEC §2 and
then restated away by the implementation review: *"a movement lives in exactly one
source."*

---

## 2. The relations

```
tWork              (ID, catalog → tCatalog, catalog_number, title,
                    section, genre, work_key, scoring, composed)
                                                    UNIQUE (catalog, catalog_number)
tCatalog           (catalog PK, composer → tComposer)
tComposer          (ID, name)

tFile              (ID, path UNIQUE, work → tWork, source, sha256, ppq, midi_format, imported)
tFileReject        (path PK, sha256, kind, detail, stamp → tDerivation)
tMovement          (ID, file → tFile, ordinal, ordinal_authority, title, title_authority, genre,
                    time_num, time_den, metre_authority, origin_tick, key_sig,
                    key, key_authority,
                    preferred, preference_reason)           UNIQUE (file, ordinal)
tMovementMetre     (movement → tMovement, at_tick, num, den) PK (movement, at_tick)
tActuator          (ID, movement → tMovement, ordinal)     UNIQUE (movement, ordinal)
tNote              (ID, actuator → tActuator, midiNote, velocity,
                    onset_tick, release_tick, rawOffset, Offset, Duration, bar, beat,
                    durationDoubt, quantise_stamp → tDerivation)
tNoteJunk          (note PK → tNote, reason)
tNoteReleaseDoubt  (note PK → tNote, doubt)

tInstrument        (ID, name)
tActuatorInstrument(actuator PK → tActuator, instrument → tInstrument)

tGenre             (genre PK, container)                   reference table, not on the chain
tDerivation        (ID, pass, version, ran_at)             UNIQUE (pass, version)
tBuildInput        (name PK, sha256, derivation → tDerivation)
                                                            what the build READ (#0473)
```

`tFile`, `tMovement`, `tActuator` and `tNote` each also carry `derivation → tDerivation`, the
stamp of the pass that wrote the row. The DDL itself, with every CHECK and the authority
rosters, lives in `src/corpus/tools/canonical/canonical_schema.py` (rosters in
`canonical_constants.py`); this listing follows it as of 2026-12-07.

`tBuildInput` is the corpus's record of what the build READ, as `tDerivation` is its record
of what CODE read it. One row per catalogue, rule YAML or committed manifest the chain
consumes, keyed by basename and holding that file's `sha256` at build time — of its text as
git stores it, every CRLF read as LF, so a checkout's line endings cannot move it. It exists because the derivation
stamps record versions only, so an edit to `bach_catalogue.yaml` or to a rule YAML left the
smart build reading CURRENT and certify green (#0473). The source ROSTER is deliberately NOT
in it — `tFile.sha256` and `tFileReject.sha256` already hold it file by file, and a second
copy would be a second source of truth; `canonical_inputs` compares those columns instead.
**Certify invariant 17** gates both halves, and `canonical_currency.build_plan` answers
REBUILD on the same evidence.

`tGenre` is the genre VOCABULARY, seeded from `src/corpus/tools/canonical/genre_vocabulary.yaml`
by `create_schema` before anything else is written. It sits on no arrow of the chain: it exists
so `tWork.genre` and `tMovement.genre` can be gated against a declared vocabulary instead of
holding whatever a writer happened to put there, which is what they did until 2026-08-03 —
`certify_fields` declared both with no domain at all.

`container = 1` names an ordered **assembly** of movements — `sonata`, `suite`, `cantata`,
`concerto`, `variation` — and is legal on `tWork.genre` **only**. A genre is a correlated
signature across the axes (`vocabulary.md` §3); a sonata's movements run slow-fast-slow-fast
and span the space rather than occupying a point in it, so `sonata` is not one movement's form.
That is why it sits on 38 works and 0 movements. `container = 0` is legal at either level: a
single-movement work's genre is a real form.

Neither column carries a FOREIGN KEY to it. Both are `NOT NULL DEFAULT ''` and `''` is the
**withheld** marker for a genre that the catalogue leaves unstated. The
[movement genre review](grammar_audit/movement_genre_coverage.md) measures current coverage.
The `tWork.genre` column also legally holds compounds (`prelude-and-fugue`), which are matched
structurally on `-and-` and gated part by part. Neither shape is an FK, so **certify invariant
16** gates them, as every cross-table rule in this corpus is gated.

Membership in the vocabulary is not the whole question. **Certify invariant 18** (#0390) asks
the other half of it: is the genre a movement carries the one `file_plan`'s catalogue join
would write? A genre set in the DB outside `build_canonical` is typically a perfectly legal
form word — #0383's 21 `toccata` sections were — so invariant 16 passes it and only
re-deriving the join can see it. `tWork.genre` is not covered: it is the join's INPUT under
#0252 rule 2, not its output.

What disappears, and why it was never an entity:

| gone | it was |
|---|---|
| `tEncoding` | the movement × file intersection — now the movement itself |
| `tTrack` | a MIDI chunk index; not a thing, a coordinate |
| `tNote.channel` | the other coordinate |
| `tick_lo` / `tick_hi` | a join key standing in for a foreign key |
| `tEvent` (most of it) | transport |

`catalog` determines the composer — BWV → Bach, `BWV Anh` → attributed, `F` → W. F. Bach,
`Wq`/`H` → C. P. E. Bach. In the current schema that is a transitive dependency on a
non-key attribute; `tCatalog` removes it.

Optional facts stay **relations, not nullable columns**, per the standing ruling that gave
us `tNoteJunk` and `tNoteReleaseDoubt`. `tActuatorInstrument` is one: "no instrument was
assigned" must stay distinguishable from "assigned instrument 0".

A DCML **score source** (`tFile.source = 'dcml'`, dcml_programme.md S1-S2, 2026-10-08) is an
expert-annotated edition transcribed to MIDI; its annotations are given facts of its file,
stored as three more relations keyed by the movement: `tScoreMeasure(movement, part, mc,
at_tick, next)` -- each written measure and the repeat map; `tScoreChord(movement, at_tick,
seq, key_pc, key_minor, root_pc, bass_pc, chord_type, label)` -- each chord label; and
`tScoreMark(movement, at_tick, seq, kind, value, key_pc, key_minor, label)` -- each cadence or
phrase mark. A file of any other family has none. Tier 2 TRANSCRIBES them (method `dcml`)
where they exist and infers everywhere else.

---

## 3. The loader's contract

### It is one pass, not three (E17)

The chain of §2 makes the current phase order **unexecutable**, and repairing that is a
restructuring rather than an edit. Today the build is a sequence of passes over a growing
database:

```
phase 0  load      every .mid  ->  tSource, tTrack, tNote, tEvent
phase 1  identify  catalogue   ->  tWork, then source -> work keys
phase 2  segment   windows     ->  tMovement, tEncoding
```

Phase 0 can store notes before anything knows what work the file encodes, because
`tNote.track → tTrack.source → tSource` needs no work. There is no such path here: a note
needs an actuator, an actuator a movement, a movement a file, and a file a work — and E4
makes `tFile.work` NOT NULL. **A note cannot be stored until its file has been identified
and segmented.**

Phases 0, 1 and 2 therefore become **one per-file pass** — parse, identify, segment,
derive actuators, write — with the catalogue read once before it. `read_source` is
already a pure parse returning a `SourceParse`, so the pass splits the same way: a pure
`plan_file(parse, works, rules) -> FilePlan | FileReject` and an imperative
`write_file(conn, plan)`. That split is what keeps the merged pass testable, because
there is no longer an intermediate database state to inspect between load and segment.

Two consequences:

- **A refused file is never stored at all.** It has no `tFile` row to hang a rejection
  on, which is why `tFileReject` is keyed by **path**.
- **The elision is not the only thing without a second chance.** The rescue list below
  is about `tEvent`, but once the file is written there is no `tEvent` to return to at
  all: a movement's ordinal, its title, its metre and its actuator set are each decided
  in that one pass or not at all.

### It elides

MIDI transport coordinates never enter the model. `(track, channel)` determines actuator
identity at load and is then dropped; a GM program number determines an instrument and is
then dropped. The elision is **not recoverable without a rebuild**, so it wants a certify
check — actuator count per movement against a fresh read of the file — rather than trust.

`onset_tick` is **not** in this category and stays. Track and channel are how the file was
packed and carry no musical information; a tick *is* the timing, the given datum the corpus
orders by (SPEC §3).

### It must rescue three things first

`tEvent` dies with `tTrack`. Three of its kinds are facts about entities that survive, and
once the coordinates are gone nothing connects them to anything:

| kind | rows | becomes |
|---|---|---|
| `program_change` | 10,209 | `tActuatorInstrument` |
| `track_name` | 31,610 | `tMovement.title` — track 0 carries e.g. `BWV.827/3  Partita #3 <Corrente>` |
| `marker` | 21,066 | movement boundaries — 48 movements are `boundary_authority = 'midi_marker'` today |

The other ~185,000 events (`control_change` 126,568, `midi_port` 28,198,
`orphan_note_off` 18,239, `pitch_bend`, `sysex`, `channel_pressure`, …) are transport and
go with the tracks.

"Decorate the actuator later" therefore means **capture now, interpret later**. There is no
second opportunity.

---

## 4. Rulings

All operator, 2026-07-30, unless noted.

- **E1** — a work's key is **catalog + catalog_number**. No variant, no decoration. "Bach
  wrote work XYZ so its key is catalog BWV number XYZ, indisputable fact."

- **E2** — a **movement belongs to its file**. Two files encoding the same music hold two
  movements. *Reverses SPEC §2; restores the 2026-07-28 wording.* Measured: 406 of 1233
  movements are currently in more than one file (403 in two, 3 in three), and the machinery
  that fused them is the direct cause of #0217.

  **`ordinal` is the movement's position within the WORK**, not its index within the file.
  *Corrected 2026-07-31; the first form said index-within-file and was degenerate:*
  **1585 of 1595 files contain exactly one movement**, so nearly every ordinal would have
  been 1 and a suite's movement order would have been destroyed — BWV 807's Bourrée I and
  its Gigue both "movement 1" of their own files.

  `UNIQUE (file, ordinal)` still holds — one file cannot hold two movement-6s — and two
  files of one work may each carry a movement 6. That is correct and is the point: same
  music, two transcriptions, neither fused.

  It is also what makes E11's keying work. A catalogue record `807/6` titles *every* file's
  movement 6. And #0217 cannot recur: there is no cross-file fusion left to get wrong, so a
  bad ordinal is one file's error rather than a merge that silently relabels four movements.
  Assigning the ordinal is the identification pass's job, and the MIDI track name is its best
  witness — `BWV.812/6` states the position outright, which no filename does.

- **E3** — the chain is `note → actuator → movement → file → work`. `tNote` carries **no**
  movement foreign key; "a note belongs to a single movement" becomes structural rather
  than asserted. Measured: every note in an encoded file already falls in exactly one
  window — 0 in two, 0 in none — so the constraint costs nothing to adopt.

- **E4** — a file holds movements of **exactly one work**. This is a **loader policy, not
  an observation**: a file that spans several works is refused with a named reason, and
  `tFile.work` is NOT NULL because of the policy, not because MIDI files happen to comply.

  *Corrected 2026-07-31. It was first stated as measured fact — "0 of 1595 encoded files
  span more than one work" — which is true and misleading: the measurement ran over files
  that already had encodings, and anthology files were refused before it, so they could not
  appear in it. Anthologies demonstrably exist.*

  The two in this corpus are `Well_tempered Clavier, Book 1, BWV846-869.mid` (44,180 notes,
  24 works) and `3_Part Inventions (Sinfonias), BWV787-801.mid` (9,694 notes, 15 works).
  Refusing them costs nothing: **all 24 WTC works and all 15 sinfonias are already encoded
  individually**, checked. The policy is therefore safe *here*, and would have to be
  revisited the first time an anthology is the only copy of something — at which point the
  choice is to split the file or to move the work key from `tFile` to `tMovement`.

  The certify gate is the rejection rule, not a compliance assertion: *a source resolving
  to more than one work is refused, and the refusal names the works.*

- **E5** — MIDI transport coordinates are **elided at load** and never stored. "Those are
  MIDI artefacts that pollute the model."

- **E6** — actuator identity is the distinct **`(track, channel)` pair**, not the channel.
  Measured: a channel-only rule collapses **14 movements** whose several tracks all sit on
  one channel into a single actuator, flattening the texture; and it fuses lines the file
  kept apart in **114 movements** (9.3%) where pairs outnumber channels — 4 tracks on 3
  channels (27), 5 on 4 (16), 3 on 2 (9). The "actuators = channels" shorthand is right
  about intent and wrong as a loader rule.

- **E7** — actuator **ordinal is MIDI order**. Median pitch is derivable from the notes at
  any time, so taking the given order loses nothing. **Ordinal is not register**: measured
  over 1202 multi-actuator movements, MIDI order runs top-line-first in 787 (65%),
  bass-first in 9, and interleaved in 406 (34%). No consumer may read ordinal as register;
  the column carries that warning.

- **E8** — **the instrument is read once, at the movement's start.** A later program change
  on the same actuator does not create a new one: it is a registration or timbre change,
  a performance decision below this model's resolution, and it is dropped with the rest of
  the transport (`control_change`, `pitch_bend`).

  *This retracts the ruling first taken the same day — "an instrument change starts a new
  actuator" — which measurement refuted before it was built. The retraction is recorded
  rather than silently corrected, because the reasoning is the useful part.*

  **A program change is not an instrument change.** Of 1765 consecutive program-change
  transitions on a stream, **777 (44%) are no-ops** — the same program written again — and
  **399 (23%) stay inside the organ family** (GM 16–20), which on an organ is stops being
  drawn on one manual, not a second player. The movements that exploded under the retracted
  rule are all organ works doing exactly this: `bwv0538_01` (Toccata and Fugue in D minor)
  cycles Church Organ · Reed Organ · Bassoon · Flute and would have become **111
  actuators**; then 564 (37), 596 (35), 593 (33), 552 (31), 594 (23).

  After E9's own mapping collapses the organ stops to `organ` and sends synth patches, GM 0
  and anachronisms to nothing, only **222 of 988** real program changes alter the instrument
  at all — **102 of 8444 streams, 1.2%** — and the survivors are `organ → ocarina` (16),
  `organ → recorder` (14), `organ → piccolo` (14), `piano → tuba` (12). Sequencer tricks
  simulating a solo stop with a flute patch. The rule bought 1.2% and what it bought was
  noise.

  Actuator identity is therefore **E6 alone**, with nothing layered on it, and the
  composable 2–4 slice stays at **833**.

- **E9** — a program number is elided into an **instrument**, and the GM→instrument map is
  **data, not code** (A003). The loader asserts an instrument only where the GM value names
  one:
  - **no row** for synth patches — String Ensemble 1/2 (570 events), Voice Oohs (388),
    Choir Aahs (213), Synth Voice/Strings/Pads/FX (~130). A patch is a sound, not an
    instrument; inventing `tInstrument('String Ensemble')` is the artefact returning in
    costume.
  - **no row** for anachronisms — Steel Drums, Taiko, Banjo, Koto, Bagpipe, Shanai,
    Honky-tonk, Slap Bass. Real GM values, no baroque referent.
  - **no row for GM 0.** 786 streams, 7.7%. It is both a real choice and the value a
    sequencer leaves when nobody chose; the two are indistinguishable. *"Unset, don't
    assert a piano in Bach, HE ONLY SAW PIANOS LATE IN LIFE."*

  What remains is the corpus describing itself correctly: Harpsichord 30.4%, Church Organ
  12.3%, then flute, oboe, violin, recorder, reed organ, bassoon, cello, viola.

- **E10** — an **unsegmented file is not a reject**. Once a movement belongs to its file, a
  file that could not be split is a file with **one** movement. The category existed only
  because the old model demanded an encoding window. Measured: 239 files and 982,861 notes
  rejoin the corpus at no cost.

- **E11** — the catalogue is a **build-time lookup**; everything must be captured in the
  DB. After the build the DB is authoritative and nothing joins to
  `bach_catalogue.yaml` at read time. This dissolves finding **#0218** rather than fixing
  it: there is no standing join left to break.

  *Consequence, stated and not contradicted rather than separately ruled:* the 886
  catalogue works with no music are **not captured**. There is nothing to capture, the
  catalogue remains where you look them up, and "every work has at least one movement"
  stays a checkable constraint instead of an aspiration.

- **E12** — **versions are not a work-level entity.** Where two files genuinely encode
  different readings they are already two files with their own movements (E2), and the
  reading is a property of the transcription, which is the only place it can be observed.
  Measured: 84 of 1261 BWV numbers carry more than one catalogue record (202 records — 58
  by dotted key, 26 by repeated key, no overlap), but only **34 have any music**, covering
  188 of 1233 movements; 9 of the versioned records describe a version that is *lost*.
  Of the 34, several are not versions at all — BWV 600/601/646 are one setting under two
  hymn texts, and 118/1006/1025/1061 are the same work catalogued twice. The residue whose
  **movement content** actually differs is roughly six works: BWV 244, 245 (five readings),
  249, 1050, 1080 (autograph vs print), 1019. A version table for six works is not
  justified; two files with their own movements covers them.

- **E13** — **metre and key are MOVEMENT facts, and the catalogue is canonical for them.**
  Tempo is dropped entirely. The three were one open item (O4) on a wrong premise: that they
  are file-level facts wanting a new home. They are neither one thing nor file facts, and
  `vMovement` has been surfacing them as movement properties all along.

  `tMovement` carries `time_num`, `time_den`, `key_sig` — the values in force at its start —
  plus **`metre_authority`** ∈ {`catalogue`, `midi`}, in the idiom of the existing
  `boundary_authority`, so no consumer has to guess which it is reading. (The roster now also
  holds `none`, for a movement where neither source speaks; `boundary_authority` has become
  `tMovement.ordinal_authority`.)

  **The key got only half of this until 2026-08-01 (finding 0241).** The rule above named
  metre AND key, but the build implemented it for the metre alone: `plan_metre` ranked the
  catalogue over the MIDI and recorded `metre_authority`, while the key was passed through
  raw from the key-signature byte with no authority beside it — `CatalogueMovement.key` was
  parsed and dropped on the floor. Measured over the 184 single-movement works whose
  catalogue key is one clean major/minor key, **74 (40%) of the stored keys contradicted the
  catalogue**, and 352 (work, ordinal) pairs had two source files disagreeing with each
  other. BWV 775 — the D minor Invention No. 4 — read `C`.

  The byte cannot carry the fact even in principle. It is a SIGNATURE, not a key: E-flat
  major and C minor are both "3 flats", and where the sequencer left the mode flag at zero
  the two are the same value. Its ABSENCE reads as C major, so "no source said" and "the
  source said C" are indistinguishable — 223 of 1322 preferred movements were labelled
  exactly `C`.

  `tMovement` therefore now carries **`key`** and **`key_authority`** ∈ {`catalogue`,
  `midi`, `none`}, ranked and shaped exactly as the metre's pair, with `key` NULL exactly
  where the authority is `none` (a schema CHECK, not a convention). `key_sig` stays, holding
  the byte verbatim: it is what the file said, and dropping it would hide the disagreement
  rather than resolve it. A work key reaches a movement only where the work IS that movement
  — the catalogue divides it into no movements and the file plans exactly one — because
  handing a work key to every movement of a divided work would give a cantata's inner aria
  the opening chorus's key.

  **Tempo is dropped, entire.** Operator: *"tempo is really a personal, performance thing."*
  Measured: 111,497 events, 59 per file, **736 distinct values in one file**, changing inside
  **1005 of 1226 movements (82%)**, with **988 instants where two tracks state different
  tempi at once**. That is rubato and ritardandi painted in by a sequencer — the same species
  as `control_change` and `pitch_bend`, and it goes with them. Nothing unrecoverable is lost:
  `tFile.path` + `sha256` identify the file exactly.

  **Metre changes and is modelled** — `tMovementMetre(movement, at_tick, num, den)`, 89 of
  1226 movements (7.3%). Genuine cases are `4/4 → 3/4` (11), `4/4 → 2/4` (6), `3/4 → 4/4`
  (3): French overtures, toccatas.

  **Key does not, and is not.** Only 29 movements show a change and **23 of them involve
  C major** — a sequencer resetting to zero accidentals, not a modulation. Of the 6 residue,
  one is `G,Gm`, a Menuet I/II pair whose parallel-minor trio is a movement-splitting
  question. `tMovement.key_sig` alone; the loader ignores a mid-movement reset to C. (The
  key IN FORCE is a separate question from the key that is TRUE, which is `tMovement.key`
  above — the reset filter decides which byte the movement inherits, not which key the
  movement is in.)

  **Catalogue-canonical is the destination, not today's state.** The catalogue's metre comes
  from Humdrum kern editions — scholarly text, incomparably better evidence than a MIDI meta
  event. But it cannot serve the rule yet: `time_sig` is on 33.2% of works and 49.4% of
  movement records, only 190 movement records join a corpus movement at all, and **just 24 of
  those carry a `time_sig` — 2% of the corpus**. Worse, the values are *aggregates*, exactly
  as the catalogue's own header warns ("aggregated over every digitised movement of the
  BWV"): 29 of 38 distinct work-level `time_sig` strings hold more than one metre
  (`3/4; 4/4`, `12/8; 4/4`), as do 40 of 216 at movement level. A field reading `3/4; 4/4`
  is a summary, not a metre, and a work-level metre cannot describe a suite whose four dances
  have four.

  So the rule is **interim**: the catalogue wins where it speaks (24 movements), the MIDI
  fills the rest with numerator-1 events filtered out (finding **#0220**), and
  `metre_authority` records which. Work-level `time_sig` / `score_keys` are summaries and
  must never be read as a movement's metre. Filling the catalogue with movement-level,
  single-valued key and metre from kern is a separate job (`workflow/todo.md`) — and note it
  does not reach far on the sources already cited: those collections cover **166 of 1226
  movements (14%)** and include no suite, partita, lute or organ work.

- **E14** — of `tEncoding`'s 22 columns, **keep the verdict and drop the workings.** The
  table stored a decision's *inputs* in perpetuity: eight quality metrics
  (`onsets_displaced`, `duration_doubt`, `grid_class`, `gate_constant`, `tempo_events`,
  `onset_dispersion`, `metre_reliable`, `nonbinary_durations`) computed once, used once, and
  **read by nothing outside the build and its own three tests**. A decision's audit trail
  belongs in a build report, not in the schema.

  Gone with the entity: `ID`/`movement`/`source` (the movement *is* the file's movement),
  `tick_lo`/`tick_hi` (E3), `tracks`/`channels` (E5, transport) with `notes` being
  `COUNT(*)`, `junk_notes` (a rollup of `tNoteJunk`), `is_junk` (**7 rows of 1642**, and
  `tSegmentReject` already exists), and `quality_stamp`/`canonical_stamp` (on top of the
  row's own `derivation`). `tempo_events` is dead outright under E13.

  **The verdict survives and moves to `tMovement`** as `preferred` + `preference_reason`.
  It cannot be cheapened to a per-file rule: of the **406 movements that exist in more than
  one file**, the `bwv*` family wins **238** and the named family **125**, so "always trust
  collection X" would be wrong 31% of the time. Quality varies movement by movement inside
  both collections. Selection had a job in 406 of 1233 movements at all — the other 820 are
  `only_encoding` — and of those 406 the metrics decided 372, tied on 25 (`path_order`) and
  deferred to `named_source` on 9.

  `tMovement` therefore carries: `ordinal`, `title`, `time_num`, `time_den`, `key_sig`,
  `metre_authority`, `key`, `key_authority`, `preferred`, `preference_reason`. (It has since
  gained `ordinal_authority`, `title_authority`, `genre` and `origin_tick`; §2 lists the
  current columns.)

  *What this costs, restated honestly (2026-07-31, finding 0222):* re-running selection means
  re-reading the files rather than re-sorting a table — and **there is now no tool that does
  it.** `canonical_reselect.py`, named here as the mechanism, imported two functions the
  entity model retired, so it had been unimportable since the repoint; the operator ruled it
  deleted. `canonical_build.py`'s `--adopt` was not a substitute: it builds from scratch over
  an empty schema, so nothing can have been preferred beforehand and the flag was inert. It
  is removed too. Re-selecting over a built corpus needs a NEW entry point.

  The second half of the original claim was wrong when it was written and is now TRUE again.
  For a year `tFile.path` + `sha256` did not pin the files: `sha256` was STORED and never
  re-verified against disk, `certify_fields` checked only that it was 64 characters long, and
  invariant 3 re-read whatever was at the path NOW without asking whether it was the file that
  was loaded — the sampled re-hash that once made the claim true lived in
  `certify_determinism.py` and went with the rest. **Certify invariant 17 restores it
  (#0473)**: `canonical_inputs` re-hashes every offered source and compares it to
  `tFile.sha256` / `tFileReject.sha256`, by full PATH, at 121 ms for the whole 1,935-file
  roster. So a re-selection would re-read the files, and the gate now does tell it they are
  the same files. Nothing else consumes the metrics.

- **E15** — a movement's title is taken in the order **catalogue → MIDI track name →
  filename**. No source covers the corpus, so the order is what matters, not a choice
  between them. Coverage over 1226 canonical movements: filename **823 (67%)**, a `<...>`
  title in the track-0 name **288 (23%)**, a catalogue movement record **184 (15%)**, and
  **147 (12%)** have none of the three — an untitled movement is a real answer.

  **The filename ranks last because it is the only source that makes no checkable claim
  about what it is**, and it is the one that mislabelled four movements (#0217). It also
  carries ordinal prefixes (`6.Gigue`) and typos (`Passagio`).

  **The track name outranks it because it states its own identity and can therefore be
  audited**: of the 288, **238 assert a BWV and ordinal that match the movement they sit
  on**. Most of the 50 residue are not disagreements — `BWV.812/6 <Gigue>` on corpus
  ordinal 5 is the name giving the *published* ordinal where the file merged Menuet I and II
  — and genuine sloppiness is rare (`bwv0819a_03` claiming `BWV.819/3`). Where the name's
  own claim contradicts the movement, the loader must report it rather than silently prefer
  one.

- **E16** — **the catalogue's shape falls out of `tWork → tMovement`, and `kind` disappears.**
  The file becomes a list of works, each carrying `catalog` + `number` and a nested
  `movements:` list whose `ordinal` *is* `tMovement.ordinal` (E2 as corrected). The nesting
  is no longer a separate act of design; it is the entity model serialised. The join
  `(catalog, number, ordinal)` needs no bridging rule, which is what #0218 was about.

  Three consequences settle the leftovers:

  **`kind: work` / `kind: movement` become position, not a field** — a record is a work
  because it is top-level, a movement because it is under `movements:`.

  **`kind: section` is dissolved into `tCatalog`.** It brought nothing: measured over its
  251 records, **241 have no parent work record**, **0 carry a field their parent lacks**,
  and **0 match a corpus `catalog_number`**. It is not a level — it is a junk drawer from
  the markdown conversion. **230 of 251 carry `section: fragment`** with keys like `I 3`,
  `II 42`, `N 213`, `deest`, `—`, which are not BWV numbers at all but rows from the other
  Wikipedia tables: the BWV Anh. numbering, the N numbers, works outside the catalogue,
  and unnumbered ones. Those are **works of their own catalogue** under POP D1, and the
  mechanism already exists and is already used — `tWork` carries `BWV Anh` 20, `F` 4,
  `Wq` 4, `H` 2. The only genuine sections-of-a-work are the eight Christmas Oratorio parts
  (248I–VI), and the corpus does not key by them anyway: BWV 248's music sits under
  `catalog_number = '248'` with no part level.

  **Versions are handled by the movement**, confirming E12 from the other direction. Two
  readings are two files with their own movement sets, so the difference lives at the
  movement level and no version entity is wanted; `tFile.source` names *which* reading, and
  that is the only part the movements do not carry. In this corpus the question is nearly
  moot: we hold two *transcriptions of one reading* far more often than two readings. Of
  the 34 versioned numbers with music only ~6 differ in movement content, and the only
  works whose files disagree on movement count are BWV 526, 1029 and 1060 — three
  single-movement files beside one whole-work file, not versions. Collapsing the catalogue's
  version rows costs the per-version `key`/`scoring`/`date`, but under E11 only works with
  music are captured and the lost readings are the ones we hold nothing for (BWV 4.1 is
  *lost*), so nothing measurable goes.

  **`genre` and `section` move into the schema**, because E11 requires it: 1940 of 2067
  records carry a genre (59 distinct values) and all 2067 carry a section (16 values). Genre
  is load-bearing — the genre taxonomy and the `composition_model` registry key off it —
  and a catalogue field with no column is a field E11 cannot honour. `tWork` also regains
  `work_key`, `scoring` and `composed`, which §2's first listing dropped by omission;
  `catalogue_parse` has been producing all three on `CatalogueWork` all along.

  **The relationship is one-way.** The DB is generated *from* the catalogue, never back:
  **886 catalogue works have no music** and are not captured (E11), so the file is a
  superset and a round-trip would silently lose two thirds of it.

- **E17** — **load, identify and segment are ONE per-file pass.** §3 states it and why;
  the ruling is that the phase table changes rather than the schema bending to keep three
  passes. Measured: with the §2 schema in place the existing writer cannot run at all
  (`tests/corpus/canonical_load_notes_test.py` — 12 failures, `no such table: tSource`),
  which is not a bug to patch but the shape of the model asserting itself. A refused file
  is never stored, so `tFileReject` is keyed by path.

  *Raised as finding #0221 and ruled 2026-07-31.*

- **E18** — **the set a `preferred` movement is preferred WITHIN is `(work, ordinal)`,
  and it is a query, not a stored fusion.** E14 keeps the selection verdict; E2 abolishes
  the cross-file movement identity that verdict used to range over. The two are
  compatible only if the competition set is recoverable, and it is: two movements of one
  work sharing an ordinal are the same music. That is already E2's own claim from the
  other direction — *"a catalogue record `807/6` titles every file's movement 6"*.

  Nothing is stored, so nothing can be fused wrongly, which is what #0217 was. Measured:
  406 of 1233 movements exist in more than one file, and the query returns exactly those
  sets. The certify gate is **at most one preferred movement per (work, ordinal)**, plus
  **at least one** wherever the set is non-empty — a set with no preferred reading is a
  movement no consumer can find.

  **Amended 2026-10-06: the premise does not hold where two source families SEGMENT a work
  differently.** Then one piece of music sits at two ordinals, and a per-ordinal choice mixes
  the two segmentations.
  - BWV 808's named '6.Gigue' was preferred beside the bwv Gigue at ordinal 8, and the catalogue
    titled it 'Gavotte I'. This is #0217 returned by the selection rather than the fusion.
  - In BWV 915, ordinal 1 contained ordinal 2.
  - In BWV 810, the Gigue displaced Passepied II.

  `segmentation_witness.py` finds the converse: a stated-ordinal movement whose opening run recurs
  in another family's movement at a different ordinal.
  - **One family finer:** the coarser family's witnessed movements are barred from selection.
  - **Equal cuts:** the witness is one mis-cut file (BWV 895's named '1.Prelude' holds the fugue
    too), and the host is barred.

  The query stays the competition set, and the bar only removes candidates from it. Certify
  invariant 15e gates the result.

- **E19** — **E10 and POP D3 collide, and a SUB-movement letter is refused rather than
  given ordinal 1.** Found while building E17, not predicted by either document.

  D3 rules sub-movement letters (`4a.Sarabande`, `5b.Minuet 2`, `7c.Recitative`) residue
  in v1, and under the old model that was harmless because those files landed in the
  **unsegmented report** — which was a reject, so they never entered the corpus. E10
  abolishes that category. Left alone they take ordinal 1, and then the catalogue titles
  four different English Suite movements *Prelude*: finding #0217's disease with a
  different vector, and wider — it would reach every one of the 53 such files.

  They are not *unpositioned* by accident: the filename **does** state a position, and it
  is not an integer movement ordinal. So the refusal is honest and its kind is named
  `unpositioned`, recorded on `tFileReject` rather than in a report that stops existing
  when the build ends.

  Measured, and the discriminator matters: 573 files state no ordinal, of which 145 are
  their work's only file and **375 are the same single-movement work encoded twice**
  (`bwv0781.mid` beside `2_Part Inventions … BWV781.mid`). Ordinal 1 is *correct* for all
  520 of those — they are movement 1, and the pair is exactly E18's competition set with
  two members. Only the **53** letter files are a guess. A rule keyed on "the work has
  sibling files" would have refused 375 files for nothing.

  **Second half of the same ruling: an UNATTESTED ordinal may not reach the catalogue.**
  `single` means "no source stated a position, and this file is one movement, so it is
  movement 1" — true of a one-movement work *and* of a whole-work file the markers could
  not split, and those are not the same claim. The catalogue is therefore consulted for
  title, genre and metre only where some source actually states the position
  (`filename`, `track_name`, `midi_marker`, `catalogue`). Guessing an ordinal and then
  using the guess to look up a title is how a whole suite gets named after its first
  movement.

---

## 5. Open

*Ids are stable: a closed item keeps its number and is recorded as closed rather than
letting the survivors renumber.*

- **O1 — CLOSED 2026-07-31.** Was: the actuator explosion under the first form of E8. The
  explosion was organ registration read as instrument change; E8 was retracted and the
  question no longer exists. No cap and no junk-file rule are needed.

- **O2 — CLOSED 2026-07-31.** Was: what to do with the 50 `unidentified` files (185,816
  notes) given `tFile.work` is NOT NULL. Answer: **nothing in the model changes** — no
  nullable work, no placeholder. The 50 are three unrelated groups, each with its own
  answer:

  | group | files | notes | answer |
  | --- | --- | --- | --- |
  | catalogue gaps — BWV 541, 545, 706, 897 | 8 | 15,923 | recoverable; four catalogue rows fix it (finding **#0219**) |
  | redundant anthologies — WTC I, 3-part Sinfonias | 2 | 53,874 | refused by E4; every constituent work is already encoded individually |
  | Anna Magdalena Notebook, collection prefix defeated the matcher | 8 | 6,780 | filename parsing; 53 of that collection's 70 files encode fine |
  | not Bach — J. C. Bach sonatas, Op. 16/17, Handel, Beethoven Op. 129 | ~32 | 109,239 | POP D1 — captured under their own catalogue when one exists; held out until then |

- **O3 — CLOSED 2026-07-31.** The MIDI file entity is **`tFile`**, and `tSource` is retired.
  The original reason (freeing "source" for the catalogue's manuscript versions) died with
  E12; three grounds replaced it. E12 puts the reading label *on the file*, so the word is
  wanted as an attribute — `tFile.source = 'altnickol'` reads, `tSource.source` does not.
  In Bach scholarship a *source* is a manuscript or a print, not a MIDI file somebody
  sequenced in 1997, and `vocabulary.md` does not protect the word (its three hits are two
  "source of truth" and the `material-source` axis). And the churn is negligible: real usage
  is 39 occurrences, all inside `src/corpus/tools/canonical/`, which this rework rewrites
  wholesale — the 47-file first count was substring noise from `SubjectSource`,
  `subject_source` and `MinedSubjectSource`, which is itself the argument that `tSource` is
  not a searchable name.

- **O4 — CLOSED 2026-07-31.** See **E13**. The premise was wrong: metre, key and tempo are
  not one question and they are not file facts.

- **O5 — CLOSED 2026-07-31.** See **E15**: catalogue → track name → filename. Measuring it
  also exposed that E2's first form keyed `ordinal` to the file rather than the work, which
  E2 now corrects.

---

**All five open items are closed.** What remains before this can be built is not a list of
questions but the work itself: the loader rewrite, the certify gates named in §4 (E4's
rejection rule, E5's actuator re-read, E13's numerator-1 filter), and the doc-drift register
in §6. Findings **#0219** (four missing catalogue works) and **#0220** (numerator-1 metres)
are independent of the rebuild and can land first.

---

## 6. Doc-drift register

Changes ENT forces elsewhere, to be made in the same commit as the implementation:

| document | what must change |
|---|---|
| SPEC §2 "The four identities" | rewritten: five entities, `tMovement` keyed `file + ordinal`, `tEncoding` removed. The BWV825 example that motivated `tEncoding` now resolves as two files. |
| SPEC §4 "Track is an actuator" | **the reasoning stands and is reinforced** — actuator is given, voice is an inference, and the corpus still makes no inference. What changes is that the actuator becomes a *row* and `(track, channel)` stops being stored. §4a (why the voice surface was removed) is untouched. |
| SPEC §7 "Schema" | replaced by §2 here. |
| SPEC §8 "The loader" | gains §3 here — the merged pass, the elision and the three rescues. |
| SPEC §8 phase table | **rewritten.** Phases 0, 1 and 2 are one per-file pass (E17), so the table no longer describes the build. The numbering keeps its gaps: a phase number is an identity, not a position. |
| POP §1a "26 colliding keys, first row wins" | retired — the catalogue is one record per key and its parser refuses a repeat (E1). |
| SPEC §10 "Invariants" | E4 becomes a certify gate; the actuator-count re-read check is new. |
| POP D2 (family work) | **retired.** It existed to represent a BWV number whose catalogue rows are all versions; E1 + E12 remove the problem. |
| POP §1a "first row wins" | retired with D2. |
| `CLAUDE.md` "Musical Analysis" | the half-open tick-window read instruction goes; the read becomes `tNote JOIN tActuator JOIN tMovement`. |
| finding #0217 | closed by E2 — the fusion that caused it has no place in the model. |
| finding #0218 | closed by E11 — no standing catalogue join remains. |
