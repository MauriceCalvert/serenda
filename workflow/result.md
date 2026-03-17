## DIAG-SUSP Result: Suspension Chain Diagnostic

### 1. Call-path trace

`allow_suspensions=True` IS passed in production. Hypothesis 1 (never requested) is **ruled out**.

Two call sites:

**Hybrid path** (`sg_generate.py:551`):
```python
ctx: SolverContext = SolverContext(
    ...
    zone_tag="cs_fortspinnung",
    ...
    allow_suspensions=True,
    suspension_types=susp_types,
    prefix_degrees=cs_km_degrees,
)
```

**Fallback path** (`sg_generate.py:569` → `_solve_best_cs_safe:743`):
```python
fallback = _solve_best_cs_safe(
    ...
    zone_tag="cs_fortspinnung",
    allow_suspensions=True,
    suspension_types=susp_types,
)
```
Both pass `zone_tag="cs_fortspinnung"` (starts with `"cs_"`), `allow_suspensions=True`,
and `suspension_chain_bonus=40` via `cs_weights`.

### 2. Constraint chain

**Guard** (`sg_solver.py:324-328`): All four conditions are met in production CS paths:
1. `ctx.allow_suspensions` = True
2. `ctx.fixed_voices` non-empty (CS always has the subject)
3. `ctx.zone_tag.startswith("cs_")` = True (`"cs_fortspinnung"`)
4. `ctx.objective_weights.suspension_chain_bonus > 0` = True (40)

**Suspension BoolVars** (`sg_solver.py:331-347`):
- Created for each `k in ctx.strong_indices` where `k != 0` and `k < n - 1`.
- Preparation: `model.add(d[k] == d[k - 1]).only_enforce_if(is_susp)` (line 338)
- Resolution: `d[k+1]` must step down from `d[k]` via `degree_distance == -1` (lines 340-346)

**Chain bonus** (`sg_solver.py:348-361`):
- Only awarded when two **consecutive** non-None suspension bools are both True.
- Individual suspensions carry **zero** objective weight.
- Weight per chain link: 40 (production), vs figure_weight=100 per placement.

**Conflicting hard constraint** (`sg_solver.py:100-138`):
```python
for k in ctx.strong_indices:
    ...
    allowed = [deg for deg in ct if ((deg - 1) % 7) in safe_set]
    ...
    model.add_allowed_assignments([d[k]], [(a,) for a in allowed])
```
This forces `d[k]` at **every** strong beat to be a chord tone. This is a hard
constraint with no suspension exemption. A suspension requires `d[k]` to be a
**non-chord tone** (a dissonance held from the preparation). The two requirements
are mutually exclusive for any true suspension.

### 3. Test results

**Test A — 1 bar (4 positions), bonus=1000, all else=0:**
- Solver status: OPTIMAL
- Result: `[1, 1, 3, 2]`
- Held notes at strong beats: none
- Only 2 strong indices (`[0, 2]`); first always gets None → no chain opportunity

**Test B — 2 bars (8 positions), bonus=1000, all else=0:**
- Solver status: OPTIMAL
- Result: `[1, 1, 3, 3, 3, 3, 3, 3]`
- Held notes at strong beats: positions 4 and 6
- **But**: degree 3 at positions 4 and 6 is a chord tone of I = {1, 3, 5}.
  These are consonant repetitions, not suspensions. No dissonance is created.
  The chord-membership constraint forces the held note to be consonant.

**Test C — 2 bars (8 positions), production weights:**
- Solver status: OPTIMAL
- Result: `[1, 2, 3, 3, 1, 2, 3, 4]`
- Held notes at strong beats: none
- Even consonant repetitions vanish; other objectives (contrary motion,
  oscillation penalty) push toward varied motion.

### 4. Conclusion

**Constraint conflict** — two independent bugs prevent suspensions:

**Bug 1 (blocking): Strong-beat chord-membership kills dissonance.**
The hard constraint at `sg_solver.py:135-138` forces every strong-beat degree to be
a chord tone. A suspension by definition places a non-chord tone (dissonance) on the
strong beat. These are contradictory. The solver can only produce consonant held notes
(d[k]==d[k-1] where d[k] happens to be a chord tone), which are musically trivial
repetitions, not suspensions.

**Bug 2 (secondary): No individual suspension reward.**
The objective structure at `sg_solver.py:348-361` only rewards **chains** (consecutive
suspensions), not individual suspensions. A single suspension gets zero bonus. Even if
Bug 1 were fixed, a suspension would need to appear in a chain to earn any reward, and
the chain bonus (40) is dominated by figure_weight (100). Individual suspensions would
need their own objective term.

**Bug 3 (secondary): No dissonance requirement in the BoolVar.**
The `is_susp` constraints enforce preparation (d[k]==d[k-1]) and resolution (step down)
but never require d[k] to form a dissonance with the fixed voice. Even if the
chord-membership constraint were relaxed at suspension positions, the solver could
claim "suspension" for a consonant held note. The BoolVar needs an additional constraint:
`(fixed_deg - d[k]) % 7 not in CONSONANT_INTERVAL_CLASSES`.

### Fix path (for next task brief)

1. **Exempt suspension positions from chord-membership.** When `is_susp` is True,
   skip the `add_allowed_assignments` for `d[k]` at that strong beat, or make it
   conditional: enforce chord membership `only_enforce_if(is_susp.negated())`.

2. **Add individual suspension bonus.** Each `is_susp` should carry its own
   objective weight (e.g. `suspension_bonus = 20`), separate from the chain bonus.

3. **Add dissonance requirement.** When `is_susp` is True, require
   `(fixed_deg - d[k]) % 7` to be a dissonant interval class.

All three are required. Fix 1 alone allows non-chord tones on strong beats but
without Fix 3, the solver won't distinguish consonant repetitions from true
suspensions. Without Fix 2, the solver has no incentive to create isolated
suspensions.

### Code changes

None. Analysis only. Diagnostic test created at `tests/sg_solver_susp_test.py`.
