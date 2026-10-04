# The cs2 source — design S8 (the third invertible line)

Status: **BUILT, 2026-08-29** (sub-stages 1 the layered solver, 2 the triple certifier, 3 the
pipeline — §4.3 and §5 carry the BUILT notes). This is the R5.3 **entry
condition** of `nvoice_readiness.md` — "re-establish a cs2 SOURCE" — and the concrete build of the
long-deferred **"design S8"** the counterpoint solver has named at every wall
(`frame.py:83`, `vertical.py:41`, `objective_attack_duet.py`, `counterpoint_solver_legal_set.md` §8).

Authority chain (precedence order):

- `nvoice_readiness.md` **R5.3** (the entry condition), **R2.8(a)** (the #0076 cs2 contract has no
  owner post-retirement), **R1.3** (the inner voice is a *third subject-bearing imitative line*),
  **R1.5** (the imitative model carries the sinfonia).
- `nvoice_perceptual_target.md` **§1/§2** — the make-or-break core. This source produces *material*;
  §1/§2 are judged at the **ear-gate**, which lands with the deployment (dep b), not here.
- `docs/Tier3_Design/counterpoint_solver_legal_set.md` — the 2-voice CP-SAT solver this extends
  (**§5** the co-legality principle "every pair of lines that sound together is clean", **§8** "CS2 …
  folds in later", **§12** invertibility-as-profile). This doc **extends** §8 from a deferral into a
  build; the doc-drift updates to §8/§12 land in the build commit.
- `nvoice_r3_5_inner_voice_measurement.md` — the corpus grounding (below).
- `planner_authority_rejected.md` — the refused routes (below).
- `workflow/way_of_working.md` governs (analysis-first, predict-before-run, stop on surprise).

---

## 0 · Scope — what this is, and the boundary with the realizer

R5 has two real dependencies (readiness R5 header). This doc is **dependency (a) only**: the
**source** — generate → certify → promote → carry a `subject + cs1 + cs2` triple into the compose
runtime. Dependency (b) — the 3-voice **realizer/entry-chain** (`solver_pair`, the excised layered
interior, the `three_part_exposition` render, a `sinfonia` genre, the cadence/ensemble 3-voice
asserts) — is the *following* sub-stage and is **out of scope here**, except that this doc restores
the `three_part_exposition.yaml` recipe *data* (cheap, R5.3 names it) as the deployment target.

**In scope (dep a):**
1. Extend the offline CP-SAT counterpoint solver to produce a third invertible line CS2.
2. Certify the triple's invertibility (a per-pair profile, like the 2-voice one).
3. Carry cs2 through the DCP search → rank → manifest → promote pipeline.
4. Carry cs2 through `DcpSubjectSource` → `GeneratedSubjectPair` at compose time.
5. Re-install the #0076 guarantee (a 3-voice genre never gets a `cs2=None` pair).
6. Restore `data/exordia/three_part_exposition.yaml` (the recipe that consumes `counter_subject_2`).

**Out of scope (dep b — a later sub-stage):** `_line_for_voice`/`_fit_and_assign`/`_build_entry`
third-voice render; `cadence_render_pipeline` `len(spec.octaves)==2`; `ensemble_loader`
`harpsichord3.yaml`; a `sinfonia.yaml` genre; the full §1/§2 ear-gate.

**The gate for THIS work is offline** — conformance (the triple is counterpoint-clean and invertible,
certified against the real `check_piece`) + a covering sweep + an *audible probe* of the raw triple
(the three lines sounding, before compositional deployment). The perceptual §1/§2 ear-gate is a
property of the *deployed* texture and lands with dep (b).

---

## 1 · Corpus grounding (why a triple-invertible complex is the right material)

From `nvoice_r3_5_inner_voice_measurement.md` (operator-ratified at Gate R1b) — the 15 keyboard
Sinfonias:

- The inner voice **directly states the subject** — it shares the subject's opening interval-string
  with an outer voice in **14/15** (§2.5), leading in 9/15. It is a *third subject-bearing imitative
  line*, not a reactive fill (R1.3).
- Register separation is **tessitura, not ambitus** (§2.1): treble > inner > bass central bands hold
  15/15 while ranges interpenetrate ~an octave. The complex must separate by central band and
  **permute** by register, never by disjoint ambitus.
- Prominence is **dynamic** (§2.2, §1.3): leadership rotates with the entries.

The canonical technique that makes one subject rotate cleanly among three tessitura-separated,
register-interpenetrating voices — the top/middle/bottom line swapping who states the subject — is
**invertible (triple) counterpoint**: three lines mutually invertible so any register arrangement
sounds. So the material this source must produce is a **triple-invertible complex `{S, CS1, CS2}`**.

The subject-bearing property (R1.3) is realised at **deployment** (the entry chain rotates the
subject into each voice; between its entries a voice carries CS1 or CS2). The **source** produces the
invertible complex; the **realizer** (dep b) rotates it. This is exactly what the excised
`three_part_exposition.yaml` did (S migrates down: v0 S → v1 answer/v0 CS1 → v2 S/v1 CS1/v0 CS2).

*(The finer material split — where the inner voice states subject vs a countersubject vs free
material; prime/inverted/stretto — is R3.3-owed and is a **deployment/selection** refinement, not a
source-material blocker. The source produces the full invertible complex; the deployment may use it
strictly or freely.)*

---

## 2 · The contract — what a triple IS

### 2.1 The invertibility target: triple counterpoint at the octave

The N-voice composition models already emit the convention `inversion_distances = [7] * (voice_count
- 1)` (`device_schedule_model.py:122`, `periodic.py:100`, `prelude_arch.py:272`,
`ritornello_model.py:60`); the imitative model binds `len(inversion_distances) == voice_count - 1`
(`imitative.py:162`). So a 3-voice genre declares **two** distances. The canonical default is
`[7, 7]` — **triple counterpoint at the octave**: all three pairs (`S↔CS1`, `S↔CS2`, `CS1↔CS2`) are
invertible at the octave, which guarantees any octave-rearrangement of the three lines is consonant —
exactly the freedom the rotating-subject exposition needs.

This deliberately keeps the **octave** in for the triple, even though §12 dropped it from the
*2-voice* prize (where it merely clamps the span). For **three** voices that must permute, octave
invertibility is not a luxury — it is the condition that makes the complex work in any register
order. Tenth/twelfth invertibility of the pairs is *additional* capability, recorded in the profile
(§2.3), not required of the baseline.

The old engine used exactly this shape (`inversion_distances=[7,7]`, the #0076 test brief): cs2
solved simultaneously invertible against S at `distances[0]` and against CS1 at `distances[1]`, the
forbidden classes unioned via `compute_variable_intervals(distances)`. We keep the semantics and
move them onto the realised-grid CP-SAT model.

### 2.2 The lines

`{S, CS1, CS2}` are three free melodic lines on the fixed cell grid, in one register-neutral domain
shared by all three and ORDERED S over CS1 over CS2 *(2026-09-17: the RH/middle/LH keyboard bands this
named are gone -- `counterpoint_solver_legal_set.md` §20)*, each countersubject within the span Bach's
countersubjects keep, obeying the full subject-hard law set
(`counterpoint_solver_legal_set.md` §4) on **every sounding pair** — the §5 principle "every pair of
lines that sound together in any statement is clean", now with three pairs `{(0,1),(0,2),(1,2)}`
instead of one. CS1 and CS2 are **fixed recurring countersubjects** (not subject copies); the subject
copy in each voice is added by the deployment, not the source.

### 2.3 The certified profile (per pair)

Like the 2-voice pair (§12), the triple's invertibility is **measured on the realised pitches**, not
read off the solve mode. Each of the three pairs gets its own `{octave, tenth, twelfth}` profile via
the generalised `invertibility_profile`/`_derived_faults` (§4.3). A triple is **admitted** iff all
three pairs are octave-invertible (`7 ∈ certified` for each pair); the tenth/twelfth capabilities are
recorded for the intricacy ladder but not required.

---

## 3 · Generation — additive, layered CS2 on the existing 2-voice library

**The chosen approach is layered (TV-2 / approach B), not joint-3 (approach A).** This is *additive*
(way_of_working standing constraint): the committed 2-voice `S+CS1` library
(`data/counterpoint/subjects/<frame>/`) is **untouched and reused**; CS2 is layered on. Joint-3
co-optimise (approach A) stays the ear-gated *purity upgrade* (readiness R6, the B→A gate) if the
layered material proves insufficient — it is not the first cut, per the standing TV-2 ruling and
"implement the ruling, not its generalisation."

Rationale beyond additivity: the layered solve is the exact shape of the deleted `_cand_cs2`
(map-history Q2) — cs2 = the same CP-SAT solve as cs1, differing only in that S **and** CS1 are fixed
inputs and CS2 is the one free line, doubly-invertible. And the source is **offline** (library-fill),
so the "reactive middle" the ear refused is not in play here — that refusal was of the *deployed*
3-voice texture (per-line character + deployment), never of library material.

### 3.1 The solve

For each certified `S+CS1` survivor in the committed library (per frame, per seed):

1. Build a **3-voice `SolveFrame`** (`n_voices=3`): voices 0=S, 1=CS1, 2=CS2, all three in the
   register-neutral domain (`counterpoint.solve_register`, `counterpoint_solver_legal_set.md` §20). *(Until
   2026-09-17 the compass came from the keyboard scoring's hands: S and CS1 both the right hand, CS2 the left,
   which seated S and CS1 on one centre, crossed on 59% of the 1-bar frame's 16ths, and gave CS2 the left
   hand's floor to slide to -- median span 14 steps.)*
2. **Freeze** voices 0 and 1 to the survivor's realised material (attack pattern + diatonic `pos`
   contour), leaving voice 2 free — the "fixed voices" of `_cand_cs2`, expressed as pinned grid
   variables. S seats at its highest placement in the domain, CS1 at its highest placement never above S
   (`law_freeze`), and each draw's grid gives every voice only the range its seat needs
   (`solve_register.stack_ranges`; over the whole shared domain the 2-bar solve timed out, §20 of
   `counterpoint_solver_legal_set.md`).
3. Apply the subject-hard laws to the **two new pairs** `(0,2)` and `(1,2)` (parallels, unprepared
   dissonance, exposed second, crossing, physical leap, range) — one `Verticals` per pair via the
   already-parameterised `build_verticals(off0, off1, tag)`. [2026-09-23, W4: `solve_layered`
   also registers `add_beat_octaves` per new pair, after the parallels law; the frozen home pair
   (0,1), swept before that law, keeps any beat octaves it has until its frame is re-swept.]
4. Apply **invertibility** to the new pairs: `(0,2)` at `distances[0]`, `(1,2)` at `distances[1]`
   (both octave in the default), via `add_invertibility` generalised to take the pair's `Verticals`
   and melodic voice indices.
5. **Maximise the CS2 objective** (§3.2) — a real objective, not feasibility-only (the §11.9 lesson:
   legal ≠ musical; an unscored line is legal noise).
6. **Extract** voice 2; **certify** the triple (§4.3); **reject the whole survivor** on infeasibility
   (#0076), and move to the next.

### 3.2 The CS2 objective

*(2026-09-17: CS2 also draws a SPAN bound per rhythm draw, the span of a Bach countersubject of like density
over a subject of its length -- `counterpoint.span_draw`, `counterpoint.law_span`,
`counterpoint_solver_legal_set.md` §20 -- and the triple gate refuses a CS2 wider than the class's widest.
The objective below is unchanged; the drawn span is what keeps its run reward from carrying CS2 down.)*

`attack_melodic_terms` (the per-attack objective §11.12) is per-voice general — it loops
`range(n_voices)` and scores CS2's line (step/leap/run/re-articulation) for free, and CS2, the
bass-drawn voice ≥ 1, takes the BASS profile (step == leap, repeats un-priced) that objective was
built for. The inter-voice `duet_attack_terms` (contrary 30 / suspension 40 / imperfect 15, **no
dovetail** — fork 4) are summed over the **two new pairs** `(0,2)`, `(1,2)`. Because S and CS1 are
frozen, the objective optimises **only CS2** — a well-posed single-free-voice maximised solve,
exactly like the old `generate_countersubject`.  (The 3-voice migration to the attack objective is
un-audited pending an ear-check — §11.12.)

**Objective-balance note (a risk, §7):** summing two pairs doubles the inter-voice magnitude vs the
per-voice melodic terms; the weights (adapted from the old SG, §11.10/§11.11) were balanced for one
pair. Re-check the balance at the audible-probe gate; do **not** tune weights to pass a gate (the
named hard-stop reflex, `planner_authority_rejected.md` §8).

### 3.3 The head / material of CS2

CS2 is a **free countersubject** grown by the solve under its objective — mirroring how CS1 is grown
(head-first pins only the *subject*; the CS is free — since 2026-09-16 the subject is composed and frozen whole,
the CS still free). It is **not** a subject copy: the subject-bearing
property is deployment's job (§1). This keeps the source additive and minimal; deriving CS2's head
thematically from the subject (the old `generate_cs_kopfmotiv_candidates` inversion) is an optional
*selection* refinement, deferred.

---

## 4 · The solver walls to move (from the code map)

The grid model, melodic terms, `extract`, and the input plumbing are **already `0..V-1`** — no shape
change. The walls, in dependency order:

| # | site | change |
|---|---|---|
| 1 | `frame.py:80` `assert n_voices == 2` | allow `n_voices in (2, 3)`; add `VOICE_CS2 = 2` |
| 2 | `vertical.py:41` assert + single `Verticals` | build one `Verticals` per sounding pair; `build_verticals(off0,off1,tag)` already parameterised |
| 3 | law modules reading the single `vt` (`law_parallels`, `law_dissonance`, `law_exposed`, `law_crossing`, `invertibility`) | run per pair; thread the pair's voice indices where a law reads `md.up[0]/[1]` (`invertibility._forbid_parallel_family`) |
| 4 | `objective_attack_duet.py` assert + `1-v` idiom | sum contrary/dovetail/suspension/imperfect over the pairs; rework dovetail |
| 5 | `certify.py` (2-voice profile; `exchange_shift`/`_UNBOUNDED_RANGE` pairwise) | certify **per pair**; realise all three lines through `check_piece`; extend the range dict to `{0,1,2}` (§4.3) |
| 6 | `pair_export.py:42-43,60-61,69` (`voices[0]/[1]`, `cs2=None`) | read `voices[2]`; fill `cs2_degrees/durations/pitch_levels/alteration`; stamp the CS2 profiles; extend `library._dedup_key` |

**The layered solve keeps 1–4 tractable**: with S and CS1 frozen (pinned pos/attack), only voice 2's
variables are free, so the per-pair fan-out of the laws is against a frozen neighbour (its `md`/`pos`
are constants) — the model stays close to a 2-voice solve in free-variable count.

### 4.3 Certification of the triple

`certify._derived_faults` lifts one CS over one subject and runs `check_piece` on a 2-line texture.
Generalise:

- **Per-pair profile.** For each ordered pair `(i,j)` in `{(0,1),(0,2),(1,2)}`, measure
  `{octave, tenth, twelfth}` by the existing lift-and-`check_piece`, using that pair's realised
  degrees/pitch_levels. Three `InvertibilityProfile`s per triple.
- **Full-texture cleanliness.** Additionally realise **all three** lines together through
  `realise_statement_voices` and run `check_piece` once on the 3-voice texture, keeping only
  `PAIR_GATE_HARD_KINDS` — the "every pair that sounds together is clean" check on the *home*
  arrangement (guards against a fault the pairwise-lift geometry misses).
- `_UNBOUNDED_RANGE` extends to `{0:(0,127),1:(0,127),2:(0,127)}`.
- The triple is **admitted** iff every pair is octave-invertible **and** the full-texture check is
  clean.

**Checker caveat carried forward (#0100, map-history Q4):** the checker's unconditional-dissonant
perfect fourth (`PIECE_CONSONANT_SEMITONE_CLASSES` missing class `5`) over-flags a legitimate 6/3
triad's fourth and *was itself a source of the excised build's audible thinness*. A 3-voice texture
makes this bite (the fourth-over-a-lower-third is consonant). This is `nvoice_readiness.md` **R2.6(a)**
(the chord-context fourth), whose build the readiness doc says is "reconciled with the generator's
fourth-handling at R5" — i.e. **here**. It is folded into this build as the minimal chord-context
relaxation the certifier needs, with its must-reject fixtures, so the triple certifier does not refuse
clean 6/3 fourths. *(This is the one R2.6 sub-item R5 owns; the other three stay operator-gated.)*

**BUILT (sub-stage 2, 2026-08-29 — offline-gated).** `counterpoint.certify` gains `triple_profiles`
(the three per-pair `InvertibilityProfile`s, each via the one 2-voice `invertibility_profile` with
the pair cast into its subject/CS1 roles), `clean_orders` (the deployment-seated orderings that pass
`check_piece`), and `certify_triple` (profiles + orders + `admitted`). The per-pair profile is a
2-voice measurement (a fourth in an inverted pair is genuinely dissonant, matching the solver's
per-pair invertibility) — the chord-context fourth relaxation lives only in the FULL-texture check.
**Stamp-vs-recompute: RECOMPUTE.** The two CS2-pair profiles are not stamped onto
`GeneratedSubjectPair` (that pushed the module over its M008 cap and duplicated what the `.yaml`
output already recomputes); the emit path calls `triple_profiles` when `cs2` is present. Only the
(0,1) S×CS1 profile stays stamped (`invertible_at`), read in many places. **The R2.6(a) fourth** is
one shared checker authority `checker.piece_checker_consonance.chord_context_consonant` (read by the
strong-beat dissonance detector AND the masked-resolution proximity detector, so they agree),
mirrored on the grid by `counterpoint.law_dissonance` (feasible = legal) — **two-voice byte-identical**
(no other sounding voice ⇒ a fourth stays dissonant), with must-reject fixtures (6/3 accepts, bare
fourth and 6/4 stay flagged). `triple_demo` delegates its certification to `certify` (one source).

---

## 5 · The pipeline — carrying cs2 to the composer

Every schema on the path names exactly one countersubject (`cs_*`). Add cs2 end to end (map-dcp §6,
map-source §2):

1. **`pair_export.to_generated_pair`** — fill `cs2_degrees/durations/pitch_levels/alteration`; stamp
   the CS2 invertibility profiles.
2. **DCP result** (`DcpSubjectResult`) — add `cs2_dovetail`, `cs2_rhythm_changes`, the CS2/pair
   certifications; `evaluate_pair` runs `_statement_clean` / `_cs_has_rhythmic_motion` /
   `cs_rhythm_life_metrics` on cs2 too.
3. **`CatalogueEntry` + `format_entry`** — a second `counter_subject:` block: `cs2_degrees`,
   `cs2_durations`, `cs2_pitch_levels`, `cs2_alteration`, the CS2 certified distances/shifts.
4. **Manifest** (`emit_survivor`, `_emit_header`) — the `cs2_*` rows + any new capability tally.
5. **`pair_from_survivor`** (`subject_dcp_render.py`) — read the `cs2_*` keys mirroring cs1; add them
   to `_REQUIRED`; stop hard-coding `cs2=None`.
6. **`DcpSubjectSource.generate`** — cs2 rides the final `dataclasses.replace(pair, home_key=…)`
   already (no change); `_meets_intricacy` may gain a `triple` rung (below).
7. **`promote_manifest`** copies verbatim — no change; `provenance.json` sweep counts + `_readme.csv`
   gain cs2 tallies.

**Intricacy.** A 3-voice draw is `triple`-shaped by construction (every promoted 3-voice row is an
admitted triple). The existing ladder (`ordinary/rich/tour_de_force`) is over the *2-voice* S↔CS1
profile; the 3-voice frame's rows are a distinct population, so the sinfonia draw simply reads the
3-voice frame. A finer triple-intricacy rung (e.g. "all pairs also tenth-invertible") is an optional
`_meets_intricacy` extension, deferred.

**BUILT (sub-stage 3, 2026-08-29 — offline-gated).** The pipeline carries a triple end to end:

- **Frame key `_3v`.** `subject_dcp_frame.frame_dirname(..., voice_count=2)` suffixes `_<N>v` only
  for `voice_count >= 3`, so the sinfonia sweep writes/promotes/draws from `4-4_1bar_bar_3v` and never
  overwrites the 2-voice invention frame (2-voice key byte-unchanged). Threaded through the source
  (`brief.voice_count`), the promoter (the manifest's `voice_count` header) and the campaign
  (`dcp_frames.yaml` `voices:`).
- **Manifest cs2.** `emit_survivor` emits the `cs2_degrees/durations/pitch_levels/alteration` lines
  (mirroring the `cs_*` keys `pair_from_survivor` already reads — round-trip byte-identical for a
  2-voice row), the CS2 rhythmic life, and the three pairs' RECOMPUTED profiles
  (`certify.triple_profiles`, the recompute option of §4.3); the frame header gains `voice_count`.
- **DCP gate.** `evaluate_pair` runs the TRIPLE gate for a cs2 pair (`subject_dcp_triple_gate`):
  `statement_pair_faults` on (S, CS2) and (CS1, CS2), the rhythmic-motion floor on CS2, and
  admission on `certify_triple(...).admitted` — the reject-on-faulty of §6, completing the solve's
  per-pair approximation with the real `check_piece` (Gate 0's lesson). `library._dedup_key` carries
  cs2 (two triples sharing S+CS1 are distinct).
- **The layered sweep.** `subject_dcp_bridge.layer_cs2_on_survivor` freezes a committed
  octave-invertible S+CS1 survivor and solves CS2 (`solve_layered`, distances (7, 7)); the
  `subject_dcp_layered.run_layered_sweep` driver reads the committed 2-voice manifest, streams the
  per-survivor layering on the pool (`pool.layer_one`), and writes the `_3v` manifest/demos. Dispatched
  by `run_search(voice_count=3)`; CLI `--voices`, per-frame `voices:`.
- **The #0076 guarantee.** A 3-voice frame's promoted library holds ONLY admitted triples, so
  `DcpSubjectSource` on a 3-voice brief never yields `cs2=None`; the asserting
  `check_three_voice_pair_never_lacks_cs2` (`subject_source_dcp_test`) drives the DcpSubjectSource
  draw and proves it. `three_part_exposition.yaml` restored; `data/genres/sinfonia.yaml` added as the
  deployment target (dep b composes it).
- **Covering sweep + audible probe.** A covering sweep (200 octave-invertible survivors, both modes)
  yielded **183 admitted triples** (89 major / 94 minor), promoted to `4-4_1bar_bar_3v/`. The pipeline
  round-trips: `dcp_render_entry` re-renders a committed row to the raw triple sounding, no re-solve.

*(Demo `.pdf` is skipped for a triple in BOTH render paths — `render_survivor` and `write_top_n`'s
`_write_survivor` — the engraver is 2-voice, a follow-up. The CS2 line-direction objective term of
§8c finding 2 stays operator-gated, not built here.)*

---

## 6 · Validation (the #0076 guarantee)

The old guarantee: a `voice_count ≥ 3` genre whose recipe states `counter_subject_2` gets **either a
pair with complete cs2 or a clean `None` on infeasibility — never a `cs2=None` pair**. The reject
lives at the source (the `_cand_cs2` `return None`); here it is the "reject the whole survivor on
CS2 infeasibility" of §3.1 — a 3-voice frame's promoted library contains **only** admitted triples,
so `DcpSubjectSource` on a 3-voice brief never yields `cs2=None`.

- **Re-install the real guard**, not the stale one: the enforcing
  `check_three_voice_pair_never_lacks_cs2` (asserts `cs2_degrees is not None` for a 3-voice
  sinfonia brief), **not** the reverted `check_generate_fugue_cs2_contract` that `pytest.skip`s on
  None (map-history Q5).
- **Compose-path validity.** The live pair type `GeneratedSubjectPair` carries no invertibility
  validator (that lives on the retired `SubjectPair`). Add a lightweight structural guard where cs2
  is read (`exordium_recipe_material` `counter_subject_2`, already asserts presence; and a shape
  check `len(cs2_degrees)==len(cs2_durations)==len(cs2_pitch_levels)`).

---

## 7 · What the goal requires that this design does NOT (yet) address

(way_of_working: state the gaps before building.)

1. **Feasibility / yield of the octave-invertible triple — the #1 risk, and Gate 0.** All-pairs
   octave invertibility is genuinely tight (§12: even 2-voice octave clamps span + bans the
   strong-beat P5). The layered CS2 might be infeasible against many prizes, giving a library too
   sparse to cover a frame. The old engine proved a triple feasible (seed 42) on a *different* model;
   this must be **confirmed on the realised-grid CP-SAT** before the full build. **Gate 0 = a
   feasibility probe** (§8). If yield is too low, the fallback is not to loosen the octave requirement
   blindly (that breaks permutability) but to re-analyse: certify only the *permutations the
   exposition deploys* rather than all six — an operator-direction point, surfaced from the probe, not
   guessed.
2. **Objective balance across pairs** (§3.2) — re-checked at the audible probe, never weight-tuned to
   a gate.
3. **Answer co-legality** — still deferred in the 2-voice solver (§10 deferred list); a 3-voice
   exposition (S + answer + two CS) makes it more acute. Carried, not solved here — same status as
   2-voice.
4. **Coverage / the frame.** No `sinfonia` genre issues a frame yet; the nearest sibling
   (invention/duetto) issues `4-4_1bar_bar_2v`. The 3-voice sweep fills a **new** frame population
   (same `<metre>-<bars>bar_<hr>` key, but 3-voice rows). A covering sweep for the sinfonia's frame is
   a build step; whether the sinfonia is 1-bar or 2-bar is a genre decision (dep b).
5. **The deployment (dep b).** This source only *produces* cs2; the ear-gate (§1/§2) needs the
   realizer. The audible probe here hears the *raw* complex, not the composed sinfonia.

---

## 8 · Gates and build order (sub-staged; each gate offline until the ear-gate)

**Gate 0 — feasibility probe. PASSED 2026-08-29.** Pinned six real `4-4_1bar_bar_2v` prize subjects
and asked CP-SAT for two clean octave-invertible countersubjects (all three pairs octave-invertible,
class-based, no span clamp), verifying each solved triple with the real `check_piece`. Result: **6/6
feasible** (the all-pairs-octave constraint is *not* too tight — §7(1)'s risk is retired), **4/6
first-solutions check_piece-CLEAN** with no tuning; the other two carried `masked_resolution` /
`exposed_second_over_sustain` — checker hard-kinds **beyond the 5 subject-hard solve laws**. That is
the 2-voice pipeline's own shape: the solve is an approximation, and the `check_piece` **certify-gate**
(`statement_pair_faults`/`evaluate_pair`) rejects faulty candidates while `fill_library` supplies more.
**Two design consequences, folded in below:**
- The solve model can stay the 5-law + octave-invertibility approximation *per pair* (it need not model
  every checker kind); soundness is completed at the **certify-gate** (§4.3), which runs the full
  `check_piece` on the 3-voice texture and rejects `masked_resolution` / `exposed_second_over_sustain` /
  etc. — the reject-on-faulty of §6, with `fill_library` yielding enough clean triples.
- Yield is ample (≥4/6 clean on the *first* solve, before any retry), so a covering 3-voice sweep is
  realistic. *(Probe: `scratchpad/cs2_probe.py`, worktree `s/cs2-source`.)*

**Build (only if Gate 0 confirms):**
1. Solver: relax the walls (§4 #1–4), the per-pair laws + invertibility, the CS2 objective.
   Conformance: soundness (real `check_piece` reports zero subject-hard patterns on the three pairs
   over a sweep), completeness (a known-clean triple fixture is feasible), illegality (a
   one-fault-per-pair fixture refused), falsifiers (each new per-pair constraint load-bearing).
2. Certifier (§4.3): per-pair profile + full-texture check; the R2.6(a) chord-context fourth with
   must-reject fixtures.
3. `pair_export` + `library` cs2 fill + dedup.
4. Pipeline (§5): result/entry/manifest/render/render-from-survivor cs2 fields; round-trip test.
5. A **covering sweep** of the 3-voice frame; promote; provenance.
6. **Restore `three_part_exposition.yaml`** (data) and the #0076 guard (§6).
7. **Audible probe** (the offline musical gate): render the raw triple `{S, CS1, CS2}` sounding
   together (extend `dcp_render_entry`); Bob reads it (perceptual), Chaz reads the trace
   (architectural). This is *not* the §1/§2 ear-gate — it is a sanity read of the material before the
   realizer is built on it.

**Ear-gate (§1/§2):** lands with dep (b) — the deployed sinfonia, multi-seed sweep, whole-set verdict.

### 8b · Findings from the first raw-triple render (2026-08-29)

Rendering 6 triples through the (now n-voice) `dcp_render_entry.py` surfaced two design
refinements — the audible probe doing its job:

1. **Certify in the DEPLOYMENT arrangement, not only the solve arrangement.** The solve enforces
   octave-invertibility on ONE register arrangement, but the demo (and the real exposition) re-seats
   the lines by whole octaves for tessitura. Octave re-seating changes **literal-interval** faults
   (an `exposed_second`, interval 1-2, becomes a ninth and vice-versa) and can surface a
   `parallel_perfect` / `masked_resolution` absent in the solve arrangement. So §4.3's certifier
   checks the triple in the deployment seating (`theory.stack_seat`, the per-clef seat of finding
   8c.1). **Admission resolved (sub-stage 2), the §7(1) operator-gated all-six-vs-deployed choice:**
   the interpenetrating tessitura (finding 8c.1, no forced separation) legitimately lets a
   *non-deployed* octave-rearrangement brush a tail `exposed_second_over_sustain` the exposition
   never uses, so admission is **per-pair octave-invertibility (the guarantee the verticals are
   consonant in every rearrangement) AND the home S/CS1/CS2 tessitura full-texture clean** (§4.3's
   literal criterion, and `solve_layered_test._admitted`). The remaining clean orderings are
   MEASURED and CARRIED (`certify_triple.clean_orders`) for the exposition to draw its rotations
   from — not an admission gate. *(prize01 is 4/6 clean, prize02 6/6; both admitted.)*
2. **Rhythm-draw is mandatory for CS1 and CS2 too (design S11.11).** Free-rhythm + the step/run
   objective drives both countersubjects into all-16th scalar runs — the exact "tails are all scalar
   runs" the operator rejected. The fix is the shipped 2-voice discipline (`solve_drawn`, retired 2026-09-16 with
   the joint path; `solve_complex` carries it now): draw each
   CS rhythm from the corpus note-value mix and pin it, then solve pitch under the objective. CS1
   draws from the active soprano mix (R3.5: the inner voice is near-co-equal density), CS2 from the
   slower bass mix. This is not optional polish — without it the triple is unlistenable.

Also surfaced (mechanical, deferred): the demo **PDF engraver** (`output.subject_demo_pdf`,
`rest_fill(voices=(0,1))`) is 2-voice-hardwired; a triple renders `.mid`/`.note`/`.yaml` and skips
the `.pdf` until the engraver is made n-voice — a follow-up, the audition being `.mid`-first.

### 8c · Bob → Chaz on the REAL layered source (2026-08-29, session 2)

The committed layered solver (`counterpoint/solve_layered.py`: freeze the library's certified S+CS1,
draw CS2's rhythm from the bass mix -- since 2026-10-04 the answering draw, clear of the subject and CS1,
`counterpoint.rhythm_answer` -- class-based octave-invertibility on the two new pairs) was
gated (2-voice conformance byte-identical; a new `solve_layered_test` proves admitted triples from a
real prize + exact freeze + reject-on-infeasible) and its raw triples rendered for the two references
(`prize01_minor_s522`, `prize02_major_s392`). **Bob (blind, both) confirms the make-or-break:** the
three lines invert cleanly in every rotation, verticals consonant on every strong beat, no parallels
— *"textbook triple counterpoint at the octave… the genuine achievement,"* and the bass-mix
rhythm-draw kept it off the all-16th wall (§8b.2 discharged). Three findings, classified:

1. **Register overflow — RESOLVED, fixed at SOURCE (per-clef seat), sub-stage 2.** prize02's
   combinations reached MIDI 101 (F7). Root cause: `subject_demo_seat.seat_section` (len≥3 branch)
   seated the LOWEST voice on the bass centre and drove **every** upper voice toward the *treble*
   centre, then cleared overlaps upward with **no ceiling** — so a third voice cleared the second
   (already near the treble) into the attic. **Operator rulings (2026-08-29): a post-hoc "clamp" is
   illegal (fix at source, CLAUDE.md), and the overlap-clearing "smells".** The fix is
   `theory.stack_seat.stack_octave_shifts`: seat **each** line on ITS OWN clef centre by whole
   octaves — lowest→bass, highest→treble, the middle spread between (a generalisation of the
   two-voice branch; the centres are ~10 semitones apart, so the lines interpenetrate ~an octave,
   the corpus tessitura of §1, not disjoint staves). The top line is anchored near the treble by
   construction, so no permutation runs off the keyboard — **no clamp, no forced clearing**. The
   geometry is shared with the certifier (`counterpoint.certify` imports `theory.stack_seat`), so
   the certified arrangement IS the rendered one. Verified: prize02 tops at MIDI 81 (was 101),
   prize01 at 79, both admitted.
2. **CS2 line direction — a SOFT source signal, an objective decision (not a gate-tune).** Both reads
   flag CS2 (and, for prize01, the frozen CS1 — a bare scale, unchangeable library material)
   *"wobbling on neighbours"* rather than travelling to a goal. The CS2 objective
   (`attack_melodic_terms` + the `duet_attack_terms` over the new pairs) rewards step/run/contrary/
   imperfect (bass-profiled CS2, no dovetail) but carries **no term for span-level direction** (an arch / a placed apex). A
   direction-shaping term is a deliberate design addition, operator-gated — never a weight tweak to
   pass this probe (`planner_authority_rejected` §8, the named hard-stop). Held for a ruling.
3. **No recede / no call-and-response / no arch / verbatim repeats — DEPLOYMENT (dep-b), expected.**
   The combinations demo stacks all three lines sounding continuously; leadership rotation, recessive
   prominence, call-and-response in time/register, and the overall arch are the **realizer's** work
   (§0/§1: the source produces the invertible complex; the realizer rotates it), and the §1/§2
   ear-gate lands there. Not a source defect; nothing to change here.

**Verdict:** the layered source is validated at the material level. §4.3 (certifier + the per-clef
seat of finding 1) is BUILT (sub-stage 2, offline-gated); §5 (pipeline) is next. Finding 2 (the
CS2 line-direction objective term) still awaits an operator ruling — it is a design addition, not a
gate-tune, and is not built here.

---

## 9 · Doc-drift to reconcile in the build commit

- `counterpoint_solver_legal_set.md` **§8** ("CS2 — out of scope now, folds in later") and **§12**
  ("Out of scope … CS2 / ≥3-voice") → point to this doc; the CS2 build is no longer deferred.
- `frame.py:83`, `vertical.py:41`, `objective_attack_duet.py` "(design S8)" comments → reference this doc
  and the relaxed `n_voices in (2,3)`.
- `nvoice_readiness.md` **R5.3** (mark the entry condition built), **R2.6(a)** (the chord-context
  fourth built here), and the R2 EXIT / R2.6 "awaits the spacing re-ruling" note the handoff flags.
- `subject_generator_retirement.md` — the retired engine's cs2 generation is now re-established on the
  counterpoint engine (a pointer, not a re-open).

---

*Drafted 2026-08-29 from a five-agent code map of the subject/counterpoint/imitative subsystem +
`nvoice_r3_5` corpus grounding, held to R1.3/R1.5 and the make-or-break §1/§2. The layered-CS2
approach is additive (the 2-voice library is untouched) and is the ruled TV-2 solver shape; joint-3
(approach A) remains the ear-gated purity upgrade. Gate 0 (feasibility) precedes the build.*
