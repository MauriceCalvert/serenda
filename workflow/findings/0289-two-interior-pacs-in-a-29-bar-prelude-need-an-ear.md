---
id: 0289
slug: two-interior-pacs-in-a-29-bar-prelude-need-an-ear
severity: medium
disposition: superseded
scope: src/cadence/cadence_planner.py, docs/Tier1_Normative/laws.md
rules: [D017, E007]
blocked_by: []
---

# Two interior PACs in a 29-bar prelude — the ear refused them, and they are misplaced by the journey

Measured 2026-08-06 at `--home-key C --seed 1000`, on the first composes of these genres since the
close-shape artefact landed:

**`prelude`** — 29 bars, journey C@1 G@11 C@24:

```
bar 10  C  PAC  [span-end   s4  cadenza_doppia]
bar 23  G  PAC  [span-end   s4  cadenza_doppia]
bar 29  C  PAC  [final      s5  cadenza_piana +cadential-trill]
```

**`sarabande`** — 27 bars, journey C@1 G@12 C@14:

```
bar 13  G  IAC  [double-bar s4  cadenza_doppia]
bar 27  C  PAC  [final      s5  cadenza_piana +cadential-trill +hemiola]
```

## RULED BY THE EAR, 2026-08-06 — the operator listened

> *"i listened. both are terribly scholarly. prelude has an interior cadence at bar 9, eeurk"*

**"eeurk" is not a request for a review-gate; it is the review-gate.** Candidate 1 below — *correct as
it stands* — is dead.

**Bar 9 versus the trace's bar 10 is not a discrepancy.** `CadenceSpec.bar` is the **resolution** bar
(`domain_cadence.py:12`, 1-based) and a PAC consumes **2 bars** (`:16`), so the cadence sounds across
bars 9–10. The ear located it exactly; no off-by-one exists.

## My "idiomatically placed" reading was WRONG, and this is the substance

This finding first said the two interior cadences "sit exactly where D017 says an interior cadence is
idiomatic … bars 10 and 23 bracket the prelude's C→G→C journey". **The bracketing is right and the
conclusion does not follow.** Read the trace against the journey:

```
KeyJourney:  C@1   G@11   C@24
Cadence:     bar 10 C PAC        bar 23 G PAC
```

**Each cadence closes in the key it is about to LEAVE, one bar before the modulation.** D017 licenses
an interior cadence *"chiefly to mark a modulation to a new key area"* — a cadence that closes HOME
and only then modulates marks nothing; it is the **routine phrase-stamp the same sentence forbids**.
Bar 23 in G before the return to C@24 is the identical shape.

So the defect is not only the one this finding was opened for. There were two questions and the second
is worse:

* **Loudness** — can a strength-4 PAC be "light: barely audible and not breaking the flow"? The
  decoration taper is satisfied (s4 `cadenza_doppia`, no cadential-trill, no hemiola), so the
  falsifiable half of D017 passes.
* **Placement** — are these marking an arrival at all? **By the journey, no.** This is not a
  review-gate judgement; it is checkable against `plan.key_areas` and it fails.

## Root cause, measured

`CONTINUOUS_FLOW_IDIOMS = {"suspension_chain", "dialogue"}` (`constants_taxonomy.py:59`). Across the
seven surviving genres:

| genre | idiom | continuous? |
|---|---|---|
| `canon`, `invention` | `dialogue` | yes — in the set, **and** they declare `continuous_flow: true` |
| **`prelude`** | **`broken_chord`** | **no** — not in the set, no explicit key, defaults False |
| `sarabande`, `minuet`, `bourree`, `hornpipe` | chordal/periodic | no — and for a binary dance at the double bar that is the case D017 sanctions |

A running-figuration prelude is continuous in exactly the sense `dialogue` is: **BWV 846 spins to one
final cadence with no interior cadence at all.** The constant's own comment says it is "scoped to the
idioms that are inherently continuous", and `broken_chord` was never added. That reads as an omission
rather than a decision — the same shape as `rhythm_split.py:145` being the one hard index among three
adjacent lookups (#0286).

## It does NOT age out

§5.1b moves **only the final** cadence out of the planner; `plan_cadences` keeps its interior-arrival
loop, its `continuous` flag and its budget (`planner_authority_specs.md` §5.1b, edit 1). These
arrivals survive step 3 unchanged. An earlier reading that §5.1b "changes it either way" was wrong.

## And the larger verdict is NOT this finding

**"Both are terribly scholarly"** is a judgement on both whole pieces, and removing an interior
arrival will not make either interesting. **That is now diagnosed and filed as #0290**: the harmonic
plan is one textbook formula run until the bars are used up (seed 1002 repeats fourteen chords
verbatim), and every span closes itself with `IV V | V I` **in the grid**, before any cadence
renderer runs.

**Which demotes this finding.** Candidate 2 below — adding `broken_chord` to `CONTINUOUS_FLOW_IDIOMS`
— removes the cadence renderer's arrival and **leaves `IV V V I` sitting at bars 9-10**, still
sounding like a close. The operator's own question, *"if the planner considered that the piece without
separate cadence is 10 bars, we're up shit creek"*, is answered by #0290's grid: **yes, and the
cadence is a hat on a block the harmony already closed.**

Fix this one if it is cheap, but **#0290 is the disease**. Do not let a second audition after a
cadence change be read as vindication.

## Repro

```
python tools/compose.py --genre prelude   --home-key C --seed 1000 --out <dir>
python tools/compose.py --genre sarabande --home-key C --seed 1000 --out <dir>
```

Read the `.trace` cadence list. Baseline recorded in
`workflow/completed/20260806-184552225197_baseline-before-s5-1b-prelude-and-sarabande-cade.md`.

## Resolution shape

The audition has happened for the `prelude` and it went against the cadence, so this is no longer
"decide after listening" — it is "fix, then listen again".

1. ~~**Correct as it stands.**~~ **DEAD** — ruled by the ear 2026-08-06.
2. **Add `broken_chord` to `CONTINUOUS_FLOW_IDIOMS`** — the root cause above, and the smallest change
   that matches both the constant's stated scope and BWV 846's behaviour. It removes the interior
   loop for the figuration prelude entirely rather than tuning what it emits. **This is the candidate
   to try first**, and it is an ear-gated texture change: recompose at the same seed and listen
   again, never merge on the diff.
3. **Cap the interior cadence TYPE, not only its decoration** — let the budget emit an IAC or a half
   close but never a PAC. Broader than (2): it governs every genre with a live interior loop, and it
   would make D017's "light" requirement falsifiable on type rather than only on the taper. Consider
   only if (2) proves too blunt for the dances, which legitimately cadence at a double bar.
4. **The PLACEMENT is checkable and currently wrong** — independent of (2) and (3). An interior
   cadence that closes the key it is leaving, one bar before the modulation, marks nothing. Whatever
   else changes, a cadence claiming to mark a key arrival should be testable against
   `plan.key_areas`, and today nothing tests it. This is the one part of this finding that could
   carry a checker rather than a review-gate.

`CADENCE_BUDGET_BARS_PER` — the density question — is **not** the lead. Two interiors in 29 bars only
matters once the interiors are in the right place and the right weight.

**Do not treat any of these as closing the audition.** The operator's verdict was on both whole
pieces, and the cadence is one symptom.

## Related

- **D017** — the law, and the source of both the checker and the review-gate.
- `planner_authority_specs.md` §17 item 2 — the ruling that D017 supersedes the older
  "no interior cadences" ruling. This finding is downstream of that supersession.

## Resolution

**Superseded** by #0290 on 2026-08-25 (findings-drain pass). The two interior PACs are a symptom of the deeper cadence-placement disease diagnosed in #0290; that finding owns the real cause and the fix. This one closes without its own code -- the ear-check it asked for is subsumed by #0290's.
