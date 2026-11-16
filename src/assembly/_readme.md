# assembly

**Multi-movement assembly** — the level above a single piece.

- `suite_composer.py` — compose a suite or partita: a sequence of movements sharing one home
  key, each composed through the normal pipeline, ordered and keyed as a set rather than
  independently.

The suite's assembly (docs/Tier3_Design/toccata.md S6o.1):

- `opening_cell.py` — The OPENING CELL of a work (docs/Tier3_Design/toccata/toccata_implement.md S4c item 8;
  toccata.md S6p.1 rule 6 and S6p.4 item 3: in 7 of Bach's works the opening plants the material the later sections
  use -- 910's flourish holds fugue I's head, a ...
- `section_join.py` — JOIN two composed sections into one piece (docs/Tier3_Design/toccata.md S6o.1): the capriccio,
  then its fugue, one work played straight through (his "Harpsichord, fugue inside", after BWV 910-916).
- `work_join.py` — WRITE a multi-movement work's joined files (the `.note`, `.mid`, one-tempo `.human.mid`, `.formation` and `.trace`) from its movements in order, through `section_join`; split out of `tools/capriccio_fugue.py` at the M008 gate.
- `suite_plan.py` — A suite's PLAN, read off its data (data/taxonomy/suites.yaml, A003): the movements an assembly
  occasion composes, split out of `assembly.suite_composer` at the M008 gate.

## Outputs

A composed suite: the movement pieces plus the shared tonal frame that binds them, handed on
to rendering and publishing like any single composition.
