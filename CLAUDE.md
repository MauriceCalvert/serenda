# Sérenda Project Guide — Claude Code

You **MUST** read these files now and keep them in the foreground:
1. `docs/Tier1_Normative/laws.md`
2. `v1_7_plan.md` — the current build plan and operator rulings (prior cycles archived in `workflow/archive/plans/`)
3. `workflow/chaz.md` — your architectural diagnosis persona
4. `workflow/bob.md` — your musical ear

## GIT
You must not make modifications on master, you must work in your own branch in D:\projects\Barok\barok\source\serenda\.claude\worktrees.
When merging onto master or fast-forwarding it you must fast-forward branch maurice as well.
Do not create your worktree until you have something to file on it.

## Work Tracking

Work is tracked in-repo. The old two-Claude conductor/player protocol
(`task.md`/`result.md` handoff) is retired; its documents are archived
in `workflow/archive/`.

- **Findings** — defects with a concrete repro — are markdown files
  `workflow/findings/NNNN-slug.md` with front-matter (`id`, `slug`,
  `severity` ∈ {high, medium, low}, `disposition` ∈ {open, implemented,
  wontfix, duplicate, superseded}, `scope` (package/module), `rules`
  (law ids from laws.md), `blocked_by`). Use the next free id. An
  `implemented` finding needs a `## Resolution` section.
- `todo.cmd` at the repo root (→ `workflow/tools/todo.py`) prints the
  ready/blocked queue; `workflow/tools/validate.py` checks invariants
  (wire it into a pre-commit hook — see workflow/README.md). Run
  `validate.py` before every commit if the hook is not installed.
- Larger or looser work items without a single repro live in
  `workflow/todo.md`. Prefer a finding when there is a concrete repro
  so the queue stays complete.
- `workflow/completed.md` is the activity log; add a dated entry at the
  top for each major piece of work. Use `log.cmd "Short title"` (body on
  stdin) — it prepends newline-safely and never churns LF/CRLF. Do **not**
  hand-edit the head: a stray whole-file rewrite flips the EOL and breaks
  the next exact-match edit.

If there is no instruction from the user, run `todo.cmd` and propose
the top READY finding.

---

## Communication

- Verdict first, rationale second
- No filler
- Ask if unclear, don't guess
- Use 1-based bar notation

---

## Documentation

Doc drift is a defect. When you change behaviour, update every document
that states the old behaviour in the same commit as the change. When a
doc and the code disagree and you cannot fix it in the current commit,
file a finding rather than leaving the disagreement silent.

---

## Testing

Write tests for what you build (pytest; this project uses `check_`
functions and `Check*` classes per pytest.ini). Run targeted tests for
the code you touch as you work; run the full suite before any commit.
Never invent your own test runner.

Validators must be falsifiable: any new checker ships with fixtures it
must reject. A validator that has never failed proves nothing.

## Pipeline and Evaluation

After completing all code changes, you MUST:

1. **Run the pipeline yourself.** This is not a test suite — it is the
   composition pipeline and you must run it to evaluate your work.
   Until a driver exists, evaluation is done by reading generated
   output files directly.

2. **Run the Bob → Chaz checkpoint.** Read the output files. Write
   Bob's assessment first (perceptual only), then Chaz's diagnosis
   (architectural only). Never mix the two vocabularies.

3. **Document what you did at the top of completed.md** via
   `log.cmd "Short title"` (date and timestamp are stamped for you).

4. **If the work closes a finding**, flip its `disposition` to
   `implemented` and append `## Resolution` in the same commit as the
   fix.

5. **If the task completed successfully, commit**.

---

## Coding

Type hint everything.
Try/catch blocks are forbidden unless absolutely necessary.
All of Tier1_Normative must always be respected.
Code must be absolutely defensive; always assume external data (YAML etc.) is faulty.
Obvious defaults are good. If there is any doubt, throw.
Do not say `if ...: raise` — use asserts.
When you throw, the message must make the fix obvious.
Avoid nested `if` — use early returns.
Constants live at minimal scope by reach (operator ruling 2026-06-24,
supersedes the former "all constants in `common/constants.py`" rule): a
constant used across modules, or carrying normative force, lives in
`common/constants.py`; a constant used by a single module is module-private
in that module; a constant used by a single function is local to it. Never
inline a magic number, and never duplicate a constant across files — a value
shared by two sites is hoisted to the narrowest scope that covers both.
Any function that "fixes" things is illegal; fix at source.
The realisation layer must be deterministic: no random number generation.
This bounds composition through the engraved music (the `.note` file / score
must be byte-reproducible). The humanisation performance pass is the one
sanctioned exception (operator ruling 2026-06-22): it sits past the engraving
boundary, so A005 does not reach it and it may use a true render-time RNG —
two renders of the same piece differing is correct, as a human performance
would. See `docs/Tier5_Guides/humanisation.md` and v1.6 plan item C3.

---

## Problem Handling

Quick fixes are forbidden. Changes must be canonical and robust, regardless of effort.
Don't show changes, make them.

## API Discovery

Never write ad-hoc Python scripts to probe internal APIs. Read the source
files to learn function signatures, return types, and module structure
before writing any code that calls them.

## Designing

Before proposing any implementation, state what the goal requires that the
proposed approach does not address.
