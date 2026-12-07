# New-chat prompt — build `weaver`, the general imitative weave engine

> **HISTORICAL — BUILT (banner added 2026-09-15).** This prompt was carried out: `weaver` landed @44d7c264 (2026-08-31) as `src/weave/weaver.py`, `weaver_episode.py`, `weaver_exposition.py`, `weaver_key.py`, `weaver_station.py` and `weaver_tables.py`; `weaver_search.py`, `weaver_search_steps.py` and `weaver_station_stretto.py` joined them later. `weaver.py:3`, `weaver_exposition.py:3`, `weaver_key.py:3`, `weave_realise.py:12` and `composition_model/woven.py:10` cite this file as the design. The flag the body calls `driver._WEAVE_SCHEDULER_READY` is now `composition_model.woven.WEAVE_SCHEDULER_READY` (`True`), read by `is_woven`. The complete as-built algorithm is `docs/Tier3_Design/weaver_design/weaver_algorithm.md`, which calls this file the build log (where they disagree, the code wins). The worktree `serenda-wt/weave-scheduler` and the "Current worktree state" below are gone. **The interim `max_leap` / `physical_leap` guidance below is void:** the excision landed @c87fa7b3 before this build, and `weave_gate.gate_faults` takes no `max_leap` (`weave_gate.py:55`: `notes`, `metre`, `compass`, `relaxed`, `cadences`, `kinds`, defaulting to `WEAVE_HARD_KINDS`). Design point 6's separate close is the unified close (`unified_close.md`).

Paste everything below into a new Claude Code session. It runs in the **existing worktree**
`serenda-wt/weave-scheduler` (branch `s/weave-scheduler`, off `master`). Self-contained.

---

You are building the general **imitative weave engine**, a clean new module called **`weaver`**, by
generalising the *logic* of the ear-approved `weave_plan.compose_example_a` — WITHOUT modifying that
function (it stays as the worked example / reference; the tests use it). This is a from-a-settled-
design build, not an exploration. **Do not invent a new texture.** Two prior invention attempts were
rejected by the operator's ear (details under GUARDRAILS); the only sanctioned texture is the one
`compose_example_a` produces.

Work in THIS worktree: `serenda-wt/weave-scheduler`. Use its own venv:
`.venv\Scripts\python.exe` (Bash-tool form `.venv/Scripts/python.exe`). Read `workflow/way_of_working.md`
and follow it (analysis-first, predict the MUSICAL result before running, the operator's EAR is the
gate). Ask before committing. `max_leap` is being excised in a separate session — **ignore
`physical_leap` faults** entirely (gate with `max_leap=None`).

## The settled architecture (operator, this session)

- **One composition engine** at the top. Below it, texture **strategies** (matching the existing
  `composition_model` split): **Polyphonic** (imitative / non-imitative), **Homophonic**, **Figurative**.
- **The weave IS the Polyphonic/Imitative renderer** — chop-and-weave — one mechanism for canon /
  fugue / invention / sinfonia at **any voice count**. It is NOT a sinfonia-specific engine.
- Build `weaver` **voice-count-general** (no hard-coded `n == 3`). It serves the 3-voice sinfonia
  now; 2-voice and 4-voice fold in later. The **current 2-voice invention is a learning exercise,
  kept byte-identical for now and retired later** once `weaver` demonstrably does 2-voice — so do
  NOT touch the invention / block path in this step.
- Textures **combine**: the weave's episodes are little figurative cell-sequences nested in the
  imitative frame. That is by design.

## The one rule (why prior attempts failed)

The objective is musical and you cannot hear it. The target is **reproducing the working reference**
(`compose_example_a`), never the checker or the metrics. The operator confirmed the reference output
(`weave_planA_1.mid`, `weave_planA_3.mid` in `d:\downloads\serenda` — `compose_example_a` run on real
sinfonia complexes) is **"the weave, exactly."** `weaver` must reproduce THAT texture, generalised to
read the plan. Read the memory `reproduce-the-working-reference-not-the-checker`.

## Read FIRST (before writing code)

- `src/weave/weave_plan.py` — `compose_example_a(cx)` and `_voice_line`, `_model`. **This is the
  reference logic to generalise.** Also `compose_and_gate`.
- `tools/weave_prototype/exa_build.py` — the hand-authored prototype the serenda machinery is a port
  of (the itinerary in words is in its docstring). `exb_build.py` (4-voice, has subject inversion +
  two strettos) and `exc_build.py` (asymmetric trio, NO stretto) show the range the general engine
  must cover.
- `docs/Tier3_Design/weave_solution_from_fable.md` §2/§5 — the certification-transport method and the
  automatic-planner description (acyclic itinerary, first-fit, the novelty rule, the two laws).
- `docs/Tier3_Design/nvoice_weave_grammar.md` §3.1/§3.3 — the certified-subset weave and why an
  arrange-only / rearrangement-only path is INERT (do not build one).
- `docs/Tier4_Specs/weave_realizer_wiring.md` §4.3 — the schedule-adapter mapping table.

## What `compose_example_a` does (the reference itinerary to generalise)

A fixed 13-bar Example-A itinerary, realised from *any* complex's own certified tables:

1. **Exposition (staggered, home key, subject migrates down, inner voice SINGS):**
   v0 `S@0`; then v1 `S@0` + v0 `CS1@0`; then v2 `S@0` + v1 `CS1@0` + v0 `CS2@0`; then a full-complex
   entry `order=(0,1,2) @0` with a bass breath.
2. **Descending episode:** `episode_notes(model=_model(cx,4,-1), weave_voices=(0,2), dwell_voice=1,
   copies=4)`. Two outer voices march half-bar CELLS; inner voice DWELLS (holds).
3. **Mediant entries (`level=+2`):** `entry_notes(order=(0,1,2))` then `entry_notes(order=(2,1,0))`
   with breaths — the subject migrates through the voices again in the new key-area.
4. **Ascending episode:** `episode_notes(model=_model(cx,3,1), weave_voices=(0,2), dwell_voice=1,
   copies=3)`. **In the prototype (exa_build ep2) this episode is VOICE-EXCHANGED** — the general
   engine should pass `exchange=True` on the ascending episode (outer pair trades the cells).
5. **Stretto (`level=+3`):** `stretto_notes(delta=1/2, lead_voice=2, follow_voice=0, dwell_voice=1)`.
6. **Cadence (`level=0`).** ← the general engine **DROPS this** (see design point 6).

The key facts the operator emphasised: the inner voice **sings full CS material in the entries** and
**only dwells during episodes**; the **subject migrates** through the voices at entries (role
rotation); the **outer pair exchanges cells** in episodes. A piece that is *all episodes* leaves the
inner voice on minims with no line to state — that failure was explicitly rejected.

## The design of `weaver` (generalise the above, driven by the plan)

`weaver` reads the **plan** for the FORM and the **complex's certified tables** for the MATERIAL.

**Division of labour (get this exactly right — it is where prior attempts went wrong):**
- **From the plan (`FormalPlan`):** the entry schedule (`entries`: bar, `local_key`, `lead_voice`,
  `treatment`), the piece length (`body_bars`), the key journey (carried in each entry's
  `local_key`), and `arc.climax_bar`. Episodes are simply the **gaps between consecutive entries**.
- **From the complex:** the episode CELL material (`sequence_models(cx)` / `_model`), the seats
  (`seat_octave_for`), the dwell tones, the stretto delta (`stretto_entries`), the tonal-answer
  ficta (`tonal_answer_ficta`).
- **Do NOT read `EpisodeSpec`'s material fields.** A sinfonia plan's episodes are inert
  (`transposition_interval == 0`, cycling skeletons); realising them literally is the arrange-only
  monotony that was rejected. Use the entry gaps for episode *positions*; derive material + direction
  from the method + the surrounding key-areas.

**The itinerary `weaver` lays (voice-count-general):**
1. **Exposition** = the first `voice_count` entries: the staggered build-up (subject migrates through
   the voices at home level 0, earlier voices trailing the countersubjects — the inner voice sings).
2. **Development entries** = the remaining entries: each a full-complex statement at
   `level_for_key(home, local_key)`, subject in `lead_voice` (order via `entry_order`), the plan's
   **treatment honoured**: `statement` → `entry_notes`; `stretto` → `stretto_notes`; `inversion` →
   inverted subject (`weave_line.inverted`) against the countersubjects.
3. **Episodes** = the gaps between consecutive entries: a **voice-exchanged** cell episode
   (`episode_notes(..., exchange=True)`) marching a certified model in the direction that **bridges
   the surrounding key-areas** (descending to relax toward a lower/home area, ascending to arrive at
   a higher area / the climax), the outer pair weaving and the inner voice(s) dwelling.
4. **No final cadence** (design point 6).

**Design points (operator rulings this session):**
1. **First-fit gate-repair.** Each station has several certified CANDIDATES (sequence models/cells,
   seats, entry orders, stretto deltas). Try them in a fixed order; keep the first that keeps the
   assembled surface **gate-clean (with `max_leap=None`, leaps ignored)**. This is the prototype's
   Step-3 repair, and it is what makes the engine robust across complexes where the hard-coded
   `compose_example_a` just `assert`s on its single choice. Level infeasibility is repaired by the
   one-note **tonal answer** (`tonal_answer_ficta`).
2. **Devices: deploy-or-substitute.** If a device (stretto/inversion) is feasible for this complex,
   deploy it; if the plan's requested device is NOT feasible, deploy the **next feasible option**
   (e.g. a plain statement, or another certified treatment) — **never refuse the whole piece for it.**
   **SUPERSEDED 2026-10-06** (his R1, 2026-10-05: a device station yields its device or nothing, plan_fidelity_spec.md S22): a device that cannot seat refuses the SUBJECT and the driver
   draws the next; a plain statement never replaces it.
3. **Novelty guard (anti-loop).** No two stations coordinate-identical (differ in level / direction /
   exchange / order). The journey + alternating episode direction supply most of it; the guard is the
   backstop, important for longer pieces.
4. **Voice-count-general.** Weave the outer pair, dwell the inner voice(s); for 2 voices there is no
   dwell (both weave); for 4, per `example_b`. No `n == 3` hard-coding.
5. **Leaps ignored** — `max_leap` is excised separately; gate with `max_leap=None`; do not chase
   `physical_leap`. The real correctness faults are `masked_resolution` / `parallel_perfect`.
6. **No final cadence** — the weave composes the BODY only; a separate post-hoc engine adds the
   cadence at the plan's PAC bar. Drop `cadence_notes`.
7. **Determinism** — a pure function of `(cx, plan)`; no RNG (L025).

## Machinery to orchestrate (all in `src/weave/`, the sanctioned port; read each signature)

- `weave_register.complex_from_scoring(*, pair, scoring) -> WeaveComplex` — build `cx` (lines
  `{S,CS1,CS2}`, `key`, `metre`, per-voice `compass`/`bands`/`centres`, `max_leap`).
- `weave_plan._voice_line(*, cx, line_id, voice, level, onset, prov, breaths=(0,0))` — one seated
  line (exposition build-up).
- `weave_entry.entry_notes(*, cx, order, level, onset, prov, ficta_by_line=None, breaths=None)` — a
  full-complex statement; `entry_order(lead_voice, n)`, `transposition_levels(cx)`,
  `tonal_answer_ficta(cx, level)` (asserts a ≤1-note repair exists — catch the infeasible case per
  design point 2, do not let it crash the piece).
- `weave_episode.episode_notes(*, cx, model, weave_voices, dwell_voice, onset, copies, prov,
  exchange=False)`; `sequence_models(cx, copies)`; `weave_plan._model(cx, copies, direction)`.
- `weave_stretto.stretto_notes(*, cx, delta, lead_voice, follow_voice, dwell_voice, level, onset,
  prov)`; `stretto_entries(cx, level)` (the certified deltas; empty ⇒ complex does not stretto).
- `weave_line.inverted(line, axis)` — the diatonic mirror (search axes 0..6 for a clean one).
- `weave_gate.gate_faults(*, notes, metre, compass, max_leap=None)` — PAIR_GATE_HARD_KINDS; pass
  `max_leap=None`. `weave_note.to_notes`, `surface_sorted`, `Placed`.
- `weave_rest_pass.grammar_rest_pass(*, cx, placed)` — the downstream chop (breathing).
- `weave_place.seat_octave_for(*, line, key, level, band, centre)` — the seat.
- `weave_measure.measure(placed, metre, n_voices)` — diagnostics (rest %, dovetail, subject-bearer
  rotation, apexes) — a FLOOR for self-checking, never the goal.
- `weave_render_midi.write_surface_midi(*, placed, metre, key, path, tempo_bpm=88)` — raw `.mid`.

`level_for_key(home_key, local_key)` (recreate it): diatonic step between the two key roots' letters,
folded to `[-3, 3]` (octave-equivalent; the seat picks the register):
`step = (LETTERS.index(local[0]) - LETTERS.index(home[0])) % 7; return step-7 if step>3 else step`,
with `LETTERS = "CDEFGAB"`.

## What the sinfonia plan concretely carries (measured this session)

`composition_model == "imitative"`, `voice_count == 3`, metre `(4,4)`, `continuous_flow: true`
(so exactly **one** cadence — the final PAC — and no interior cadences; interior arrivals are elided).
Per-seed example (seed 1000, `body_bars=26`, journey C→G→Dm→C):
- `entries` (10): `(bar, local_key, lead_voice, treatment)` — `(1,C,0,statement) (2,C,1,statement)
  (3,C,2,statement) (4,C,0,statement) (7,C,1,statement) (10,G,2,inversion) (13,G,0,statement)
  (16,Dm,1,inversion) (19,Dm,2,stretto) (22,C,0,statement)`. `lead_voice` is round-robin 0,1,2.
  Treatments seen: only `statement`, `inversion` (every 3rd dev entry), `stretto` (high tension +
  stretto-viable). Key journey lives in `local_key` (NOT in `key_areas`, which is `()` for imitative).
- `episodes` (7): the gaps (2 bars each), `from_key==to_key`, `transposition_interval==0` — **inert;
  use only their positions, or derive positions from the entry gaps.**
- `cadences` (1): the final PAC. `arc.climax_bar` moves with length; `arc.register_apex ≈ {0:85,1:71,2:62}`.

## The consort (register)

`data/consorts/wind_trio.yaml`: v0 flute `[60,91]` c≈75, v1 recorder_bass `[53,76]` c≈64 (narrow),
v2 bassoon `[34,69]` c≈51. The narrow separated compasses are the hard part: a wide subject (≈19+
semitones) does not seat in the recorder at any octave (`seat_octave_for` asserts). `consort_admits`
is necessary-not-sufficient. Handle via first-fit / substitution; a genuinely unseatable draw refuses
(honest, like the block path refuses infeasible seeds). "Choose a better subject" (the operator) —
some seeds' subjects simply fit; scan for them.

## Wiring

- `src/weave/weave_realise.py` `_raw_surface(*, cx, plan)` currently returns `compose_example_a(cx)`
  (interim). Change it to call `weaver`. Keep the grammar-rest pass + gate below it; gate the final
  surface with `max_leap=None`.
- `src/driver.py` `_WEAVE_SCHEDULER_READY` is already `True`.
- **Leave `weave_plan.compose_example_a` unchanged** (the example; `weave_realizer_test.py` uses it).
- New module: `src/weave/weaver.py` (or split if M008 needs it — ≤80 SLOC/module, ≤30/function;
  technique-named; measure with `workflow/tools/lawcheck/check_m008.py` before trusting the gate).
  Give it a clean entry point, e.g. `weave(*, cx: WeaveComplex, plan: FormalPlan) -> list[Placed]`.

## GUARDRAILS — do not repeat these rejected attempts

- **Fortspinnung / all-episodes** (every bar a cell-march, inner voice always dwelling): REJECTED —
  "inner voice only plays minims, no voice swapping, very repetitive." The inner voice MUST sing in
  entries; the subject MUST migrate.
- **Block-butting with independent per-block seating**: caused seam leaps and airless texture. (Leaps
  are now ignored, but the fix is still the reference's structure + `grammar_rest_pass`, not a new
  seating scheme.)
- Both were "my own version." The operator's instruction: **use the prototype method (the
  `compose_example_a` logic), generalised** — not a re-invented texture.

## Verification (in order)

1. Analysis first: predict the itinerary `weaver` will lay for a concrete seed (entries, episode
   gaps, levels, directions) and why it reproduces the reference texture — before running.
2. Run `weaver` on real sinfonia complexes (build the plan via `brief.brief_resolver.resolve` →
   `driver_pipeline._resolve_scoring` → `composition_model.get_model(...).generate_pair` →
   `planner.formal_planner.plan`; then `weave_register.complex_from_scoring`). Gate with
   `max_leap=None`; `grammar_rest_pass`; `measure` as a floor.
3. Render the raw surface with `write_surface_midi` to `d:\downloads\serenda` for the **operator's
   ear** (WIP audition = unhumanised `.mid` is enough). The target is the `weave_planA_*.mid`
   texture, generalised — inner voice singing in entries, subject migrating, outer pair exchanging,
   the journey audible, no monotony. Iterate on the operator's verdict, not the metrics.
4. Then the full pipeline: `tools/compose.py --genre sinfonia --seed <good> --out <dir>` should
   produce a woven `.mid` (with leaps ignored the gate should stop refusing). Invention byte-identical.
5. Owed before any commit: tests for `weaver` (each new checker ships a must-reject fixture, E007),
   `workflow/tools/validate.py`, targeted tests, forced lawcheck; then ask the operator to commit.

## Current worktree state

Clean except two interim changes vs `HEAD` (`e3d004f9`): `src/driver.py` (`_WEAVE_SCHEDULER_READY =
True`) and `src/weave/weave_realise.py` (`_raw_surface` returns `compose_example_a(cx)`). Your job
replaces that interim wiring with `weaver`. No other uncommitted changes; my earlier invented modules
were reverted.

## max leaps

the notion of max_leap for an instrument has been excised, an instrument can leap freely in its ambitus.