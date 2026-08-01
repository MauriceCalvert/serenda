---
id: 0235
slug: corpus-writes-ornaments-as-notes-and-the-engine-models-them-as-signs
severity: high
disposition: open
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
