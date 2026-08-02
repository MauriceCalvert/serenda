# Implementation prompt — Performance Render layer (autonomous build)

Hand this to a fresh Sérenda session. It is self-contained. **Run it to
completion without pausing for confirmation.** Bob is the musical gate.

---

## Mission

Implement the canonical, target-agnostic performance render layer **exactly** per:
- `docs/Tier3_Design/performance_render_model.md` (design)
- `docs/Tier4_Specs/performance_render.md` (contracts + test matrix + phase map)

These two documents are the source of truth. They already live on branch
**`s/performance-render`** (worktree `serenda-wt/performance-render`). Build the
code on that same branch so docs and code ship together. The P0/P1 code was
drafted then removed — reconstruct it from the spec.

## Read first (mandatory, before any code)

1. `CLAUDE.md`, then whatever its read-when table sends you to for this work — at
   minimum `workflow/way_of_working.md`, `docs/Tier1_Normative/laws.md`,
   `workflow/chaz.md` and `workflow/bob.md`.
2. The two documents above.
3. The code you will extend — read the source before calling it (CLAUDE.md "API
   Discovery"): `src/humanisation/{engine,analysis,dynamics,articulation,profile}.py`,
   `_write_mid` in `src/exordium/exordium_writer.py`, and `_Event` / `_to_ticks`
   / `TICKS_PER_WHOLE` in `src/subject_generator/subject_writer.py`.

## Work model (CLAUDE.md GIT)

- Build on `s/performance-render` in its external worktree. Never commit on
  `master`, never check it out. Integrate later by ff into `master` only, after
  the byte-identity guard passes on the branch.
- Commit **each phase** separately with a clear message; `log.cmd "…"` an entry
  to `completed.md` per phase (CLAUDE.md Pipeline & Evaluation step 3).
- Run `workflow/tools/validate.py` before each commit.

## Build — staged, each phase committable, falsifiable, byte-identity-gated

Implement **P0 → P4** (P5 vibrato/pedal and P6 Reaper manifest are stretch; do
them only if P0–P4 are green and Bob-approved). Follow spec §6 / design §10
verbatim. Every new validator ships a fixture it must reject (CLAUDE.md Testing).

- **P0 — target descriptor layer.** `humanisation/curve.py` (`ControlCurve`,
  spec §1), `humanisation/target.py` (`RenderTarget`, `VoiceCurves`,
  `build_target`, `load_target`, validation per spec §2.1), and the three
  descriptors `data/humanisation/targets/{pianoteq_harpsichord,sine_baroque,
  gm_soundfont}.yaml` (spec §2.2). Tests: the loader rejects each fixture in spec
  §5 row 1.
- **P1 — the curve channel, off by default (KEYSTONE).** Extend `_write_mid`
  with `target` + `curves` params (spec §3) emitting the dynamic CC and
  keyswitches, and **byte-identical when both are absent** (every existing
  caller). Tests: spec §5 rows 2–6 (byte-identity, CC emission, no-CC modes,
  keyswitch, gm_soundfont).
- **P2 — dynamics as a curve.** Generalise `dynamics.apply_dynamics` to emit a
  per-voice `dynamic` `ControlCurve` (phrase contour + per-note modulation — the
  **phrase-is-the-unit, slur hand-off** model of design §3, NOT independent
  per-note swells). `velocity = curve.sample(onset)` MUST equal today's velocity
  for the keyboard profiles. Thread curves through `compose()` and persist them
  in the humanise sidecar (`build_humanise_sidecar`) so the lab re-render carries
  them. Wire to `_write_mid` for `cc` targets. Falsifiable: a held wind note's CC
  stream is non-flat; keyboard velocities byte-identical.
- **P3 — articulation labels + keyswitches.** Lift `articulation.py` to choose an
  abstract label from slur/phrase/metric/harmonic context; keyboard realisation
  unchanged (duration), keyswitch realisation emits the target keyswitch.
  Falsifiable: spec §5 row 5 fixtures.
- **P4 — chord roll + voicing.** Onset stagger within a vertical
  (`chord_roll_ms`), top-of-chord velocity lift. Keyboard byte-identity holds for
  the non-chordal genres.

## Determinism / byte-identity (the hard gate)

- No RNG in the deterministic core (the sanctioned drift/touch veneer is out of
  scope here).
- The **keyboard corpus MUST stay byte-identical** through P1, and through P2 via
  the sample-at-onset identity. Run BOTH guard instruments (`serenda-byte-identity-guard`):
  the engraved-`.note` guard and the CP-SAT model snapshot. Regenerate goldens
  ONLY for an intentional, Bob-approved musical change, in the same commit.

## Tests

Targeted tests as you go; **full suite (`runtests.cmd`) before every commit**.
Never invent a test runner. Implement the full spec §5 matrix; a validator that
has never failed proves nothing — ship the rejecting fixtures.

## Pipeline + Bob musical judgement (the acceptance gate)

After **P2** (first audible phase) and again at the **end**, run the pipeline
(this is evaluation, not a test): compose the wind sinfonia and render it through
the `sine_baroque` target to per-voice audition MIDI, plus the keyboard genres
through `pianoteq_harpsichord`/`gm_soundfont`. Then **ask Bob** (perceptual only,
`workflow/bob.md` voice — never architectural vocabulary):

- Does a held wind note **bloom and taper** (messa di voce), or sit flat?
- Are all three voices **audible and balanced**, or do inner voices vanish?
- Is there per-note **"wah-wah"** (the failure mode) — or does the dynamic ride
  the **phrase**, handing off cleanly across slurs?
- Does **articulation read** — legato connected, staccato detached?
- Versus the harpsichord render, is the wind now convincing, or still "samples"?
- Is the **keyboard render unchanged** by ear (it must be — byte-identity backs
  this)?

**Bob's verdict is the musical gate.** If Bob says "not yet" (flat / wah-wah /
inner voices lost / a regression), iterate **within that phase** until Bob is
satisfied — do not advance or commit a regression. Then write **Chaz** separately
(architectural diagnosis only). Never mix the two vocabularies.

## Autonomy — run without stopping

Drive all phases to completion. Do **not** pause to ask for confirmation between
phases, and do **not** ask about design choices the two documents already settle
— make the canonical decision per the docs and proceed. Halt only if:
(a) a genuine ambiguity the docs do not resolve **and** it materially changes
output; or (b) Bob rejects on a matter that is the operator's *taste* call, not
correctness — then stop, produce a crisp audition + the one specific question,
and wait. Otherwise: finish.

## Definition of done

P0–P4 implemented; full suite green; **keyboard corpus byte-identical** (both
guards); Bob approves the sustained render's aliveness with no keyboard
regression; per-voice audition MIDI (and WAV if the lab render path is wired)
produced for the operator's final ear; `completed.md` logged per phase; each
phase committed on `s/performance-render`; ready to ff into `master`. Leave a
short closing summary: what landed, Bob's final verdict, Chaz's final diagnosis,
and the audition file paths.
