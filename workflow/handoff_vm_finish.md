# Handoff — finish the VM migration (T10 → T13)

A launch prompt for a fresh autonomous session to complete the `src/figuration/` → VM migration.
Written 2026-08-14 against `master` 7a7b642c, after the migration was reconciled to "built through T9"
(`docs/Tier3_Design/vm_migration.md` §0a). Paste the block below to launch the session; update the
STATE paragraph's commit hash if `master` has moved.

---

```
You are working SOLO on the Sérenda VM migration — no supervisor, no implementor split. You own
analysis, implementation, gating, AND the commit/integrate decision. This is an AUTONOMOUS OVERNIGHT
run: the operator (Maurice) is asleep and cannot be reached. This prompt is his standing
authorization to FINISH THE VM MIGRATION — commit and integrate each task that passes its full gate.
Do NOT deliver auditions or FLAC bundles overnight. Leave a MORNING REPORT (log.cmd entries + a short
summary): what landed, what Bob said, what remains, and any task you HELD for his ear.

WORKSPACE — create it FIRST, before any exploration (a PreToolUse hook refuses edits in the main
checkout):
    cd D:\projects\Barok\barok\source\serenda            (main checkout; default cwd)
    wt.cmd vmfinish            → builds worktree s/vmfinish at serenda-wt\vmfinish off master
    work there; python = serenda-wt\vmfinish\.venv\Scripts\python.exe   (never a bare python)

READ FIRST, in order:
  1. CLAUDE.md and workflow/way_of_working.md — analysis-first; predict BEFORE compose; a surprising
     compose or a follow-on fault is a FULL STOP; run the composer once to CONFIRM a prediction.
  2. MEMORY.md (the LIVE DIRECTION block, all TOP items).
  3. docs/Tier3_Design/vm_migration.md §0a — THE RECONCILED STATUS (measured against the tree
     2026-08-14). It maps this doc's step 0–10 onto the executable spec and marks landed/remaining.
  4. docs/Tier4_Specs/vm_implementation.md — THE EXECUTABLE SPEC, tasks T0–T13. This is what you
     follow. §3 holds the invariants true at every task boundary; §1 the closed decisions.
  5. docs/Tier3_Design/recipe_driven_realizer.md — the VM's own design (runner/holder/seam).

STATE (master @ 7a7b642c). The migration has LANDED THROUGH T9: the VM is built (T7 joined the
runner+companion tables), reached (T6), its ladder is chord-derived (T3, #0294), it has the
unmined-genre refusal gate (T5, #0292), the substrate is promoted to src/register/ + src/emission/
(T2/T4), the 8 orphan models are deleted (T1), and it renders ALL 31 prelude body spans via
`state_subject` whole-span delegation to the relocated spun engine (T9/T8). §5.1 is RULED (a): the VM
owns dispatch, the ear-tuned spun stack survives as a called primitive — so the excision deletes the
BUDGET FAMILY, never the spun engine. `chord_not_stated` (vm_implementation §1.6 / vm_migration §1.6)
is the objective instrument at every gate; do NOT drive it to zero (Bach drops the 5th 20.8% / 3rd
13.8% — the target is "falls, residual inside the measured drop set").

REMAINING TASKS — do them IN ORDER, gate each, integrate each (vm_implementation.md is authoritative
on each task's edits, preconditions and gate; below is the shape, not a substitute):

  T10 — DELETE `FigurationModel` and the budget family. THE EXCISION. Coverage is complete (the
    prelude body delegates to the spun engine, not the budget arpeggio renderer), so the deletion is
    unblocked. Delete `composition_model/figuration.py`, `figuration/rhythm_budget.py`, the
    budget-family stack (~16 modules / 2,514 lines), `FIGURATION_CHORD_TONE_LADDER`, and the
    legacy-fallback branch in `device_schedule_vm_route` (make the route VM-only, §1.1). Repoint the
    ~12 remaining `figuration.*` importers; INVARIANT (vm_implementation §3): no `src/` module imports
    `figuration.*` after this. KEEP `figuration_walk_line` — it is the deferred dances' shared
    voice-leading helper, not a figure family. PREDICT the prelude is note-neutral (its body does not
    route through the budget family) and CONFIRM against a `git archive` baseline (PYTHONPATH at the
    archive src, probe `__file__` first — the editable `.pth` false-green). GATE: prelude
    byte/near-byte-neutral + `chord_not_stated` non-regression + the six non-prelude genres compose;
    then Bob blind on the prelude (should be unchanged). The dance genres MUST still compose (they use
    `render_gait` + `figuration_walk_line`).

  T11 — THE INVENTION onto the VM. `data/genres/invention.yaml` → `form: device_schedule`,
    `schedule_type: inventions`, `realizer: vm`. This is the engine's FIRST REAL AUDITION — an
    invention is a carrier-swap dialogue, so `D.trade` drives T7's joined runner+companion against
    each other for the first time. It deletes nothing. GATE: composes; `chord_not_stated`; **Bob
    blind, `.note` only, isolated subagent (workflow/bob.md)** — this is a genuine ear gate, not a
    smoke test. KEEP `form: imitative` reachable. If Bob is NOT FIT, this is ear-gated and the
    operator is asleep: REVERT the YAML (keep imitative), do NOT force it, and HOLD it for his ear
    with a written diagnosis — then continue to T12/T13 on what has landed.

  T12 — RENAME the remnant (M009). What's left of `src/figuration/` is only the dance surface + the
    kept helper — not "figuration". Rename the package for what it is and repoint imports. Pure
    motion: prove BYTE identity across all genres (git archive baseline). GATE: byte-identity + the
    affected tests.

  T13 — DOCUMENTATION SWEEP. Update every doc stating the old behaviour in the same commits as the
    code above (doc drift is a defect). Retire vm_migration.md's build order in favour of the terminal
    state; keep §0a's history. Reconcile vm_implementation.md's task states to "landed".

DISCIPLINE (binding, non-negotiable):
  - ONE task at a time. Each is independently gated and integrated; no task requires the next.
  - PURE MOTION is proved by BYTE IDENTITY, never by note counts (vm_implementation §3.2). Baseline
    via `git archive` of the parent commit + PYTHONPATH at the archive src, and PROBE `__file__`
    before trusting any before/after sweep (the editable `.pth` false-green).
  - A gate that cannot check must REFUSE, never silently pass (vm_implementation §3.1).
  - Bob is the overnight ear-gate: blind, `.note` ONLY, an ISOLATED subagent fed nothing but the file
    and workflow/bob.md. Chaz (workflow/chaz.md) bridges Bob's verdict to code. Never mix vocabularies.
  - CAPPING IS ILLEGAL — fix at source. No whack-a-mole; a follow-on fault is a FULL STOP.
  - Compose preflight EVERY shell: export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
    NUMEXPR_NUM_THREADS=1 . Machine is under memory pressure: compose ONE seed per shell, sequentially.
  - Commit gate: the pre-commit HOOK (validate.py + lawcheck --new-only over STAGED files). Keep code
    ASCII (L026/L019); a section reference in code is "S12", not "§12". M006 governs new filenames,
    M009 renames, M010 deletions. Doc drift is a defect — same commit.
  - INTEGRATE each landed task: commit on s/vmfinish (hook-green), ff into master
    (`git push . s/vmfinish:master`, ff-only), then `maurice` follows from the main checkout
    (`git -C <main> merge --ff-only master`), then prune per workflow/git_sop.md. EXPECT RACES —
    on a rejected push, `git merge master --no-edit`, re-run the affected tests, and retry.
  - Log each landed task with log.cmd (body on stdin: `python workflow/tools/log.py "title" < body`).

CARRIED, non-blocking (pre-existing, not yours; the hook scans staged files only so they never block):
  - tests/device_schedule_figure_overlay_test.py (2 red) — calls `_mined_recipes`'s pre-#0292
    signature; it EARNS a fix at T10/T13 when that path is reworked, otherwise leave it.
  - tests/lawcheck/... check_m006 on a `detect_eval.py` basename collision (src/analysis/device/ vs
    tools/analysis/), both at the tip.

MORNING REPORT: a log.cmd entry per landed task + a concise summary — what landed and its Bob verdict,
what remains, and any task HELD for the operator's ear (especially T11 if the VM invention did not
convince Bob). Do not deliver a FLAC; name the seed(s) to render in the morning.
```

---

## Notes for whoever launches this

- **T10 is low-risk.** The prelude body already delegates to the spun engine, so deleting the
  *budget-family* renderer should not move the prelude's notes. The real work is repointing the ~12
  `figuration.*` stragglers and not breaking the deferred dances.
- **T11 is the one genuine gamble** — the invention on the VM is the engine's first real audition and
  is ear-gated. The prompt instructs REVERT-AND-HOLD (not force) if Bob is not convinced, so a
  bad-sounding invention will not land unattended.
- **Excision follows coverage**, and coverage for the prelude body is complete — that is why T10 is
  unblocked. Do not excise ahead of coverage for any other genre (the dances stay deferred, D1).
