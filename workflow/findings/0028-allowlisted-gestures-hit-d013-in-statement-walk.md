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

## Full-vocabulary evidence (2026-06-16)

The repro above used Freude's small provisional allow-list. To test the
coupling obstacle across the WHOLE vocabulary, a test affect/genre/brief
was added that admits every head gesture:

- `data/rhetoric/affects/full.yaml` (affect `Full`): `allowed_gestures`
  lists all 23 head gestures; tonal knobs mirror Freude so the gesture
  list is the only variable.
- `data/genres/full.genre.yaml` (genre `full`, `default_affect: Full`),
  registered in `planner.formal_planner.GENRE_{DEFAULT,MIN}_BARS` /
  `GENRE_BARS_RANGE` (invention-shaped geometry).
- `briefs/full.yaml`; `tools/gesture_sweep.py` gained `--brief/--out` so a
  single brief can be swept to a SEPARATE report without clobbering the
  committed #0027 one.

Sweep over the five batch seeds at `gesture_pool_bias` 0.5 and 1.0
(`workflow/gesture_sweep_full.md`):

- Admission works at scale: ~15/23 gestures clear the allow-list + e/f/g
  legality and reach the pool (vs the handful Freude admits). Five die at
  the admission legality wall `chord_membership_e` (both chromatic
  descents, `rhythmic_hammer`, `rhythmic_repeated_accel`,
  `triadic_ascending_4`) -- the expected #0027 do-not-fix deaths, NOT this
  finding.
- **Of the ~11 that reach the pool, only `triadic_leap_fill` and
  `triadic_wide_4` ever survive to render -- on every seed and at both
  bias levels.** Every scalar / compound / rhythmic / chromatic gesture
  reaches the pool and is then lost. The invariance under per-seed pool
  reshuffling (`kopfmotiv.py` `rng.shuffle`) rules out ordering luck: the
  loss is systematic to the head shapes -- the gesture-vs-CS coupling this
  finding names, not admission and not pool promotion.

So this finding's obstacle is GENERAL: the D013/R015 statement-walk death
is the single gate standing between essentially the entire curated
vocabulary and rendered output. Fixing Ask 1 at source is what unlocks the
vocabulary as a whole, not just individual Freude heads.

Scope note: the full-vocabulary sweep demonstrates the COLLAPSE (only the
two triadic heads render); it does not by itself attribute each lost
gesture to D013 vs an earlier continuation-gate failure -- the winner-
take-all `selected` stage masks a loser's exact death gate. A per-km
continuation+statement-walk funnel would attribute it, but was judged not
worth a byte-identity-sensitive `generate()` refactor given the mechanism
is already root-caused; the at-source fix (Ask 1) does not depend on that
attribution.

Tooling caveats surfaced during the run, worth their own finding if
`gesture_sweep.py` becomes the audition workhorse: (i) override copies
under `output/gesture_sweep/` went missing / lost keys mid-run
(`tunables_b0_0.yaml` vanished, crashing 4/5 bias-0.0 probes;
`tunables_b1_0.yaml` later lacked `oscillation_penalty`); (ii) the
orchestrator block-buffers stdout (no live progress) -- it should run with
`-u` or flush per probe. Separately, `briefs/full.yaml` seed 13 is fully
infeasible at every bias ("No subjects survived") and wants isolating
(genre config vs seed-specific).

## Diagnosis (2026-06-16) + partial progress

Repro confirmed (Freude C 42, bias 0.5): `pool[0] = dance_bourree_upbeat`,
admitted == reached_pool, `selected = None`. The parallels arise in the
**CS body solve**, not the answer: for a wide gesture head the CS-prefix
inversion transform rejects every candidate
(`transform.py:246-298` `_adjust_for_consonance`, attack-sampled, returns
None for all strategies on a bold head), so the CS body is solved freely
with no anchored prefix; its line then sits in parallel-perfect motion
with the subject at the kopfmotiv-junction common offset created by the
subject's **sustained** gesture-head apex note. The solver's coupling
gates miss it because they are **attack-sampled and degree-collapsed**:
the strong-beat vertical check (`solver.py:184-240`) and the
parallel-perfect avoidance (`solver.py:406-432`,
`_build_parallel_forbidden_pairs` `:754-777`) sample the subject only at
the CS's own attack indices, in the `%7` degree domain -- so they never
see (i) a CS attack during a sustained subject note, nor (ii) the
explicit octave realization the statement walk reads
(`_pair_statement_faults`, generate.py).

Ask 2 (non-silent fallback) -- **DONE.** `generate._log_statement_rejection`
now emits an L021-style WARNING when a gesture-born pair is dropped by the
statement walk, naming the gesture and pointing here; a plain enumerated
rejection stays INFO. Verified on the repro (the
`dance_bourree_upbeat` drop now warns) and locked by two falsifiable
caplog tests in `tests/sg_generate_test.py`.

Asks 1 + 3 (fix the coupling at source; re-audition) -- **deferred,
open.** The at-source fix is a CP-SAT coupling change: drive the CS
solve's parallel/consonance constraints over the **union of common
offsets** of CS and subject (including CS attacks during sustained
subject notes), and constrain against the realized **pitch-level**
contour, not just the `%7` degree class; secondarily, make
`generate_cs_kopfmotiv_candidates` yield an anchored prefix for wide
heads instead of collapsing to zero candidates. This is a deep,
regression-prone solver change (cf. #0023, where the analogous naive
patch regressed other pieces) and is intentionally left for a focused
pass; the non-silent signal above makes its absence visible meanwhile.
