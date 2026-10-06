## 2026-10-06 (14:11) — R9 no breath on a sixteenth run; plan 2x faster (cadence template memo); R17 measured, held

His third round on the plan-fidelity rulings (asked with explanations): R9 = no breath where a run of sixteenths has nothing to breathe on; R17 = finish and measure, then (after the measurement) fix the organ-trio weave's rejection rate first; FRAGEN parked.

R9 built: playability/breath._breath_at returns no breath for a run with no note of a quaver or longer -- the breath waits for the next carrier, no note is ever deleted; BREATH_DELETE unlawful. sinfonia C 1 and trio_sonata C 2 (the wind consorts) recompose byte-identical: no screen piece had the case.

Plan speed: cadence_template.load_cadence_template memoised -- a plan parsed the same YAML 14 times (~40% of plan time); a plan 2.1 s -> 1.2 s, organ_trio C 6 116 -> 80 s, trio_sonata C 2 140 -> 106 s, .note byte-identical.

R17 (re-plan per substitute) built and measured in the nvoice-parts worktree, NOT committed: correct (six screen pieces compose, five byte-identical, organ_trio C 6 moves, zero plan residue; a substitute the planner refuses is refused like a weave refusal) but organ_trio C 2 / C 5 take ~3.3 min, over the three-minute rule -- the organ-trio weave refuses ~79 of 80 pool subjects on its own gate, and each refusal now costs a plan. Record: output/fortspinnung/plan_fidelity_spec.md S19.
