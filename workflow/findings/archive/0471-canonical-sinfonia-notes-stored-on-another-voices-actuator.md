---
id: 471
slug: canonical-sinfonia-notes-stored-on-another-voices-actuator
severity: medium
disposition: wontfix
scope: corpus.tools.canonical
rules: []
blocked_by: []
---

# canonical.db stores some sinfonia notes on another voice's actuator, so actuator-based analysis misreads the entries

## Problem

The countersubject span mine (`tools/mine_countersubject_span.py`, 2026-09-17) locates exposition entries by
imitation, per actuator. In four of the fifteen sinfonias an entry's first note, or a note in unison with another
voice, sits on the WRONG actuator in `corpus/canonical.db`:

- **BWV 788** (Sinfonia 2): the alto's first note at bar 3 is stored on the bass's actuator.
- **BWV 789** (Sinfonia 3): the alto enters at 3+5/8, but its unison notes (E5 at 3+3/4, D5 at 4+1/4) are stored on
  the soprano's actuator, so no actuator carries the alto's head and no leader is found at all.
- **BWV 792** (Sinfonia 6): the alto's first note (E4) is stored on the bass, so the entries are located an eighth
  late.
- **BWV 801** (Sinfonia 15): the bass entry's first note at bar 4 is stored on the soprano, so the bass statement is
  located a bar early (L = 2 bars instead of 3) and the soprano's window-2 countersubject span reads 14, which
  includes that stray bass note.

The pattern (a unison, or a voice's first note coinciding with another voice's note) suggests the loader's
note-to-actuator split resolves shared or coincident notes by track order, not by the voice that owns them.
That is an inference from four cases, not yet read in the loader.

## Repro

`python tools/mine_countersubject_span.py --db corpus/canonical.db` from the main checkout, then read the
`imitation_located.movements` rows for BWV 788, 789, 792 and 801 in `data/mined/_corpus/countersubject_span.yaml`
(`meta.no_leader` lists 789). The mine's readme section *Known corpus defect* records the notes and onsets. Confirm
against the source MIDI of each movement (`tFile` path) that the note belongs to the other voice.

## Coverage

Four sinfonias found by one analysis that needs a voice's head intact. Not yet surveyed: the other sinfonias, the
inventions, the WTC fugues, any file whose voices share notes in unison.

## Impact

Every actuator-based reading of those movements: entry detection, per-voice spans and contours, the per-actuator
gesture and figure mines. The span law's data carries one polluted line (BWV 801, span 14, in the 2-bar class of
77); it sets no ceiling (BWV 795's 15 does) and moves the draw by one line in 77, so the span law is not blocked.

## Fix sketch

Read `src/corpus/tools/canonical/`'s note-to-actuator assignment for a type-0 / type-1 file where two voices meet
in unison, find where a coincident note is attributed, fix it at source, rebuild with
`tools\corpus\build_canonical.cmd` (certify is its final gate), and re-mine `countersubject_span.yaml` and the other
actuator-based mines.

## Resolution

**WONTFIX: the premise is refuted, and what is left is REFUSED work.** The fix sketch says to
read the note-to-actuator assignment, find where a coincident note is attributed, and fix the
rule at source. Read on `s/f0473-corpus2` (2026-09-21). **There is no such rule.**

- `midi_load/note_pairing.NotePairer` holds pairing state **per chunk**, keyed on
  `(channel, pitch)`, and never alters a note's `number` (its chunk index). A unison across two
  chunks cannot truncate — SPEC section 8 clause 4 — and a note-off in one chunk cannot close a
  note in another.
- `plan_actuators.plan_actuators` groups strictly by each note's own `(number, channel)` and
  sorts the distinct pairs for the ordinal. Nothing reads pitch, register, adjacency or "which
  voice this looks like".

So a note's actuator IS the stream the file wrote it on, and certify invariant 3 already re-reads
every source and re-counts the distinct pairs per movement, which would catch any drift.

### The measurement on the four named movements

Read with the loader's own `read_source`, against the corpus rebuilt 2026-09-21:

| BWV | streams | cross-stream unisons | `overlap_truncated` |
|---|---|---|---|
| 788 | (4,11) (5,12) (6,13) | 0 | 0 |
| 789 | (1,0) (2,0) (3,0) | 0 | 0 |
| 792 | (4,11) (5,12) (6,13) | 0 | 0 |
| 801 | (1,0) (2,0) (3,0) | 4 | 0 |

**Nothing is merged and nothing is lost.** 788, 789 and 792 hold no coincident same-pitch note
across streams at all, so there was never a unison to resolve. 801 holds four, and every one is
kept on its own stream — both voices' notes present, which is the opposite of the finding's claim.

**The named notes are exactly where the FILE puts them, and in 789 they are the soprano's.**
BWV 789 is 4/4 at ppq 240, so a bar is 960 ticks and bar 3 begins at 1920. The two notes the
finding names — "E5 at 3+3/4" and "D5 at 4+1/4" — are tick 2640 pitch 76 and tick 3120 pitch 74,
both on track 1, the stream whose median pitch is 74. Each is held 480 ticks, a half note, while
track 2 (median 66) states the subject in eighths from tick 2520. A sustaining upper voice under
a moving middle voice is a three-part texture, not a mis-filed note. In 788 and 792 the picture
is the same shape from the other side: the file writes a middle-voice entry on the lowest
*stream* and long held notes on the middle one. That is the transcriber's packing, recorded
faithfully.

### What the finding is actually asking for

"The voice that owns them" is not a fact the corpus holds. `tActuator` is a producer of sound,
`tActuator.ordinal` is MIDI order and not register, and **there is no `tVoice` and no
`tNote.voice`: separation was built, measured, and degraded gait, contour and imitation — it is
REFUSED work, not deferred** (CLAUDE.md, *Musical Analysis*; ENT E5/E6/E7). Re-attributing a note
from the stream that carries it to the voice it "belongs to" IS voice separation. So the fix this
finding asks for cannot be built, and nothing here needs a rebuild to prove: the corpus already
agrees with its sources note for note.

### The reachable half, built

The behaviour the finding alleged was broken had **no fixture**. SPEC clause 4 stated it in prose
and nothing proved it, while the neighbouring cross-CHANNEL unison (one track, two channels) was
pinned — and the cross-TRACK, same-channel case is precisely the sinfonia shape, since 789 and
801 write all three voices on channel 0. Two fixtures added to `canonical_load_notes_test.py`:

- a cross-track unison on one channel keeps BOTH notes, on actuators 1 and 2, untruncated;
- a coincident note stays on the stream that wrote it even when the LOWER-numbered stream sounds
  ABOVE the higher-numbered one — the shape most likely to tempt a future rewrite into deciding
  attribution by register.

Both would fail against the implementation this finding inferred, which is what makes the
refutation permanent rather than a paragraph.

### Left for the owner of `data/mined/`

`data/mined/_corpus/_readme.md` carries a section headed **"Known corpus defect: a note stored on
another voice's actuator"** (around line 203) repeating this finding's refuted claim and saying
"the defect is fixed at source, not here". It is not a corpus defect and there is nothing to fix
at source. That file is `data/mined/`, held by another session, so it is named here rather than
edited. The mine's real assumption — that one actuator is one voice through an exposition — is
what breaks on these four movements, and `mine_countersubject_span.py` is where it lives.
