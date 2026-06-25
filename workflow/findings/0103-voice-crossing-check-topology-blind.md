---
id: 103
slug: voice-crossing-check-topology-blind
severity: medium
scope: src/checker/piece_checker (_check_voice_crossing, _crossing_fault), src/driver (check_piece call), src/common/domain (Scoring/Instrument.body)
rules: [L004, D011, D012]
blocked_by: []
disposition: implemented
---

# The voice-crossing check is topology-blind: it fires the keyboard "hand identity" rule on a consort, where crossing is idiomatic

## Repro / evidence

Lab run-0038 (`output/lab/run-0038/`): a 3-voice sinfonia consort
(`forces: [recorder_alto, recorder_tenor, recorder_bass]`, three independent
monophonic bodies). `result.json` lists a slew of `voice_crossing` faults,
each with the detail string `"... (persistent crossing, L004; hand identity
lost, #0015)"` — e.g. onset 8.0 voices [0,1], onset 9.25 voices [1,2],
onset 20.0 voices [1,2], etc.

The "#0015 hand identity lost" rationale is a **keyboard** physical
constraint: on a harpsichord the two hands share one body, so a persistent
register swap is unplayable/illegible. On a consort each voice rides its own
physical instrument — there is no shared hand to lose. Register inversion
between independent instruments is ordinary, idiomatic baroque counterpoint
(trio sonatas, fugue expositions cross constantly).

Trace of the defect:
- `_check_voice_crossing` (`src/checker/piece_checker.py:223`) runs
  **unconditionally** for every piece. It receives only `by_voice`, `metre`,
  `sections` — no instrument/topology information.
- `_crossing_fault` (`src/checker/piece_checker.py:278`) hard-codes the
  keyboard message `"hand identity lost, #0015"`.
- `check_piece` (`src/checker/piece_checker.py:95`) *does* take a
  `simultaneity` parameter, but that is the **rhythmic-alignment** axis
  (`independent`/`chordal`/`mixed`, `constants.py:582`) — orthogonal to
  instrument topology — and it is not passed to the crossing check anyway.
- The topology signal already exists and is unused here: `Scoring.assignments`
  maps voice → `Instrument`, and `Instrument.body` (`common/domain.py:101`,
  voice_instrument_model.md §3) distinguishes shared-body (keyboard, two
  hands) from distinct-body (consort). The `#0074` range work already drew
  exactly this line for the *range* check (`driver.py:666`: "On a keyboard the
  two hands share one body... a consort each voice rides a distinct
  instrument"); the crossing check was never given the dual treatment.

Severity note: `voice_crossing` is **not** in `PIECE_ERROR_KINDS`
(`constants.py:57`), so it is a *warning* — it does **not** inflate
`hard_fault_count`, gate acceptance, or affect `score_piece`. The damage is
that it floods the trace and the operator's fault review with bogus warnings
for a consort doing exactly the right thing, burying the warnings that matter.

## Why it matters

- **L004 / D012**: the crossing prohibition derives from the keyboard
  hand-identity constraint and must be *scoped* to where it applies, not
  applied uniformly across all forces (the same spirit as D012's "never apply
  Fux-strict rules uniformly").
- **D011**: a voice is defined by its role and its instrument, not its
  register name; a fault model that punishes register inversion between
  independent bodies contradicts that.
- **Prerequisite for the contrapuntal-function model**
  (`docs/Tier3_Design/contrapuntal_function_model.md`, FD-12, F0.a): that
  model's whole point is function **handoff** between voices, which *creates*
  register crossing on a consort. Until this is scoped, every consort run
  under the function model drowns in false "hand identity lost" warnings. This
  must land **before** the function layer.

## Resolution path

Scope the crossing rule to **shared-body voice pairs**, per-pair (not
per-piece), so mixed forces (keyboard + obbligato) are handled correctly too.

- Derive a "do voices `va` and `vb` share a physical body?" predicate from
  `Scoring.assignments` / `Instrument.body`, and thread it into `check_piece`
  → `_check_voice_crossing`.
- A persistent crossing is a fault **only** when both voices ride the same
  body. Consort → every pair is cross-body → silent. Keyboard → the two hands
  share the body → unchanged.
- The "#0015 hand identity" message stays only on the shared-body path.

Determinism / byte-identity: keyboard pieces produce the **identical** fault
set (the engraved-`.note` guard and CP-SAT snapshot are unaffected — the
checker does not touch generation); only consort warnings disappear.

## Acceptance (falsifiable)

- A **keyboard** fixture with a persistent hand-cross still emits the
  `voice_crossing` fault (the rule is not gutted).
- A **consort** fixture (distinct bodies) with a persistent cross emits **no**
  `voice_crossing` fault — assert the fault list is empty for that case.
- Both fixtures ship together; the validator must reject the consort fixture
  *today* (it currently fires) and pass after the fix — a validator that never
  failed proves nothing.

## Related

- `docs/Tier3_Design/contrapuntal_function_model.md` (FD-12, F0.a) — this
  finding is its hard prerequisite.
- `#0074` / `#0079` (per-voice compass; the range check already topology-aware)
  — the same shared-body distinction, applied to the dual rule.
- Found alongside `#0104` (lab re-humanise drops the consort GM programs) in
  the run-0038 investigation.

## Resolution

Implemented 2026-06-25 (F0.a, branch `s/cfunction`). The crossing rule is now
scoped to **shared-body voice pairs**, per-pair, derived from the body
topology that already exists in the scoring model.

- **Single source of body identity (A007).** Added `Scoring.voice_bodies()`
  (`src/common/domain.py`): `{voice: inst.body or inst.name}`. The
  `body or name` fallback was already duplicated inline in `voice_compass()`
  and `voice_planning_band()`; both now route through a shared
  `Scoring._voices_by_body()` grouping, so the topology convention lives in one
  place. Pure refactor — the two range methods return identical dicts (the
  byte-identity guard covers it).
- **Threaded into the checker.** `check_piece` takes `voice_bodies:
  dict[int, str] | None`; it passes it to `_check_voice_crossing`, which builds
  a `_shared_body_pair_selector` for `for_simultaneous_pairs`: the rule visits
  only pairs whose two voices map to the same body. `voice_bodies is None`
  (partial fixtures, the entry/CS pre-grid gates) keeps the historic all-pairs
  behaviour, so those callers and the keyboard corpus are unchanged. The
  selector asserts every checked voice has a body when a map is supplied.
- **Driver wiring.** `compose()` passes `voice_bodies=scoring.voice_bodies()`
  alongside `voice_ranges=scoring.voice_compass()` — the same body topology
  drives both the range gate (#0074) and the crossing scope.
- **The `#0015` "hand identity lost" message** now reaches the fault only on
  the shared-body path (a keyboard); a consort never produces it.

Determinism / byte-identity: the checker does not touch generation, and the
`voice_compass`/`voice_planning_band` refactor preserves their output exactly,
so the engraved-`.note` guard and CP-SAT snapshot are unaffected. Keyboard
pieces produce the identical fault set; only consort `voice_crossing` warnings
disappear.

Falsifiable fixtures (`tests/piece_checker_test.py`):
- `check_persistent_crossing_on_shared_body_still_flagged` — a persistent
  cross with both voices on one body still emits `voice_crossing` (the rule is
  not gutted).
- `check_persistent_crossing_on_distinct_bodies_silent` — the **identical**
  geometry on two distinct bodies emits **no** `voice_crossing`. The existing
  `check_persistent_crossing_flagged` (no topology supplied → fires) is the
  falsifying contrast: only the body topology differs, and it flips the
  verdict.
