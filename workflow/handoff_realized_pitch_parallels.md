# Handoff prompt — realised-pitch parallel-perfect leaks (#0023 + #0028)

Paste the block below into a fresh Claude Code chat in this repo. It is
self-contained; it assumes no memory of the diagnosis session.

---

## PROMPT

You are closing two open findings that share ONE root cause:
**`workflow/findings/0023-episode-interior-parallels-batch5.md`** (high)
and **`workflow/findings/0028-allowlisted-gestures-hit-d013-in-statement-walk.md`**
asks 1 + 3 (medium). Read both findings in full first (0023's "Verified
diagnosis (2026-06-16)" section and 0028's "Diagnosis (2026-06-16)"
section are the load-bearing parts), then read `CLAUDE.md`,
`docs/Tier1_Normative/laws.md`, `v1_plan.md`, `workflow/chaz.md`,
`workflow/bob.md`. Work on a branch under
`.claude/worktrees` (never on main).

### The shared root cause (verified)

D013 (no parallel perfects at common offsets) is enforced inside the
generators on an **attack-sampled, degree-collapsed (`%7`)**
approximation of the two-voice surface. The piece checker
(`src/checker/piece_checker.py` `check_piece`) instead reads the
**realised MIDI pitch surface**. Parallels that exist in the realised
surface but not in the attack-sampled `%7` approximation therefore pass
the generator and fail the checker. They leak at THREE layers:

1. **Episode figuration (Phase F).** The episode solver
   (`src/episode/episode_solver.py`) pins a clean skeleton at knot/grid
   level (HC3/HC6/HC7 in `hard_constraint_cost` + `transition_cost`), then
   `src/episode/episode_renderer.py` applies diminution figures
   (figure_select / Phase F) that decorate BOTH voices with sub-beat
   passing motion. The decoration realises parallels at SIXTEENTH offsets
   the solver never saw. Repro: compose the Klage Am batch at the
   committed `gesture_pool_bias` 0.5 — `Am_99` errors `8.4`/`10.1` (inside
   Episode bars 7-10), `Am_2026` error `19.1` (inside Episode 16-22).
2. **Stretto entry assembly.** A stretto entry overlapped against the
   existing voice can sit in parallel perfect/unison. Repro: compose
   Freude C seed 42 (bias 0 OR 0.5) — error `29.2`, `69/69 -> 72/72`
   (parallel unison), inside "Entry bar 27 C stretto voice=1".
3. **CS solve (this is #0028 ask 1).** For a wide gesture head the CS
   prefix inversion transform rejects all candidates
   (`src/subject_generator/transform.py` `_adjust_for_consonance`,
   attack-sampled), so the CS body solves freely and sits in parallel
   motion with the subject at the kopfmotiv-junction common offset created
   by a SUSTAINED subject note. The subject solver's coupling gates
   (`src/subject_generator/solver.py` strong-beat vertical check and
   `_build_parallel_forbidden_pairs`) are attack-sampled and `%7`, so they
   miss (i) a CS attack during a sustained subject note and (ii) the
   realised octave. `generate()` then drops the gesture for a plain
   subject (now non-silent — #0028 ask 2 is DONE).

### DO NOT repeat this dead-end (already falsified)

The 0023 finding's *original* "suspected mechanism" — that the episode
renderer's SOFT leader-aware fallback (`transition_cost(...,
hard_constraints=False)` in `episode_solver.py`, called at three sites in
`episode_renderer.py`) admits a priced parallel — is **WRONG**. A previous
session implemented exactly the proposed fix (a dominating finite cost for
parallels + a distance-0 unison lock in the soft path, hard path kept
byte-identical, unit-tested to fire) and composed the full five-seed batch
at bias 0 and 0.5: **zero change**, the soft-penalty trace keys appeared in
no trace. The parallels are POST-SOLVE (figuration) or in other layers,
not the fallback. That change was reverted. Do not re-attempt a
solver-cost fix for these faults.

### At-source fix plan (canonical, D008/D010)

Build/reuse ONE realised-pitch parallel-perfect detector over a two-voice
note list (the `check_piece` parallel logic is the authority; consider
factoring a small shared helper, or reuse `generate._pair_statement_faults`
which already calls `check_piece` on a realised pair). Then apply it AT
SOURCE in each layer — reject/repair the offending choice during
generation, never post-hoc "fix" a finished surface (a `fix_*` function is
illegal here):

1. **Figuration:** when choosing/applying diminution figures to the two
   episode voices, evaluate the realised two-voice surface of the candidate
   figure pairing; reject a pairing that introduces a D013 parallel at any
   common offset and fall back to a cleaner figure (or the plain
   skeleton). Deterministic (no RNG in realisation).
2. **Stretto:** when placing a stretto entry, check the realised overlap
   against the existing voice; if it parallels, adjust the entry's
   octave/anchoring or reject that stretto offset at source.
3. **CS solve (#0028 ask 1):** drive the CS solve's parallel/consonance
   constraints over the UNION of common offsets of CS and subject
   (including CS attacks during sustained subject notes), constrained
   against the realised PITCH-LEVEL contour, not the `%7` degree class;
   and make `generate_cs_kopfmotiv_candidates`
   (`src/subject_generator/countersubject.py` ->
   `src/subject_generator/transform.py`) yield an anchored prefix for wide
   heads instead of collapsing to zero candidates.

Tackle them in this order (figuration first = highest-severity #0023; then
stretto; then CS/#0028). Each layer is regression-prone — land and verify
one before starting the next.

### Verification protocol (per layer, before each commit)

- Compose the five-seed batch BOTH ways:
  - bias 0: `SERENDA_SG_TUNABLES=<copy of data/rules/sg_tunables.yaml with
    gesture_pool_bias: 0> python tools/compose_cli.py briefs/v1_freude_c.yaml
    --seed 42 --seed 7 --seed 13 --out <tmp>` and the same for
    `briefs/v1_2_klage_am.yaml --seed 99 --seed 2026`.
  - bias 0.5 (committed default): same composes with no override.
- Pre-fix fault census (current `main`): bias 0 — C_42 `29.2` (1), all
  others 0. bias 0.5 — C_42 `29.2` (1), Am_99 `8.4`/`10.1` (2), Am_2026
  `19.1` (1), C_7/C_13 0. The targeted faults must CLEAR with **no new
  faults anywhere**, and C_7/C_13 must stay clean. Grep traces for
  `[error]`.
- These are intentionally output-CHANGING fixes (not byte-identity).
- Each fix ships a FALSIFIABLE test (a fixture the new check must reject) —
  laws.md / CLAUDE.md require it. Run the full `pytest` suite and
  `python workflow/tools/validate.py` before every commit.
- Run the Bob -> Chaz checkpoint on the regenerated pieces; document at the
  top of `workflow/completed.md` with date + timestamp.
- Flip `0023`/`0028` `disposition: implemented` with a `## Resolution`
  in the same commit as the fix. Update every doc that states old
  behaviour (doc drift is a defect).

### Loose end to decide

The C_42 `29.2` stretto-entry parallel is currently described inside
`0023` but is a DISTINCT class from the episode-interior figuration
parallels. Either file a new finding for it or fold it explicitly into
`0023`'s scope when you fix the stretto layer — don't leave it
half-attributed.

### Pointers

- Episode: `src/episode/episode_solver.py`, `src/episode/episode_renderer.py`
  (Phase F figuration + figure_select; the three `hard_constraints=False`
  fallback sites are NOT the bug).
- Checker / realised-pitch authority: `src/checker/piece_checker.py`
  (`check_piece`), `src/subject_generator/generate.py`
  (`_pair_statement_faults`).
- CS / #0028: `src/subject_generator/countersubject.py`,
  `src/subject_generator/transform.py` (`_adjust_for_consonance`),
  `src/subject_generator/solver.py` (`_build_parallel_forbidden_pairs`,
  strong-beat vertical check). Line numbers in #0028 predate an unrelated
  knob-cleanup edit; navigate by symbol.
- Stretto assembly: grep `stretto` in the driver / entry renderer.

## END PROMPT
