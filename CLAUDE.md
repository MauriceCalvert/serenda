# Serenda Project Guide — Claude Code

You **MUST** read these files now and keep them in the foreground:
1. `docs/Tier1_Normative/laws.md`
2. `workflow/chaz.md` — your architectural diagnosis persona
3. `workflow/bob.md` — your musical ear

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
  (wire it into a pre-commit hook — see workflow/README.md).
- Larger or looser work items without a single repro live in
  `workflow/todo.md`. Prefer a finding when there is a concrete repro
  so the queue stays complete.
- `workflow/completed.md` is the activity log; append a dated entry at
  the top for each major piece of work.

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

Defer updates. Track what needs changing, execute only when explicitly told.

---

## Testing

Do not run test suites (`pytest` or any test runner).
The user runs test suites separately and will report any failures.
NEVER invent your own test runner.

## Pipeline and Evaluation

After completing all code changes, you MUST:

1. **Run the pipeline yourself.** This is not a test suite — it is the
   composition pipeline and you must run it to evaluate your work.
   The pipeline command will be defined when the system reaches that stage.
   Until then, evaluation is done by reading generated output files directly.

2. **Run the Bob → Chaz checkpoint.** Read the output files. Write
   Bob's assessment first (perceptual only), then Chaz's diagnosis
   (architectural only). Never mix the two vocabularies.

3. **Document what you did at the top of completed.md with date and timestamp**.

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
All constants must reside in `common/constants.py`.
Any function that "fixes" things is illegal; fix at source.
The realisation layer must be deterministic: no random number generation.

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
