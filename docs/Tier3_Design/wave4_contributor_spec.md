# Wave 4 Implementation Spec — solver↔countersubject `ModelContribution` protocol

Status: **IMPLEMENTED 2026-06-24 @ ea13555** (all four sub-waves 4a-0/4a-1/4a-2/4b
landed byte-identical; model-snapshot byte-identical throughout; the
deliberate-reorder falsifiability fixture is `tests/cs_contributor_reorder_test.py`).
BUILD SPEC produced by an adversarial design panel (recon → 3 designs →
adversarial judge → synthesis). Implements §2/§7.1 of
`subject_generator_decomposition.md`. Backbone = order-forensic, grafted with
clean-protocol's falsifiability fixture + agnosticism proof and
strangler-minimal's ABORT sentinel + golden-never-regenerated discipline.

Byte-identity for the solver = **CP-SAT var-creation-index order + add_*/term
append ordinal order**. The proof instrument is
`tests/cs_solver_model_snapshot_test.py` (captures `str(CpModel.Proto())` as a
golden; opt-in via `SERENDA_MODEL_SNAPSHOT=1`). All line numbers are against
`src/subject_generator/solver.py` at the Wave-3 head — RE-VERIFY by symbol
before editing.

## 1. Sub-wave split (each independently model-snapshot-provable byte-identical)

| Sub-wave | Scope | Files | Proof |
|---|---|---|---|
| **4a-0** | Broaden the snapshot FIRST (close the witness gap: today both cases use ONE fixed voice; live compose() uses TWO). Add `SnapshotCase`s: `cs_double_counterpoint` (two fixed voices — the live shape), `cs_line_span` (`line_span_excess_penalty>0`, `global_pl_bounds` set so `eff_min/eff_max` differ from `pl_min/pl_max`), `cs_stretto` (`stretto_offsets` set), and an `cs_abort` over-constrained case asserting `solve_pitch_sequence` returns None. Regenerate goldens ONCE, commit. NO src/ change. | test + golden | New goldens committed; non-regen run matches; reachability asserts extended (two-voice parallel-forbidden in `cs_double_counterpoint`; `eff_min/eff_max` distinct from `pl_min/pl_max` in `cs_line_span`; stretto forbidden-assignments in `cs_stretto`). |
| **4a-1** | `ObjectiveWeights` split → add frozen `CounterpointWeights`, sixth `SolverContext` field `counterpoint_weights`. Repoint the 4 CS-weight reads. No emit/append/gate/value change. | `solver.py`, `countersubject.py`, `generate.py` | All snapshot goldens **byte-identical** (NO regen); `.note` fast guard green. Re-homing a value is model-invisible (proto carries no field names). |
| **4a-2** | `BuildState` + `ModelContribution` Protocol + `ABORT` + driver loop; contributors **INLINE in `solver.py`** (wrap-in-place only, verbatim body → `emit`, locals → `state.<field>`). Nothing relocates. | `solver.py` | All snapshot goldens byte-identical; full suite green (var-index drift moves `.note` too). |
| **4b** | Relocate the 7 `[CS]` contributors to `countersubject.py`; `solver.py` imports them; driver list references imported names. Pure code-move, list order unchanged. Add the deliberate-reorder falsifiability fixture. | `solver.py`, `countersubject.py`, test | Snapshot goldens byte-identical under the env var; `grep solve_pitch_sequence body` → zero of {counterpoint,suspension,contrary,stretto,dissonance,parallel}; reorder fixture RED then green on revert; `.note` guard green; Bob/Chaz. |

The golden is **never regenerated** in 4a-1/4a-2/4b — a regen there is the regression signal. 4a-0 is the one sanctioned regen (adds cases, changes no existing emission).

## 2. `ModelContribution` protocol (source-traced)

`BuildState` (frozen-by-discipline mutable scratch threaded in emission order) MUST carry the COMPLETE cross-block locals — omitting any forces a recompute that creates a var at a drifted creation index:
`model, n, onsets (L228-232), prefix_len (L392), max_span (L432), pl_lb/pl_ub (L434-435), d (L218), pl (L439), span_tuples (L465), rep_bool (suspension handshake: writer L290 → readers L367/L510/L702/L936), pl_min/pl_max (L532/L535, read by span-excess L735, **cp_model.IntVar**), span_lo/span_hi (L546/L561 = pl_min OR eff_min, **cp_model.IntVar**), objective_terms (L641), aborted (replaces L383 return None)`.

`ABORT = True` sentinel; `emit(ctx, st) -> None` appends to `st.model`/`st.objective_terms` in emission order; the inline `if <gate>:` guard stays the FIRST `emit` statement (gates never move to the driver); sets `st.aborted` instead of `return None`. Driver: `_build_core_spine(ctx,n)` emits the var-index spine (model, d[], prefix fixes, onsets, prefix_len/max_span/pl_lb/pl_ub) — NOT a contributor (relocating it renumbers indices); then `for c in _CONTRIBUTORS: c.emit(ctx,st); if st.aborted: return None`; then `maximize(sum(objective_terms))`; then run.

## 3. Ordered contributor list (list index = emission order; `[CS]` relocates in 4b)

0 `junction_d0` (238-253, core) · 1 `suspension_reification` (255-327, **CS**, #0092 keep-live, writes rep_bool) · 2 `strong_beat_consonance_gate` (329-387, **CS**, core-seeded always-fires, reads rep_bool, may abort; Block B/C04 L353-366 stays INLINE here) · 3 `weak_beat_budget` (389-406, core) · 4 `tonic_recurrence` (408-416, core) · 5 `closing_degree` (418-423, core) · 6 `pitch_levels` (425-442, core, writes pl) · 7 `pl0_anchor` (444-461, core, writes span_tuples L465) · 8 `degree_pl_coupling` (478-518, core, reads span_tuples/rep_bool/prefix_len) · 9 `contour` (520-528, core) · 10 `span_block` (530-562, core, writes pl_min/pl_max/span_lo/span_hi) · 11 `parallel_perfect_avoidance` (564-590, **CS**) · 12 `stretto_compatibility` (592-626, **CS**) · 13 `figure_placement` (640-677, core) · 14 `oscillation_repeat_bans` (679-704, core, reads rep_bool) · 15 `ascending_bias_obj` (706-712, core) · 16 `span_bonus_obj` (714-726, core) · 17 `span_excess_penalty_obj` (728-742, core, reads pl_min/pl_max by identity L735) · 18 `line_span_excess_obj` (744-764, core, reads span_lo/span_hi L760) · 19 `leap_bonus_obj` (766-780, core) · 20 `stepwise_bonus_obj` (783-792, core) · 21 `direction_continuity_obj` (797-813, core) · 22 `contrary_motion_obj` (816-846, **CS**) · 23 `strong_beat_dissonance_obj` (863-923, **CS**, #0092 keep-live) · 24 `suspension_reward_obj` (936-952, **CS**, #0092 keep-live, reads rep_bool).

idx 1 + idx 2 are inseparable co-producers (`susp_cons_` is born inside idx 2, gated on rep_bool from idx 1) — they relocate together in 4b but stay two list entries.

## 4. `ObjectiveWeights` split

Stays `ObjectiveWeights` (subject-melodic, every solve): figure_weight, ascending_bonus, span_bonus, leap_bonus, span_excess_penalty, span_soft_limit, stepwise_bonus, continuity_weight, **line_span_excess_penalty, line_span_soft_target** (block H is voice-agnostic — no fixed_voices gate L751 — so its weights stay core; cleaner than splitting H's home).

New frozen `CounterpointWeights` (read only with fixed_voices/suspension gate): `contrary_motion_bonus=0` (gains a default — currently none, L98), `strong_beat_dissonance_penalty=0` (#0092), `suspension_individual_bonus=0` (#0092), `suspension_chain_bonus=0` (#0092). Home: `SolverContext.counterpoint_weights` (6th field, sibling of objective_weights). CS contributors read `ctx.counterpoint_weights.<f>`; core reads `ctx.objective_weights.<f>`.

Subject path stops passing inert CS weights byte-identically: the subject caller builds `ObjectiveWeights` WITHOUT the 4 moved fields + a default `CounterpointWeights()` (all 0). The CS contributors read those 0s, hit their `if weight>0` gate, emit nothing — identical to today (the 0 from CounterpointWeights == the 0 from ObjectiveWeights; `str(proto)` carries no field names). Both construction sites are keyword (verify by grep before 4a-1): `countersubject.py` threads `contrary_motion_bonus` + `suspension_*`/`strong_beat_dissonance_penalty` (from cs_weights.yaml) into `CounterpointWeights` exactly as today.

## 5. Per-step proof obligation

Run EXPLICITLY `SERENDA_MODEL_SNAPSHOT=1 python -m pytest tests/cs_solver_model_snapshot_test.py` (all cases, golden compare) + the fast `.note` guard (`tests/byte_identity_guard_test.py tests/cs_byte_identity_guard_test.py -k "not sinfonia"`) each step. 4a-0: new goldens committed, determinism passes twice, reachability asserts extended (ONLY step that regenerates). 4a-1: all goldens byte-identical (no regen). 4a-2: all goldens byte-identical, full suite green. 4b: goldens byte-identical, agnosticism grep clean, reorder fixture RED→green, Bob/Chaz.

## 6. #0092 handling

Blocks A (idx 1), F (idx 23), G (idx 24) become ALWAYS-registered contributors — never deleted, never blessed-dead. Internal gates verbatim as first `emit` statement (`len(fixed_voices)==1 AND bonus>0` for A/G L279-282; `strong_beat_dissonance_penalty>0` for F). They stay compose()-unreachable but snapshot-live; bool names `susp_rep_`/`susp_cons_`/`sbd_` unchanged so the reachability asserts keep proving they fire. The suspension feature is THREADED through `st.rep_bool` (writer idx 1; readers idx 2, 8, 14, 24), not one block.

## 7. Residual risks / not resolved (per CLAUDE.md "Designing")

1. **Snapshot stays opt-in** — the order golden runs only under the env var; default commit can miss a reorder. Mitigation: file a finding to wire `SERENDA_MODEL_SNAPSHOT=1` into the pre-commit hook for the wave's duration; without it 4b's order proof is unenforced between commits.
2. **Coverage = the crafted contexts, not the brief Cartesian product** — a reorder manifesting only under an unexercised shape (stretto+suspension combined, `n` outside fixtures) escapes goldens AND the ~12-input `.note` guard. 4a-0 closes the three biggest gaps, not their combinations.
3. **Block B (C04) stays wrapped-in-place inside idx 2** — no emission ordinal of its own; relocating it splits the Step-2 loop and reorders `susp_cons_`/`add_allowed_assignments`.
4. **idx 8 and idx 14 stay core but read `st.rep_bool`** (CS-published) — the "core is CS-blind" claim has one honest asterisk (core reads a CS-published handle, one-directional). Documented, not eliminated.
5. **abort↔return-None equivalence is asserted, not golden-proven** unless the 4a-0 `cs_abort` case is added (it is — feeds over-constrained fixed voices, asserts None).
6. **ortools 9.15 text format is the golden substrate** — an ortools bump mid-wave reformats `str(Proto())`, forcing a regen that could mask a reorder. The wave assumes the version is frozen.
7. **`line_span` weight stays core** — defensible by its no-fixed_voices shape, not forced; a later finding could re-split.
