---
id: 71
slug: cadences-have-no-perceptible-variety
severity: medium
scope: planner/cadence_planner
rules: [D005, A003]
blocked_by: []
disposition: implemented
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

## Implementation (landed; disposition stays `open` pending the ear)

Built the canonical cadence engine the operator's design note
(`docs/Tier3_Design/cadence_notes.md`) specifies. Three orthogonal,
data-driven axes (`src/cadence/cadence_policy.py` + `data/cadences/policy.yaml`,
A003):

1. **structure -> slot** (`assign_slot`): final / double-bar / section-end /
   phrase-extension / phrase-antecedent, read from `is_final` / `is_medial` /
   arc tension. Replaces `cadence_type_for`'s raw-tension type table.
2. **slot -> (strength, type)** (`cadence_for_slot`), a seeded `variant`
   (A005: `random.Random(seed + SEED_CADENCE_VARIANT_SALT)` in the planner)
   picking the type. This kills root cause 1: every model now reaches
   HC / IAC / DC / PAC (and PHRYGIAN in minor) by slot; nothing hard-codes PAC
   but the FINAL close. The periodic model's medial is the DOUBLE-BAR slot
   (IAC or PAC by draw), no longer always PAC.
3. **type + strength + metre -> tells** (`cadence_tells`), and the tells +
   variant **select the realisation** (`realise`) from a per-type template
   menu. This kills root cause 2: one PAC realises as composta / doppia /
   trillata across positions and seeds, not one fixed formula.

Selection is the only thing that changed; the renderer still stamps whatever
`CadenceSpec.template` names. Added the new renderable **PHRYGIAN** type
(minor iv6 -> V, one bar, bass (b)6 -> 5 semitone) — template, harmonic proto,
invariant, renders checker-clean.

Evidence: the ratified Full corpus (`briefs/full.yaml` seeds 13/42/3331) stays
fault-clean and now reads `IAC->DC->PAC`, `DC->DC->PAC`, `PAC->DC->PAC`
(was PAC-dominated); minuet medials draw IAC or PAC by seed; cross-run cadence
output is deterministic per seed (A005). Provenance is in the trace
(`L2 Cadence ... [slot sN template tells=...]`).

Falsifiable validator: `cadence_policy.load_policy` cross-validation REJECTS a
placed slot that emits a non-renderable type, a gated default realisation, a
model with no FINAL slot, and a realisation requiring an undefined tell —
fixtures in `tests/cadence_policy_test.py`.

Deferred (wired/traced, realisation pending — see cadence_notes.md): the
HEMIOLA tell's metric reshape (harmonic-grid seam risk) and the PLAGAL coda
(piece-length change). EVADED/ELIDED remain the budget's passing-modulation
demotion, not stamps.

## Resolution

Operator ear verdict 2026-06-23: **approved.** Auditioned the humanised
default render; the cadence variety reads — the corpus no longer sounds
PAC-monotonous (`IAC->DC->PAC`, `DC->DC->PAC`, `PAC->DC->PAC`), minuet
medials draw IAC or PAC by seed, and the new PHRYGIAN close is audible in
minor. The canonical slot/tells engine (`src/cadence/cadence_policy.py` +
`data/cadences/policy.yaml`, merged @9c59c4d) is accepted; both root causes
(PAC-only type collapse outside imitative genres; three near-identical PAC
templates) are answered by the structure->slot->(strength,type)->tells->
realisation pipeline.

Deferred items remain deferred, not blocking this close: the HEMIOLA tell's
metric reshape and the PLAGAL coda (both wired/traced, realisation pending —
see `docs/Tier3_Design/cadence_notes.md`). EVADED/ELIDED stay the budget's
passing-modulation demotion, not stamps.
