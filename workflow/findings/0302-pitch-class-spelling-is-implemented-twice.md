---
id: 0302
slug: pitch-class-spelling-is-implemented-twice
severity: low
disposition: implemented
scope: src/device_schedule/plan_tree_block.py, src/annotation/vocab.py
rules: [A007]
blocked_by: []
---

# Pitch-class spelling is implemented twice

`annotation.vocab.pc_name` (a 12-entry table) and
`device_schedule.plan_tree_block._pc_name` (a search over `LETTERS`/`NATURAL_PC`,
naturals first, then sharps, with a `pc{n}` sink) both answer *what letter is this
pitch class*. Same rule (sharp default, definitions.md S9), two implementations —
A007, and the sink means they disagree on nothing today only by luck.

## Repro
`grep -rn "def _pc_name\|def pc_name" src/` returns both.

## Direction (summary analysis, not a fix on the spot)
`annotation.vocab` is the canonical surface-forms module and the one the checker's
report now reads (`piece_checker_render`, 2026-08-15), so the plan-tree copy is the
one to delete. Two things to settle first, which is why this is its own session and
not a delete: whether `device_schedule` may import `annotation` (A009 permits it —
neither is a layer in `LAYER_MAP` — but the plan tree is a diagnostic surface and the
edge should be a decision, not an accident), and what happens to the `pc{n}` sink,
which is unreachable for a real pitch class and is a fallback (L021) if it ever is.

## Resolution

Deleted `device_schedule.plan_tree_block._pc_name`; `_chord_token` now spells the root
through `annotation.vocab.pc_name`, the canonical surface-forms module the checker's report
already reads -- one spelling authority, not two (A007). Verified byte-identical output for
every real pitch class (0-11).

The two settled questions:
- **The annotation<-device_schedule edge is deliberate.** A009 permits it (neither is a
  LAYER_MAP layer); the plan tree is a diagnostic surface and should name a root the same
  way the checker does. Documented at the import.
- **The `pc{n}` sink is gone, not ported.** It was unreachable for a real root_pc and was an
  L021 fallback if ever hit; `pc_name` asserts `0 <= pc <= 11` instead -- fail loud, no
  fallback. Strict improvement.
