# Bob, blind, on six of Bach's harpsichord toccatas (2026-10-08)

His request: *"get bob's blind critique on the 6 bach harpsichord toccatas"*. The six are BWV 910, 911, 913, 914, 915
and 916; 912 is left out because `canonical.db` stores only 111 of its bars (toccata.md S1). The reads calibrate Bob
on the music our toccata imitates: what he calls a fault in Bach is, by the override (way_of_working item 4), not a
fault in ours.

**Verdict.**
- **All six are "competent", most "more than competent"**, and every reader heard the sectional chain correctly: the
  flourish, the Adagio, the fugue or fugues, the close.
- **One BLOCKER in about 1,180 bars, and it is Bach's own:** 911, medium confidence. The alto holds a suspension on a
  key the soprano strikes. The stored MIDI holds it so (verified below).
- **The FLAWs Bob names in Bach are the kinds he names in ours:**
  - a part striking a key another part holds (6/6);
  - brief crossings within the one player (6/6);
  - a cell or figure repeated four to nineteen times over one harmony, an episode "marking time" (6/6).

## 1. Method

**The sheet.** One `.note` per WORK, written from `canonical.db` by a scratch script
(`bach_toccata_sheets.py`, the session's scratchpad; recipe below). Read under the runbook's multi-part blind
protocol (S5): one isolated reader per piece, given only `workflow/bob.md`, the `.note` and the score information.
The `.note` holds:
- the work's preferred movements in order, offsets and bars running on;
- each note's corpus bar and beat (the beat in the time signature's unit);
- its value: the MIDI gate rounded to the nearest plain or dotted value, as `tools/research/toccata_digest.py` reads Bach (the
  inter-onset `Duration` truncates a held note in a polyphonic stream);
- its track: the actuator's MIDI order, 0-based;
- no header that names the source; junk notes excluded.

**The pieces.** Neutral names `piece_A` to `piece_F`, shuffled, the key outside the read folder:

| piece | A | B | C | D | E | F |
|---|---|---|---|---|---|---|
| BWV | 911 | 916 | 915 | 914 | 910 | 913 |

**Score information:** `formation: tracks 0-3 harpsichord (one player)`, plus the time signatures and where they
change. The metre is beyond the runbook's one line, added because three works change metre and a printed score
shows it.

**Limits of the sheet, read before the faults:**
- **A track is a MIDI actuator, not a voice or a hand.** Bob read tracks as parts. So "track 3 silent for 100 bars",
  "the bass moves to track 2" and part of the "crossings" are the files' encoding.
- **Rounding a gate to a plain or dotted value cannot express triplets.** 915's 12/16 fugue (stored as 4/4) reads as
  dotted values on a triplet grid, and its 238 "re-strikes of a held key" (piece C, fault 1) are the sheet's.
- **Rounding UP lengthens some held notes,** so part of every work's count of collisions is the sheet's too. 911's
  BLOCKER is not: its gates are read raw below.
- **No tempo:** the corpus dropped it. Several readers say tempo would settle whether a repeated passage sounds
  brilliant or treadmill.

## 2. The six verdicts (reports kept in `output\toccata\bob_bach\reports\`, scratch)

| piece (BWV) | Bob's one sentence | BLOCKER | his biggest named problem |
|---|---|---|---|
| A (911) | "competent ... in places better than competent" | 1 (medium): 165-167 | the alto a step under the soprano in a 9-8 chain, the soprano striking its held keys |
| B (916) | "competent ... and good in places" | 0 | TASTE: the opening Allegro's ritornello returns five times near verbatim; one arpeggio cell x19 (39-48) |
| C (915) | "competent ... and good music" | 0 | the sheet's triplet artefact; then FLAW: episodes idling on one-beat cells x4-8 |
| D (914) | "competent keyboard music with clean harmony" | 0 | FLAW: the fugue never leaves i and v; episodes "rock in place"; "circles rather than travels" |
| E (910) | "competent ... better than competent" | 0 | FLAW (borderline): bar 57, the bass part leaps into the treble and the floor vanishes |
| F (913) | "competent ... more than competent" | 0 | FLAW: about 36 keys struck while another part holds them, many at entries |

**911's BLOCKER, read in the source.** `canonical.db` 911/2 bars 132-134 (piece A's 165-167), actuators 2 and 1. The
held F5 at bar 132 beat 4 has a raw gate of 0.37 of a whole. The soprano's F5 at beat 4.75 strikes inside it, and so
do D♯5, D5 and C5 in the bars after. That is the stored performance of Bach's suspension chain, not the sheet's
rounding. On one keyboard the player lets the alto go a 16th early.

## 3. What Bob faults in Bach, by kind

1. **A key struck while another part holds it** (6/6). Sites:
   - B 85-175;
   - D 18-115;
   - E 90-192, systematic in 101-107;
   - F about 36 times, many at entries;
   - A 165-167, graded a BLOCKER there.

   It is graded a FLAW everywhere else ("a player resolves these silently").
2. **Brief crossings within the one player** (6/6). The part identities behind them are MIDI actuators, so these are
   partly encoding.
3. **One cell repeated over one harmony** (6/6, every reader's main FLAW or TASTE):
   - C: episodes on one-beat cells x4-8 (93-161);
   - B: one arpeggio cell x19 (39-48), and the ritornello x5;
   - E: 21 bars of one broken-chord figure (101-121), "treadmill-like";
   - D: tonic-dominant rocking (91-95, 136-139);
   - F: 18 bars of one repeated-note cell (124-141);
   - A: "the second half stalls" (87-171).
4. **A static key plan** (D, 914/4: nine entries in E minor and B minor only).
5. **Thin or abrupt endings** (A, B, D): a bare-octave final sound, a short Picardy chord, a bare tonic bass.
6. **Passing parallels** (B, D, E): all graded inaudible or passing.

## 4. What this means for our gates

- **Bob's repetition complaint is not a reason to refuse a sequence.**
  - He names Bach's own one-cell episodes and long sequences, in every work, as FLAWs or TASTE, never BLOCKERs.
  - So the "one machine" that stops `toccata_implement.md` D2 is, where it matches these sites, a fault Bach writes.
  - The override needs the site shown: the bars above are that showing (way_of_working item 4).
- **A key struck while another part holds it, and a brief crossing, are Bach's too.**
  - These are our checker's `voice_unison` / `part_collision` and crossing warnings, and S6q.6's "the top's 16th
    strikes the alto's held key".
  - Graded a FLAW on ours, they are discounted fault by fault where the shape matches.
  - Graded a BLOCKER (911's case), the precedent is now on record. It must still be shown for the bar in question,
    not assumed.
- **Bob hears form.** All six reads named the sections and their joins correctly, from notes alone. His verdicts on
  our toccata's chain (S6p's R7, read blind) can be trusted as readings of form, not only of faults.
- **His uncertainty is tempo.** Where a passage's verdict hinges on "brilliant or marking time", a render for the
  operator's ear settles it, not Bob.

## 5. Recipe

The scratch script's call (it reads `canonical.db` read-only and writes the six sheets, their prompts and the key):

```
.venv\Scripts\python.exe <scratchpad>\bach_toccata_sheets.py D:\projects\serenda\corpus\canonical.db <repo> output\toccata\bob_bach\read output\toccata\bob_bach\key.csv
```

If these reads are wanted again (another population, or the same after a corpus rebuild), the script belongs in
`tools/` with a test that refuses a sheet naming its source. That is not done here.
