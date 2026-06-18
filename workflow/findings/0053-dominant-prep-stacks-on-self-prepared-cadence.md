---
id: 53
slug: dominant-prep-stacks-on-self-prepared-cadence
severity: medium
scope: planner/harmonic_planner
rules: [D010, D008]
blocked_by: [48, 49]
disposition: implemented
---

# The dominant-prep generator stacks a V in front of cadences that already open on their own pre-dominant

## Relationship to #0048 / #0049

This is the **structural fix** for the V -> IV -> V -> I retrogression
documented in #0048. #0048 was resolved by *accepting* the IV (operator
decision 2026-06-18: "Only #0049 (V/V), accept the IV"; the post-prep
IV -> V -> I reads as an idiomatic dominant pedal releasing into a
cadential pre-dominant). That decision tolerates the symptom; it does
not remove the defect. #0048's own "Direction" only offered grid-label
edits (cosmetic — the grid drives spelling, not the sounding notes) or
risky cadence-template surgery. This finding records the third option,
now **verified viable and low-risk**: fix the prep generator so it stops
producing the retrogression in the first place.

Do not start this until the naughty-wescoff queue-drain (#0044, #0046,
#0047, #0048, #0049, #0050, #0051, #0052) has landed on master — it
edits the same function (`_apply_dominant_prep`) and the same file.

## Repro

```
python tools/compose_cli.py briefs/v1_freude_c.yaml --seed 42 --out output/x
```

Read `output/x/invention_C_42.trace` (`L2h Harmony`). Every full
cadence's prep `V` feeds straight into the cadence's pre-dominant:

```
bar 18 Am V D prep   ->  bar 19 Am iv PD   (-> 19.5 V -> 20 V -> 20.5 VI)
bar 24 Dm V D prep   ->  bar 25 Dm iv PD   (-> 25.5 V -> 26 V -> 26.5 VI)
bar 30 C  V D prep   ->  bar 31 C  IV PD   (-> 31.5 V -> 32 V -> 32.5 I)
```

The retrogression is real in the **sounding notes**, not just the grid
label: the cadence's first bar is supplied by a fixed template
(`cadenza_composta`) whose bass genuinely plays degree 4 (pre-dominant)
on beat 1. The grid trace is reporting the truth.

## Root cause

`_apply_dominant_prep` (`src/planner/harmonic_planner.py:527`) overrides
the episode bar immediately before **every** 2-bar full cadence with a
whole bar of `V` (final close: `V/V` then `V`). It never inspects what
the cadence's own first bar plays. Two of the three cadence templates
already open on their pre-dominant, so the injected `V` lands on a `IV`:

| template (`CADENCE_TEMPLATE_FOR_TYPE` / `template_for`) | bar-1 bass opens on | prep `V` -> | retrogression? |
| --- | --- | --- | --- |
| `cadenza_composta` (default PAC/IAC/DC) | degree 4 (pre-dominant) | V -> IV | yes |
| `cadenza_doppia` (peak-tension intermediate PAC) | degree 4 (pre-dominant) | V -> IV | yes |
| `cadenza_trillata` (hot final close, #0022-tuned) | degree 1 -> held 5 | V -> I | no |

So the defect is a **blind generator**, not a faulty template: composta
and doppia are legitimate compound cadences that carry their own
pre-dominant approach; bolting a second (dominant) approach on the front
is the bug. `cadenza_trillata` — the hand-tuned one (#0022/#0038/#0045)
— is *not* affected and must not be touched.

This is a D010 defect: the prep generator *produces* the very
retrogression the harmony trace then flags, instead of preventing it.

## Why the fix is contained (verified)

`_apply_dominant_prep` already has the information it needs. Assembly
order in `formal_planner` is `plan_cadences` (line 131) -> ... ->
`plan_harmonic_grid` (line 172, which calls `_apply_dominant_prep`). By
the time the prep runs, each `CadenceSpec.template` is **already
populated** with the resolved template name (`cadence_planner.py:303`).
The guard can read it directly — no new coupling, no plumbing.

## Direction

In `_apply_dominant_prep`, when the cadence ahead is realised by a
template whose first bar opens on a pre-dominant (composta, doppia), do
not stamp a redundant dominant prep onto the lead-in. The cadence
supplies its own approach; the prep zone's lead-in should connect to the
cadence's pre-dominant (leave the episode bar as planned, or shape it as
a pre-dominant/tonic lead-in), not deflate from a dominant.

Make "opens on a pre-dominant" a declarative property, not an if-chain
on template names (A001): add a constant (e.g.
`CADENCE_TEMPLATES_SELF_PREPARED` in `common/constants.py`, or derive
the opening function from the loaded template's first-bar bass degree)
so a future template inherits the correct behaviour without editing the
generator.

Interaction with #0049: the final close's `V/V -> V` two-bar prep is
correct in front of `cadenza_trillata` (`V/V -> V -> I`). In front of a
composta final it would give `V/V -> IV` — the same retrogression — so
the self-prepared guard must apply to the `V/V` final prep too, not only
the one-bar intermediate prep.

## Falsifiable fixture

Any fix ships a planner-level test asserting that, for a plan whose full
cadence resolves to `cadenza_composta` (and one to `cadenza_doppia`),
the bar immediately before the cadence is **not** marked
`is_dominant_prep` with a dominant override — and a companion fixture for
`cadenza_trillata` that asserts the prep **is** still applied (the guard
must not over-fire and silence the legitimate trillata prep).

## Resolution (2026-06-18)

`_apply_dominant_prep` (`harmonic_planner.py`) now skips the prep stamp
entirely when the cadence ahead is realised by a self-prepared template.
The set is declarative -- `CADENCE_TEMPLATES_SELF_PREPARED` in
`common/constants.py` = {cadenza_composta, cadenza_doppia} -- read from
the already-populated `CadenceSpec.template` (no new plumbing, A001). The
guard precedes the is_final/zone logic, so it governs both the one-bar
intermediate prep and the two-bar V/V final prep (the #0049 interaction).
`cadenza_trillata` is absent from the set, so its #0022-tuned prep is
untouched.

Seed-42 Full: the two intermediate composta DCs (bars 21, 26) now trace
`self-prepared (cadenza_composta) -- dominant prep skipped`; the V -> IV
retrogression in front of them is gone. The final PAC is cadenza_trillata
(not self-prepared), so its `V/V -> V -> I` prep stands.

Falsifiable: `harmonic_planner_test.check_self_prepared_cadence_skips_dominant_prep`
(composta + doppia finals assert no prep stamped) and
`check_non_self_prepared_cadence_keeps_the_prep` (trillata final asserts
the V/V prep survives -- the guard must not over-fire). Dropping the
guard fails the first; widening it to trillata fails the second.
