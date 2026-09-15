## 2026-09-15 (22:43) — Planner-axis artefact and rhythm plan REFUSED: the dead chain deleted, the work-share bound moved to the register loader

Operator rulings (2026-09-15, answering "is the entire uncompleted work finished?"): the planner-axis mining chain, the one survey remainder with no owner (survey items at lines 714, 790 and 834), is "refused". Asked to explain in plain terms, he then ruled: throw the bar-by-bar rhythm plan (planner_authority.md 8 step 5) away too, and throw out the unused parts, but keep the Bach-variety checker.

REFUSED, recorded in planner_authority_rejected.md 9 (new)
- The per-slice planner_axes artefact: its mine, its promoted file, its parser and its loader.
- The rhythm plan, with its bar-context multipliers, drawn rates and curve walk.
- Nothing was ever mined for either. Everything built had tests as its only callers.

DELETED (8 modules, their fixtures, dead fields and constants)
- Modules: axis_draw/axis_artefact_{load,parse,axes,stats}, axis_resolve, axis_walk; close/close_context; planner/rhythm_plan_context.
- Inside live modules: axis_hull.blend_conditioned, axis_artefact.ClassMultiplier, and PlannerAxes's context_multipliers / autocorrelation / within_sd (the register frame passed them empty).
- Constants: BAR_CONTEXTS, OPENING_BARS, MIN_SLOT_ATTACKS, DENSITY_AXIS, DENSITY_CLASSES, AXIS_KINDS, AXIS_DRAWS, SERIAL_KINDS, EQUAL_UNISON_SHARE, CONTINUO_SHARE, and the salts 601/607/613.
- Kept live: the hull blend, streams, quote gate and corpus stamp (the quality draw, the register frame and the close length read them); axis_distribution, D018's distribution-test arithmetic.

SURFACED AND FIXED
- The quote gate's work-share bound (HULL_MAX_WORK_SHARE): its only enforcement was the deleted parser, and the register frame's loader never checked it, so axis_quote's "unreachable at load" claim was false on the live path.
- Measured on the committed register artefacts: inventions 1/15, preludes 1/35, far under 0.90.
- register_frame_load now asserts the bound, with a must-reject fixture. The test helper's two-movement artefact now spans two works.

DOCS
planner_authority.md 8; measurements banners; planner_authority_specs banners on 5.5-5.7, 6, 6.2b, 6.4b, 6.5, 6.6, 6.8, 7, 9, 10, 11, 12, 14.2-14.4, 16.2 and 17; laws.md D018 and L029 (CONTINUO_SHARE retired); the lawcheck L029 registry comment; seeds.md; register_authority(_specs); vm_migration; vm_implementation; #0386; #0346 (after route (b), ClosePlan.span_bars has no intended consumer left).

REBASE
Master moved from 0322a198 to aa7a5787 mid-change (the findings drain's #0369, #0373, #0378, #0383, #0361). The worktree rebased with --autostash, clean. The baseline was recomposed from a git-archive export of aa7a5787; an import check confirmed master's own axis_resolve ran.

GATE
- py_compile and lawcheck --new-only clean on the 14 touched .py.
- M008 measured directly, nothing over cap: register_frame_load 69->72, axis_artefact 49->40, axis_hull 32->23, constants_planner_axes 38->25.
- validate.py OK (380).
- Targeted tests: 287 passed, 1 failed. The failure is lawcheck_test::check_m006_holds_across_the_project: duplicate basename model.py (src/annotation/model.py added 2026-07-08, tools/weave_prototype/model.py added 2026-08-30, both after the M006 cutoff). None of its inputs is touched here (this change's only lawcheck edit is a check_l029 docstring), so it is independent of this change. It likely surfaced with #0369's gitdate change. Routing reported to the operator.
- Confirming compose, predicted and run once: prelude, invention and canon_third at C/1000 are byte-identical to aa7a5787, .brief included; each .pdf differs only in 68-79 metadata bytes. No musical change, so no Bob/Chaz pass.
