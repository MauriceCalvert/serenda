# v1.1 plan — the tension pass (operator calibration verdict 2026-06-10)

Status: ratified in chat 2026-06-10, after the operator listened to
the v1 batch (output/v1, seeds 42/7/13/99/2026).

**Calibration verdict (criterion 5):** "They all meet the
requirements — Kapellmeister, faultless harmony — but incredibly
boring. We're missing surprise and tension."

Diagnosis (workflow/bob_chaz_v1_batch.md, plus the verdict): the v1
wiring manufactures inertness — the tension curve barely reaches the
notes, every entry is a literal statement (v1 restriction, #0009),
planned dissonance is zero (suspension machinery dead, #0003), every
recurrence is literal (one cadence template per type, DC unreachable,
uniform episode sequencing), and harmony is diatonic by design
(ruling 5's floor). The diatonic ceiling has been heard.

## Work items (1-4 execute now)

1. **Wire the suspension engine.** Planned dissonance is the baroque
   tension currency.
   - Episode suspensions: the episode solver's HC1 (anti-stasis:
     any repeated pitch = INF) makes suspension preparation
     structurally impossible. Add a narrow suspension license:
     a repeat is admitted ONLY into a strong beat that is dissonant
     against the other voice, and the following move MUST resolve
     down by step (else INF) — D010: the generator prevents, the
     R015 checker still detects. Reward weight in
     data/episode/solver_config.yaml (A003). The renderer ties the
     licensed pair (equal pitch, second on the strong beat) into one
     note, which is exactly the suspension notation; HC1 guarantees
     no other equal-pitch pairs exist.
   - Cadential suspension formulas: map high-tension cadences to the
     suspension-laden templates that already exist unmapped in
     data/cadences/templates.yaml (cadenza_doppia, cadenza_trillata)
     — see item 3c.
   - CS-solver wiring (#0003 proper): implement the
     suspension_chain/individual objective terms the CS solver
     accepts and ignores, weights loaded from YAML, defaults 0 —
     wire-but-zeroed per ruling 3, byte-identical v8 output until a
     weight moves.

2. **Re-enable inversion/stretto/fragmentation entries behind a
   realisation-aware gate** (#0009). treatment_for proposes from the
   table; _build_entry renders the proposed treatment's anchor
   candidates and admits it only if some candidate passes the piece
   checker; otherwise it falls back to statement and the fallback is
   traced. Stretto at the climax is the classic intensification the
   arch curve calls for.

3. **Give the tension curve real consumers.**
   a. Episode rhythm-transform selection becomes tension-aware:
      high tension prefers diminution-class transforms (more notes),
      low tension prefers original/augmentation.
   b. Fragmentation acceleration: episode fragment lengths shorten as
      tension rises toward the climax (shorter cells, more
      repetitions = rising urgency).
   c. Cadence template selection by tension: high-tension PACs stamp
      cadenza_doppia; the final PAC stamps cadenza_trillata when the
      close is hot, cadenza_composta otherwise. Selection is data
      (constants table), not if-chains.
4. **Make the deceptive cadence reachable.** cadence_type_for gains a
   row: a major-key arrival at tension >= 0.75 (non-final) resolves
   deceptively (DC). The renderer and formal_plan.als already support
   it; today no code path can choose it.

Fault-risk note: items 1-2 deliberately move the fault dashboard
while calibrating; the realisation gates and the R015 checker keep
them honest. Acceptance: a regenerated 5-seed batch with the
dashboard, plus traces showing suspensions/treatments/cadence variety
actually occurring.

## Item 5 — reminder of what it means (NOT executed now)

**HarmonicGrid** (docs/Tier5_Guides/harmony_design.md) is the headline
post-v1 feature ruling 5 deferred until listening revealed the
diatonic ceiling — which this verdict is. It replaces "harmony as a
byproduct of sequential transposition + cadence stamps" with a
planned per-bar harmonic grid the planners and solvers consume:
secondary dominants (V/V, V/vi), chromatic approach notes, mode
mixture, real harmonic rhythm — i.e. surprise at the HARMONIC level,
which items 1-4 cannot provide (they sharpen rhetoric and texture
within diatonic harmony). It is its own phase: grid design, planner
integration, solver consonance contexts, checker awareness of
chromatic tones (L007/L010 interactions), and a recalibrated
Krumhansl baseline. Schedule after a second listening shows what 1-4
bought.
