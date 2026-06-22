---
id: 71
slug: cadences-have-no-perceptible-variety
severity: medium
scope: planner/cadence_planner
rules: [D005, A003]
blocked_by: []
disposition: open
---

# Cadences have no perceptible variety anywhere

## Origin (operator, 2026-06-22)

While revisiting the prelude the operator flagged, as a cross-cutting
side-note: *"we really need to do something about cadences, they have
absolutely no variety anywhere."* This finding records the report and the
first-pass diagnosis; it is not yet fully scoped.

## Repro

Any current output. The prelude baseline render makes it sharpest because
its key journey is I → V → I with authentic arrivals only:

```
output/prelude_revisit/prelude_C_42.trace
L2 Cadence bar 13 C PAC   (cadenza_composta)
L2 Cadence bar 27 G PAC   (cadenza_doppia)
L2 Cadence bar 32 C PAC   (final)
```

Every cadence is a PAC, and every PAC is one of three close-variant
templates.

## Root cause (first pass)

Two layers, both in `cadence_planner.py`:

1. **Cadence TYPE collapses outside the imitative genres.**
   `cadence_type_for` (lines 34-58) only ever returns HC/IAC/DC when the
   *arc tension* at the arrival crosses a threshold AND the arrival is a
   structural-weight `major`/`minor` interior arrival. The figuration and
   periodic models place their own cadences directly (both PAC by
   construction — see `periodic.py._cadence`, and the figuration spans
   resolve to PACs), so the type table is never even consulted there.
   Result: in every non-imitative genre, *all* cadences are PACs.

2. **PAC has only three templates, and they are close variants.**
   `template_for` (lines 75-91) selects from `{cadenza_composta,
   cadenza_doppia, cadenza_trillata}` purely by tension threshold. All
   three are authentic closes differing mainly in suspension/figuration
   density; they are fixed note formulas (the cadence templates), so even
   when the selector switches, the ear hears the same gesture. There is no
   variety in approach chord, bass motion, metric placement, or
   ornamentation beyond those three presets.

So the perceived monotony is real and structural: the *kind* of cadence
barely varies, and the *realisation* of the dominant kind (PAC) is a small
fixed set of near-identical formulas.

## Direction (D005 / A003)

Not yet designed. Candidate levers, to be ordered by ear:

- Let the non-imitative models choose cadence *type* with genuine variety
  (a half cadence at a mid-phrase arrival, a deceptive cadence at a
  peak), not default every arrival to PAC.
- Expand the PAC template family and/or compute the cadential approach
  from the budget and the figure idiom (A003 data, D005 budget) rather
  than picking one of three fixed presets.
- Vary the cadence's metric placement / length so it does not always land
  as the same two-bar stamp.

Any fix ships under the cycle's wire-but-zeroed + lab-audition discipline
and closes only on an operator ear verdict, not a green checker. A new
cadence-selection validator must ship with a fixture it rejects.
