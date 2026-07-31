# Canonical Corpus — Entity Model (rework)

*Operator-driven rework of the corpus schema, 2026-07-30. It starts from the world
entities rather than from the tables that exist, and it reverses one load-bearing ruling
of `canonical_corpus_spec.md` §2. Every rule below cites the measurement that grounds it;
measurements are live queries against `corpus/canonical.db` on the date above, not
estimates. Nothing here is implemented — `canonical.db` is under an operator rebuild hold.*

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
tWork              (ID, catalog → tCatalog, catalog_number, title)
                                                    UNIQUE (catalog, catalog_number)
tCatalog           (catalog PK, composer → tComposer)
tComposer          (ID, name)

tFile              (ID, path UNIQUE, work → tWork, sha256, ppq, midi_format, imported)
tMovement          (ID, file → tFile, ordinal, title)      UNIQUE (file, ordinal)
tActuator          (ID, movement → tMovement, ordinal)     UNIQUE (movement, ordinal)
tNote              (ID, actuator → tActuator, midiNote, velocity,
                    onset_tick, release_tick, Offset, Duration, bar, beat, durationDoubt)

tInstrument        (ID, name)
tActuatorInstrument(actuator PK → tActuator, instrument → tInstrument)
```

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

---

## 3. The loader's contract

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

- **E3** — the chain is `note → actuator → movement → file → work`. `tNote` carries **no**
  movement foreign key; "a note belongs to a single movement" becomes structural rather
  than asserted. Measured: every note in an encoded file already falls in exactly one
  window — 0 in two, 0 in none — so the constraint costs nothing to adopt.

- **E4** — a file holds movements of **exactly one work**. Measured true: 0 of 1595 encoded
  files span more than one work. Enforced as a foreign key *and* a certify invariant, since
  an anthology file would break it and nothing in the model prevents one arriving.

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

- **E8** — **an instrument change starts a new actuator.** The instrument therefore stays
  single-valued and needs no temporal modelling; `tNote.actuator` records which segment a
  note belongs to. Measured: 66 of 1226 movements change actuator count, and the composable
  2–4 slice moves 833 → 819. *See O1 — the tail is not benign.*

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

---

## 5. Open

- **O1 — the actuator explosion under E8.** Most of the 66 affected movements gain one or
  two actuators, but the tail runs to 20, 24, 33, 37, and **one movement reaches 111**.
  That is a file doing timbral effects with rapid program changes, and 111 "producers of
  sound" models nothing. It wants inspecting as a junk-file candidate rather than a blanket
  cap, but the loader needs an answer before it runs.

- **O2 — the 50 `unidentified` files** (185,816 notes). E10 absorbs `unsegmented`; these
  have no work, and `tFile.work` is NOT NULL. Nullable work, a placeholder work, or held
  out — undecided.

- **O3 — naming.** This document says `tFile` for the MIDI file so that "source" is free.
  If `tSource` is kept instead, the catalogue-side word must change; they cannot both be
  "source".

- **O4 — meta-events.** `tTempo`, `tTimeSignature` and `tKeySignature` hang off `tTrack`,
  which dies. They are file-level facts at ticks and belong on `tFile` — but 18 / 26 / 103
  files respectively carry them on more than one track, so the move needs a dedupe rule.

- **O5 — title precedence.** `track_name` (E-rescue) and the catalogue (E11) can both name
  a movement, and they disagree: measured over the 166 catalogue movement records added on
  2026-07-30, 7 disagreed with the DB — 4 of them #0217's mislabels, 3 benign spelling
  variants (`Corrente`/`Courante`, `Giga`/`Gigue`, a `Passagio` typo). A precedence rule is
  needed, not a merge.

---

## 6. Doc-drift register

Changes ENT forces elsewhere, to be made in the same commit as the implementation:

| document | what must change |
|---|---|
| SPEC §2 "The four identities" | rewritten: five entities, `tMovement` keyed `file + ordinal`, `tEncoding` removed. The BWV825 example that motivated `tEncoding` now resolves as two files. |
| SPEC §4 "Track is an actuator" | **the reasoning stands and is reinforced** — actuator is given, voice is an inference, and the corpus still makes no inference. What changes is that the actuator becomes a *row* and `(track, channel)` stops being stored. §4a (why the voice surface was removed) is untouched. |
| SPEC §7 "Schema" | replaced by §2 here. |
| SPEC §8 "The loader" | gains §3 here — the elision and the three rescues. |
| SPEC §10 "Invariants" | E4 becomes a certify gate; the actuator-count re-read check is new. |
| POP D2 (family work) | **retired.** It existed to represent a BWV number whose catalogue rows are all versions; E1 + E12 remove the problem. |
| POP §1a "first row wins" | retired with D2. |
| `CLAUDE.md` "Musical Analysis" | the half-open tick-window read instruction goes; the read becomes `tNote JOIN tActuator JOIN tMovement`. |
| finding #0217 | closed by E2 — the fusion that caused it has no place in the model. |
| finding #0218 | closed by E11 — no standing catalogue join remains. |
