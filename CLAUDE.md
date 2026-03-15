# Brava Project Guide — Claude Code

You **MUST** read these files now and keep them in the foreground:
1. `docs/Tier1_Normative/laws.md`
2. `workflow/player.md` — your persona and evaluation rules
3. `workflow/chaz.md` — your architectural diagnosis persona
4. `workflow/bob.md` — your musical ear

## Task System

Check `workflow/task.md` for pending tasks. If it exists, execute it
following the instructions in `workflow/player.md`. When complete
(including the mandatory Chaz checkpoint), write your results to
`workflow/result.md` and delete `workflow/task.md`.

If there is no `workflow/task.md`, ask the user what to do.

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

2. **Run the Bob → Chaz checkpoint** from the task brief. Read the output
   files. Write Bob's assessment first (perceptual only), then Chaz's
   diagnosis (architectural only). Answer every question in the task
   brief's Checkpoint section.

3. **Write `result.md`** with: code changes, Bob's assessment, Chaz's
   diagnosis.

4. **Delete `task.md`**.

5. **Document what you did at the top of completed.md with date and timestamp**.

6. **If the task completed successfully, commit and push**.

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
All constants must reside in `shared/constants.py`.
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

## File Search

Use ripgrep (rg) instead of grep.
Never glob or list the project root bare — `.git` and `.cache` are huge.
Always qualify:
- Subdirectory: `src/**/*.py`
- Pattern suffix: `**/*.py`
- Ripgrep with `--type py`

## Designing

Before proposing any implementation, state what the goal requires that the
proposed approach does not address.
