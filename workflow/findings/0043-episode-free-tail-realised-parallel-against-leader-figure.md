---
id: 43
slug: episode-free-tail-realised-parallel-against-leader-figure
severity: high
scope: episode/figuration
rules: [D013, D010, D008]
blocked_by: []
disposition: implemented
---

# Episode free tail: a leader figure during the follower's sustain realises a D013 parallel the solver never sees

## Repro

Lab compose `full / Full / C`, seed 3331, `subject_max_span_diatonic: 10`
(lab run-0029). One criterion-2 error:

```
parallel_perfect at 12: parallel octave/unisons 95/8->12: 48/60 -> 50/62
```

Bar 12→13 seam: bass C3 (sustained) / upper C4 at offset 11.875, then
bass D3 / upper D4 at 12.0 — two octaves a step apart, both rising =
parallel octaves. The renderer traced it and deferred:
`free-tail realised D013 parallel persists on the plain skeleton; left to
the checker (#0023, D015)`.

## Root cause (confirmed by instrumentation)

This is the **same directed free tail** as [[0042]] (`episode_renderer.py`
§13, the `target_pitch_level` passage) — a different defect in the same
span. It is the realised-pitch leak class of [[0023]]/[[0028]], surfacing
in the free-tail follower solve.

The episode solver (`episode_solver.py` `_find_path`) checks parallels
(HC3) only at the **follower's attack points**, against the leader
**resampled onto the follower's grid** (`_resample_to_grid`, which carries
the value SOUNDING AT each follower onset). The follower's grid here is
sparse; the leader's is dense. The leader plays a lower-neighbour figure
D4–C4–D4 across 11.75–12.0, dipping to **C4 at 11.875** — an offset the
follower has **no attack at** (it sustains C3 through it). Resampled onto
the follower's grid the leader reads D4 (11.75) → D4 (12.0): **static**,
`l_dir = 0`, so HC3's `both_move` guard is false and it never fires. The
realised parallel lives entirely at the common offset 11.875 → 12.0, which
the attack-sampled solve cannot evaluate. The plain-skeleton fallback
cannot help: the skeleton's own approach is what parallels.

Instrumentation (seed 3331): leader_voice=1, follower_voice=0, tail knots
at onsets 11.75 and 12.75 — **neither offset of the parallel (11.875,
12.0) is a knot**, so it is free-interior, chosen freely by a blind
solver, not forced by pinned endpoints.

## Resolution (D010 "generators prevent", D008 "no downstream fixes")

Prevention at the choice point, in the solver — not a post-hoc re-check
and repair (rejected as a downstream fix). The parallel hard-constraint
now reads the leader's value at the **common offset immediately before
each follower attack** (its latest attack `< onset`), not the
attack-sampled previous value, so a leader move landing during the
follower's sustain is seen.

- `ExistingVoiceGrid` gains an optional `pre_pitch_levels`; `_find_path`
  uses it as `lp_prev_par`/`l_prev_deg_par` in the HC3/HC6 parallel block
  ONLY (soft costs untouched). `None` → falls back to the attack-sampled
  previous, so all other call sites are byte-identical.
- `episode_renderer._resample_pre_attack_pls` computes it (last source
  attack strictly `< onset`); populated in the free-tail follower solves
  (figured and plain). Reduces to the attack-sampled value when no leader
  attack falls in the gap.

The realised check reuses the same semantics as `find_pair_parallels`
(the shared checker authority) but applied AT SOURCE in the solver's
choice, never on a finished surface.

Output change at seam 3331: the bass's two bar-13 pitches (D3, F#3) are
reordered so the consonant F#3 (a sixth under the upper D4, the G-major
leading tone) lands on the downbeat instead of the octave-forming D3.
Same pitches, parallel gone. hard_fault_count 1.0 → 0.0; no new fault.

## Verification

- Target case (seed 3331): parallel cleared, `hard_fault_count` 1.0 → 0.0,
  no new fault, scores within noise (harmonic_quality 0.506 → 0.501).
- Falsifiable test `check_solve_rejects_parallel_via_pre_attack_leader`
  (`episode_solver_test.py`): a leader dip during the follower's sustain;
  the control (`pre_pitch_levels=None`) takes the parallel path, the fix
  blocks it.
- Five-seed batch (Freude C 42/7/13, Klage Am 99/2026) at gesture_pool_bias
  0 AND 0.5: **zero criterion-2 errors**, no new faults, C_7/C_13 clean.
- Full pytest 521 passed / 3 skipped; `validate.py` OK.
- Bob perceptual checkpoint: clean improvement, ship it (the F#3 downbeat
  restores two-voice independence; the C3→F#3 tritone leap is idiomatic,
  lands on a chord tone, answered by step).

Scope note: prevention is applied at the free-tail follower solves (the
confirmed leak site). The systemic root — every generator constraint
evaluating an attack-sampled `%7` approximation instead of the realised
pitch surface over the union of common offsets ([[0023]]/[[0028]]) —
remains a tracked follow-up, not closed here.
