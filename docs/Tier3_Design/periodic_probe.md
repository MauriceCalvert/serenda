# Periodic probe — the binary dance form (M2), staged as M1 was

*Design note, opened 2026-06-22. Status: Probe 1 auditioned and RULED by
ear (2026-06-23): the binary form ALONE does not read as a distinct genre.
Probe 2 (the gait) is in progress, staged 2a (triple-metre infra, the 3/4
cadence templates — done) then 2b (the metric-gait surface). The second
instance of the genre-pluralism thesis
([genre_pluralism.md](genre_pluralism.md), the `periodic` model), landing
on the [composition_model_registry.md](composition_model_registry.md)
rails the M1 prelude's branch-in-place was refactored into.*

---

## 1. Why this exists

`periodic` is the dances (genre_pluralism §4): **spine = a metric gait,
relation = symmetric phrasing in binary form, time-governor = binary tonal
motion I→V ‖ V→I.** It is the genre_phases "form" rung — a piece whose
organising principle is the *regular phrase + the binary key plan*, not a
subject answered (imitative) and not a self-perpetuating figure
(figuration).

## 2. Staging — one thing at a time (genre_phases law)

The prelude proved the method: never add a new *form* and a new *idiom* in
one step, because a failure with two causes cannot be diagnosed. So:

### Probe 1 — *form only*: "does binary symmetric form read as a different genre?"

Hold the **surface constant** — reuse the prelude's figure-over-bass
texture in 4/4, unchanged — and vary **only** the form: two symmetric
halves split by a structural **medial cadence that tonicises the dominant**
(the I→V half-close), returning to a **final tonic PAC** (V→I). Audition a
minuet against the same-brief prelude (through-composed) and full
(imitative). If the binary structure — the strong dominant cadence at the
exact midpoint and the symmetric return — reads as a distinct genre, the
periodic form is real and Probe 2 fires.

This holds metre at 4/4 *and* the figure-spinning surface constant: the ONE
audible variable is the binary form. (A probe that can return a false
negative is worse than no probe — prelude_probe §3. Varying metre or the
surface *idiom* here would confound the form test.)

**Amendment (2026-06-22, after the first audition).** The first render held
the surface *too* constant: minuet and prelude shared their first 54 notes
(bars 1–6 byte-identical) and both cadenced at bar 8, so they sounded
identical — the binary form was masked, a false negative. The missing
ingredient is the binary form's own defining audible marker: the
**repeats**, ‖: A :‖: B :‖. Repeats are *performance* (A004), not a surface
idiom, so adding them is still a form-only test — it does not import the
gait. Realised via the `reprise_bars` model hook + `_expand_reprises` at
MIDI-write time (the .note / checker / scorer stay each-half-once; only the
.mid sounds each half twice). Without the repeat, "binary form held under an
identical surface" is genuinely inaudible — which is itself the lesson the
repeat encodes.

### Probe 1 outcome (operator audition, 2026-06-23): RULED — form alone is not the genre

Re-rendered `output/m2_probe1/` (minuet vs prelude vs full, seed 3331, C,
the binary form with its ‖: A :‖: B :‖ repeats) and put under the operator's
ear. Verdict: the minuet and the prelude use *"identical material, just
shuffled differently — close to identical"*; only `full` (imitative) sounds
*"completely different."* So **binary form ALONE, under an identical surface
and metre, does not read as a distinct genre** — exactly the limit the staging
flagged as a risk. This is not a defect in the periodic model (the binary
spine is correct and clean and stays); it confirms what §5 and the
[m2-periodic-state] note already held: **a minuet's identity lives in its
gait, not its cadential skeleton.** Probe 1's question is answered "no," and
the work moves to the gait — where the genre actually is.

### Probe 2 — *the gait*: "does the metric-gait surface make it a minuet?" (in progress)

Introduces the dance's identity proper: **triple metre** and the
**metric-gait surface** (a phrased melody+accompaniment in the minuet rhythm,
replacing the figure-over-bass). This is what turns "a binary form" into "a
minuet." Staged so the gait still lands one coherent change at a time:

- **2a — triple-metre infrastructure (done, 2026-06-23).** The 3/4 cadence
  templates the gait needs: `cadenza_doppia`, `cadenza_trillata` (the two a
  PAC can select by tension) and `cadenza_grande` now carry 3/4 variants
  ([data/cadences/templates.yaml](../../data/cadences/templates.yaml)),
  re-barred from the 4/4 originals and the proven 3/4 `cadenza_composta`,
  verified parallel-clean (D013) across major/minor and suspension in
  `cadence_renderer_test.py` with a falsifying bad-3/4 fixture. The metre
  flip itself is held for 2b: the figure-over-bass surface does NOT transplant
  to 3/4 (its #0073 rhythm budget stalls), so flipping metre while that
  surface is still in place would be throwaway. The minuet genre stays 4/4
  until 2b swaps the surface and the metre together.
- **2b — the metric-gait surface (next).** Replace figure-over-bass with a
  phrased melody + accompaniment in 3/4, COMPUTED not predefined (the #0073
  lesson: reuse the singing-subject and rhythm-budget machinery; no
  `bass_pattern` table). The metre flips to 3/4 here, with the surface. This
  is the one auditioned as "a minuet." Cadence variety (#0071) is folded in
  where the dance's form demands it (a medial half-cadence vs the final PAC).

## 3. Probe 1 — what was built

On the registry rails, the periodic model is a strategy
([src/composition_model/periodic.py](../../src/composition_model/periodic.py))
registered with **no orchestrator edits**:

1. **Binary spine** (`plan_spine` override — the genre_pluralism R1
   "model-defined sections" seam). The default spine (`allocate_key_bars`,
   anchoring the last arrival at 80%) is wrong for a dance: it has no
   midpoint. The periodic spine builds the key journey
   `I → V(midpoint) → I` and **two structural cadences** — a medial PAC in
   the dominant at `total_bars // 2`, a final PAC in the tonic at the end —
   built exactly as `cadence_planner` builds them, so the renderer treats
   them identically. The two equal halves are the *symmetric phrasing*.

2. **Binary invariant** (`validate_periodic_invariants`,
   [plan_invariants.py](../../src/planner/plan_invariants.py)). The
   figuration coverage set PLUS the binary contract: a medial cadence that
   tonicises the dominant, a final tonic PAC, the medial cadence at the
   midpoint (symmetric halves). Falsifiable — it rejects a medial cadence
   in the tonic, off-midpoint, or absent.

3. **Surface held constant** (`build_sections` / `render_body`): the
   figure-over-bass spans fill every non-cadence bar, reusing the figuration
   renderer verbatim. Probe 2 swaps this for the gait surface.

4. **Genre YAML** ([data/genres/minuet.genre.yaml](../../data/genres/minuet.genre.yaml)):
   `composition_model: periodic`, 4/4, 16 bars (even → symmetric halves),
   the figure surface. No subject knobs (the model gates them off).

## 4. Acceptance — by ear only

The operator judges by audition ([operator-cannot-read-music]); no score
inspection.

- **Probe 1 passes** iff the figuration *minuet* (binary, symmetric,
  medial dominant cadence) reads as a *different genre* from the same-brief
  *prelude* (through-composed) — not merely different notes. A pass fires
  Probe 2 (the gait); a fail says the binary form alone is inaudible and
  re-aims M2.

Audition set (output/m2_probe1/, seed 3331, C):
`minuet_C_3331.mid` · `prelude_C_3331.mid` · `full_C_3331.mid`.

## 5. What the goal requires that the obvious approach does not address

- **"Reuse the figuration spine" is not enough.** The default spine has no
  midpoint cadence; a dance *is* its binary midpoint. The periodic model
  had to own the spine (`plan_spine`), which the M1 refactor did not expose
  — added here as the R1 model-defined-sections seam, default-preserving
  for imitative/figuration (verified byte-identical).
- **The gait is the model's identity, and it is NOT in Probe 1.** Probe 1
  is honest only as a *form* test; calling its output a finished minuet
  would over-claim. Triple metre + the gait surface are Probe 2, and triple
  metre additionally needs 3/4 cadence templates the library lacks.
- **Determinism (A005).** The binary spine is a pure function of
  total_bars + home_key; no realisation RNG.

---

*Related:* [genre_pluralism.md](genre_pluralism.md) §4/§8 (the model and
its place in the order), [prelude_probe.md](prelude_probe.md) (the M1
method this mirrors), [composition_model_registry.md](composition_model_registry.md)
(the rails).
