## 2026-09-15 (15:19) — Survey resumed: prune 14 dead items, triage todo.md, file #0372/#0373

Resumed the 2026-09-14 uncompleted-work survey. Its session had run two workflows whose results the
operator never saw -- a prune classification (DEAD 14 / PARKED 23 / INCOMPLETE 20 / BROKEN 11 /
UNCERTAIN 4) and a todo.md triage (PROMOTE 2 / KEEP 14 / DELETE 10). Operator ruled 2026-09-15:
prune + todo cleanup, the dead brief knobs included. The chord-quality generalisation he picked on
09-14 stays open and unstarted.

Every DEAD verdict was re-checked against today's tree before deleting (the classification was
single-source and a day old): all 14 still had zero consumers.

PRUNED (code):
- src/emission/spell.py (spell_chord_tone, no caller since 76c3e711); melody_skeleton.arch_peak_bar.
- Brief knobs figure_trading, harmonic_shape, da_capo, archetype_pinned: ResolvedBrief fields,
  resolver plumbing, constants. The three that were genre/brief KEYS are now REFUSED with the reason
  (brief_resolver_genre._RETIRED_KNOBS): the resolver never refuses an unknown key, so deleting them
  bare would have turned a stale key into a silent no-op. Same treatment as `composition_model:`.
- Dead with harmonic_shape: plan_prelude_arc + its _ARC_* constants (only caller was the wtc_arc
  branch) and FigurationSpec.held_inner (only setter False, no reader). figuration_span_plan collapsed
  to its one live shape (every span soprano-led, the FigurationSpec default).
- tonicise_key_seams + _apply_seam_tonicisation (no caller; pivot_seams is the clash-free successor).
- briefs/figtrade_probe.yaml (existed only to set the inert knob).
- tests/figuration_trading_test.py -> tests/prelude_lead_swap_guards_test.py: the inert key dropped;
  the two checks asserting the trade itself removed (they tested D.trade under the knob's name); the
  crossing, parallel-clean and walk-guard fixtures kept. New tests/brief_retired_knob_test.py: four
  rejects (each knob from a brief, one from a genre file, the reason in the message) + the control
  that every shipped genre still loads.

ARCHIVED (git mv, not deleted): workflow/rules.md, handoff.md, handoff_realized_pitch_parallels.md,
handoff_vm_finish.md -> workflow/archive/; docs/Tier5_Guides/imitative_design.md, subject_algorithm.md,
subject_scoring.md -> docs/archive/.

TODO.md: 10 stale sections deleted (cadence redesign, arioso, harmonic-grammar campaign, canonical
corpus, lab UI, SG parameter rework, notation output, spun-peer constants, WTC prelude thread,
register-by-ROLE -- each landed or its target deleted); KEEP sections corrected in place; the
untriaged loose paragraphs moved under their own heading. Promoted:
- #0372 the surface algebra's opt-in cannot be taken: render_surface asserts a head + AriosoPlan that
  no planner has drawn since D3, so the operator's dance-unshelving trigger throws on its first compose.
- #0373 L002: the (0, 127) sentinel at 10 sites in 4 packages (the todo said 3).

DOCS, same commit: brief_resolver.md, domain.md, planner_authority.md, vm_migration.md (da_capo added
to the sectional restore line), arioso_prelude.md, dialogue_texture_grounding.md,
register_authority_specs.md, bicinium_genre.md (its "already modelled on the imitative path" claim
was false), vm_implementation.md, data/genres/_readme.md, workflow/README.md, CLAUDE.md (mined Bach
artefacts are no longer frozen: #0201/#0204/#0248 regenerated them from canonical.db).

SURFACED AND FIXED at the gate: packaging_test was red again -- src/subject_provenance.py (121a4dc2,
today) was never added to pyproject py-modules. Exactly the drift the survey predicted: no gate runs
packaging_test.

Gate: 270 targeted checks pass (25 test files incl. packaging); lawcheck --new-only clean; forced-new
M008 clean on the rewritten figuration_span_plan and both new tests, with src/driver.py as the positive
control (flagged, as expected); validate OK (366 findings). Confirming compose, prediction written
first: bourree C/1000, prelude C/1000, invention G/1 byte-identical .note/.mid/.human.mid/.trace main
vs worktree; each .brief loses exactly the four keys. No audible change, so nothing for Bob/Chaz.

NOT DONE, deliberately: tools/composition_guide/digests.json (and the html built from it) still
describes the deleted knobs -- the guide's stale content is #0371's. The survey's other threads
(chord-quality, the Tier 2/3 doc repairs, the open ear gates) are untouched.
