---
id: 0235
slug: corpus-writes-ornaments-as-notes-and-the-engine-models-them-as-signs
severity: high
disposition: implemented
scope: src/subject_mining/mine.py, src/checker/piece_checker_repetition.py, src/analysis/proof/corpus_check.py, src/common/domain_note.py
rules: [S001, A007, E003]
blocked_by: []
---

# Nothing bridges the corpus's written-out ornaments to the engine's ornament SIGN

The engine models an ornament as a **sign**: `Note.ornament` carries a `VALID_ORNAMENTS`
token, is planner-owned, and "the `.note`/`.mid` writers ignore it (a sign is realised by
the player)". The corpus models an ornament as **notes**: a trill in `canonical.db` is
twenty-one alternating semiquavers, because that is what the MIDI holds.

No pass converts between them. Every attempt to feed real Bach into the engine therefore
meets its ornaments as structural material, and this single cause produces three unrelated-
looking failures.

## Repro 1 -- the checker reports 26 errors over real Bach, all of them ornaments

`tools/analysis/corpus_check_cli.py --catalog BWV --work-genre invention` runs the engine's
own `check_piece` over the 15 two-part Inventions (rung R6 of the divergence study):

```
TOTAL errors=26 over 14 of 15 movements
  literal_repeat:error             7
  parallel_perfect:error          19
  unprepared_dissonance:warning   15
```

Every one of the 26 sits on a written-out ornament. BWV 778's lower voice in bars 16-17 is
literally

```
47 48 47 48 47 48 47 48 47 48 47 48 47 48 47 48 47 48 47 48 47
```

-- a trill. It produces the `literal_repeat` ("loops a 2-event cell 36x") AND all four of
that movement's `parallel_perfect` flags, because each `47 -> 48` step, read as a
structural voice move against the upper voice's real `67 -> 66`, is a parallel twelfth.
The remaining movements are the same shape: BWV 773's flags are a trill on 79/80 in the
upper voice and one on 55/56 in the bass, BWV 786's is a whole-tone trill on 64/66, BWV
780's is a trill on 74/75.

Classification of all 19 `parallel_perfect` errors: **19 of 19** occur at a step of an
a-b-a-b oscillation of at most a whole tone, involving the flagged pitch. (An automated
test scoring the four notes ENDING at the fault attributes 15 of 19; the four it misses --
BWV 773 at 7/2, 47/2, 51/2 and BWV 786 at 15 -- are cases where the fault IS the trill's
first step, so a backwards-only window cannot yet see the alternation. They were confirmed
by reading the passages.)

**Real Bach's counterpoint passes.** The residue after ornaments is zero, and six of the
fourteen expressible movements are error-free outright.

## Repro 2 -- the miner refuses BWV 772 for the same reason

`mine.py:55-56` requires every note of the subject and countersubject window to be at
least a semiquaver (`_GRID_MIN = Fraction(1, 16)`). Invention 1 fails it:

```sql
SELECT n.Duration, COUNT(*) FROM tNote n JOIN tActuator a ON a.ID = n.actuator
WHERE a.movement = 1385 GROUP BY n.Duration ORDER BY CAST(n.Duration AS REAL) LIMIT 4;
-- 0.010416666666666666 | 2     (1/96)
-- 0.020833333333333332 | 16    (1/48)
-- 0.03125              | 2     (1/32)
-- 0.0625               | 337   (1/16)
```

The eighteen sub-semiquaver notes are the bar-1 written-out ornament. The grid floor is
correct -- those durations are not composable (`VALID_DURATIONS`) -- but it is rejecting an
ORNAMENT, not a subject the engine cannot hold. Collapse the ornament to a sign and BWV
772's subject fits the grid exactly.

## Why this is one defect and not three

The literal-repeat law, the parallel check and the miner's grid floor are each correct as
written. What is missing is the boundary pass: nothing reduces a corpus movement's
written-out ornaments to `Note.ornament` signs before the movement enters the engine's
note domain. Adding an exemption to each consumer would be three fixes for one cause, and
would leave the fourth and fifth consumers to discover it again.

## Fix

An ornament-collapse pass at the corpus/engine boundary, reducing a detected oscillation
or ornamental group to its structural note plus a `VALID_ORNAMENTS` sign. It belongs on the
READ side (`analysis.io` / `subject_mining`), not in the corpus: `canonical.db` should keep
recording what the source holds.

Detection is well-posed for the common cases and must ship with fixtures it REJECTS (E007),
because the failure mode is over-collapsing real material: a genuine alternating figure --
Bach writes those too -- must survive. The reject fixtures should include a two-note
oscillation that is thematic rather than ornamental.

## Not fixed by this

Whether `Note.ornament` covers the vocabulary actually present in this corpus (mordent,
trill, turn, appoggiatura, slide) is unmeasured. Measure before asserting.

## Notes

Both repros come from the Bach-vs-engine divergence study. This finding is the gate on its
rung R1 (inject Bach's subject): until it lands, the minable slice excludes BWV 772, and
rung R6's ceiling reads as 26 errors against real Bach when the true figure is 0.

## Resolution

`analysis.io.ornament_collapse` re-encodes a sub-floor group as one structural note plus a
`VALID_ORNAMENTS` sign; `analysis.io.canonical_stream` is the ONE place the corpus becomes
engine-shaped notes, so the pass runs once and every consumer reads through it (A007).
R6 over the 15 Inventions goes **26 errors -> 10**, and error-free movements 6 -> 10 of 14.

**The discriminator is categorical, not a threshold.** A note below `VALID_DURATIONS`'s 1/16
floor is one the engine cannot compose (L006), which by S001 is performance and not score.
Measured over the slice: 1,260 sub-floor notes in `{1/32, 1/48, 1/24, 1/64, 3/64, 1/96}`, and
NOT ONE on-grid two-pitch alternation of six notes or more. So the engine's own rhythmic
vocabulary separates the populations and no number had to be chosen to make it do so.

`VALID_ORNAMENTS` was measured, per the open question above, and was too short: it held only
`trill`, and the corpus's groups are bimodal (2-5 notes against 8-72). `mordent` was added,
split from `trill` by whether the group fills a BEAT -- a metrical fact the movement states,
never a note count.

### Three claims in this finding were wrong, and are corrected here

1. **"Every one of the 26 sits on a written-out ornament" is false.** Four are on-grid Bach
   figuration that no ornament pass may touch: BWV 774's octave drums (`57 45 57` and
   `74 74 62`, quavers) and BWV 783's arpeggios (`76 80 76 73`, `73 76 78 76`). They are a
   separate cause -- **#0236**.
2. **BWV 772 holds 32 sub-semiquaver notes, not 18.** The finding omits `1/24 x12` entirely,
   and its own list (`1/96 x2, 1/48 x16, 1/32 x2`) sums to 20.
3. **`_grid_fits` rejects the COUNTERSUBJECT, not the subject.** BWV 772's head is
   `60 62 64 65 62 64 60 67` (C D E F D E C G), every note at 1/16 and already on-grid. The
   follower enters at tick 3000; the ornament at ticks 3360-3520 falls in the countersubject
   window `[entry, 2*entry)`.

### What is NOT closed

* **Compound ornaments** (an approach figure running into an alternation) are REFUSED, not
  guessed at, and the R6 driver prints each one. Six `parallel_perfect` errors survive
  because of it -- **#0237**, which carries the resolution path.
* **The four on-grid figures** -- **#0236**.
* **Criterion 5 (round trip) is partial by construction, not by omission.**
  `output.ornament_realise` re-expands a sign into strict 1/32s from the UPPER auxiliary
  while the corpus wrote 1/24+1/48 from the MAIN note, and a sign does not record how many
  alternations the player made. Structural pitch, onset and span round-trip; the written
  notes cannot. Pinned by `check_round_trip_preserves_the_structural_pitch_and_span`.
* **Criterion 2 (`mine_pair` accepts BWV 772) is NOT delivered.** The miner reads three
  committed `.note` fixtures under `data/mined_subjects/`, never the DB, and BWV 772 is not
  among them; `MinedSubjectSource` has no production caller (every model wires the CP-SAT
  `DEFAULT_SUBJECT_SOURCE`). A009 additionally forbids `subject_mining` from importing
  `analysis`, so the collapse can only reach the miner through a written `.note`. The
  operator chose a `tools/` collapsed-`.note` writer for that; it is not built here.
