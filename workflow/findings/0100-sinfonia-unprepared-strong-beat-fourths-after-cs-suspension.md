---
id: 100
slug: sinfonia-unprepared-strong-beat-fourths-after-cs-suspension
severity: medium
scope: episode (consort interior verticals), cadence/entry renderer
rules: [D012, D008]
blocked_by: []
disposition: implemented
---

# Three-voice sinfonia carries unprepared strong-beat fourths (R015 hard errors) after the #0092 CS-suspension work

## Origin

Surfaced at the orchestrator's Bob gate for #0079 (consort register floor),
2026-06-25. #0092 (CS suspension reification + strong-beat-dissonance price)
was auditioned only on the **two-voice invention** before merge; its effect on
the **three-voice sinfonia** was not gated. Reconciling #0079 onto #0092 and
reading the combined sinfonia trace exposed three `unprepared_dissonance`
hard errors that are present in the #0092-only render too — i.e. #0092-era,
not introduced by #0079.

## Repro

`python tools/compose_cli.py briefs/sinfonia_probe.yaml --seed 42 --out output/x`
→ `output/x/sinfonia_C_42.trace` reports (post-#0079, on mainline):

```
Faults: 3 error(s), 15 warning(s)
19.1: [error] unprepared_dissonance -- voices (0,1): interval class 5 (86 vs 81) strong beat, neither prepared (R015)
25.1: [error] unprepared_dissonance -- voices (0,1): interval class 5 (79 vs 74) strong beat, neither prepared (R015)
31.1: [error] unprepared_dissonance -- voices (0,1): interval class 5 (77 vs 72) strong beat, neither prepared (R015)
```

All three are bare perfect fourths between the **upper voice pair (0,1)** on a
bar downbeat, neither step-approached nor suspension-prepared. 31.1 is bar 32
beat 1 — the final cadence region, where #0092 reifies a suspension-4-3 tell.

The same three offsets appear in the pre-#0079 render (mainline at the #0092
tip), confirming the cause is the CS-suspension/strong-beat-dissonance work
landing in the three-voice consort, not the register fix. #0079's register lift
reduced the sinfonia's total from **60 → 3** errors; these three are the
counterpoint residue it does not touch.

## Diagnosis (to confirm at build)

`strong_beat_dissonance_penalty` (lifted 0→25 by #0092) discourages **unprepared**
downbeat dissonance and licenses the **prepared** suspension — but it is a cost
term in the CS solve, not a hard guard, and in the three-voice texture the upper
pair can still land an unprepared fourth on the beat when the suspension is
voiced against the subject (the lower fixed voice) rather than the co-upper voice.
Either the SBD price is not reaching the (0,1) vertical in the K-voice consort
solve (cost-term inertness, [[episode-solver-two-cost-paths]]), or the cadential
4-3 is voiced such that the resolution leaves a bare fourth above. The fix is at
source in the consort CS / joint solve (D008 — no downstream patch), making the
strong-beat fourth either prepared (suspension/step) or avoided.

## Acceptance

A clean sinfonia compose (seed 42 + others) reports **zero** `unprepared_dissonance`
errors from R015, with the #0092 prepared suspensions intact (the cadence keeps its
4-3 lean) and #0079's register floors unchanged. Falsifiable fixture: a sinfonia
whose CS solve, before the fix, lands an unprepared strong-beat fourth in the upper
pair must be rejected by a test asserting the (0,1) downbeat vertical is prepared.

## Relation

#0092 (the CS-suspension work that surfaced this; its gate audited only the
two-voice invention), #0079 (the register fix this rode in behind), #0081 (consort
middle/floor — same three-voice consort subsystem). See
[[episode-solver-two-cost-paths]] (a cost term inert on one solve path).

## Resolution

**Root cause (not the CS solve).** The faulting (0,1) verticals are NOT decided
by the countersubject solve and its `strong_beat_dissonance_penalty`; they are
decided by the **consort cadence interior voice**. The three sinfonia faults sit
in cadence bars (19/25/31 = the cadence approach of the bar-20/26/32 cadences).
The cadence renderer (`cadence_renderer.render_cadence`) stamps the structural
soprano (voice 0) + bass (voice 2), then fills the interior (voice 1) with
`render_middle.layer_interior_voice` — a free line solved against the frozen
outer pair by the SINGLE-voice DP `solver_path._find_path` (the second of the
two melodic-cost paths). That path only **PRICES** an unprepared strong-beat
dissonance against a frozen neighbour (`cfg_upsd`); it never vetoes it, and the
interior's endpoint knots were hard-pinned to pl 0 = the local tonic
(`MIDDLE_VOICE_ANCHOR_DEGREE`). At a pre-dominant (iv/IV) cadence opening the
soprano is on degree 4 over a degree-4 bass, so the tonic-pinned interior sounds
a bare perfect fourth UNDER the soprano on the strong downbeat — an unprepared
R015 error the price could not dodge because the knot is hard. (The #0092
suspension price was a red herring: the structural pair carrying the 4-3 lean is
byte-identical before/after this fix; only the new interior line moved.)

**Fix at source (D008), two coordinated edges of the same path:**

1. `render_middle._consonant_interior_knot_pl` (new): the interior's opening and
   closing knots pin to the level nearest the register anchor whose degree is
   **consonant against every frozen outer sounding there**, oriented by realised
   register — not blindly the tonic. `layer_interior_voice` uses it for both
   endpoint knots.
2. `solver_path._find_path` gains `cadence_strong_consonance` (default False,
   so every other caller is byte-identical): inside the cadence zone it HARD-
   vetoes an unprepared strong-beat dissonance against a frozen neighbour on the
   DEPARTED vertical (the single-voice analogue of the joint solve's existing
   veto in `solver_pair`), and filters the SOFT-LAST final-knot window to
   neighbour-consonant levels (the departed veto cannot reach the final note,
   which has no successor). `layer_interior_voice`'s hard solve passes it True;
   the guaranteed-feasible relaxation (`hard_constraints=False`) keeps the D015
   backstop. The cadence/entry interior is the only consumer.

**Seeds now clean of R015 `unprepared_dissonance` errors:** 42 (3 → 0), 7
(3 → 0; baseline carried 17.3×2 + 31.1, leaving only its pre-existing #0079
`range` + `parallel_perfect` errors), 13 (5 → 0; 16.1/25.1/32.1/33.3×2, leaving
only its pre-existing `parallel_perfect` errors). The bar-32 PAC keeps its
`suspension-4-3` lean: the structural soprano+bass cadence notes are byte-
identical pre/post (verified by diff), since the fix touches only the interior.
No new `range` faults (the knot pls stay inside the interior compass).

**Golden regen:** the engraved-`.note` guard was re-rendered; the diff is
**sinfonia-only** — invention / minuet / chaconne / prelude goldens are
byte-identical (they never call `layer_interior_voice`). The CS model-snapshot
golden is unchanged (the CS solve was untouched).

**Falsifiable test:** `tests/consort_unprepared_fourths_test.py`. `CheckSourceDecision`
reconstructs the bar-19 (Am iv) repro vertical and asserts (a) the pre-fix tonic
pin WAS a dissonant fourth under the soprano (defect exhibited), and (b) the
source decision now returns a both-outer-consonant level off the blind tonic pin.
`CheckSinfoniaConsortClean` composes seeds 42/7/13 and asserts zero R015 errors,
and that the documented seed-42 offsets (18/24/30) are gone.

### Bob (perceptual)

The cadences land cleanly now: where bar 19/25/31 used to ring a hollow,
unsupported fourth on the very downbeat — the inner voice clashing the top — the
inner voice now sits a comfortable third under the melody and a sixth over the
bass, the sound of a filled triad arriving. The final PAC keeps its lean: the
4-3 suspension over the dominant is intact, the trill still there, the close
still pulls. The interior is a real moving line into each cadence (D–A–B–A,
G–B–C into the last bar), not a held tonic pad. Nothing flattened; the cadence
gained body without losing its tension.

### Chaz (architectural)

The defect lived on the single-voice DP (`_find_path`), not the CS solve the
finding first suspected. That path only priced an unprepared strong-beat
dissonance against a frozen neighbour and hard-pinned the interior endpoints to
the tonic, so a pre-dominant downbeat fourth was unpriceable (hard knot) and
unvetoed (soft cost). The joint solve (`solver_pair`) already hard-vetoes the
same R015 case; the asymmetry was the bug. The fix restores symmetry from one
source: the endpoint knots choose a both-outer-consonant level
(`_consonant_interior_knot_pl`), and the cadence-zone strong-beat veto is mirrored
into `_find_path` behind a default-off flag the cadence/entry interior alone
sets. Single path touched, single guard added, every other `_find_path` caller
byte-identical (the engraved guard confirms: sinfonia-only diff). The structural
cadence pair is untouched, so the #0092 suspension is preserved by construction.
