---
id: 0302
slug: pitch-class-spelling-is-implemented-twice
severity: low
disposition: open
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
