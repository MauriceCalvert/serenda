---
id: 119
slug: i1-fortspinnung-development-periodic
severity: medium
scope: src/composition_model/periodic.py, src/episode/episode_planner.py, src/planner/plan_invariants.py, src/common/constants.py
rules: [A001, A005, A006, A007, A008, A009, D005]
blocked_by: []
disposition: implemented
---

# I1 — Development as a surface relation in the periodic model (Fortspinnung treatment)

First integration milestone of Part B (component_refactor_plan.md). Wires the
now-free soft-cost `CounterpointSolver` + de-paired episode machinery (Part A,
Phases 3-4) into the **periodic** model as a Fortspinnung *treatment*: the
binary second-half body span is developed by sequencing a motivic cell through
the harmonic grid, instead of restating a fresh gait tune.

Fortspinnung is a SURFACE relation, not a `composition_model`
(genre_pluralism.md S6): the binary spine and its `I->V || V->I` time-governor
are untouched, no registry entry is added, and nothing carves a new grammar.
Only the second half's *surface* changes.

## Repro / evidence

Behaviour (worktree `s/i1-fortspinnung`), minuet seed 42, 16 bars:

```
# OFF (default) -- byte-identical to the committed golden:
python tools/compose_cli.py briefs/minuet_probe.yaml --seed 42 --out /tmp/off --mechanical
cmp /tmp/off/minuet_C_42.note tests/golden/byte_identity/minuet_C_42.note   # identical

# ON -- one development episode in the second half, 0 hard faults:
SERENDA_PERIODIC_FORTSPINNUNG=1 python tools/compose_cli.py briefs/minuet_probe.yaml --seed 42 --out /tmp/on --mechanical
# trace: "1 episodes"; "Episode bars 9-14 C -> C"; figuration bars 1-6 (the gait)
```

The engraved corpus is byte-identical with the flag OFF; the byte-identity
guard (minuet/chaconne/prelude) passes, and an imitative before/after `.note`
diff (`full` seed 42) is byte-for-byte identical (sha256 `94189369…`) — the
`_assemble_spec` extraction below is behaviour-preserving.

## Design (what was built)

1. **Gate** — `PERIODIC_USE_FORTSPINNUNG` (env `SERENDA_PERIODIC_FORTSPINNUNG`,
   default OFF), `common/constants.py`. OFF ⇒ no extra `content_rng` draw, no
   episode, corpus byte-identical (the melody-core gate pattern).
2. **Content generator** — `episode_planner.plan_development_episode(...)`:
   builds ONE `EpisodeSpec` from a hand-built `PairedSkeleton` (no subject
   pair) — the genre_pluralism.md S11 "content generator" a non-imitative model
   needs to reuse the episode engine. The per-span assembly (repetition count,
   drift cap, fragmentation + rhythm-transform schedules, register/octave
   seating, exchange, free tail) was extracted verbatim from `plan_episodes`
   into a shared `_assemble_spec(...)` that both callers use (A007), so the
   imitative path is unchanged.
3. **Cell builder** — `periodic._development_cell(...)`: a one-bar two-voice
   motivic cell (seeded upper contour off a tonic chord-tone + a slower
   two-note bass), drawn in the planner (A005), self-asserting the skeleton
   contract (the DTO has no `__post_init__`). `periodic._plan_fortspinnung(...)`
   picks the latest second-half body span (≥ 2 bars), builds the episode with a
   seeded descending transposition, and removes the carved figuration.
   `harmonic_planner._episode_bar_proto` roots each repetition at
   `wrap_degree(1 + transposition*rep)`, so the melodic and harmonic sequences
   descend together — a textbook Fortspinnung.
4. **Validator** — `plan_invariants.validate_figuration_invariants` /
   `validate_periodic_invariants` gained a defaulted `episodes` arg so
   figurations + episodes + cadences must jointly tile the piece (a carved gap
   or a figuration/episode overlap now raises). Default empty ⇒ the figuration
   and variation callers are byte-identical.

The driver's existing episode loop renders it via the soft-cost solver — no
render-path change (A006/A008/A009: the treatment is entirely planner-side).

## Ear-gate status

Part B is **ear-gated, not guard-gated** — the operator's ear is the acceptance
instrument, and the flag is OFF by default until he approves. Six A/B files
rendered to `D:/Downloads` (`i1_minuet_C_{13,42,3331}_{A_baseline,B_developed}.mid`).
The soft-cost episode leaves a few residual-vertical warnings (0 hard errors),
in the same band as the legacy gait surface (seed 13: 8 off vs 6 on).

## Resolution

Implemented on branch `s/i1-fortspinnung`, gated OFF. Verified: lawcheck clean;
new tests (`tests/periodic_fortspinnung_test.py`, 31) + existing validator /
episode-planner tests (70) + byte-identity guard green; OFF byte-identical
(golden + imitative diff); ON produces a valid developed minuet (0 errors).
**Merge is blocked on the operator ear-gate** (no automated oracle) — do not ff
to master until he auditions the D:/Downloads A/B set and approves. Follow-on
(same seam, cheap once this lands): the figuration/prelude host, then quoting
the piece's own head as the cell, then I2 (two-voice imitation by the soft-cost
route).
