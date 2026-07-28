# Canonical Corpus — Specification

*Design spec, settled 2026-07-28 (operator dialogue). Specifies a corpus built **from
scratch**: new schema, new loader, new metadata, complete tests. **The movement is the
fundamental unit.** Supersedes `bach_clean_spec.md` (the `bach.db` → `bach_clean.db` fork
model) and absorbs the schema design drafted earlier the same day. Corpus DBs are
gitignored (main-checkout only), so the source lives on a branch and runs against the
main-checkout `gestures/corpus/`.*

---

## 0. Why a rewrite, not a repair

The corpus is not merely dirty. Information is destroyed at import, and then a chain of
downstream "fixes" conceals that it was destroyed. Every measurement taken on 2026-07-28
had to be re-derived from the source MIDI files because no DB column could be trusted to
mean what it said.

### The loader loses data

`D:\projects\Barok\BarokV4\source\main\midireader.py`:

| defect | site |
|---|---|
| Empty tracks dropped, unrecorded | `if len(track_notes) > 0:` gates `Track.create` |
| Tempo map destroyed — 12 to 281 change points collapsed to one duration-weighted mean; outside 20–300 BPM nothing is written | `_calculate_tempo` |
| Only the FIRST time signature survives; metre changes discarded; `tTimeSignature` never written at all | `is None` guards in `_handle_meta_message` |
| `time_num`/`time_den` read from `Meta` on a `Piece` created four lines earlier, before that meta is written — so they are **always 4/4**, and every piece is quantised as 4/4 | lines 83–88 |
| `bar_beat_from_offset` documents whole notes; the call passes quarter notes, while the stored offset is `start_time/4` | line 124 |
| A repeated pitch overwrites the still-sounding one and loses it (the warning is commented out) | `active_notes[msg.note] = time_qn` |
| Zero-duration notes dropped silently; hanging notes given duration-to-end-of-track, unmarked | lines 171–172, 111–112 |
| `except Exception: pass` swallowing meta errors | line 203 |

`rawDuration` being a MIDI **gate time** rather than a notated duration — the finding that
cost the requantisation project half its premise — originates here, at `time_qn -
start_time`.

### The repair chain hides the loss

`gestures/tools/setmetadata.py` states its own purpose: *"tempo to 99, drop empty tracks —
two data-quality fixes"*, and `_update_database` rewrites `bar` and `beat`. So:

- `bach.db` reports **zero** empty tracks. The sources are 92% empty tracks (370 chunks
  across a ten-file sample, 342 with no notes). Two layers dropped them; neither recorded it.
- `bar`/`beat` match the real metre despite the 4/4 and unit defects above, because they
  were silently recomputed downstream. A predicted 4/4 fingerprint is **absent from the
  data** for exactly this reason.
- Tempo is the constant **99** — a fallback standing in for a 270-event map. Fallback is a
  sin (operator ruling); this is one, in the corpus itself.
- #0203 follows directly: the committed device-schedule grammars encode a metre `bach.db`
  no longer reports, because a downstream tool rewrote the metre with nothing recording it.

### What the rewrite must therefore guarantee

**Record, never fix.** A loader that cannot interpret something stores what it saw and a
reason. No defaulting, no averaging, no dropping. Every later judgement is a separate,
stamped, reversible layer over an immutable import.

---

## 1. Principles

1. **One database.** No fork, no second "clean" DB. "Clean" is a *named selection*, not a
   smaller copy. The fork is what let #0200 assemble a 1282-piece hybrid that would have
   certified green.
2. **Nothing is deleted.** Rows are marked and demoted, never removed. `bach_clean.db`'s
   `tMeta.delete_reason` reads `kept` on all 877 rows that carry it — the deleted rows are
   gone, so only survivors can hold an explanation. A reason on the survivor is not a
   record of the deletion.
3. **Given and derived are distinct, and derived is stamped.** Given = what the MIDI file
   says. Everything else carries a `derivation` version so staleness is *detectable*
   rather than discovered by accident.
4. **Identity is never inferred from an encoding artefact.** Measured: 223 single-track
   pieces, **0 surviving** the 2-to-4-voice rule — a 100% kill of two-part inventions and
   WTC preludes (BWV776, 777, 779, 782, 783, 786, 846) whose lines share one MIDI track.
   The criterion was right; it counted `tTrack` rows.
5. **Deduplication is selection, not deletion.** 882 rows cover 573 distinct work+movement
   keys — 309 surplus. Duplicates are represented and ranked, not searched for and removed.
6. **Every invariant is falsifiable and ships a fixture it must reject** (E007). The old
   splitter fired 5 times in 877 files and shipped, because nothing could fail.

---

## 2. The four identities

`tPiece` currently does four jobs. The catalogue proves it cannot: `bach_catalogue.md`
lists 12 `DB ids` for BWV825 (2 encodings × 6 movements) and 7 for BWV1067 (7 movements of
one encoding). One column, two meanings, indistinguishable.

| entity | what it is | identity |
|---|---|---|
| `tWork` | the catalogued composition | catalog + number + variant |
| `tMovement` | **the fundamental unit** | work + ordinal |
| `tSource` | one MIDI file, immutable | path + sha256 |
| `tEncoding` | one realisation of one movement, from one source | movement × source × window |

`tEncoding` is forced by the corpus, not chosen for elegance: without it, "the same
movement encoded twice" is unrepresentable and must be resolved by deleting one.

The term *encoding* matches `analysis/io/worksets.py`, which already says "one encoding per
index" and already implements a choosing policy (`most_tracks`, `prefer_named`). That
policy moves into the schema rather than being rewritten (A007).

A source may bundle several works; its encodings simply point at movements of different
works. A **movement** lives in exactly one source (operator ruling) — invariant 6.

---

## 3. Given versus derived

**GIVEN** — read from the file, never rewritten:

- `tNote.onset_tick`, `tNote.release_tick` — integer MIDI ticks, exactly as in the file.
- `tSource.ppq`, `tSource.midi_format`, `tSource.sha256`.
- the tempo map, the time-signature list, the key-signature list, track names, programs.

**Ticks, not whole notes.** This is a change from the earlier draft and from the current
corpus, and it follows from S0: `rawOffset` today is the *importer's arithmetic*
(`ticks/ppqn/4`), with defects 4 and 5 upstream of it. Ticks are integers, exact, and
lossless given `ppq`; the whole-note position is then a derived value anyone can recompute
and check. Encoding windows are therefore anchored on ticks (`tick_lo`, `tick_hi`), which
are given, rather than on a derived float.

`release_tick` is stored because it is what the file contains. It is a **gate time**, not a
notated duration (a notated 1/16 appears as 11/192). Duration is derived from the
inter-onset interval; the gate only tells you whether a rest follows. Never read
`release_tick - onset_tick` as notation.

**DERIVED** — recomputed, each stamped with `derivation`:

`rawOffset` (whole notes), `Offset`, `Duration`, `bar`, `beat`, `durationDoubt`,
`tNote.voice`, the `tVoice` lines themselves, movement boundaries, every quality metric, junk marks, and
the canonical selection itself.

`tNote.voice` deserves emphasis because it looks authoritative — 100% populated in the
current corpus — and is not. It is an **assignment** the build made. Since it carries the
voice-count criterion that decides membership, it needs a stamp and a recorded method, like
any other judgement.

---

## 4. Track is an actuator; voice is an inference

Operator ruling 2026-07-28: *"voice is hard to define exactly. One thing is certain:
track == actuator."*

This is the load-bearing distinction of the whole schema, and it cuts the other way from
how the earlier draft framed it. A `tTrack` is **not** merely an encoding artefact kept for
provenance. It denotes an **actuator** — the physical producer of the sound: a hand, an
organ manual, the pedalboard, an instrument, a player. That is a musical fact, it is
**given**, and it is certain.

A **voice** is a tracked line, and it is an *inference*. The two are independent in both
directions: one actuator routinely carries several voices (a hand playing three lines), and
one voice routinely moves between actuators (a line handed from right hand to left). Neither
contains the other, which is why `tNote.track` and `tNote.voice` are separate references.

Three consequences follow, and they change what the corpus promises.

**The corpus is complete and correct without voice separation.** Everything given —
actuators, notes, ticks, tempo, metre — stands on its own. `tVoice` is a derived layer that
may be partial, low-confidence, or absent for a source, and the DB is still valid. That is
why `tNote.voice` is nullable and `tVoice` carries `separation` and `confidence`: a corpus
that cannot honestly separate a line must be able to *say so* rather than assert a number.
Forcing a value is how `S`/`A`/`T`/`B` came to be 100% populated and unfalsifiable.

**Selections should prefer the certain criterion.** Actuator count is exact and free; voice
count is inferred and uncertain. Since nothing is deleted (S1), a "2-to-4-voice" selection
is a query with a confidence threshold, not a build-time filter — and where an actuator-level
fact suffices, it is the better instrument. The old rule failed not because it counted
tracks but because it counted tracks *while claiming to count voices*, and then deleted on
the result: 223 pieces, 100% of them.

**The actuator constrains the inference.** A hand has a compass (`vocabulary.md` §6: an
instrument's or actuator's fixed physical span) and cannot hold two lines arbitrarily far
apart, so separation *within* a track is physically bounded in a way separation across the
whole texture is not. That is the strongest lever available to the separation method, and
it exists only because the actuator is recorded rather than dissolved into a voice count.

## 4a. Voice: identity, not register

`vocabulary.md` §4 is explicit:

> **Voice** — a tracked line… A voice is its **role** and its pair, **not its register name.**

The current corpus labels `tNote.voice` with `S`/`A`/`T`/`B`, which is a register-name
vocabulary and contradicts the canonical dictionary. It is also insufficient once deletion
stops: **444 of 1883 pieces carry more than four tracks, up to 34.** Four letters cannot
label a cantata with four vocal parts plus strings plus continuo, two equal trebles in a
trio sonata, or a five-voice fugue.

- `tVoice` — the tracked line, one row per line per encoding, unbounded. `idx` orders by
  register for determinism and asserts nothing about role. `separation` records the method
  that inferred the line and `confidence` how well; nothing else.

### There is no role column, and the reason is the roster's own law

The obvious move is a `tVoice.role` drawn from `contrapuntal_roles.md`, whose seven primary
paths — **lead, follower, countermelody, free, walking, filler, pedal** — are exactly the
right vocabulary, citation-grounded, already consumed by the engine's function model
(#0113). It is the wrong place for them.

That roster's governing law is that **exactly one voice is the foreground figure at any
instant, and the lead hands off between voices across phrases** (P1/P2). A contrapuntal
role is therefore a property of a *voice over a span*, not of a voice. Stamping `lead` on a
line is false the moment the subject moves to another voice — which is not an edge case, it
is the thing fugal texture consists of.

So the roles arrive in the decoration layer as spans, `(voice, tick_lo, tick_hi, role,
confidence)`, using that existing roster unchanged and unduplicated (A007). The base corpus
records lines; it does not interpret them.

What *is* time-invariant about a line already has a home: the part name and instrument are
GIVEN on `tTrack` (track name, `program_change`). Continuo, ripieno and concertino are read
from there or judged in decoration — they are not a second vocabulary.

Identity stays stable when lines cross — the thing a register label cannot do without
relabelling mid-piece or lying about register. A track count is an ACTUATOR count (S4):
exact and meaningful in its own right, but never a substitute for a voice count.

`vocabulary.md`'s "strictly 2 voices, continuo the one sanctioned 3-voice texture"
constrains what Sérenda **composes**. The corpus is descriptive and must hold what Bach
wrote. The two must never be conflated — conflating them is how 223 pieces were deleted.

---

## 5. Junk

Junk is **marked, never removed** (operator ruling). `JUNK_MAX = 0.02`.

- `tNote.junk_reason` — NULL = sound; otherwise names the fault, so the criterion is
  extensible and auditable rather than a bare boolean. Founding cases: out-of-compass
  (MIDI 0, > 108), `zero_duration`, `hanging` (no note-off before end of track),
  `overlap_truncated` (a re-onset of a still-sounding pitch), `percussion` (channel 9).
- `tTrack.junk_reason` — `no_notes` for an empty chunk, `meta_only` for a conductor track.
  **This is the first move of the load**, and it is the normal case, not an exception: 342
  of 370 sampled chunks carry no notes, and the constant 37 chunks per file is a
  sequencer's fixed template, not musical structure.
- `tEncoding.is_junk` — measured, `junk_notes / notes > JUNK_MAX`.

`JUNK_MAX` is **not** the requantisation duration-doubt budget (D9), which is also 2%. A
doubtful duration is a real note read imperfectly; junk is a note that should not exist. A
movement can sit well inside one budget and blow the other.

**Junk is measured per encoding and only then reaches the movement.** If one encoding is
full of stray markers and another is clean, the movement is not junk — the clean encoding
simply wins the canonical slot, via S6. A movement is junk only when *every* encoding of it
is junk, and that is a derived report, not a stored flag, so it cannot drift out of step.

---

## 6. Canonical selection

`is_canonical` is **stored with a reason** (operator ruling), and duplicates are chosen
between by **quantising quality**.

| column | meaning | good |
|---|---|---|
| `onsets_displaced` | onsets requantisation had to move | low |
| `duration_doubt` | notes whose recovered duration is uncertain | low |
| `grid_class` | two-stage grid provenance: coarse / fine / flagged | fine |
| `gate_constant` | per-file gate shortfall (0, 1/192, 1/480) — identifies the source tool | 0 |
| `tempo_events` / `onset_dispersion` | where expression lives (see below) | map, not onsets |
| `metre_reliable` | whether the source's metre survived scrutiny | true |
| `nonbinary_durations` | dotted/tuplet values recoverable at all | > 0 |
| `is_junk` | S5 | false |

`onsets_displaced` is the sharpest single measure: **how much the encoding had to be
repaired.** The corpus needed 217,713 onsets moved, and that is not spread evenly.

**The tempo map is a quality signal, and today it is thrown away.** Every sampled source
carries 12–281 `set_tempo` events; `bach.db` keeps none. Rubato encoded as tempo changes
leaves the notated grid clean; rubato baked into onsets corrupts it — and **without the
tempo map you cannot tell which happened.** A file with 281 tempo events and exact onsets
is a well-typeset source; one with flat tempo and the same expression in its onsets is a
recorded performance, much worse for analysis, and identical if you only read the notes.

**`tMeta.timing_exactness` cannot do this job** — it is `1.000000` for 876 of 882 pieces. A
measure constant across 99.3% of the corpus cannot rank two encodings; any rule built on it
degenerates into whatever tiebreak runs next.

Selection is a declarative ordered rule table (A001, not an if-chain), each rule naming the
reason it writes: `operator` (hand-pinned, **immune to recomputation**), `quantise_quality`,
`most_voices`, `named_source`, `only_encoding`.

**The selection is itself derived and can go stale.** Improve requantisation, the metrics
move, and the winner may change — silently altering which music the corpus presents. That
is #0203 again, but affecting content. `canonical_stamp` records the version the choice was
made under; a rebuild *reports* every movement whose winner would now differ instead of
swapping it. `operator` pins are never recomputed.

---

## 7. Schema

```sql
CREATE TABLE tWork (
    ID            INTEGER PRIMARY KEY,
    catalog       TEXT    NOT NULL,            -- 'BWV'; also TWV/HWV/K/RV -- see S15
    catalog_number TEXT    NOT NULL,            -- '825', '846a', '1080'
    variant       TEXT    NOT NULL DEFAULT '', -- version suffix ('.1'/'.2'), '' if none
    title         TEXT    NOT NULL,
    work_key      TEXT,
    scoring       TEXT,
    composed      TEXT,
    catalog_row   INTEGER,                     -- provenance into bach_catalogue.md
    UNIQUE (catalog, catalog_number, variant)
);

CREATE TABLE tMovement (                       -- THE FUNDAMENTAL UNIT
    ID                  INTEGER PRIMARY KEY,
    work                INTEGER NOT NULL REFERENCES tWork(ID),
    ordinal             INTEGER NOT NULL,      -- 1-based within the work
    title               TEXT    NOT NULL DEFAULT '',
    boundary_authority  TEXT    NOT NULL,      -- filename | midi_marker | catalogue | operator
    boundary_confidence REAL    NOT NULL,      -- 0..1
    derivation          INTEGER NOT NULL,
    UNIQUE (work, ordinal)
);

CREATE TABLE tSource (
    ID          INTEGER PRIMARY KEY,
    path        TEXT    NOT NULL UNIQUE,
    sha256      TEXT    NOT NULL,
    ppq         INTEGER NOT NULL,              -- ticks per quarter note
    midi_format INTEGER NOT NULL,
    imported    TEXT    NOT NULL
);

CREATE TABLE tTrack (                          -- an ACTUATOR (S4): hand / manual /
    ID          INTEGER PRIMARY KEY,           --   pedalboard / instrument / player.
    source      INTEGER NOT NULL REFERENCES tSource(ID),
    number      INTEGER NOT NULL,              -- chunk index, 0-based, EVERY chunk
    name        TEXT    NOT NULL DEFAULT '',
    instrument  INTEGER REFERENCES tInstrument(ID),
    junk_reason TEXT,                          -- no_notes | meta_only | NULL
    UNIQUE (source, number)
);

CREATE TABLE tEncoding (
    ID                  INTEGER PRIMARY KEY,
    movement            INTEGER NOT NULL REFERENCES tMovement(ID),
    source              INTEGER NOT NULL REFERENCES tSource(ID),
    tick_lo             INTEGER NOT NULL,      -- half-open window, GIVEN units
    tick_hi             INTEGER NOT NULL,
    voices              INTEGER NOT NULL,      -- COUNT of this encoding's tVoice rows
    tracks              INTEGER NOT NULL,      -- actuator count: exact (S4)
    notes               INTEGER NOT NULL,
    junk_notes          INTEGER,
    is_junk             INTEGER NOT NULL DEFAULT 0,
    onsets_displaced    INTEGER,               -- quality vector (DERIVED)
    duration_doubt      INTEGER,
    grid_class          TEXT,
    gate_constant       TEXT,
    tempo_events        INTEGER,
    onset_dispersion    REAL,
    metre_reliable      INTEGER,
    nonbinary_durations INTEGER,
    quality_stamp       INTEGER,
    is_canonical        INTEGER NOT NULL DEFAULT 0,
    canonical_reason    TEXT,
    canonical_stamp     INTEGER,
    UNIQUE (movement, source, tick_lo)
);

CREATE TABLE tVoice (                          -- a tracked LINE, per encoding.
    ID              INTEGER PRIMARY KEY,       -- Identity ONLY -- no role column: a
    encoding        INTEGER NOT NULL REFERENCES tEncoding(ID),   -- contrapuntal role is
    idx             INTEGER NOT NULL,          -- register order, determinism only
    separation      TEXT    NOT NULL,          -- method that inferred this line
    confidence      REAL    NOT NULL,          -- 0..1
    derivation      INTEGER NOT NULL,
    UNIQUE (encoding, idx)
);                                             -- ...time-varying. See S4.

CREATE TABLE tNote (
    ID            INTEGER PRIMARY KEY,
    track         INTEGER NOT NULL REFERENCES tTrack(ID),
    voice         INTEGER REFERENCES tVoice(ID),   -- DERIVED + NULLABLE: an inference,
                                               --   independent of track in BOTH directions
    midiNote      INTEGER NOT NULL,
    channel       INTEGER NOT NULL,
    velocity      INTEGER NOT NULL,
    onset_tick    INTEGER NOT NULL,            -- GIVEN
    release_tick  INTEGER NOT NULL,            -- GIVEN: a gate time, never notation
    rawOffset     REAL,                        -- DERIVED: onset_tick / (ppq*4)
    Offset        REAL,                        -- DERIVED
    Duration      REAL,                        -- DERIVED, from the IOI
    bar           INTEGER,                     -- DERIVED
    beat          REAL,                        -- DERIVED
    durationDoubt INTEGER,                     -- DERIVED, tri-state
    junk_reason   TEXT,                        -- S5
    derivation    INTEGER NOT NULL
);

CREATE TABLE tTimeSignature (
    source INTEGER NOT NULL REFERENCES tSource(ID),
    at_tick INTEGER NOT NULL,
    num    INTEGER NOT NULL,
    den    INTEGER NOT NULL,
    PRIMARY KEY (source, at_tick)
);

CREATE TABLE tTempo (
    source           INTEGER NOT NULL REFERENCES tSource(ID),
    at_tick          INTEGER NOT NULL,
    usec_per_quarter INTEGER NOT NULL,
    PRIMARY KEY (source, at_tick)
);

CREATE TABLE tKeySignature (
    source  INTEGER NOT NULL REFERENCES tSource(ID),
    at_tick INTEGER NOT NULL,
    key     TEXT    NOT NULL,                  -- as the file spells it
    PRIMARY KEY (source, at_tick)
);

CREATE TABLE tDerivation (                     -- one row per pass that wrote derived data
    ID        INTEGER PRIMARY KEY,
    pass      TEXT NOT NULL,                   -- 'quantise' | 'voice' | 'quality' | ...
    version   TEXT NOT NULL,
    ran_at    TEXT NOT NULL,
    UNIQUE (pass, version)
);
```

`vMovement` presents the canonical encoding of each movement in piece-shaped columns — the
compatibility surface for the existing harness. Specified in S11.

---

## 8. The loader

`gestures/tools/canonical/midi_load.py`. Pure import: it writes GIVEN columns and junk
marks, and nothing else. It performs no inference, applies no default, and repairs nothing.

### Contract

1. **Every chunk becomes a `tTrack` row**, in file order, including empty ones. Empty →
   `junk_reason = 'no_notes'`; a chunk carrying only meta → `'meta_only'`.
2. **Every `note_on` with velocity > 0 becomes a `tNote` row.** No exceptions, no filters.
   Channel 9 is marked `percussion`, not skipped.
3. **Ticks are stored as read.** `onset_tick`, `release_tick`. `ppq` and `midi_format` go
   on `tSource`. No division, no unit conversion, at load.
4. **A re-onset of a still-sounding pitch closes the previous note at the new onset** and
   marks it `overlap_truncated`. It is never overwritten and lost.
5. **A note with no note-off** is closed at end-of-track and marked `hanging`.
6. **A zero-length note is kept** and marked `zero_duration`.
7. **Every `set_tempo`, `time_signature` and `key_signature` becomes a row** in its table,
   at its tick. Nothing is averaged, deduplicated, or first-wins.
8. **Errors are loud.** No bare `except`. A file that cannot be read fails the load with
   its path and the reason; it is never silently skipped.
9. **Deterministic.** The same file yields byte-identical rows. `sha256` on `tSource` makes
   that checkable.

### What the loader must NOT do

No metre defaulting, no tempo averaging, no `tempo = 99`, no dropping of empty tracks, no
quantisation, no bar/beat computation, no voice assignment, no key inference. Each is a
later stamped pass over immutable data. Every one of those, done at load, is a defect
recorded in S0.

### Phases

| phase | module | writes |
|---|---|---|
| 0 | `midi_load.py` | `tSource`, `tTrack`, `tNote` (given), `tTempo`, `tTimeSignature`, `tKeySignature` |
| 1 | `work_identify.py` | `tWork` from `bach_catalogue.md` |
| 2 | `movement_segment.py` | `tMovement`, `tEncoding` windows |
| 3 | `voice_separate.py` | `tVoice`, `tNote.voice` |
| 4 | `quantise.py` | `Offset`, `Duration`, `bar`, `beat`, `durationDoubt` |
| 5 | `encoding_quality.py` | the quality vector |
| 6 | `canonical_select.py` | `is_canonical`, `canonical_reason` |
| 7 | `canonical_certify.py` | **mandatory gate** — every invariant in S10 |

Phases 1–6 are the population design and are specified separately. Phase 0 and phase 7 are
fully specified here, because they are what make the rest checkable.

---

## 9. Metadata

Three sources, never mixed:

- **From the file** (given): ppq, format, track names, program changes, tempo map, time
  signatures, key signatures, text and copyright events.
- **From the catalogue** (`docs/Tier6_Reference/bach_catalogue.md`): BWV, variant, title,
  key, scoring, date → `tWork`. 1917 rows, of which 1783 `bach.db` pieces already map to
  487 BWV numbers. **Caveat for the population design:** only 248 rows are `movement` rows,
  and BWV825, BWV1007 and BWV1067 are each a single `work` row — the catalogue cannot
  authorise movement boundaries for the works that need splitting.
- **Derived**: everything in S3's second list, each stamped via `tDerivation`.

`tMeta` as a key-value bag is retired. Its current contents (`bwv`, `keypitch`, `keymode`,
`authkey`, `polyphony`, `timing_exactness`) become real columns on the entity they describe.
A key-value bag cannot be constrained, and `delete_reason = 'kept'` on every surviving row
is what that costs.

**No metadata may be a fix.** If a value is unknown it is NULL with a recorded reason. It is
never defaulted, averaged, or back-filled with a constant.

---

## 10. Invariants

Enforced by `canonical_certify.py`, run as the mandatory final phase. Each ships fixtures it
must reject (E007).

1. **No silent loss.** For every source, `COUNT(tNote) == ` the number of `note_on`
   messages with velocity > 0 in the file, and `COUNT(tTrack) == ` the number of chunks.
   *This is the single most valuable gate in the spec: the old loader fails it on both
   counts, and it would have caught every defect in S0.*
2. **Partition.** Encodings of one source have pairwise-disjoint tick windows, and every
   note falls inside exactly one. Their note counts sum to the source's.
3. **Selection.** Every movement having any encoding has exactly one canonical.
4. **Completeness.** Movement ordinals within a work are contiguous from 1. Every movement
   has at least one encoding — a movement exists *because* notes exist; catalogue coverage
   is a report over `tWork`, not rows with no notes.
5. **Derivation.** No derived column carries a stamp older than the current pass without
   being reported stale. No `operator` pin is overwritten by a recomputation.
6. **One source per movement.** An encoding names exactly one source.
7. **Window sanity.** `tick_lo < tick_hi`; both within the source's tick range.
8. **Voice locality.** A note's `tVoice` belongs to the encoding whose window contains it.
9. **Junk.** `is_junk` agrees with `junk_notes / notes > JUNK_MAX`; a movement reported junk
   has every encoding flagged.
10. **Determinism.** Re-loading a source with unchanged `sha256` produces identical rows.

---

## 11. Tests

`gestures/tests/`, pytest, `check_` functions and `Check*` classes (pytest.ini). A validator
that has never failed proves nothing, so every gate ships a fixture it must reject.

### Loader unit tests — synthetic MIDI written in-test with `mido`

One fixture per S8 clause, each constructed to fail against the *old* loader:

| fixture | must produce | old loader gives |
|---|---|---|
| a 37-chunk file, 3 sounding | 37 `tTrack` rows, 34 marked | 3 rows |
| a conductor track with 270 `set_tempo` | 270 `tTempo` rows | one averaged meta value |
| two `time_signature` events | 2 `tTimeSignature` rows | 1 |
| a re-onset of a sounding pitch | 2 notes, first `overlap_truncated` | 1 note, first lost |
| a note with no note-off | 1 note, `hanging` | 1 note, unmarked |
| a zero-length note | 1 note, `zero_duration` | 0 notes |
| a channel-9 note | 1 note, `percussion` | 0 notes |
| `ppq` of 96, 480, 960 | ticks stored unchanged | float division, ppq lost |
| a piece in 3/8 | no bar/beat written at all | bars computed as 4/4 |

### Round-trip and determinism

- **Tick-exact recovery** — every `note_on` in a synthetic file has a row whose
  `onset_tick` equals the message's absolute tick.
- **Byte-identical re-load** — loading twice gives identical rows, including ids.
- **Real-corpus no-silent-loss** — over a sample of real files, invariant 1 holds. Run
  against `bwv0846_01.mid` it must report 37 tracks and 549 notes.

### Invariant reject fixtures

One per S10 gate: overlapping windows, a note outside every window, two canonicals on one
movement, a gap in movement ordinals, a stale derivation stamp, an operator pin overwritten
by recomputation, a voice belonging to a foreign encoding, `is_junk` disagreeing with its
ratio.

### Property tests

- Every derived column is a pure function of given columns plus a stated stamp: wipe the
  derived columns, re-run the pass, get the same values.
- Junk marks never change note counts — marking is not filtering.

---

## 12. Retirement of the existing corpora

Operator ruling 2026-07-28: **retire both; keep `bach.db` read-only for provenance.** The
new corpus is **`gestures/corpus/canonical.db`** (operator, same date) — a name that
collides with neither, since reusing `bach_clean.db` over a new schema would be the
identity shim of #0200 exactly. The name is composer-neutral because §7 is: `tWork.catalog`
takes `BWV` but equally `TWV`, `HWV`, `K`, `RV`, so the *content* is Bach-only while the
schema is not.

- **`bach_clean.db` is retired outright.** It is a derived artefact of a model this spec
  replaces, and it is the fork whose existence caused #0200. Everything built on it goes
  with it: the whole T1–T7 decoration stack, `tSection`, `tCadence`, `tCell` (26,854 cells),
  `tTheme`, `tPieceClass`, and its certify gates. None of it is migrated; all of it is
  rebuilt over the canonical corpus once the decoration re-key lands.
- **`bach.db` is kept, read-only, as provenance only.** It is the only record of what the
  corpus looked like before this rewrite, and `bach_catalogue.md`'s `DB ids` column keys to
  its `tPiece.ID` values. It is never written and never analysed from again.

**Read-only must be enforced, not intended.** Four tools currently write to it —
`setmetadata.py`, `corpus_normalise.py`, `ensure_vpiece.py`, `build_baroque.py` — and
`setmetadata` is precisely the tool whose silent rewriting of `bar`, `beat` and `tempo`
produced #0203. Retirement therefore means: those tools are retired or refuse `bach.db`,
and `canonical_certify.py` asserts that no tool in the tree opens it read-write. A
convention that "we don't write to it any more" is exactly the assurance that already
failed.

### The transitional freeze

Retiring `bach.db` for analysis has a consequence #0201 does not currently state. Every
mined artefact — the device grammar, the gesture vocabulary, the head gestures, the mined
subjects, `analysis/runs`, and the 3,766 `.note` files under `samples/` — is derived from
it. Those artefacts cannot be regenerated until the canonical corpus exists, and they must
not be regenerated from a retired source in the meantime.

So they are **frozen**: usable as they stand, not re-derivable, and regenerated from the
canonical corpus as the last step. #0201's steps 1 and 4 are blocked on this spec rather
than on the operator, and should be re-dispositioned accordingly. Its steps 2 and 3
(`--db` on the device/grammar tools, `5fb02c5`) survive unharmed and are in fact what makes
the eventual repoint a flag change rather than an identity shim.

## 13. Migration and compatibility

- **`vMovement`** is the compatibility surface: the canonical encoding of each movement in
  piece-shaped columns. Every existing consumer reads `vPiece`; this view is load-bearing
  and needs its own design.
- **Ids do not survive.** Movement ids are new. Every explicit-id workset and every
  discovery JSON re-keys to movements. The id portability measured on 2026-07-28 (877
  shared ids, 877 identical `sourceFile`) does **not** carry over, and #0201's remaining
  steps must be re-read in that light.
- **The decoration stack re-keys to movement** — `tSection`, `tCadence`, `tTheme`,
  `tPieceClass`, `features.py`, `form_digest`. This is most of the downstream work and it
  retires #0192 by construction. Deferred by operator ruling: *"decoration comes later"*.
- **Rebuild cost.** T1–T7 rebuild entirely; `cells_build`'s df/idf are global aggregates
  and cannot be built partially.

---

## 14. Accepted limitations

- **Written-out repeats are not modelled** (operator ruling: too hard). Two consequences
  must be respected rather than rediscovered: no duplicate comparison may key on note count
  or duration, and an encoding with a written-out repeat must not read as *richer* in the
  quality vector.
- **A movement shared between two works** is not representable. The catalogue has real
  cases — `846/1` is listed both as WTC I No. 1 movement 1 and as Notebook A. M. Bach
  No. 29, with the same DB ids. `tMovement.work` is single-valued, so one parent wins and
  the other relationship is lost. Flagged, not solved.
- **Movement boundaries have no authority** for the works that need splitting (S9). The
  population design must infer them from filenames and MIDI markers, which is exactly why
  `boundary_authority` and `boundary_confidence` are NOT NULL — without them the first run
  launders guesses as facts.

---

## 15. Open

- `vMovement` column list.
- The voice-**separation** method, and how it earns its `confidence`. The vocabulary
  question is closed (S4): there is no role column.
