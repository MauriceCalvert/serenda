## 2026-07-22 (18:57) — Rename verb→figure (device-ISA/grammar) + fix GestureSeed.minor_affinity

Executed rename.md §B verb→figure (operator scoped: verb now, treatment deferred), plus a pre-existing bug fix the operator requested.

verb→figure (finding 0185): opcode namespace V.→F. (V.subject/arpeggio/scale/hold/suspension/trill/osc_axis), data contract (base_recipes.yaml + verb_recipes.yaml→figure_recipes.yaml, verbs:→figures: key, bass_verb→bass_figure), device_schedule ISA (verb_isa/verb_schedule→figure_*), grammar package src/grammar/verbs→figures, MinedVerbRecipe/VerbRecipe/realize_verb/known_verbs→figure_*, analysis mining harness (analysis/device/verb_*→figure_*), 19 docs + vocabulary.md §7. KEPT: reverb/ReaVerb/verbatim/overbeaming (guarded), render_verb (REAPER command — reverted false positive), Roman-numeral V (opcode-specific regex), gestures/research prototypes, Form sectional. Byte-identical prelude/fortspinnung/gavotte .note/.mid/.trace/.ly vs 74c4d55.

minor_affinity fix (finding 0186): GestureSeed dataclass was missing the minor_affinity field its own melody_head selector reads+writes → melody-core genres crashed. Added `minor_affinity: float | None = None` at source; activates the designed mode-bias filter. prelude_arch_form(9)+melody_core+gesture_vocab_port now pass. Behaviour-activating (not output-neutral) — kept separate from the rename.

Exposed finding 0187 (OPEN): prelude_fortspinnung seed 1007 leaps 27st in the spun upper voice — pre-existing (was crash-masked on baseline), spun-applied-dominant register seat. Filed for its own pass.

Lab excluded per operator (being rewritten). validate.py: 180 findings valid. Broad regression running. NOT committed (awaiting approval).
