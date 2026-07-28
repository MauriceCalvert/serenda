# Canonical Corpus — Specification

*Design spec, settled 2026-07-28 (operator dialogue). Specifies a corpus built **from
scratch**: new schema, new loader, new metadata, complete tests. **The movement is the
fundamental unit.** Replaces the `bach.db` → `bach_clean.db` fork model, whose spec, build and corpus were
deleted the same day. Corpus DBs are
gitignored (main-checkout only), so the source lives on a branch and runs against the
main-checkout `gestures/corpus/`.*

*Revised 2026-07-28 (adversarial spec review; 19 confirmed/partial defects fixed in place):
`tEvent` + per-chunk meta keys, (channel, pitch) note identity, velocity-0 / orphan-note-off /
SMPTE clauses, the junk vs release-doubt split, invariants 2/4/6/9 restated falsifiably, and
the §13 consumer reality. The three decisions the review made on the operator's behalf
are flagged inline; all three were **confirmed by the operator the same day**.*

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
- #0204 follows directly: the committed device-schedule grammars encode a metre `bach.db`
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
works. An **encoding** derives wholly from one source and is never assembled across files
(operator ruling 2026-07-28, restated by the review: the ruling's recorded wording — "a
movement lives in exactly one source" — is contradicted by this section's own BWV825
example, whose movements each live in *two* sources; the certain, schema-enforced fact is
per-encoding. Restatement confirmed by the operator, 2026-07-28). A movement may be
encoded in several sources; the duplicates are separate encodings, ranked by S6.

---

## 3. Given versus derived

**GIVEN** — read from the file, never rewritten:

- `tNote.onset_tick`, `tNote.release_tick` — integer MIDI ticks, exactly as in the file
  (`onset_tick` always; `release_tick` is loader-synthesized for a truncated or hanging
  note, and `release_doubt` names exactly those rows).
- `tSource.ppq`, `tSource.midi_format`, `tSource.sha256`.
- the tempo map, the time-signature list, the key-signature list, track names.
- every other file event — markers, text, lyrics, copyright notices, cue points,
  instrument names, program changes, control changes (sustain CC64 included), pitch
  bends, aftertouch, sysex, orphan note-offs — as `tEvent` rows (§7; the kind roster is
  OPEN, so no message type can fall between the named kinds). Movement boundaries
  claim `midi_marker` authority (§14), so the markers they are read from must live in the
  DB: a derived column is a pure function of *given columns* (§11), never of a re-opened
  file.

**Ticks, not whole notes.** This is a change from the earlier draft and from the current
corpus, and it follows from S0: `rawOffset` today is the *importer's arithmetic*
(`ticks/ppqn/4`), with defects 4 and 5 upstream of it. Ticks are integers, exact, and
lossless given `ppq`; the whole-note position is then a derived value anyone can recompute
and check. Encoding windows are therefore anchored on ticks (`tick_lo`, `tick_hi`), which
are given, rather than on a derived float.

`release_tick` is stored because it is what the file contains. It is a **gate time**, not a
notated duration (a notated 1/16 appears as 11/192). Duration is derived from the
inter-onset interval; the gate only tells you whether a rest follows. Never read
`release_tick - onset_tick` as notation. The **final note of a line has no successor IOI**;
its duration rule belongs to the quantise-pass design and is an open item (§15) — it must
be stated there, not improvised at implementation time.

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
**given**, and it is certain — *for a chunk that sounds*. Two bounds on the certainty,
recorded rather than assumed: a junk chunk (`no_notes` / `meta_only`, §5) denotes no
actuator at all — §5's own data says 342 of 370 sampled chunks are sequencer-template
padding; and in a **format-0** file the single chunk multiplexes every channel, so there
the actuator lives at the *channel*, which `tNote.channel` preserves. An actuator count is
therefore the count of **sounding** tracks for a format-1 source and a channel count for
format-0 — never a raw chunk count.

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

What *is* time-invariant about a line already has a home: the part name is GIVEN on
`tTrack` (track name); program changes are GIVEN rows in `tEvent` — a track may change
program mid-file, so a single instrument column would be a first-wins fix (S0) and does not
exist. Continuo, ripieno and concertino are read from there or judged in decoration — they
are not a second vocabulary.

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
  extensible and auditable rather than a bare boolean. Founding cases: `out_of_range`
  (MIDI 0 or > 108 — a fixed absurdity window, deliberately **not** the per-actuator
  *compass* of `vocabulary.md` §6; a compass check needs an instrument and is a
  decoration-layer judgement), `zero_duration`, `percussion` (channel 9, the GM drum
  channel — caveat: a source encoding real timpani on channel 9 will mark real music,
  which the reason string keeps auditable and reversible; confirmed by the operator,
  2026-07-28).
- **A note read imperfectly is NOT junk.** `overlap_truncated` (a same-channel re-onset
  closed it early) and `hanging` (no note-off before its chunk ended) live in
  `tNote.release_doubt`, not `junk_reason`: the note is real music whose *gate* is
  unreliable — pervasive in performance-derived MIDI (legato repeated notes) — and it must
  never count a movement toward junk. Junk is a note that should not sound; release-doubt
  is a note read imperfectly. This is the same distinction as `JUNK_MAX` vs the
  duration-doubt budget below, applied one layer down.
- `tTrack.junk_reason` — `no_notes` for an empty chunk, `meta_only` for a conductor track.
  **This is the first move of the load**, and it is the normal case, not an exception: 342
  of 370 sampled chunks carry no notes, and the constant 37 chunks per file is a
  sequencer's fixed template, not musical structure.
- `tEncoding.is_junk` — measured, `junk_notes / notes > JUNK_MAX`, where `junk_notes`
  counts `junk_reason` marks only; `release_doubt` never counts (gate: S10.9).

`JUNK_MAX` is **not** the requantisation project's duration-doubt budget (its "D9"; that
spec is retired with the fork model, the budget survives in the quantise pass), which is
also 2%. A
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
| `gate_constant` | per-**source** gate REGIME, not a magnitude (operator ruling D6): NULL nothing measured, **-1 irregular** (no stable per-source constant -- a negative modal shortfall, a non-unit fraction, or a mode covering under half the pairs; measured 271 of 1,884 sources), 0 no shortfall, else the modal shortfall's whole-note **denominator** -- 192 and 480 are the founding classes and a real 1920 class exists. Identifies the source tool; stored per encoding, so all encodings of one source must agree (gate: S10.6). An irregular source additionally forces every gate-consulting duration branch to `durationDoubt = 1`. | 0 |
| `tempo_events` / `onset_dispersion` | where expression lives (see below) | map, not onsets |
| `metre_reliable` | whether the source's metre survived scrutiny | true |
| `nonbinary_durations` | dotted/tuplet values recoverable at all | *report only — never ranked*: a movement legitimately written in even values has 0, and ranking on it would prefer the wrong encoding of simple movements |
| `is_junk` | S5 | false |

`onset_dispersion` is the standard deviation, in whole notes, of each onset's distance to
the recovered grid — defined here so the ranking rule has a unit, not a vibe.
`tempo_events` alone is heuristic (a mapped file can *also* carry baked-in onset rubato);
it is read together with `onset_dispersion`, which is the decisive half of the pair.

`onsets_displaced` is the sharpest single measure: **how much the encoding would have
to be repaired.** *(Gloss corrected 2026-07-28, population design §4a: the earlier
"217,713 onsets moved" figure was the raw corpus's dotted-note duration-damage count;
the requantisation build actually moved 713,691 onsets — float-noise repairs of the
old importer's arithmetic. Over integer ticks that repair class cannot exist, so the
column counts onsets fitting no recovered grid.)*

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
`most_voices`, `named_source`, `only_encoding`, `path_order` (the deterministic terminus —
(source path, tick_lo) ascending, so no selection can tie; it writes its OWN reason
rather than borrowing `quantise_quality`, which would tell a consumer that quality
decided a tie quality did not break -- operator ruling D5, confirmed 2026-07-28).
The table is **data** (A003): it lives at
`gestures/tools/canonical/selection_rules.yaml`, versioned and reviewable;
`canonical_select.py` executes it and hard-codes no rule. No rule may key on note count or
duration (§14: written-out repeats must not read as richer).

**The selection is itself derived and can go stale.** Improve requantisation, the metrics
move, and the winner may change — silently altering which music the corpus presents. That
is #0204 again, but affecting content. `canonical_stamp` records the version the choice was
made under; a rebuild *reports* every movement whose winner would now differ instead of
swapping it. `operator` pins are never recomputed.

---

## 7. Schema

```sql
CREATE TABLE tWork (
    ID            INTEGER PRIMARY KEY,
    catalog       TEXT    NOT NULL,            -- 'BWV'; also TWV/HWV/K/RV -- see S12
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
    ordinal             INTEGER NOT NULL,      -- catalogue position under the boundary
    title               TEXT    NOT NULL DEFAULT '',   --   authority: IDENTITY, not
    boundary_authority  TEXT    NOT NULL,      --   sequence -- gaps legal (S10.4).
    boundary_confidence REAL    NOT NULL,      -- 0..1    filename | midi_marker |
    derivation          INTEGER NOT NULL REFERENCES tDerivation(ID),  -- catalogue | operator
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

CREATE TABLE tTrack (                          -- an ACTUATOR when it sounds (S4):
    ID          INTEGER PRIMARY KEY,           --   hand / manual / pedalboard /
    source      INTEGER NOT NULL REFERENCES tSource(ID),     -- instrument / player.
    number      INTEGER NOT NULL,              -- chunk index, 0-based, EVERY chunk
    name        TEXT    NOT NULL DEFAULT '',   -- programs live in tEvent: a track can
    junk_reason TEXT,                          --   change program mid-file, and a single
    derivation  INTEGER NOT NULL REFERENCES tDerivation(ID),  -- instrument column
    UNIQUE (source, number)                    --   would be first-wins.
);                                             -- junk_reason (no_notes | meta_only |
                                               --   NULL) is a load JUDGEMENT and so
                                               --   carries a stamp (principle 3)

CREATE TABLE tEncoding (
    ID                  INTEGER PRIMARY KEY,
    movement            INTEGER NOT NULL REFERENCES tMovement(ID),
    source              INTEGER NOT NULL REFERENCES tSource(ID),
    tick_lo             INTEGER NOT NULL,      -- half-open window, GIVEN units
    tick_hi             INTEGER NOT NULL,
    voices              INTEGER,               -- COUNT of this encoding's tVoice rows;
    tracks              INTEGER NOT NULL,      --   NULL until voice_separate ran (S4) --
    notes               INTEGER NOT NULL,      --   a NOT NULL here would force a number
    junk_notes          INTEGER,               --   where honesty needs "unknown".
    is_junk             INTEGER NOT NULL DEFAULT 0,  -- tracks: SOUNDING tracks in the
    onsets_displaced    INTEGER,               --   window (junk chunks excluded); the
    duration_doubt      INTEGER,               --   actuator count for format-1 (S4)
    grid_class          TEXT,
    gate_constant       INTEGER,               -- gate-shortfall denominator: 0 = none,
    tempo_events        INTEGER,               --   192, 480 (shortfall = 1/den, S6);
                                               --   -1 = irregular, no stable constant
                                               --   (population design, confirmed 2026-07-28)
    onset_dispersion    REAL,                  --   per-source fact, must agree across
    metre_reliable      INTEGER,               --   the source's encodings (S10.6)
    nonbinary_durations INTEGER,
    quality_stamp       INTEGER REFERENCES tDerivation(ID),
    is_canonical        INTEGER NOT NULL DEFAULT 0,
    canonical_reason    TEXT,
    canonical_stamp     INTEGER REFERENCES tDerivation(ID),
    UNIQUE (movement, source, tick_lo),
    CHECK (is_canonical = 0 OR canonical_reason IS NOT NULL)  -- "stored with a reason"
);                                             --   is a constraint, not a hope

CREATE TABLE tVoice (                          -- a tracked LINE, per encoding.
    ID              INTEGER PRIMARY KEY,       -- Identity ONLY -- no role column: a
    encoding        INTEGER NOT NULL REFERENCES tEncoding(ID),   -- contrapuntal role is
    idx             INTEGER NOT NULL,          -- register order, determinism only
    separation      TEXT    NOT NULL,          -- method that inferred this line
    confidence      REAL    NOT NULL,          -- 0..1
    derivation      INTEGER NOT NULL REFERENCES tDerivation(ID),
    UNIQUE (encoding, idx)
);                                             -- ...time-varying. See S4.

CREATE TABLE tNote (
    ID            INTEGER PRIMARY KEY,
    track         INTEGER NOT NULL REFERENCES tTrack(ID),
    voice         INTEGER REFERENCES tVoice(ID),   -- DERIVED + NULLABLE: an inference,
                                               --   independent of track in BOTH directions
    midiNote      INTEGER NOT NULL,            -- note identity at load is
    channel       INTEGER NOT NULL,            --   (channel, midiNote), never pitch
    velocity      INTEGER NOT NULL,            --   alone (S8.4)
    onset_tick    INTEGER NOT NULL,            -- GIVEN
    release_tick  INTEGER NOT NULL,            -- GIVEN: a gate time, never notation
    rawOffset     REAL,                        -- DERIVED: onset_tick / (ppq*4)
    Offset        REAL,                        -- DERIVED
    Duration      REAL,                        -- DERIVED, from the IOI
    bar           INTEGER,                     -- DERIVED
    beat          REAL,                        -- DERIVED
    durationDoubt INTEGER,                     -- DERIVED: NULL = not yet judged,
                                               --   0 = exact, 1 = doubtful -- the NULL
                                               --   state is NAMED (#0203)
    junk_reason   TEXT,                        -- S5: should not sound
    release_doubt TEXT,                        -- S5: overlap_truncated | hanging | NULL
                                               --   -- real note, unreliable gate
    derivation    INTEGER NOT NULL REFERENCES tDerivation(ID),
                                               -- the LOAD stamp: junk_reason /
                                               --   release_doubt / given columns
    voice_stamp   INTEGER REFERENCES tDerivation(ID),
                                               -- phase 3: voice
    quantise_stamp INTEGER REFERENCES tDerivation(ID),
                                               -- phase 4: Offset..durationDoubt.
                                               -- One stamp PER WRITING PASS: a single
                                               --   stamp cannot record three passes,
                                               --   and inv 5 is per column-group
    CHECK (junk_reason IS NULL OR release_doubt IS NULL)
);                                             -- junk = should not sound; doubt = real
                                               --   note read imperfectly. Never both
                                               --   (S5, S8.6)

-- The three metre/tempo/key tables are keyed (track, seq): WHICH chunk carried the
-- event is given, and seq preserves file order. seq is the event's 0-based position in
-- its chunk's FULL event stream -- ONE shared index space across tTimeSignature /
-- tTempo / tKeySignature / tEvent, so per-table values are sparse and global file
-- order is reconstructible by sorting on seq (two conforming loaders must store
-- identical seq values; a per-table counter would not be spec-defined).
-- A (source, at_tick) key cannot hold the data: measured over the 1,884 source files,
-- 752 (40%) carry same-tick set_tempo events with CONFLICTING values, and multi-track
-- exports routinely repeat tick-0 metre per track. Nothing is deduplicated (S8.7);
-- the EFFECTIVE value at a tick (MIDI semantics: last in file order wins) is a derived
-- reading over rows that preserve everything.

CREATE TABLE tTimeSignature (
    track   INTEGER NOT NULL REFERENCES tTrack(ID),
    seq     INTEGER NOT NULL,                  -- event index within its chunk
    at_tick INTEGER NOT NULL,
    num     INTEGER NOT NULL,
    den     INTEGER NOT NULL,
    PRIMARY KEY (track, seq)
);

CREATE TABLE tTempo (
    track            INTEGER NOT NULL REFERENCES tTrack(ID),
    seq              INTEGER NOT NULL,
    at_tick          INTEGER NOT NULL,
    usec_per_quarter INTEGER NOT NULL,
    PRIMARY KEY (track, seq)
);

CREATE TABLE tKeySignature (
    track   INTEGER NOT NULL REFERENCES tTrack(ID),
    seq     INTEGER NOT NULL,
    at_tick INTEGER NOT NULL,
    key     TEXT    NOT NULL,                  -- as the file spells it
    PRIMARY KEY (track, seq)
);

CREATE TABLE tEvent (                          -- EVERY remaining file event, GIVEN
    track   INTEGER NOT NULL REFERENCES tTrack(ID),
    seq     INTEGER NOT NULL,                  -- shared chunk index space (above)
    at_tick INTEGER NOT NULL,
    kind    TEXT    NOT NULL,                  -- founding kinds: marker | text | lyric |
    channel INTEGER,                           --   copyright | cue | instrument_name |
    num     INTEGER,                           --   program_change | orphan_note_off |
    num2    INTEGER,                           --   control_change | pitch_bend |
    text    TEXT,                              --   channel_pressure | poly_pressure |
    PRIMARY KEY (track, seq)                   --   sysex | sequencer_specific | ...
);
-- The kind roster is OPEN, not closed: a message type not named above still gets a row
-- under its SMF name -- "every event has a row" admits no unlisted-type escape.
-- Payloads: channel for channel-voice events (NULL for meta); num/num2 for numeric
-- payloads (program; controller/value for control_change -- CC64 sustain bears directly
-- on gate-time reading; bend value; pressure); text for text payloads and, hex-encoded,
-- for sysex/sequencer_specific blobs. Markers are the midi_marker boundary authority
-- (S14) -- they MUST be in the DB.

CREATE TABLE tDerivation (                     -- one row per pass that wrote derived data
    ID        INTEGER PRIMARY KEY,
    pass      TEXT NOT NULL,                   -- 'load' | 'quantise' | 'voice' |
    version   TEXT NOT NULL,                   --   'quality' | ... -- phase 0 mints
    ran_at    TEXT NOT NULL,                   --   'load' so junk marks are stamped
    UNIQUE (pass, version)
);
```

`vMovement` presents the canonical encoding of each movement in piece-shaped columns —
the header/membership surface consumers **repoint to**: `worksets.py` and
`device_bars.py` read the poisoned name `vPiece` today and are rewritten to `vMovement`
(S13); it is a landing pad, not transparent compatibility. Specified in S13.

---

## 8. The loader

`gestures/tools/canonical/midi_load.py`. Pure import: it writes GIVEN columns and junk
marks, and nothing else. It performs no inference, applies no default, and repairs nothing.

### Contract

1. **Every chunk becomes a `tTrack` row**, in file order, including empty ones. Empty →
   `junk_reason = 'no_notes'`; a chunk carrying only meta → `'meta_only'`.
2. **Every `note_on` with velocity > 0 becomes a `tNote` row.** No exceptions, no filters.
   Channel 9 is marked `percussion`, not skipped. **A `note_on` with velocity 0 is a
   `note_off`** (the running-status convention most encoders use exclusively): it closes
   the sounding (channel, pitch) *of its own chunk* (clause 4's state) and creates no
   row. A contract that omitted this would read a v=0-terminated file as all re-onsets
   and junk-mark the entire encoding.
3. **Ticks are stored as read.** `onset_tick`, `release_tick`. `ppq` and `midi_format` go
   on `tSource`. No division, no unit conversion, at load. **SMPTE division is rejected
   loudly** (path + reason): its ticks are frame-based, `ppq` does not exist, and storing
   a frame rate as `ppq` would silently wreck every derived position for the source.
4. **Note identity is `(channel, midiNote)`, never pitch alone — and sounding-note
   state is PER CHUNK**, so the full identity is (chunk, channel, pitch); chunks never
   share state at load. (SMF *playback* merges chunks onto global channel state, but
   load is not playback: two chunks that both use channel 0 — routine in lazy exports —
   must not truncate each other's unisons, and clause 5's per-chunk bound already
   presumes per-chunk pairing. Without this sentence two conforming loaders would mark
   different notes.) A re-onset of a still-sounding (channel, pitch) closes the previous
   note at the new onset and marks it `release_doubt = 'overlap_truncated'`; it is never
   overwritten and lost. A same-pitch unison on *another channel* of the same chunk is
   an independent note — measured over the source corpus, pitch-only keying would fire
   21,832 FALSE truncations (Brandenburgs, Orchestral Suites: doubled tutti unisons)
   against 18,022 genuine same-channel re-onsets.
5. **A note with no note-off** is closed at the end of **its own chunk** (format-1 chunks
   end at different ticks; the note's chunk is its only given bound) and marked
   `release_doubt = 'hanging'`. The chunk's end is its `end_of_track` event's absolute
   tick; a chunk lacking `end_of_track` (tolerated by readers) uses its last event's
   tick. The synthesized release is why the row carries `release_doubt` (§3's
   release_tick caveat).
6. **A zero-length note the FILE gives** (its note-off at its own onset tick) **is
   kept** and marked `zero_duration`. A zero length the *loader synthesizes* — a
   same-tick truncation under clause 4, or a chunk-end closure under clause 5 — is
   `release_doubt` only, never `zero_duration`: junk and release-doubt are mutually
   exclusive (schema CHECK), because a real note read imperfectly must not count toward
   `JUNK_MAX` (S5).
7. **Every `set_tempo`, `time_signature` and `key_signature` becomes a row** in its table,
   keyed (track, seq) so same-tick events — including *conflicting* ones, present in 40%
   of the source files — are all held in file order. Every other event — text-class,
   program change, control change, pitch bend, aftertouch, sysex: the OPEN kind roster
   of §7 — becomes a `tEvent` row. Nothing is averaged, deduplicated, or first-wins.
8. **An orphan `note_off`** (including velocity-0 `note_on`) for a (channel, pitch) not
   sounding *in its own chunk* (clause 4's state) becomes a `tEvent` row
   (`orphan_note_off`, `num` = pitch). Not fatal, not dropped: it is in the file, so it
   is in the DB. (The event is given; the *orphan* classification is a mechanical fact
   of the per-chunk state, stamped like every load judgement.)
9. **Errors are loud.** No bare `except`. A file that cannot be read fails the load with
   its path and the reason; it is never silently skipped.
10. **Deterministic.** The same file yields byte-identical rows. `sha256` on `tSource`
    makes that checkable.

### What the loader must NOT do

No metre defaulting, no tempo averaging, no `tempo = 99`, no dropping of empty tracks, no
quantisation, no bar/beat computation, no voice assignment, no key inference. Each is a
later stamped pass over immutable data. Every one of those, done at load, is a defect
recorded in S0.

### Phases

| phase | module | writes |
|---|---|---|
| 0 | `midi_load.py` | `tSource`, `tTrack`, `tNote` (given), `tTempo`, `tTimeSignature`, `tKeySignature`, `tEvent` |
| 1 | `work_identify.py` | `tWork` from `bach_catalogue.md` |
| 2 | `movement_segment.py` | `tMovement`, `tEncoding` windows (`voices` stays NULL) |
| 3 | `voice_separate.py` | `tVoice`, `tNote.voice`, `tEncoding.voices` |
| 4 | `canonical_quantise.py` | `rawOffset`, `Offset`, `Duration`, `bar`, `beat`, `durationDoubt` |
| 5 | `encoding_quality.py` | the quality vector |
| 6 | `canonical_select.py` | `is_canonical`, `canonical_reason` (rules: `selection_rules.yaml`) |
| 7 | `canonical_certify.py` | **mandatory gate** — every invariant in S10 |

Phases 1–6 are the population design and are specified separately. Phase 0 and phase 7 are
fully specified here, because they are what make the rest checkable. A phase's module may
be a **package** when M008's 80-SLOC bound does not hold a single file — `midi_load/` with
per-clause submodules is the expected shape; the table names the entry point, not a
single-file promise.

---

## 9. Metadata

Three sources, never mixed:

- **From the file** (given): ppq, format, track names (`tTrack`), tempo map, time
  signatures, key signatures (their tables), and every other event — program changes,
  markers, text, lyrics, copyright, cues — as `tEvent` rows. Every given item has a named
  schema home; a given item without one is a spec defect, not an implementation detail.
- **From the catalogue** (`docs/Tier6_Reference/bach_catalogue.md`): BWV, variant, title,
  key, scoring, date → `tWork`. 1901 body rows (the file's own Coverage header says 1917 —
  it counts each table's header line as a section row, #0206), of which 1783 `bach.db`
  pieces already map to 487 BWV numbers. **Caveat for the population design:** only 271
  rows are `movement` rows (corrected from 248, #0205),
  and BWV825, BWV1007 and BWV1067 are each a single `work` row — the catalogue cannot
  authorise movement boundaries for the works that need splitting. *(Measured
  2026-07-28: 271 movement rows, not 248; they cover 142 works, none of the ones
  needing splitting — the caveat stands.)*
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

1. **No silent loss.** For every source: `COUNT(tNote) == ` the number of `note_on`
   messages with velocity > 0 in the file; `COUNT(tTrack) == ` the number of chunks; and
   **every other message is accounted for** — matched note-offs as `release_tick`,
   `end_of_track` as the chunk bound, and everything else as exactly one row in
   `tTempo` / `tTimeSignature` / `tKeySignature` / `tEvent` (the OPEN kind roster, §7),
   counted **per message type**, so no class — lyrics, cues, control changes, sysex —
   can be dropped silently. *This is the single most valuable gate in the spec: the old
   loader fails it on every count, and it would have caught every defect in S0.*
2. **Partition.** Encodings of one source have pairwise-disjoint tick windows, and every
   note falls inside **at most** one; an encoding's `notes` equals the count its window
   contains. Notes inside no window, and sources with no identified work (hence no
   encodings — the catalogue maps only 1783 of 1883 pieces, §9), are **legal and
   reported**: certify emits per-source unassigned-note and unidentified-source counts.
   A total-coverage gate here would force windows to be invented over interstitial noise
   and works to be invented for unidentifiable sources — data laundered to satisfy an
   invariant, the S0 sin with a green light on it.
3. **Selection.** Every movement having any non-junk encoding has exactly one canonical;
   its `canonical_reason` is non-NULL, drawn from the S6 rule names (belt: the schema
   CHECK; braces: this gate); and **the canonical is non-junk whenever the movement has
   any non-junk encoding** — S5's "the clean encoding simply wins" is a gate here, not a
   hope about the rule table's ordering.
4. **Identity of ordinals.** `tMovement.ordinal` is the movement's position under its
   `boundary_authority` (the catalogue position when authority = catalogue; the filename
   or marker number otherwise): **identity, not sequence — gaps are legal.** The corpus
   routinely holds one famous movement of a work (BWV147 exists in the sources only as
   movement 10). Contiguity is NOT gated: renumbering a lone middle movement to 1 would
   destroy the identity `work + ordinal` carries and silently re-key everything when a
   fuller source lands later. Gated instead: ordinals are ≥ 1, unique within a work
   (schema), and every movement has at least one encoding — a movement exists *because*
   notes exist; catalogue coverage and per-work gaps are a report over `tWork`, not rows
   with no notes. *(Review decision 2026-07-28 — catalogue-position ordinals; confirmed
   by the operator the same day.)*
5. **Derivation.** No derived column carries a stamp older than the current pass without
   being reported stale. No `operator` pin is overwritten by a recomputation. (`tNote`
   carries one stamp per writing pass — `derivation` = load, `voice_stamp`,
   `quantise_stamp` — so column-group staleness is decidable; a single stamp cannot
   record three passes.)
6. **Agreement.** Denormalised values agree with their referents: `tEncoding.voices`,
   where non-NULL, equals that encoding's `tVoice` row count; `gate_constant` is identical
   across all encodings of one source. *(Replaces the former "one source per movement",
   whose checkable body — "an encoding names exactly one source" — is guaranteed by the
   single FK column and could never fail: an unfailable check is not an invariant (E007).
   The per-encoding single-source fact is a design property, stated in S2.)*
7. **Window sanity.** `tick_lo < tick_hi`; both within the source's tick range.
8. **Voice locality.** A note's `tVoice` belongs to the encoding whose window contains it.
9. **Junk.** `is_junk` agrees with `junk_notes / notes > JUNK_MAX`, where `junk_notes`
   counts `junk_reason` marks only — `release_doubt` never counts (S5). *(The former
   movement clause — "a movement reported junk has every encoding flagged" — restated the
   definition of a derived report and could never fail; retired, E007.)*
10. **Determinism.** Re-loading a source with unchanged `sha256` produces identical rows.

---

## 11. Tests

`gestures/tests/`, pytest, `check_` functions and `Check*` classes (pytest.ini). A validator
that has never failed proves nothing, so every gate ships a fixture it must reject.

### Loader unit tests — synthetic MIDI written in-test with `mido`

One fixture per S8 clause. Where the old loader has a defined behaviour, the fixture is
constructed to fail against it; rows marked `—` pin NEW contract surface with no old
counterpart — they exist to falsify a wrong *new* loader, which is what E007 actually
demands:

| fixture | must produce | old loader gives |
|---|---|---|
| a 37-chunk file, 3 sounding | 37 `tTrack` rows, 34 marked | 3 rows |
| a conductor track with 270 `set_tempo` | 270 `tTempo` rows | one averaged meta value |
| two `time_signature` events | 2 `tTimeSignature` rows | 1 |
| two CONFLICTING `set_tempo` at one tick | 2 rows, file order via `seq` | one value, other lost |
| a marker event | 1 `tEvent` row (`marker`) | dropped |
| a lyric, cue, copyright and instrument_name event | 4 `tEvent` rows | dropped |
| a CC64 + pitch-bend pair | 2 `tEvent` rows (`control_change` 64/value, `pitch_bend`) | dropped |
| a mid-track `program_change` pair | 2 `tEvent` rows | first-wins |
| a same-channel re-onset of a sounding pitch | 2 notes, first `release_doubt='overlap_truncated'` | 1 note, first lost |
| a cross-channel unison (same pitch, two channels, one chunk) | 2 independent notes, NO truncation | 1 note, first lost |
| a note ended by `note_on` velocity 0 | 1 note, exact `release_tick`, no marks | — |
| an orphan `note_off` | 1 `tEvent` row (`orphan_note_off`), no `tNote` row | — |
| a note with no note-off | 1 note, `release_doubt='hanging'`, closed at its own chunk's end | 1 note, unmarked |
| a zero-length note | 1 note, `zero_duration` | 0 notes |
| a same-tick same-channel re-onset pair | note 1 `release_doubt` only — NOT `zero_duration` junk | 1 note, first lost |
| a channel-9 note | 1 note, `percussion` | 0 notes |
| `ppq` of 96, 480, 960 | ticks stored unchanged | float division, ppq lost |
| an SMPTE-division header | loud rejection naming the file | frame rate stored as ppq |
| a truncated/garbage file | loud load failure naming the file | silently skipped |
| a piece in 3/8 | no bar/beat written at all | bars computed as 4/4 |

### Round-trip and determinism

- **Tick-exact recovery** — every `note_on` in a synthetic file has a row whose
  `onset_tick` equals the message's absolute tick.
- **Byte-identical re-load** — loading twice gives identical rows, including ids.
- **Real-corpus no-silent-loss** — over a sample of real files, invariant 1 holds. Run
  against `bwv0846_01.mid` it must report 37 tracks and 549 notes.

### Invariant reject fixtures

One per S10 gate: a source with a lost meta/text/CC event (inv. 1), overlapping windows
and an encoding `notes` count disagreeing with its window (inv. 2), two canonicals on
one movement, a canonical with a NULL reason, and a junk canonical beside a clean
sibling (inv. 3), a duplicate ordinal within a work and a movement with no encoding
(inv. 4), a stale derivation stamp and an operator pin overwritten by recomputation
(inv. 5), a `voices` count disagreeing with its `tVoice` rows and a `gate_constant`
differing across one source's encodings (inv. 6), an inverted window (inv. 7), a voice
belonging to a foreign encoding (inv. 8), `is_junk` disagreeing with its ratio and a
`release_doubt` note counted as junk (inv. 9), a tampered row a re-load would not
reproduce (inv. 10).

*(A note outside every window and an ordinal gap are legal-and-REPORTED states, not
violations — and the report itself is gated: an ACCEPT fixture with one unassigned note
and one unidentified source must show both non-zero counts in certify's output,
otherwise "reported" would be exactly the unfalsifiable-report pattern this revision
retired. Rejects the schema itself forbids — the duplicate ordinal, the NULL canonical
reason — are built against a constraint-stripped DB: the gate must catch them even
where the belt already holds.)*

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

**Read-only must be enforced, not intended.** The write channel was `setmetadata.py` (via
`corpus_normalise.py`) — precisely the tool whose silent rewriting of `bar`, `beat` and
`tempo` produced #0204 — plus the *sweep hazard* of `ensure_vpiece.py`, which by default
writes views into **every** `.db` in `gestures/corpus/` except its reference, and would
have injected `bach.db`'s `vPiece` into `canonical.db` on its first routine run after the
build. Enforced 2026-07-28 (review), mechanically:

- `setmetadata` / `corpus_normalise` **refuse `bach`** by name (case-insensitively);
- `ensure_vpiece` writes only DBs carrying the **legacy schema** (`tPiece` present),
  skips `bach.db` as a sweep target, **refuses it at the write site** (`ensure_db`) so a
  non-default `--reference` cannot reach it either, and opens its reference read-only —
  `canonical.db` is structurally out of reach and `bach.db` is refused outright;
- `build_baroque` asserts `bach` is not among its extraction targets, before any write;
- `build_samples` refuses the retired DB by filename — the `samples/` freeze is
  enforced at the tool, not remembered;
- `bach.db` itself is checkpointed out of WAL mode (`journal_mode=DELETE` — a killed
  process can no longer leave the #0200 stale-WAL configuration) and set
  **filesystem read-only**.

A convention that "we don't write to it any more" is exactly the assurance that already
failed; none of the above is a convention. *(The earlier draft promised
`canonical_certify.py` would assert no tool in the tree opens `bach.db` read-write — a DB
gate cannot see the tree; that clause is replaced by the tool guards above, each with a
reject test.)*

### The transitional freeze

Retiring `bach.db` for analysis has a consequence #0201 does not currently state. Every
mined artefact — the device grammar, the gesture vocabulary, the head gestures, the mined
subjects, `analysis/runs`, and the 3,751 `.note` files under `samples/` — is derived from
it. Those artefacts cannot be regenerated until the canonical corpus exists, and they must
not be regenerated from a retired source in the meantime.

So they are **frozen**: usable as they stand, not re-derivable, and regenerated from the
canonical corpus as the last step. The freeze has an explicit exit — phases 1–7 land,
certify goes green, then #0201 steps 1 and 4 run — but **no schedule**; while it holds,
the #0204-stale grammar values keep driving composition, and the spec accepts that
consciously rather than silently. #0201's steps 1 and 4 are blocked on this spec rather
than on the operator (finding updated 2026-07-28). Its steps 2 and 3 (`--db` on the
device/grammar tools, `5fb02c5`) survive as plumbing — but **not** as the earlier draft's
"flag change" claim: the membership gate's documented safety premise (id portability) dies
with the fork model (§13), so the repoint additionally requires the gate re-founded on
provenance, and `canonical.db` **must never expose a view named `vPiece`** — the name is
poisoned so any stale legacy reader or id-keyed artefact fails loudly on a missing view
instead of silently misjoining ids that overlap the old range.

## 13. Migration and compatibility

- **`vMovement` covers header and membership reads only — it cannot cover the harness's
  note reads.** Headers go through the literal name `vPiece` (`worksets.py`,
  `device_bars.py`), but every note read bypasses views entirely: `tNote JOIN tTrack ON
  n.track = t.ID WHERE t.piece = ...` ordered by `(rawOffset, -midiNote, rawDuration)`
  (`corpus_reader.py`, `build_samples.py`, `build_mini.py`, `gesture_regions.py`). The new
  schema reuses the names `tNote`/`tTrack` with different shapes, so those names cannot be
  shadowed by compatibility views: **note-reading consumers are rewritten** against the
  new schema. The header readers are a required rewrite too, not compatibility:
  `worksets.py` and `device_bars.py` repoint from the poisoned `vPiece` name to
  `vMovement` — a small SQL change each, listed here so nobody discovers it as a
  surprise crash. The committed ordering key stays exactly derivable — old `rawDuration` ≡
  `(release_tick − onset_tick) / (ppq · 4)` — so regenerated `.note` output can preserve
  the committed order. `vMovement` columns (closing the former open item): `ID`, `work`,
  `catalog`, `catalog_number`, `variant`, `work_title`, `ordinal`, `movement_title`,
  `sourceFile` (the canonical encoding's source path), `tick_lo`, `tick_hi`, `voices`,
  `tracks`, `notes`, `time_num`/`time_den` (the effective time signature at `tick_lo`),
  `tempo_usec` (effective tempo at `tick_lo`; the full map stays in `tTempo`),
  `key_sig` (file spelling at `tick_lo`), `canonical_reason`. The old `InferPitch` /
  `InferMode` / `Polyphony` are decoration-layer judgements and join in when that layer
  lands — NULL until then, never back-filled.
- **Ids do not survive.** Movement ids are new. Every explicit-id workset and every
  discovery JSON re-keys to movements. The id portability measured on 2026-07-28 (877
  shared ids, 877 identical `sourceFile`) does **not** carry over — and
  `corpus_reader.assert_pieces_present`'s docstring *relies on that portability*, so the
  gate is membership-only against `canonical.db` and must be re-founded before any
  repoint: regenerated artefacts carry a **corpus-provenance stamp** (DB path + schema
  version + `canonical_stamp`) that the gate checks alongside membership, and the
  `vPiece` name poisoning (§12) makes a stale-artefact misjoin loud in the meantime.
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
  quality vector. Concretely enforced: no `selection_rules.yaml` rule keys on `notes` (S6),
  and the vector's count columns are diagnostics, never rank keys.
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

- The voice-**separation** method, and how it earns its `confidence`. The vocabulary
  question is closed (S4): there is no role column. This is the hard open problem, and it
  gates the "2-to-4-voice" selection the corpus exists to serve — the spec's fix for the
  223-piece kill is not real until a separation method exists.
- ~~The **final-note duration rule** (no successor IOI, §3)~~ — CLOSED 2026-07-28:
  stated in `canonical_corpus_population.md` §4b (the recovered F1/F2 rule).
*(The `vMovement` column list, formerly open, is closed in §13. The three review
decisions of 2026-07-28 — the S2 encoding-level restatement of the one-source ruling,
S10.4 catalogue-position ordinals with legal gaps, and S5 percussion-as-junk — were
confirmed by the operator the same day and are recorded inline at their sites.)*
