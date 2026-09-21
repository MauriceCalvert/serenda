---
id: 465
slug: dominant-pedal-episode-holds-its-pedal-for-one-rep
severity: medium
disposition: implemented
scope: episode.render_repetition_solve._prep_pedal_win, episode.render_seams._pedal_follower
rules: [D013]
blocked_by: []
---

# A dominant-pedal episode holds its pedal for one rep, then doubles its hands at the octave

## Problem

Invention E/1126 (composes since #0438, 0 errors; worktree `f0438-construction-asserts`), episode bars 38-39 over
V/V then V "prep" slots. The trace reads `L2e Episode bar 38: dominant pedal in voice 1 (prep zone, rep 0)`, so only
the first of four reps is a pedal. Blind Bob (2026-09-16):

- bar 38: the bass B2 holds two beats, then at beat 3 leaves for F#2-F#3-A#3-C#4. The pedal does not hold.
- bar 39: both voices sound nothing but a B major chord, in octaves on beats 1, 2 and 3 (B4/B3, B4/B3, B5/B2).
  Beats 2 to 3 are octaves in contrary motion, beat 1 is approached by an exposed octave, and the leading tone D#
  is doubled at 4.50. The "pedal" is B3 re-struck, not held.
- 37:4 into 38:1: parallel octaves, both voices falling 17 semitones (the stretto entry's seam into the episode).
- The dominant tension resolves at 40:1, and the close then cadences twice more.

## Analysis (summary, not traced)

A dominant pedal in Bach holds under the whole preparation, and the upper voice moves over it. Here the pedal is a
per-REP treatment (rep 0), and the remaining reps render as ordinary episode figures. So the "prep zone" spans two
bars but the pedal covers half a bar, and the later reps' two lines land on the same chord tones an octave apart.
Open questions: why the pedal is scoped to one rep; whether the later reps' certified exchange or arpeggio is judged
against the pedal at all; and whether the 37-38 parallel octave is the seam veto missing the pedal's first note.

## Repro

```
.venv\Scripts\python.exe tools\compose.py --genre invention --home-key E --seed 1126 --out output\f0465 --no-pdf --mechanical
```
(Needs #0438's pedal seat. Before it, this seed refused.)

## Root, traced (2026-09-17, master `c6715b4d`)

**The repro has shifted.** After #0463's re-sweep and #0368, invention E/1126 still composes (41 bars, 0 errors), but
bars 38-39's four prep reps are all `realised by plain certified arpeggio` and no rep holds a pedal (no
`dominant pedal` trace line). The symptom is the same: bar 38 bass F#2 F#3 A#3 | F#2 F#3 A#3 C#4, and bar 39 both
hands on B-major chord tones only (B2 B3 B2 B3 B2 B3 D#4 under B4 D#5 F#5 ...), octaves on beats 1-3.

**Why a prep zone gets a pedal for at most the reps the arpeggio declines.**
- `render_repetition._realise_rep` tries the finding-0314 certified arpeggio FIRST, prep reps included.
- Its comment promises "the arpeggio rides the top while the bass HOLDS its pedal". The arpeggio does ride the
  leader on a prep rep (`render_certified_arpeggio`, `arpeggiate_leader = frame.is_prep_rep or ...`), but the other
  voice is `arpeggio_dovetail_candidates`' ordinary SUPPORT line, which steps through the chord. It is not a pedal.
- The held dominant pedal (`render_repetition_solve._prep_pedal_win` -> `_pedal_follower`) is reached only on the
  transform/joint-solve path, after the arpeggio has declined.
- So the old E/1126 held a pedal for rep 0, the one rep the arpeggio could not seat, and the new one holds none.

**What a fix needs first.**
- **Bach.** Over the inventions' dominant-preparation zones: does the bass hold one note through the whole zone, or
  re-strike it per half-bar or per beat? What does the upper voice do over it? `render_certified_arpeggio` cites
  BWV 779 b12.
- **Continuity.** A per-rep realisation re-starts at every rep boundary, so a pedal that holds across the zone must
  be a zone-level decision (the prep span), not a rep-level one.
- **Seam.** 37:4 -> 38:1 parallel octaves from the original report: re-check on a repro that sounds a pedal.

## Operator ruling 2026-09-21

**THE HOLD OWNS THE WHOLE STRETCH, AND THE BACH MEASUREMENT FOLDS INTO THE SAME SESSION.**

The device is currently offered bar-fragment by bar-fragment and loses to an ordinary figure almost
every time, so no long-held bass ever survives. The finding already establishes why that cannot be
repaired at the fragment level: a per-rep realisation restarts at every rep boundary, so a pedal
that holds across the zone must be a ZONE-level decision -- the prep span -- not a rep-level one.

So: the bass holds one note through the entire build-up and the upper hand moves over it. Mine what
Bach's bass actually does under a build-up (hold, or re-strike each beat) inside the SAME session
and let it shape the realisation -- do not split that into its own session, which only delays the
work by one hop. Ear check after, as verification.

**READY FOR CODE.** This finding carries the operator's ruling and needs no further input from him before it is merged. A code session may take it end to end.

## Resolution (2026-09-21, `s/f0413-ep2`)

**Implemented. The hold owns the whole stretch, the Bach measurement was taken in the same
session, and both halves of the ruling are delivered on the repro: the bass holds ONE note
across the entire two-bar build-up and the upper hand moves over it.**

### The Bach measurement the ruling folded in

`tools/probe_dominant_pedal.py` (new). It prints and writes nothing:
`data/mined/inventions/provenance.json` is staged against a corpus generation the rebuild
retired, and re-staging the slice is a campaign, not a line in this session.

Over BWV 772-786, two actuators. A PARK is a maximal run of lower-voice notes on one MIDI
pitch spanning at least a bar; it is a PEDAL when the upper voice keeps moving over it
(>= 3 notes a bar), which separates a real pedal from a held final chord.

**12 parks, 6 of them pedals. FOUR OF THE SIX ARE ONE HELD NOTE. The two that re-strike
carry 2 attacks across ~1.2 bars -- about one a bar, never one a beat and never one a
half-bar. The one DOMINANT pedal, BWV 774 b29, is a single note over 2.17 bars with the
upper voice running 5.54 notes to the bar over it.** So: hold; 1-2 bars; and the hand above
keeps running its own figure.

### The root, and it was three things

1. **The device lost to an ordinary figure, fragment by fragment.** `_render_repetition`
   tried the finding-0314 certified arpeggio on prep reps, and its comment claimed the BWV
   779 b12 case -- "the arpeggio rides the top while the bass HOLDS its pedal". It does not:
   the arpeggio's other voice is `arpeggio_dovetail_candidates`' ordinary SUPPORT line, which
   steps through the chord. Measured on the repro, invention E/1126 bars 38-39: reps 0 and 2
   held a pedal, reps 1 and 3 took an arpeggio -- pedal, figure, pedal, figure across one
   two-bar zone.
2. **What the pedal did sound was re-struck, not held.** `_pedal_follower` emitted one note
   per BAR SEGMENT, and its docstring promised "`_tie_suspensions` merges the bar attacks into
   held notes". That was true when it was written. #0037 rewrote the tie to test what a
   suspension IS -- a dissonance held and resolved down by step -- and a consonant pedal
   passes no such test, so **nothing has merged a pedal since**. The claim was never
   re-checked; this finding's original Bob read ("the 'pedal' is B3 re-struck, not held") is
   that regression, unrecognised.
3. **The upper hand restated the head instead of running.** A two-bar build-up was tiled with
   four half-bar statements of the same fragment. Over a bass that does not move, that is the
   fragment-by-fragment treatment the ruling condemns, wearing the other hand.

### What changed

- **`render_seams.prep_zone`** (new): the maximal CONTIGUOUS run of dominant-prep slots
  containing an onset, clipped to the episode. Contiguous slots are ONE build-up however many
  chords they spell (a V/V slot and the V after it); a non-prep slot between two makes two runs.
- **`_pedal_follower` emits ONE note** over its span, and takes its anchor at the ZONE's
  opening rather than the repetition's -- a V/V slot and a V slot need not name the same local
  key, so a per-rep anchor could seat two different pitches inside one build-up. Its
  `bar_length` parameter is gone with the bar split.
- **`render_seams.hold_pedals`** (new), called from `_finalise_notes`: joins the zone's
  repetition-by-repetition notes into the one held note. It is a reconstruction of notation
  intent, like `tie_suspensions`, not a repair of an arbitrary surface -- only the pedal
  voice, only inside a zone it was seated to hold, only at the pitch it holds, only
  contiguous. The zone travels on `_LoopWin.pedal_zone` ->
  `RepetitionResult.lower_pedal_zone`; the free tail over a prep span carries its own, so the
  statements' pedal and the run-on's pedal are one note.
- **The arpeggio is excluded from a prep rep** in `_render_repetition`, as the two certified
  exchange paths already were. The pedal is reached on the transform path, where it has always
  lived.
- **A dominant-preparation episode plans at most `_PREP_STATEMENTS` (2) statements**
  (`episode_planner_build._fill_schedule`, on `device == PREP_DEVICE` -- a fact the planner
  has, unlike the harmonic grid, which is built after it). The run-on takes the rest of the
  stretch, and over a prep span the run-on is the held pedal with a SOLO figure line above it
  (`_free_tail_pedal_voices`). Two is the bound the rest of the system already uses for an
  unchanged shape: the checker calls the third copy an error and the operator's 2026-08-14
  contour ruling says the same.
- **`_pedal_seam_tail`** reads the same zone anchor, so the seam veto predicts the pitch the
  pedal actually sounds.
- `_no_crossing` moved to `episode.voice_leading.line_clears_constant`, beside `is_crossed`:
  the same predicate for a varying line against a voice that does not move.

### Confirming composes

`invention E/1126` (the repro): 41 bars, **0 errors**. Bars 38-39 = offsets 37.0-39.0:
**B2, ONE note, duration 2.0** -- the whole build-up, the shape of BWV 774 b29. Over it the
upper hand runs `D#4 E4 F#4 E4 D#4 F#4 E4 D#4 C#4 E4 D#4 C#4 D#4` on `circolo_down` /
`turn_static` figures. The alternating arpeggio is gone; so are the bar-39 B-major octaves the
original report named.

`invention C/1000`: 37 bars, **0 errors**; its prep zone is **G3, ONE note, two bars**.

### What the ear said, and what it did not say

Blind Bob read the error-clean E/1126 mid-session, given nothing but the notes. He called the
dominant pedal *"a correct structural choice"* and refused the PIECE for its subject: *"the
subject's head is five repetitions of one pitch ... fix the subject; nothing downstream of it
can be fixed while it stands."* That is #0497's territory and the operator's own recorded
position; it is not reachable from the episode layer, and it is why E/1126 will not audition
whatever this finding does.
