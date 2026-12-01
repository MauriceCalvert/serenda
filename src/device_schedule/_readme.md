# device_schedule

A device schedule tells the Form which device occupies each span and which figures it uses. The scheduler reads the promoted grammar and chooses the owner and timing. The recipe realiser writes the notes. The trace shows the blocks, figures, textures and phrase breaths it chose.

**The three instruction sets**

- `device_schedule_device_isa.py` — a device realises its span through a named policy, spending
  the owner schedule's PARTS (`realise_device(owners=…, foundation=…)`): each span it emits carries
  its owner as `FigurationSpec.lead_part`, and a pedal refuses an owner equal to the foundation part
  (nvoice_parts.md K3);
  `device_schedule_contract.py` — what the piece's two-voice contract does to a spin device
  (its texture, whether its carrier swap runs, and whether the break plan's migration may hand the figure
  over: `admits_migration`; the swap dialogue, the one built contract, answers the recipe's own each time).
- `device_schedule_figure_isa.py` — a figure's realisation primitive binds to a figure family.
- `device_schedule_device_rules.py` — scoped constraints, declared and surfaced rather than buried.

**Loading**

- `device_schedule_grammar_load.py` — load and validate a device-schedule `grammar.yaml`.
- `device_schedule_grammar_recipes.py`, `device_schedule_recipe_device_parse.py`, `device_schedule_recipe_types.py` — load, split and freeze
  `base_recipes.yaml` into typed recipes.

**Execution**

- `device_schedule_walk.py` — the schedule walk: empirical start and transition distributions, the length knob.
- `device_schedule_figure_schedule.py` — per-bar figure assignment within a device block.
- `device_schedule_plan_tree.py`, `device_schedule_plan_tree_block.py`, `device_schedule_plan_tree_op.py`,
  `device_schedule_plan_tree_texture.py` (the owner turns and their planned texture),
  `device_schedule_plan_tree_breath.py` (the phrase breaths, stage BR: the `L2br Breath plan` line as a root child and
  each breath's `L2br Breath` line as a BREATH node under its block, read off `FormalPlan.breath_plan`, since tree
  mode drops the flat lines), `device_schedule_plan_tree_close.py` (the D.close block, split out for M008) — the
  trace as one indented tree, block subtree (its header gloss read under the contract, `device_gloss`) and
  per-device op line, so a run can be debugged without reading the source.

## Outputs

A device schedule and its per-bar figure assignment, handed to the recipe-driven realizer in
`realizer/`, plus a `.trace` tree recording every decision.
