# device_schedule

The **device-schedule virtual machine** — a three-ISA executor that turns a mined grammar into
a plan. A piece becomes a schedule of device blocks; each block picks figures; rules constrain
both. The grammar is data, so a new idiom is a YAML change rather than new code.

**The three instruction sets**

- `device_isa.py` — a device realises its span through a named policy.
- `figure_isa.py` — a figure's realisation primitive binds to a figure family.
- `device_rules.py` — scoped constraints, declared and surfaced rather than buried.

**Loading**

- `grammar_load.py` — load and validate a device-schedule `grammar.yaml`.
- `grammar_recipes.py`, `recipe_device_parse.py`, `recipe_types.py` — load, split and freeze
  `base_recipes.yaml` into typed recipes.

**Execution**

- `walk.py` — the schedule walk: empirical start and transition distributions, the length knob.
- `figure_schedule.py` — per-bar figure assignment within a device block.
- `plan_tree.py`, `plan_tree_block.py`, `plan_tree_op.py` — the trace as one indented tree,
  block subtree and per-device op line, so a run can be debugged without reading the source.

## Outputs

A device schedule and its per-bar figure assignment, handed to the recipe-driven realizer in
`realizer/`, plus a `.trace` tree recording every decision.
