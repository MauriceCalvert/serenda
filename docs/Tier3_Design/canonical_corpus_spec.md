# Canonical Corpus — Specification

> **SUPERSEDED IN PART BY `canonical_entity_model.md` (ENT).** ENT owns the entity
> model — what the corpus is about, what identifies each thing, and what the loader
> therefore keeps or discards — and **where ENT and this document disagree, ENT
> wins**. In particular `tEncoding`, `tTrack`, `tSource`, `tEvent`, the half-open
> tick window and all tempo are GONE; a movement belongs to its FILE (E2); load,
> identify and segment are ONE pass (E17); and the selection verdict is
> `tMovement.preferred` over the query `(work, ordinal)` (E14/E18). Read this
> document for the reasoning it still owns, never for the schema.

*Design spec, settled 2026-07-28 (operator dialogue). Specifies a corpus built **from
scratch**: new schema, new loader, new metadata, complete tests. **The movement is the
fundamental unit.** Replaces the cleaning-fork model that derived a second corpus from
`bach.db`, whose spec, build and corpus were deleted the same day. Corpus DBs are
gitignored (main-checkout only), so the source lives on a branch and runs against the
main-checkout `corpus/`.*

*Revised 2026-07-28 (adversarial spec review; 19 confirmed/partial defects fixed in place):
`tEvent` + per-chunk meta keys, (channel, pitch) note identity, velocity-0 / orphan-note-off /
SMPTE clauses, the junk vs release-doubt split, invariants 2/4/6/9 restated falsifiably, and
the §13 consumer reality. The three decisions the review made on the operator's behalf
are flagged inline; all three were **confirmed by the operator the same day**.*

---

## Ownership

This document (**SPEC**) and `canonical_corpus_population.md` (**POP**) are one design in two parts.
Neither restates the other. On any disagreement the owner below wins and the other
document is corrected in the same commit; a topic with two homes is doc drift, which is a
defect.

| topic | owner |
|---|---|
| the schema — every table, column and constraint | SPEC §7 |
| given vs derived; the tick model | SPEC §3 |
| track/voice ontology | SPEC §4, §4a |
| junk definition and `JUNK_MAX` | SPEC §5 |
| the phase list and execution order | SPEC §8 |
| phase 0 — the loader contract | SPEC §8 |
| phase 7 — invariants and certify | SPEC §10 |
| phase-0 and certify test batteries | SPEC §11 |
| retirement, migration, accepted limitations | SPEC §12–§14 |
| phases 1–6 — method, constants, per-phase reject fixtures | POP §1–§6 |
| quality-vector column *definitions* (formula, domain) | POP §5 |
| the selection *rule table*, reason roster, staleness UX | POP §6 |
| measured ground truth on the source MIDI | POP §0 |
| operator rulings D1–D11 and the D10 deviation | POP §7a |
| certify additions this population requires | POP §7 |

**Citations.** `§n` means a section of *this* document; a section of the other is written
`SPEC §n` / `POP §n`, and an invariant of SPEC §10 is `inv n`. (The former `Sn` form is
retired — it read as a third numbering scheme.)

*(`canonical_population_design.md`, the parallel design merged @98a7e6f, is **superseded**
and archived at `docs/archive/`. Its operator rulings live in POP §7a.)*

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

`src/corpus/tools/setmetadata.py` states its own purpose: *"tempo to 99, drop empty tracks —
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
2. **Nothing is deleted.** Rows are marked and demoted, never removed. The retired fork's
   `tMeta.delete_reason` read `kept` on all 877 rows that carried it — the deleted rows are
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

`tPiece` currently does four jobs. The catalogue proves it cannot: `bach_catalogue.yaml`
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
encoded in several sources; the duplicates are separate encodings, ranked by §6.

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
corpus, and it follows from §0: `rawOffset` today is the *importer's arithmetic*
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

`rawOffset` (whole notes), `Offset`, `Duration`, `bar`, `beat`, `durationDoubt`, movement
boundaries, every quality metric, junk marks, and the canonical selection itself.

The old corpus's `tNote.voice` is **not on this list, because it no longer exists** (§4).
It deserved the emphasis it once got here: it looked authoritative — 100% populated — and
was an **assignment** the build made, carrying the voice-count criterion that decided
membership. The answer this spec first gave was to keep the column and make it honest (a
stamp, a method, a confidence). Measurement said that was still the wrong answer, and the
column is gone. What replaces it is not a better inference but a **given** unit: the
**stream**, `(track, channel)` — see §4.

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
contains the other.

**This corpus does not make that inference.** There is no `tVoice` table, no `tNote.voice`,
no `tEncoding.voices`, no `voice_stamp`, and no phase 3 — excised 2026-07-29 by operator
ruling. §4a records why, because the reasoning is the load-bearing part and the absence is
otherwise indistinguishable from an oversight.

**The read unit is the STREAM: the `(track, channel)` pair.** It is not a proxy for a line
and not an approximation of one — it is *given*, it is exactly "what one actuator plays on
one channel", and it is what every measurement the corpus was built to serve actually reads
(§4a). A stream is polyphonic where the music is polyphonic: a keyboard hand sustaining a
bass under moving quavers is one stream, and its held note's IOI is the quaver's, not its
own. That truncation is **named, not separated away** — `durationDoubt = 1` marks exactly
those notes, and reading `durationDoubt = 0` is how a consumer recovers agogic length.

Three consequences follow, and they change what the corpus promises.

**The corpus is complete and correct without voice separation.** Everything given —
actuators, streams, notes, ticks, tempo, metre — stands on its own. This was the first
draft's claim in a weaker form ("`tVoice` may be absent and the DB is still valid"), which
kept a nullable socket so a corpus that could not honestly separate a line could *say so*.
Measurement retired the socket too: see §4a. The claim itself survives, stronger — there is
nothing to be absent.

**Selections must use the certain criterion.** Actuator count is exact and free; a voice
count is inferred and uncertain. Since nothing is deleted (§1), a "2-to-4-voice" selection
is a **query** over `tracks` or over distinct `(track, channel)` streams, never a build-time
filter. The old rule failed not because it counted tracks but because it counted tracks
*while claiming to count voices*, and then deleted on the result: 223 pieces, 100% of them.
That failure is what §4 exists to prevent, and removing the voice surface prevents it
harder than a nullable column did.

**The actuator would have constrained the inference** — a hand has a compass
(`vocabulary.md` §6) and cannot hold two lines arbitrarily far apart, so separation *within*
a track is physically bounded in a way separation across the whole texture is not. That
lever is recorded here because it is the one real advantage this schema would give a future
separator, and §4a's entry condition is what would license using it.

## 4a. Why the voice surface was removed, not fixed

The earlier draft of this section designed the honest voice table: identity only, no role
column, `separation` + `confidence` so a build could admit uncertainty. That design was
correct about the vocabulary and wrong about the need. **The table is gone; this section is
the reasoning, kept so it is not re-derived into existence.**

**It was built, measured, and it lost.** A corpus-wide separator (`track_mono`: a
`(track, channel)` stream whose staggered share is ≤ 0.05 is claimed as a line) ran green
over the whole corpus — 5,298 lines from 6,451 streams, 2.05M of 2.70M in-window notes
assigned, confidence mean 0.9966. It was then measured against the axes it existed to
unblock (finding 0209, `axes.md` §3a/§9):

- **Gait.** The sarabande beat-2 agogic tell shows on whole streams and *disappears* on
  claimed lines: beat-2 votes fall 4/12 → 1/8 → 0/8 as the reading narrows. The filter
  refuses streams that SUSTAIN, and sustain is precisely where the tell lives.
- **Contour, archetype-bias, surface-rhythm.** Across all 5,049 streams, step share
  0.56–0.60 and zigzag 0.56–0.58 in *every* overlap bucket — a stream reads as line-like
  whether or not it sustains. Nothing was blocked.
- **Imitation** (`material-source`, `time-offset`, `follower-transform`). Shared interval
  6-grams separate fugues from dances 84% vs 35% at stream level; the line reading is worse
  on both sides *and* loses 35 of 91 dance encodings.

**A populated table would have been a trap, and an empty one still was.** Separation
selects a biased subpopulation — everything that never sustains — and a biased
subpopulation is worse than the whole for every population statistic tried, three for
three. A `tVoice` column present-but-empty invites exactly the filter that makes an
analyst's answer worse; a docstring warning is a weaker guard than the column not existing.
`most_voices` had also decided 0 of 1,226 selections, so nothing downstream lost a reader.

**The vocabulary argument is preserved and no longer needs a table.** It stands as the
reason not to re-add one in the old shape: the retired corpus labelled voices `S`/`A`/`T`/`B`,
a *register-name* vocabulary that `vocabulary.md` §4 explicitly rejects ("a voice is its
**role** and its pair, not its register name") and that cannot stretch — **444 of 1883
sources carry more than four tracks, up to 34**. Nor could a `tVoice.role` have fixed it:
`contrapuntal_roles.md`'s seven paths (lead, follower, countermelody, free, walking,
filler, pedal) are governed by P1/P2 — exactly one voice is the foreground figure at any
instant, and the lead *hands off* across phrases — so a role is a property of a line **over
a span**, never of a line. Roles therefore belong in the decoration layer as spans, keyed
to whatever unit that layer separates for itself; the base corpus records what sounded.

What is time-invariant already has a home and needs no voice: the part name is GIVEN on
`tTrack`, program changes are GIVEN rows in `tEvent` (a track may change program mid-file,
so a single instrument column would be a first-wins fix, §0). Continuo, ripieno and
concertino are read from there or judged in decoration.

`vocabulary.md`'s "strictly 2 voices, continuo the one sanctioned 3-voice texture"
constrains what Sérenda **composes**. The corpus is descriptive and must hold what Bach
wrote. The two must never be conflated — conflating them is how 223 pieces were deleted.

**Entry condition for ever reopening this.** Not "the corpus would be richer with lines",
and not that some earlier §15 listed separation as open. The bar is a **measurement showing
that lines beat streams for a specific named axis** — the evidence that was assumed for
gait, contour, archetype-bias, surface-rhythm and imitation, and was false for all five.
Reopening means re-adding the schema surface in the same commit as the measurement that
justifies it; `canonical_rulings_test.py` fails until someone does, which is the point.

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
  counts `junk_reason` marks only; `release_doubt` never counts (gate: §10.9).

`JUNK_MAX` is **not** the requantisation project's duration-doubt budget (its "D9"; that
spec is retired with the fork model, the budget survives in the quantise pass), which is
also 2%. A
doubtful duration is a real note read imperfectly; junk is a note that should not exist. A
movement can sit well inside one budget and blow the other.

**Junk is measured per encoding and only then reaches the movement.** If one encoding is
full of stray markers and another is clean, the movement is not junk — the clean encoding
simply wins the canonical slot, via §6. A movement is junk only when *every* encoding of it
is junk, and that is a derived report, not a stored flag, so it cannot drift out of step.

---

## 6. Canonical selection

`is_canonical` is **stored with a reason** (operator ruling), and duplicates are chosen
between by **quantising quality** — the vector carried on `tEncoding` (§7).

### What this spec fixes

Four constraints, each with a gate. Everything else about selection — the rule table, the
roster of reasons, the ranking key, the rebuild UX — is **POP §6**, and is not restated
here.

1. **A canonical is never stored without a reason.** Belt: the schema CHECK on
   `tEncoding`. Braces: inv 3.
2. **The rules are data, not code.** An ordered declarative table (A001, no if-chain) at
   `src/corpus/tools/canonical/selection_rules.yaml`, versioned and reviewable (A003);
   `canonical_select.py` executes it and hard-codes no rule. The accepted reasons are the
   yaml's own roster (POP §6); inv 3 checks every stored `canonical_reason` against it, so
   the roster lives in one place and cannot drift.
3. **No rule may key on note count or duration** (§14: a written-out repeat must not read
   as richer). Counts may enter only as ratios, which are length-invariant; the vector's
   raw count columns are diagnostics, never rank keys.
4. **An `operator` pin is immune to recomputation** (inv 5), and every stored choice
   carries `canonical_stamp` — the pass it was made under — so a later rebuild can *tell*
   that the winner it would now pick differs from the one on disk. What it does about that
   is POP §6 (report by default, an explicit flag to adopt). This matters because
   selection drift changes which music the corpus presents: #0204 again, but on content.

The vector's columns are declared in §7 and **defined — formula, domain, ranked or not —
in POP §5**. The ranking key itself is POP §6. Where a column is measured but deliberately
*not* ranked (`gate_constant`, `nonbinary_durations`), POP states why; this section does
not carry a second, ageing copy of the reasons.

### Why quality is the criterion

**`onsets_displaced` is the sharpest single measure: how much the encoding would have to
be repaired.** Under integer ticks it is the count of onsets fitting no recovered grid
(POP §4a). *(The "217,713 onsets moved" figure this section used to quote was the raw
corpus's dotted-note duration-damage count, not an onset count; the requantisation build
moved 713,691 — float-noise repairs of the old importer's arithmetic, a repair class that
cannot exist over integer ticks. Corrected 2026-07-28, POP §8.)*

**The tempo map is a quality signal, and today it is thrown away.** Sources carry tempo
maps ranging from a dozen to over three thousand `set_tempo` events; `bach.db` keeps none.
Rubato encoded as tempo changes leaves the notated grid clean; rubato baked into onsets
corrupts it — and **without the tempo map you cannot tell which happened.** A file with
281 tempo events and exact onsets is a well-typeset source; one with flat tempo and the
same expression in its onsets is a recorded performance, much worse for analysis, and
identical if you only read the notes. That is why the map is GIVEN and kept in full (§3,
§8.7), and why `tempo_events` is read together with `onset_dispersion` rather than alone
(POP §6 states how they enter the key).

**`tMeta.timing_exactness` cannot do this job** — it was `1.000000` for 876 of 882 pieces
of the retired corpus. A measure constant across 99.3% of the corpus cannot rank two
encodings; any rule built on it degenerates into whatever tiebreak runs next. Any column
proposed for the key must clear that bar first, and must order the right way round — the
two grounds on which POP §5/§6 keep `gate_constant` out of the ranking.

---

## 7. Schema

```sql
CREATE TABLE tWork (
    ID            INTEGER PRIMARY KEY,
    catalog       TEXT    NOT NULL,            -- 'BWV'; also TWV/HWV/K/RV -- see §12
    catalog_number TEXT    NOT NULL,            -- '825', '846a', '1080'
    variant       TEXT    NOT NULL DEFAULT '', -- version suffix ('.1'/'.2'), '' if none
    title         TEXT    NOT NULL,
    work_key      TEXT,
    scoring       TEXT,
    composed      TEXT,
    catalog_row   INTEGER,                     -- provenance into bach_catalogue.yaml
    UNIQUE (catalog, catalog_number, variant)
);

CREATE TABLE tMovement (                       -- THE FUNDAMENTAL UNIT
    ID                  INTEGER PRIMARY KEY,
    work                INTEGER NOT NULL REFERENCES tWork(ID),
    ordinal             INTEGER NOT NULL,      -- catalogue position under the boundary
    title               TEXT    NOT NULL DEFAULT '',   --   authority: IDENTITY, not
    boundary_authority  TEXT    NOT NULL,      --   sequence -- gaps legal (§10.4).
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

CREATE TABLE tSegmentReject (                  -- why a LOADED source got no encoding
    source INTEGER PRIMARY KEY REFERENCES tSource(ID),   -- PK: at most one reject per
    kind   TEXT    NOT NULL,                   --   source, structurally, not by CHECK
    detail TEXT    NOT NULL,
    stamp  INTEGER NOT NULL REFERENCES tDerivation(ID),  -- a JUDGEMENT is stamped
    CHECK (kind IN ('unidentified', 'unsegmented', 'empty_windows')),
    CHECK (detail <> '')
);
-- A ROW EXISTS ONLY WHERE THE FACT DOES, so the key carries the meaning and no NULL is
-- asked to (operator ruling 2026-07-29; this was three nullable tSource columns).
-- `kind` names WHICH refusal fired; `detail` carries the planner's own sentence
-- ("combined: 25 markers but 11 movements attested"). The kind is queryable, the
-- detail is what tells an operator what to fix. The three kinds are the three code
-- paths that end without an encoding: unidentified (no catalogue work matched),
-- unsegmented (a work, but no boundary evidence), empty_windows (planned, but every
-- window held no notes -- the path that formerly produced no record whatsoever).

CREATE TABLE tTrack (                          -- an ACTUATOR when it sounds (§4):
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
    tracks              INTEGER NOT NULL,      -- SOUNDING tracks in the window (junk
    channels            INTEGER NOT NULL,      --   chunks excluded); the ACTUATOR count
    notes               INTEGER NOT NULL,      --   for format-1 (§4). There is NO
    junk_notes          INTEGER,               --   `voices` column: it counted tVoice
    is_junk             INTEGER NOT NULL DEFAULT 0,  -- rows, and both went in the
    onsets_displaced    INTEGER,               --   2026-07-29 excision (§4a).
    duration_doubt      INTEGER,
    grid_class          TEXT,
    gate_constant       INTEGER,               -- gate-shortfall denominator: 0 = none,
    tempo_events        INTEGER,               --   192, 480 (shortfall = 1/den, §6);
                                               --   -1 = irregular, no stable constant
                                               --   (population design, confirmed 2026-07-28)
    onset_dispersion    REAL,                  --   per-source fact, must agree across
    metre_reliable      INTEGER,               --   the source's encodings (§10.6)
    nonbinary_durations INTEGER,
    quality_stamp       INTEGER REFERENCES tDerivation(ID),
    is_canonical        INTEGER NOT NULL DEFAULT 0,
    canonical_reason    TEXT,
    canonical_stamp     INTEGER REFERENCES tDerivation(ID),
    UNIQUE (movement, source, tick_lo),
    CHECK (is_canonical = 0 OR canonical_reason IS NOT NULL)  -- "stored with a reason"
);                                             --   is a constraint, not a hope

-- There is NO tVoice table (excised 2026-07-29, §4a). The read unit is the STREAM,
-- the (track, channel) pair -- given, not inferred, and needing no table of its own.

CREATE TABLE tNote (
    ID            INTEGER PRIMARY KEY,
    track         INTEGER NOT NULL REFERENCES tTrack(ID),   -- (track, channel) IS the
    midiNote      INTEGER NOT NULL,            --   stream; there is no `voice` column
    channel       INTEGER NOT NULL,            -- note identity at load is
    velocity      INTEGER NOT NULL,            --   (channel, midiNote), never pitch
                                               --   alone (§8.4)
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
                                               -- junk_reason and release_doubt are NOT
                                               --   columns: see tNoteJunk and
                                               --   tNoteReleaseDoubt below
    derivation    INTEGER NOT NULL REFERENCES tDerivation(ID),
                                               -- the LOAD stamp: the given columns and
                                               --   both sparse note relations
    quantise_stamp INTEGER REFERENCES tDerivation(ID),
                                               -- phase 4: Offset..durationDoubt.
                                               -- One stamp PER WRITING PASS, and inv 5
                                               --   is per column-group. (voice_stamp
                                               --   went with the excision, §4a)
);

CREATE TABLE tNoteJunk (                       -- §5: this note should not sound.
    note   INTEGER PRIMARY KEY REFERENCES tNote(ID),     --   4,190 of 3,873,493 notes
    reason TEXT    NOT NULL,                   -- zero_duration | percussion |
    CHECK (reason <> '')                       --   out_of_range
);

CREATE TABLE tNoteReleaseDoubt (               -- §5: a REAL note whose gate is
    note  INTEGER PRIMARY KEY REFERENCES tNote(ID),      --   unreliable. 17,936 notes
    doubt TEXT    NOT NULL,                    -- overlap_truncated | hanging
    CHECK (doubt <> '')
);
-- As columns these were 99.89% and 99.54% NULL. As relations a row exists only where
-- the fact does. Their old companion CHECK (junk_reason IS NULL OR release_doubt IS
-- NULL -- junk = should not sound, doubt = a real note read imperfectly, NEVER BOTH,
-- §5/§8.6) cannot be written across two tables, so it is gated as invariant 2 with its
-- own reject fixture. A constraint that moves must move somewhere that can FAIL, or
-- the decomposition quietly costs a guarantee.
--
-- The read shape is unchanged: vNoteStrict LEFT JOINs both, so consumers still see
-- junk_reason / release_doubt. The decomposition is in the STORAGE, not the interface.
-- (`canonical_dbio.window_notes` was the other LEFT-JOINing reader. It joined
-- tNote -> tTrack -> tSource, none of which the entity model has, and it is deleted with
-- the certify modules that were its only callers -- finding 0222.)

-- `tracks` and `channels` answer DIFFERENT questions and neither substitutes for the
-- other. A track is a MIDI chunk — an actuator; a channel is a sound, 96.4% of them
-- carrying a single program. BWV1068's Overture is 1 track over 6 channels; BWV825's
-- Praeludium is 7 tracks over 1. Measured over the 1,226 canonical movements, a
-- movement's channels stratify by register — 2 → S 70.7 / B 54.4, 3 → S 71.5 / A 63.1
-- / B 51.4, 4 → S 72.5 / A 66.8 / T 58.7 / B 50.0, cleanly separated in 98/94/76% of
-- cases — so `channels` carries VOICE INTENT (2=SB, 3=SAB, 4=SATB) and is the column
-- to select a texture on. It is a proxy, not a measurement: it reflects the file
-- preparer's decomposition and varies within a work (BWV825 runs 1,2,1,2,4,2).

-- The three metre/tempo/key tables are keyed (track, seq): WHICH chunk carried the
-- event is given, and seq preserves file order. seq is the event's 0-based position in
-- its chunk's FULL event stream -- ONE shared index space across tTimeSignature /
-- tTempo / tKeySignature / tEvent, so per-table values are sparse and global file
-- order is reconstructible by sorting on seq (two conforming loaders must store
-- identical seq values; a per-table counter would not be spec-defined).
-- A (source, at_tick) key cannot hold the data: measured over the 1,884 source files,
-- 752 (40%) carry same-tick set_tempo events with CONFLICTING values, and multi-track
-- exports routinely repeat tick-0 metre per track. Nothing is deduplicated (§8.7);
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
-- (§14) -- they MUST be in the DB.

CREATE TABLE tDerivation (                     -- one row per pass that wrote derived data
    ID        INTEGER PRIMARY KEY,
    pass      TEXT NOT NULL,                   -- 'load' | 'movement_segment' |
    version   TEXT NOT NULL,                   --   'quantise' | 'quality' | 'select' |
    ran_at    TEXT NOT NULL,                   --   'pin' -- phase 0 mints 'load' so
    UNIQUE (pass, version)                     --   junk marks are stamped. No 'voice'
);                                             --   pass exists (§4a)
```

`vMovement` presents the canonical encoding of each movement in piece-shaped columns —
the header/membership surface consumers **repoint to**: `worksets.py` and
`device_bars.py` read the poisoned name `vPiece` today and are rewritten to `vMovement`
(§13); it is a landing pad, not transparent compatibility. Specified in §13.

---

## 8. The loader

`src/corpus/tools/canonical/midi_load.py`. Pure import: it writes GIVEN columns and junk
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
   `JUNK_MAX` (§5).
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
quantisation, no bar/beat computation, no line inference, no key inference. Each is a
later stamped pass over immutable data. Every one of those, done at load, is a defect
recorded in §0. Line inference is the one that has no later pass either: the old loader
wrote `S`/`A`/`T`/`B` at import, and there is now no column to write it into (§4a).

### Phases

| phase | module | reads (must have run) | writes |
|---|---|---|---|
| 0 | `midi_load.py` | the source files | `tSource`, `tTrack`, `tNote` (given), `tTempo`, `tTimeSignature`, `tKeySignature`, `tEvent` |
| 1 | `work_identify.py` | 0 (`tSource.path`) + `bach_catalogue.yaml` | `tWork` |
| 2 | `movement_segment.py` | 1 (`tWork`), 0 (notes, events) | `tMovement`, `tEncoding` windows |
| ~~3~~ | ~~`voice_separate.py`~~ | — | **RETIRED** — excised 2026-07-29 (§4a); the number is not reused |
| 4 | `canonical_quantise.py` | 2 (windows), 0 (ticks, metre rows) | `rawOffset`, `Offset`, `Duration`, `bar`, `beat`, `durationDoubt` |
| 5 | `movement_quality.py` | 4 (grid, δ, doubt), 2, 0 | the quality vector — COMPUTED, never stored (E14). *(`encoding_quality.py`, the per-encoding vector this superseded, is deleted — finding 0222.)* |
| 6 | `canonical_select.py` | 5 (the vector) | `is_canonical`, `canonical_reason` (rules: `selection_rules.yaml`) |
| 7 | `canonical_certify.py` | everything above | **mandatory gate** — every invariant in §10 |
| 8 | `canonical_decorate.py` | 6 (`vMovement`), 4 (bar/beat), 1 (`tWork.work_key`) | the Tier-1 decoration layer: `tNoteDeco`, `tSlice`, `tVertical`, `tMotion`, `tStreamSpan`, `tMovementMetric`, `tDurHist`, `tFigureShape`, `tSequenceCand` |
| 9 | `canonical_interpret.py` | 8 (the whole layer) | the Tier-2 interpretation layer: `tKeyArea`, `tHarmony`, `tNoteRole`, `tCadence`, `tSection`, `tCell`, `tCellOccurrence`, `tTheme`, `tMovementClass` |

**Execution order.** The numbering is a dependency order, not a filing convention:

```
0 → 1 → 2 → 4 → 5 → 6 → 8 → 9 → 7
```

- **0 first, always.** Nothing may be written before the import it stamps over.
- **1 → 2 is strict**: a movement cannot be cut from a source whose work is unidentified.
- **4 → 5 → 6 is strict**: the vector is measured from quantised data, and the selection
  ranks on the vector.
- **3 is a GAP, and stays one.** Voice separation was built, measured, written off and
  excised (§4a). The number is retired rather than closed up because phase numbers are
  cited across this spec, POP, the build modules and every certify message — renumbering
  4–7 would silently re-point all of them. Its only downstream reader was phase 6's
  `most_voices` rule, which decided 0 of 1,226 selections and is gone with it.
- **7 last, and after any partial re-run.** Certify is not a build step to be skipped when
  only one phase changed; it is the gate that makes the rest checkable. Note that "last" is
  about execution, not about the number: **phase 8 runs BEFORE phase 7**, because a gate
  that ran before a pass would not be gating it. A phase number is an identity — the same
  reading `tMovement.ordinal` takes in inv 4, and the reason the excised 3 leaves a gap —
  and certify keeps its 7 because the spec, POP, the build modules and every violation
  message cite it.
- **8 and 9 are SEPARATELY INVOCABLE, and stay so.** Each reads the layer below and writes only
  its own tables, dropping and recreating them, so both are idempotent and a change to either
  costs one pass rather than a re-import of 1,884 sources. They are in the chain so that a full
  build cannot yield a corpus whose Tier-1 or Tier-2 layer was never written; a canonical DB
  *before* them remains a legal artefact, which is why invs 13/14 REPORT an absent layer rather
  than failing it, and fail only a partial one.
- **8 → 9 is strict, and 9 has a different CONTRACT.** Tier 1 is exact and deterministic: a
  re-run reproduces the rows, which is what invariant 13 recounts. Tier 2 is CALIBRATED --
  every row carries method + confidence + `run_date`, and re-running MAY move labels (E008),
  which is why invariant 14 checks internal consistency rather than any particular label. A gate
  that demanded a label would fail on every recalibration and be switched off. Tier 2 also
  WITHHOLDS in a cascade rather than defaulting: 24 movements have no trusted metre, so no bars,
  so no key areas, so no harmony and no roles — reported at every step, invented at none.

**Re-runs.** Re-running a phase invalidates every phase downstream of it in the chain
above: re-run those too, or inv 5 reports the stale stamps (which is the design working,
not a nuisance). Re-running phase 0 invalidates everything.

The chain is executed by `tools\corpus\build_canonical.cmd` — `canonical_build.py` for phases
0–2 and 4–6 (plus the `vMovement` view) and then `canonical_certify.py`, entire or not at
all.

Phase 0 and phase 7 are fully specified here, because they are what make the rest
checkable; phases 1, 2 and 4–6 are POP §1–§6. A phase's module may be a **package** when M008's
80-SLOC bound does not hold a single file — `midi_load/` with per-clause submodules is
the expected shape; the table names the entry point, not a single-file promise.

---

## 9. Metadata

Three sources, never mixed:

- **From the file** (given): ppq, format, track names (`tTrack`), tempo map, time
  signatures, key signatures (their tables), and every other event — program changes,
  markers, text, lyrics, copyright, cues — as `tEvent` rows. Every given item has a named
  schema home; a given item without one is a spec defect, not an implementation detail.
- **From the catalogue** (`docs/Tier6_Reference/bach_catalogue.yaml`): BWV, variant, title,
  section, genre, key, scoring, date → `tWork`. 1,901 records — 1,379 `work`, 271
  `movement`, 251 `section` (POP §0). *(The markdown catalogue carried a hand-written
  Coverage header claiming 1,917 because it counted each table's header line as a section
  row, #0206; the YAML has no such header — its record counts ARE the counts.)*
  **Caveat for the population design:** the
  271 movement rows cover 142 works, none of them the ones that need splitting — BWV825,
  BWV1007 and BWV1067 are each a single `work` row, so the catalogue cannot authorise
  their movement boundaries. *(The figure read 248 until the full sweep; corrected via
  #0205, and the caveat's force is unchanged.)*
- **Derived**: everything in §3's second list, each stamped via `tDerivation`.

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

**This section was rewritten for the ENTITY MODEL (2026-07-31).** What it stated before —
partition over `tEncoding` tick windows, count crosschecks over `tSource`/`tTrack`,
sampled re-load determinism — described a battery written for the retired shape. The
entity-model repoint wrote `canonical_certify` fresh rather than porting it, and the older
`certify_*` modules were then left unregistered and unreachable; the operator ruled them
DELETED, loss accepted, on 2026-07-31. **Finding 0222 is the record**, and it names the four
rules that are now permanently unchecked — sha256 re-verification, the file-side note
denominator, an independent junk/doubt classification, and any parser-independent read of a
source. Do not read the list below as a superset of the old one. It is what runs.

Half the old battery is gone because the entity chain makes its questions UNASKABLE rather
than merely passing: a note reaches its file down one foreign-key path, so "a note in two
windows", "a note in none" and "an encoding whose movement belongs to another work" are not
green checks now, they are malformed. Keeping them would have read as coverage.

1. **Roster.** Every `.mid` in the sources directory is a `tFile`, a `tFileReject`, or
   declared in `source_exclusions.yaml` — and never both loaded and refused. A file that
   vanishes between the roster and the corpus is the failure the reject table exists to
   prevent. *(This gate compares NAMES on disk against paths in the DB. It does not open
   any file, and it does not check that an excluded file was left unloaded.)*
2. **Junk and doubt are exclusive.** No note carries both a `tNoteJunk` and a
   `tNoteReleaseDoubt` row. Junk means the note should not sound; doubt means a real note
   was read imperfectly (§5/§8.6). This was a schema CHECK while both lived on `tNote`;
   splitting them into two relations put it beyond a single table's reach, so it is gated
   here. A constraint that moves must move somewhere it can FAIL.
3. **The elision is faithful** (E5). `(track, channel)` is elided into `tActuator` at load
   and then dropped, so it is not recoverable from the corpus at all and a self-consistency
   check would prove nothing. The FILES are re-read and their distinct `(track, channel)`
   pairs counted again, **per movement, not per file**: an actuator belongs to a movement,
   so a 46-movement Goldberg written on two streams holds 92 actuators while the file has
   two distinct pairs in total, and comparing those two numbers says nothing. The movement's
   own stored notes give back its tick span (`MIN`/`MAX(onset_tick)`), and the file's pairs
   are counted inside that span. A `tFile` whose path is no longer on disk is a violation:
   the corpus would otherwise assert an elision it cannot show.

   **What this gate does NOT do** (finding 0222): it never checks that the file at that path
   is the file that was loaded. `tFile.sha256` is stored and is checked only for LENGTH
   (invariant 11); nothing re-hashes it. And its span comes from the STORED notes, so it
   cannot see a note the loader never stored.
4. **No unit metre.** No `tMovement.time_num` and no `tMovementMetre.num` is 1. A
   numerator-1 signature is an ANACRUSIS marker, never a metre (E13, finding 0220) — it is
   how an Allemande came to be served in 1/16.
5. **One preferred reading per set** (E18). The competition set is the QUERY
   `(tWork, tMovement.ordinal)`, not a stored fusion. Two preferred movements make the
   corpus ambiguous; none hides that music from every consumer reading `vMovement`. A set
   whose every reading is junk is EXEMPT and counted in the report instead — invariant 6
   forbids preferring a junk reading, and inventing a clean one is not on offer, so failing
   it here would set two invariants against each other on the same seven movements.
6. **No preferred movement is junk** — junk notes over total notes above `JUNK_MAX`.
   §5's "the clean reading simply wins" is a gate, not a hope about rule ordering.
7. **No empty parents.** No movement without an actuator; no actuator without a note. An
   actuator is a producer of sound, so one producing none is not an entity.
8. **Every derived row names its pass.** `derivation` on `tFile`, `tMovement`, `tActuator`
   and `tNote` resolves to a live `tDerivation` row, and a `tNote` carrying a `Duration`
   carries a `quantise_stamp` — a derived value whose pass is unnamed cannot be re-derived.
   *(This is a RESOLUTION check, not a staleness report. The old invariant 5's stale-stamp
   sweep and its operator-pin protection went with `certify_agreement.py`.)*
9. **Every refusal names a reason.** No `tFileReject` row has a blank `detail`. Refusing a
   file is legal; leaving the reason in a log line that dies with the build is the
   unfalsifiable-report pattern this spec retired.
10. **No `vPiece`.** That name is POISONED, so a stale legacy reader fails loudly instead of
    misjoining ids. A view by that name existing is a violation.
11. **Field discipline** (`certify_fields.py`). Invariants 1–10 are structural — not one of
    them looks at a VALUE, so a velocity of 999, a negative tick or a zero duration would
    certify green, and a NULL never had to justify itself. So every column of every table
    carries two declarations as data: a **licence** (the predicate under which it may be
    NULL; `NEVER` means it may not be, whatever the DDL says — a column nullable only
    because a later pass fills it must still be full in a FINISHED corpus) and a **domain**
    (the predicate every non-NULL value must satisfy). The third clause keeps the other two
    honest — **coverage**: the declared `(table, column)` set must EQUAL the live schema's,
    so adding a column without a rule fails and removing one leaves a rule pointing at
    nothing. "Every field is checked" is thereby falsifiable rather than true only on the
    day it was written. The decoration and Tier-2 rosters are folded in **per table actually
    present**, so coverage holds over an undecorated corpus and a decorated one alike.
12. ~~**Count crosschecks.**~~ **GONE — not renumbered, and not replaced.** It recomputed
    the denormalised counts on `tEncoding` and walked every foreign-key edge for dangling
    references. `tEncoding` does not exist, and the counts it recounted are not stored at
    all any more (the quality vector is computed per run, E14). The number stays a GAP
    because a number here is an IDENTITY — messages, tests and the operator's notes cite it
    — so recycling 12 would silently re-point every existing citation. **Nothing walks the
    foreign-key graph for orphans now**; `PRAGMA foreign_keys` is per-connection, so a row
    written while it was off survives every later open, and only a scan would find it.
13. **Decoration coherence.** The phase-8 layer agrees with the notes beneath it. Invariants
    1–11 never look at it, so 2.1M rows were green-lit unread: a re-keying bug, a
    half-finished pass or a withheld sub-layer served as a value would all have certified.
    The layer's *columns* are invariant 11's business (declared separately, folded in per
    table actually present, so coverage holds both before and after the pass); this
    invariant checks what a column cannot state about itself.

    Three layer states, one of them silent: **absent** is REPORTED (a canonical DB before
    phase 8 is real, and the fail-fast chain cannot reach certify with the pass skipped);
    **partial** is a violation (half a layer reads downstream as an absence of facts rather
    than an unfinished pass); **present** is checked. What is checked:

    - **Anchoring.** Every `tNoteDeco` row describes a live, non-junk note, names that note's
      OWN actuator, and states the movement that actuator belongs to. The old clause — "this
      note is not in the movement the decoration claims" — is retired rather than renamed:
      under E3 a note reaches its movement down the single foreign key
      `tNote.actuator → tActuator.movement`, so a stale id pointing into another window is
      unaskable. What is gated instead is the surviving DENORMALISATION: `tNoteDeco.movement`
      is kept for the per-movement index, giving a row two paths to a movement, and the two
      must agree or the layer can be read two ways.
    - **Coverage.** Every sounding note of every PREFERRED movement is decorated; the five
      per-movement tables cover every movement in `vMovement` (the four pair-wise/window
      tables are legitimately empty for some — a monophonic movement has no stream PAIR); no
      table holds rows for a movement outside `vMovement`; and the per-stream rosters
      (`tStreamSpan`, `tDurHist`) equal the `(movement, actuator)` pairs that actually sound,
      compared against the NOTES rather than against `tNoteDeco`, since two derived rosters
      agree whenever both are wrong the same way.
    - **Withholding, uniformly and for the stated reason.** The metric layer
      (`beat_strength`/`on_beat`, and `tMovementMetric.span_bars`) is absent exactly where
      the corpus refused a metre — a metre is refused per SOURCE, so per movement it is all
      or nothing. The degree layer is absent exactly where the movement's work states no one
      clean major/minor catalogue key, read back through the pass's own `parse_key`. Serving
      either where the corpus declines to state it is an invented metre or an invented key,
      the §0 sin; withholding either where it IS known silently drops a Tier-1 fact.
    - **`mel_doubt` RECOUNTED**, not range-checked. The flag is the whole doubt-forcing
      architecture — the strict view and `decorate_read`'s absent default both branch on it —
      and a domain check on a boolean proves nothing (E007). It is recomputed from the given
      onset order: doubtful iff the next note in the stream shares this note's onset (a chord
      partner, so the interval is harmonic) or the gate overran it (`durationDoubt = 1`). The
      three melodic fields are likewise checked absent exactly on a stream's last note, and
      present or absent together.
    - **One stamp.** The pass rebuilds the whole layer under a single freshly minted
      derivation whose `pass` is `decorate`, so two ids in the layer mean rows survived an
      earlier run and no longer describe the derivation they name.
14. **Tier-2 faithfulness.** The phase-9 layer agrees with what it was derived from. This has to
    be a DIFFERENT KIND of gate from 13, because Tier 2 has a different contract (§8): its labels
    are calibrated and may move between runs, so what is checkable is not a label but INTERNAL
    CONSISTENCY — a label agreeing with the rule that produced it, with the corpus fact it
    claims, and with its own siblings. Same three layer states as 13 (absent reported, partial
    failed, present checked). What is checked:

    - **Home anchoring.** A movement whose work states one clean catalogue key has its earliest
      key area IN that key, compared BY PITCH CLASS (the corpus mixes A-flat and G-sharp
      spellings, so a string compare would report every enharmonic as a fault). This is the one
      check that ties the tonal spine to an external fact; without it the detector grades itself.
    - **Dominant implies a leading tone.** `function` labels `dominant` only when the chord holds
      the local leading tone, so this holds by construction — which is exactly why it is gated:
      it is the clause that would lapse silently if the function rules were edited, and in minor
      it is what stops a natural-subtonic triad reading as a dominant.
    - **One final cadence** per movement that has any (D017); `unknown` is the type for an
      unrecognised close, never a missing row, so the verify tail stays countable.
    - **Distinctiveness agrees with its own rule.** Every `tCell.label` is recomputed from `df`
      and the witness count; a stored label that disagrees means the threshold moved without the
      labels, and every downstream grammar would then quote the wrong cells.
    - **One head** per movement with themes, and every subject/answer's ref span IS that head's.
    - **In-vocabulary classes**, one row per movement, every confidence in 0..1. The domain rules
      are built FROM the classifier's own frozensets, so a rule cannot drift from what it gates.
    - **Withholding cascades downward, never upward** — roles only where there is harmony,
      harmony only where there are key areas. A row deeper in the chain than its own input is a
      layer that ran on nothing and labelled it anyway.
    - **One `run_date` per layer.** A second means rows survived an earlier snapshot, so the
      table mixes two calibrations of labels that get compared with each other.

---

## 11. Tests

`tests/corpus/`, pytest, `check_` functions and `Check*` classes (pytest.ini). A validator
that has never failed proves nothing, so every gate ships a fixture it must reject.

### Loader unit tests — synthetic MIDI written in-test with `mido`

One fixture per §8 clause. Where the old loader has a defined behaviour, the fixture is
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
<!-- The mark names a JUDGEMENT, not a column: since 2026-07-29 junk and release doubt
     are the sparse relations tNoteJunk / tNoteReleaseDoubt, and the fixtures read them
     back through canonical_fixture.note_rows, which LEFT JOINs both. Every row of this
     table states what the loader must JUDGE, which the decomposition did not change. -->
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

One per §10 gate, in `canonical_certify_test.py` over a corpus built by the real chain —
plus an ACCEPT case, since a battery that only rejects never shows the gate passes a sound
corpus: a source neither loaded nor refused, and one both loaded and refused (inv. 1), a
note carrying both a `tNoteJunk` and a `tNoteReleaseDoubt` row — the CHECK that could not
survive the two relations splitting, re-gated where it can fail (inv. 2), an invented
actuator the file's `(track, channel)` pairs do not support (inv. 3), a numerator-1 metre
and a numerator-1 metre CHANGE (inv. 4), two preferred movements in one `(work, ordinal)`
set and a set with none (inv. 5), a junk preferred movement (inv. 6), an actuator with no
note and a movement with no actuator (inv. 7), a `Duration` with no `quantise_stamp` and a
row naming no derivation (inv. 8), a refusal with a blank reason (inv. 9), the poisoned
`vPiece` view name (inv. 10), and a velocity of 999, a negative tick, an unlicensed NULL, a
`bar` absent where the movement's other notes have one, an untitled work that still carries
catalogue data, and an **undeclared column** — the coverage clause, without which "every
field is checked" decays the moment one is added (inv. 11).

*(Inv. 12 has no fixture because it no longer exists — §10. The old battery's fixtures went
with the modules they falsified: the lost meta/text/CC event, the overlapping windows, the
`gate_constant` disagreement, the inverted window, the `is_junk` ratio, and the tampered row
a re-load would not reproduce all tested `tEncoding`-shaped gates that the entity model
deleted. Finding 0222 records what that cost.)*

Inv. 13 ships its own battery over a DECORATED valid corpus (`certify_decoration_test.py`,
one reject per clause): a dropped decoration table (partial layer), a row re-pointed at a
non-canonical movement, a decorated junk note, a mislabelled stream, a deleted `tNoteDeco`
row (an undecorated sounding note), an emptied `tSlice` (a per-movement table with a gap), a
`tStreamSpan` row for a stream that does not sound, a metric weight withheld where the beat
IS known, a half-withheld `beat_strength`/`on_beat` pair, a NULLed `span_bars` on a barred
movement, a degree stated on a keyless work, a partly-stated degree layer, a degree without
its inflection, a flipped `mel_doubt`, a melodic field withheld off a line end, a split
melodic triple, two derivation stamps in one layer, and a foreign pass stamp — plus, through
inv. 11, a `register` outside its vocabulary, a tessitura outside its own ambitus, a
`beat_strength` off the metric ladder, a `motion` of `parallel` (which `_classify` cannot
produce — parallel is a subtype of similar), and an **undeclared decoration column**. The
accept side is gated too: a decorated corpus certifies GREEN with the layer's stamp, row
counts and withheld sub-layers visible in the report, and an UNDECORATED one certifies green
while reporting the layer absent.

Inv. 14 ships the same shape (`certify_interpret_test.py`) over an INTERPRETED corpus — a fixture
of three bars in C major closing V→I under a soprano tonic, so a layer that produced nothing could
not be mistaken for one that worked. Rejects: a dropped Tier-2 table, a key area contradicting the
catalogue key, a `dominant` whose chord lacks the leading tone, two final cadences, no final
cadence, a stale distinctiveness label, a `df` above the witness count, two heads in one movement,
an entry pointing at no head, an unclassified movement, a class outside its vocabulary (named by
invs 11 AND 14, from the one frozenset), a confidence out of range, a role outside its vocabulary,
a layer present where its input is absent, two `run_date`s in one layer, and an undeclared Tier-2
column. Accepts: an interpreted corpus GREEN with coverage and verify tail in the report, and a
decorated-but-uninterpreted one GREEN with the layer reported absent.

**Measured on the built corpus (2026-07-30, over a backup-API clone).** Both layers pass certify
GREEN with 0 violations: 259 columns declared (98 core, 70 decoration, 91 Tier-2) over 2,101,086
decorated notes / 7,079,583 verticals / 4,261,254 motions, and 26,538 key areas / 696,154 harmony
spans / 2,041,112 note roles / 3,890 cadences / 3,596 sections / 15,821 cells in 1,395,247
occurrences / 43,230 themes / 1,226 classifications. The withholding is visible rather than
inferred: degree withheld on 207 movements (no clean catalogue key), the metric layer on 24 (metre
refused), and Tier-2 coverage 1,202 key areas / 1,190 harmony / 1,190 roles / 1,202 cadences of
1,226 movements.

*(An ordinal gap and a `(work, ordinal)` set whose every reading is junk are
legal-and-REPORTED states, not violations. Rejects the schema itself forbids are built
against a constraint-stripped DB: the gate must catch them even where the belt already
holds.)*

**A caution for anyone reading this section as an inventory of what is checked.** The
reject fixtures below §10's live gates are what SURVIVES. The old battery's fixtures
included the ones that mattered most and they are gone with it — no fixture now plants a
swapped source file, a note dropped before the first marker, or a misclassified junk
reason, because there is no gate left that would catch them. Finding 0222 states each in
full. Do not infer coverage from the length of this list.

### Property tests

- Every derived column is a pure function of given columns plus a stated stamp: wipe the
  derived columns, re-run the pass, get the same values.
- Junk marks never change note counts — marking is not filtering.

---

## 12. Retirement of the existing corpora

Operator ruling 2026-07-28: **retire both; keep `bach.db` read-only for provenance.** The
new corpus is **`corpus/canonical.db`** (operator, same date) — a name that
collides with neither, since reusing the retired fork's DB name over a new schema would be
the identity shim of #0200 exactly. The name is composer-neutral because §7 is: `tWork.catalog`
takes `BWV` but equally `TWV`, `HWV`, `K`, `RV`, so the *content* is Bach-only while the
schema is not.

- **The cleaning fork's derived corpus is retired outright.** It is an artefact of a model this spec
  replaces, and it is the fork whose existence caused #0200. Everything built on it goes
  with it: the whole T1–T7 decoration stack, `tSection`, `tCadence`, `tCell` (26,854 cells),
  `tTheme`, `tPieceClass`, and its certify gates. None of it is migrated; all of it is
  rebuilt over the canonical corpus once the decoration re-key lands.
- **`bach.db` is kept, read-only, as provenance only.** It is the only record of what the
  corpus looked like before this rewrite. It is never written and never analysed from
  again. The `DB ids` column that keyed to its `tPiece.ID` values went when the catalogue
  was converted to `bach_catalogue.yaml` (2026-07-30): those ids are dead, and a stale one
  misjoins silently rather than failing, so the new catalogue carries none.

**Read-only must be enforced, not intended.** The write channel was `setmetadata.py` (via
`corpus_normalise.py`) — precisely the tool whose silent rewriting of `bar`, `beat` and
`tempo` produced #0204 — plus the *sweep hazard* of `ensure_vpiece.py`, which by default
writes views into **every** `.db` in `corpus/` except its reference, and would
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
  shadowed by compatibility views.

  **Corrected 2026-07-30 — the note-read rewrite is a reader DISPATCH, not N rewrites.**
  This bullet originally said "note-reading consumers are rewritten", written before
  `analysis/io/canonical_reader.py` existed. That module reads the canonical schema and
  returns the **same** frozen `Piece`/`Row` dataclasses the legacy reader yields, so every
  digest above the read edge works on both corpora *unchanged*. What each consumer needs is
  therefore two lines — probe the schema with `provenance.is_canonical_schema`, then call
  `load_movement` or `load_piece` — not a rewrite of its note handling.
  `analysis/piece/piece_digest.py` is the worked precedent. Consumers still to dispatch:
  `run.py`, `features.py`, `form_digest.py`, `gesture_regions.py`, `build_samples.py`,
  `build_mini.py`. The header readers are a genuine rewrite, not compatibility:
  `worksets.py` and `device_bars.py` repoint from the poisoned `vPiece` name to
  `vMovement` — a small SQL change each, listed here so nobody discovers it as a
  surprise crash. The committed ordering key stays exactly derivable — old `rawDuration` ≡
  `(release_tick − onset_tick) / (ppq · 4)` — so regenerated `.note` output can preserve
  the committed order. `vMovement` columns (closing the former open item): `ID`, `work`,
  `catalog`, `catalog_number`, `variant`, `work_title`, `ordinal`, `movement_title`,
  `sourceFile` (the canonical encoding's source path), `tick_lo`, `tick_hi`,
  `tracks`, `notes`, `time_num`/`time_den` (the effective time signature at `tick_lo`),
  `tempo_usec` (effective tempo at `tick_lo`; the full map stays in `tTempo`),
  `key_sig` (file spelling at `tick_lo`), `canonical_reason`. The old `InferPitch` /
  `InferMode` / `Polyphony` are decoration-layer judgements and join in when that layer
  lands — NULL until then, never back-filled.
- **Ids do not survive.** Movement ids are new. Every explicit-id workset and every
  discovery JSON re-keys to movements. The id portability measured on 2026-07-28 (877
  shared ids, 877 identical `sourceFile`) does **not** carry over, so the gate had to be
  re-founded before any repoint.

  **Built 2026-07-30** — `analysis/io/provenance.py` + `analysis/io/membership.py`. The
  gate now checks **identity first, membership second**, because the second is meaningless
  without the first: a stale id is *present* in the new corpus, merely pointing at a
  different movement, so membership alone cannot see the fault. A corpus stamps itself as
  `(schema, db_label, derivations)`, an artefact records the stamp of the corpus it was
  mined from, and a mismatch is refused. An **unstamped** artefact is refused against
  canonical (unstamped means pre-repoint, which means bach.db piece ids) but allowed
  against legacy, whose DBs are untouched and whose ids are stable.

  Two deviations from the sketch above, both deliberate. **`db_label` is the DB BASENAME,
  not its path** — a path makes one corpus stamp differently per checkout, which is a
  false mismatch that would fire on every worktree run and get the gate switched off; the
  basename still separates `telemann.db` from `corelli.db`, which for legacy is the only
  discriminator available. **The identity is the whole `tDerivation` set, not
  `canonical_stamp` alone** — `canonical_stamp` is one derivation id (the `select` pass),
  which does not change when `load` or `quantise` is re-run, and `ran_at` is inside the
  identity so that a rebuild at an unchanged pass version still invalidates every artefact
  mined from the previous id space. The `vPiece` name poisoning (§12) remains the
  belt-and-braces for anything that bypasses the gate.
- **The decoration stack re-keys to movement** — `tSection`, `tCadence`, `tTheme`,
  `tPieceClass`. This is most of the downstream work and it retires #0192 by construction.
  Deferred by operator ruling: *"decoration comes later"*.

  **Tier 1 LANDED 2026-07-30 as phase 8** (operator ruling: extend the canonical pipeline
  rather than write a sidecar). The nine Tier-1 tables live in
  `src/corpus/tools/canonical/decorate_*.py` under `canonical_decorate`, not under
  `analysis/`: decoration WRITES the corpus, and A009 permits `analysis → corpus` and never
  the reverse, so a pipeline phase cannot import the harness. Re-keyed `piece → movement` and
  `voice → (track, channel)` STREAM; the old code used the voice only as an opaque label, so
  the substitution is faithful. Gated by invariant 13 (§10) and wired into
  `build_canonical.cmd` before certify.

  **Tier 2 LANDED the same day, as phase 9** — `interpret_*.py` + `canonical_interpret`, gated by
  invariant 14. `tPieceClass` is renamed **`tMovementClass`**: the word `piece` is poisoned in this
  corpus (§12) precisely so a stale reader fails loudly instead of misjoining ids. Two things the
  re-key had to settle rather than port. `tMeta.occasion` does not exist, so a movement's form is
  READ from its own `tMovement.title` and, failing that, from the catalogue work `genre` — and is
  WITHHELD when neither states one (418 of 1,226), because a wrong occasion propagates into a
  confident wrong form type whereas an absent one drops the movement to the structural branch at
  honest low confidence. Tempo markings are not forms (operator ruling 2026-07-30), so `allegro`
  left the ritornello set — 99 movement titles carry the word. And `interpret_section` now takes a
  bar RANGE rather than a `max_bar`, because bars are file-absolute: the retired code split
  `1..max_bar` and so placed a combined-source movement's exordium inside a different movement, in
  well-formed rows whose only fault was the numbers.

  **Correction 2026-07-30:** this bullet also listed `features.py` and `form_digest`. They
  are **not** the decoration stack — they live in `analysis/features/` and `analysis/form/`,
  write no tables, and are the two modules `analysis/run.py` (the harness entry point)
  imports. Listing them here put the harness's own dependencies behind a deferral aimed at
  the Tier-1/Tier-2 table stack, which is why the harness still cannot read `canonical.db`
  even though `canonical_reader` exists. Their repoint is a reader dispatch (first bullet),
  and whether the deferral was meant to cover them is an open operator question, not a
  settled ruling.
- **Rebuild cost.** T1–T7 rebuild entirely; `cells_build`'s df/idf are global aggregates
  and cannot be built partially.

---

## 14. Accepted limitations

- **Written-out repeats are not modelled** (operator ruling: too hard). Two consequences
  must be respected rather than rediscovered: no duplicate comparison may key on note count
  or duration, and an encoding with a written-out repeat must not read as *richer* in the
  quality vector. Concretely enforced: no `selection_rules.yaml` rule keys on `notes` (§6),
  and the vector's count columns are diagnostics, never rank keys.
- **A movement shared between two works** is not representable. The catalogue has real
  cases — `846/1` is listed both as WTC I No. 1 movement 1 and as Notebook A. M. Bach
  No. 29, with the same DB ids. `tMovement.work` is single-valued, so one parent wins and
  the other relationship is lost. Flagged, not solved.
- **Movement boundaries have no authority** for the works that need splitting (§9). The
  population design must infer them from filenames and MIDI markers, which is exactly why
  `boundary_authority` and `boundary_confidence` are NOT NULL — without them the first run
  launders guesses as facts.

---

## 15. Open

- **Whether an `operator` pin may name a junk encoding.** §10.3's non-junk gate and §6's
  pin immunity collide for one state ("that encoding is noisy, use it anyway"); the build
  refuses such a pin at the pin site rather than weakening the gate, and changing that is
  a spec change, hence the operator's. Raised by POP §8a; no pin needs it today.

**Closed by removal, 2026-07-29 — the voice-separation method.** This section's first
entry was "the voice-separation method, and how it earns its `confidence`", called the
hard open problem and said to gate the 2-to-4-voice selection the corpus exists to serve.
It is closed, and not by being solved: a separator was built to the ruled design, measured
against every axis it was meant to unblock, degraded all of them, and the whole voice
surface was excised (§4a, finding 0209). The 223-piece kill is fixed by *not deleting*
(§1) plus a query over actuator or stream counts — never by a voice count. §4a states the
entry condition for reopening: a measurement showing lines beat streams for a named axis.
Do not reopen this because a document once listed it as open.

*(Closed since the first draft, recorded so they are not re-opened: the `vMovement` column
list, in §13; the final-note duration rule, in POP §4b (the F1/F2 rule). The three review
decisions of 2026-07-28 — the §2 encoding-level restatement of the one-source ruling,
§10.4 catalogue-position ordinals with legal gaps, and §5 percussion-as-junk — were
confirmed by the operator the same day and are recorded inline at their sites. Operator
rulings D1–D11 and the accepted D10 deviation are POP §7a.)*
