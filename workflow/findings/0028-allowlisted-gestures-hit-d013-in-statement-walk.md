---
id: 28
slug: allowlisted-gestures-hit-d013-in-statement-walk
severity: medium
scope: subject_generator/generate, subject_generator/transform, subject_generator/countersubject
rules: [D008, D013, D015]
disposition: open
blocked_by: []
---

# Allow-listed gestures lead the kopfmotiv pool but their pairs hit D013 parallels in the statement walk, so generate() silently falls back to a plain enumerated subject

## Repro

Committed config (gesture_pool_bias 0.5, the #0027 allow-lists in place).
Funnel probe + a DEBUG compose on Freude C seed 42:

```
python tools/gesture_sweep.py --probe briefs/v1_freude_c.yaml --seed 42
# admitted == reached_pool == {dance_bourree_upbeat, scalar_run_4,
#   scalar_run_6, triadic_ascending_3, triadic_leap_fill}; selected = None

# DEBUG generate() on the same seed:
#   "kopfmotiv seeded by head gesture 'dance_bourree_upbeat'"   (pool[0])
#   "pair from seed 42 rejected: 4 intrinsic statement fault(s):
#        ['parallel_perfect','parallel_perfect','parallel_perfect',
#         'parallel_perfect']"
#   -> retry lands on an enumerated subject; final pair.gesture is None
```

The gesture-born candidates now LEAD the shuffled pool (pool[0] at bias
0.5 is `dance_bourree_upbeat`), so the admission half (#0027) works. They
die one layer later: `_attempt_pair`'s D013/R015 common-offset statement
walk finds parallel perfects in the pair's canonical statement, the
attempt is rejected, and the deterministic retry sequence returns a plain
enumerated subject instead. Across the five batch seeds only Klage Am 99
(`chromatic_neighbour`) survives to render; every Freude gesture is
dropped this way.

## Cause

D013 parallels stay HARD by design (#0027 scope note: correctness, not
calibration -- an allowed gesture cannot license a parallel fifth). The
parallels are intrinsic to the pair's STATEMENT alignment (subject above
CS at the pair's own pitch levels), so they trace to the gesture-vs-CS
coupling, not to the admission gate:

- The CS kopfmotiv is a transform (inversion family) of the subject
  kopfmotiv (countersubject.generate_countersubject ->
  transform.generate_cs_kopfmotiv_candidates). For a bold/wide gesture
  head the inverted prefix plus the CS body solve can sit in parallel
  perfect motion with the subject at common offsets the attack-sampled
  internal gate does not catch but the statement walk does.
- generate()'s retry funnel then does exactly what #0027 says it must
  NOT do: it silently substitutes a plain subject (D015 keeps generation
  going, but the gesture's character is lost without a surfaced signal).

This is the D008 "fix at source" case the #0027 design names explicitly:
"an allowed gesture that keeps hitting [D013] is a signal to fix the
coupling/anchoring at source (D008), not to silently fall back to a plain
subject."

## What this finding asks

1. Diagnose, per leading gesture (dance_bourree_upbeat, triadic_leap_fill,
   ...), WHERE the statement-walk parallels arise -- subject-vs-CS prefix,
   CS body, or the answer alignment -- and fix the coupling at source
   (CS transform/anchoring), so an admitted gesture that the affect lists
   can actually be deployed without D013 parallels.
2. Make the fallback non-silent: when a gesture-led pool yields only
   D013-rejected pairs and generate() returns an enumerated subject,
   surface it (L021-style) rather than dropping the gesture quietly.
3. Re-audition: confirm that, post-fix, the per-affect allow-lists
   (#0027, provisional) actually place curated gestures into rendered
   output for the batch affects, not just Klage `chromatic_neighbour`.

## Relationship to #0027

#0027 (affect-owned gesture admission) is the ADMISSION mechanism:
gestures now reach the pool and lead it, and the line-span obstacle is a
relaxable cost. This finding is the next obstacle the mechanism exposes --
the gesture-vs-CS coupling that trips D013 in the statement walk. It is a
consequence of #0027 landing, surfaced by its funnel, not a regression.
