---
id: 0296
slug: q3-hard-throws-on-applied-dominant-into-dominant
severity: high
disposition: implemented
scope: src/planner/quality_invariants.py, tests/chord_quality_test.py
rules: [D015]
blocked_by: []
---

# The chord-quality Q3 rule HARD-THROWS on a V/V -> V adjacency, killing the compose

**Any `device_schedule` piece whose grid places an applied dominant (V/V) immediately before the
dominant (V) hard-fails at planning.** Q3 ("a chord quality may not run twice") is asserted as
absolute, but V/V and V are BOTH structurally `major` (dominant function) — the quality is not freely
drawable there, so the grid forces a Q3 violation the resolver cannot avoid, and it throws instead of
logging a fault (D015).

## Repro (worktree off master @6e393fec; the failure is pre-existing on master, not VM-migration work)

```
compose --genre prelude    --home-key C --seed 8     -> FAILED: 1 chord-quality invariant violation
compose --genre invention  --home-key C --seed 1     -> FAILED: ... slots 28,29 both 'major' V/V->V
compose --genre invention  --home-key C --seed 1001  -> FAILED: ... slots 28,29 both 'major' V/V->V
```

Message: *"slots at N and N+1 both carry 'major' across a chord change (V/V -> V); Q3 forbids a
quality twice running"*.

## Root cause

`build_spans` (`device_schedule_model.py`) calls `plan_harmonic_grid(..., applied_dominants=True)`,
which blooms a V/V before a V. `harmonic_planner_resolve.py` then resolves each slot's quality under
Q3's forward-veto (`:106-109`). Q3 ALREADY exempts one forced-major adjacency —
`harmonic_planner.py:233`: *"consecutive tonic slots legitimately repeat `major` and Q3 would fail on
every..."* — but it does NOT exempt the **applied-dominant -> dominant** adjacency, which is the same
class of forced repeat: a V/V is a major triad by definition and the following V is major, so the two
majors are compelled by the harmony, not chosen by the draw. Q3 treats them as a free draw that
happened to collide and asserts, so the piece dies.

## Why this session surfaced it

T11 routes the invention onto `device_schedule` for the first time, so its subject-generator grids
newly exercise the shared quality route; they produce V/V->V adjacencies more often than the prelude's
mined-cell grids. But the defect is entirely in the shared harmonic planner (planner-side, upstream of
the realizer and the VM) — the prelude, already landed on master, hits the identical throw (seed 8).

## Resolution — 2026-08-14 (`s/vmfinish`)

**Fixed at the validator, note-neutrally.** The bug is a false positive in
`quality_invariants.check_no_repeated_quality`, not in the harmony: the resolve pass
(`harmonic_planner_resolve`) is correct — both `V/V` and `V` are forced-major by the B2 leading-tone
contract (`_DOMINANT_BRANCH_QUALITY`) and are NEVER drawn, so the adjacency is compelled, not a draw
collision. The validator was asserting a constraint the harmony cannot satisfy.

The fix adds a third Q3 exclusion, `_is_applied_dominant_pair`, alongside the two it already carries
(unnameable chord; prolongation): a pair is exempt when either slot is an applied/secondary dominant
(a slashed numeral, `V/V`). This is provably safe — a DRAWN neighbour of a secondary dominant is
forbidden `major` (the forward veto `_next_authored_quality` when the secondary is AFTER; `previous ==
'major'` in `_resolve` when it is BEFORE), so any both-major adjacency touching a secondary dominant is
always compelled, never a draw the exemption could hide. E007 fixtures ship both ways:
`check_q3_ignores_an_applied_dominant_resolution` (accept `V/V -> V`) and
`check_q3_applied_exemption_is_not_a_loophole` (still reject two DRAWN majors with plain numerals).

**Note-neutral:** the validator moves zero notes; it only stops a spurious hard-throw. Prelude/C/1000
and invention/C/1000 are byte-identical before/after. It un-crashes the `V/V -> V` seeds (invention
seed 1 now composes → invariant 4 holds; this unblocked T11). It does NOT touch **#0294** — the
broken_chord ladder still cannot spell a mixture chord, so seeds whose quality route draws mixture
(prelude 3/7/1006, invention 1001) still hard-throw on that separate, deferred defect.

## Original diagnosis (kept)

Harmonic-grammar note: the deeper design question — whether Q3's forced-major exemption should be
expressed at the resolve pass rather than the validator — is left to `planner_authority.md` §10 / the
S8.7 quality measurements. The validator exemption is the correct, minimal, note-neutral fix for the
hard-throw; a resolve-side restatement would move no notes either and is not urgent.
