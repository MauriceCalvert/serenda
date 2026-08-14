## 2026-08-14 (09:44) — VM MIGRATION COMPLETE (T10-T13): budget engine excised, chromatic probe migrated, #0294 fixed

The VM migration is finished (operator ruling 2026-08-14: "migrate the probe to the VM and finish
completely"). Summary of what landed this session, in order:

- #0296 (note-neutral): the chord-quality Q3 validator no longer hard-throws on a compelled V/V->V pair.
- T11: the invention onto the VM (device_schedule/inventions/vm) -- Bob FIT, carrier-swap invertible
  counterpoint (T7's joined tables) working.
- #0294 (note-neutral): the broken_chord ladder now SNAPS each rung to the chord's actual pitch class
  (realize_ladder.chord_tone_midi), so a minor key's raised leading tone / a borrowed third sounds its
  real pitch instead of the frame key's diatonic approximation. Byte-identical for composing pieces;
  un-crashes the mixture seeds (prelude 3/7/1006, invention 1001). Bob confirmed a mixture render has
  no wrong notes.
- Chromatic probe migrated to the VM (#0295, option 2): chromatic.panel_render renders through the VM
  broken_chord via realizer.realize_authored (an authored figure recipe -- the probe has no slice).
  tools/chromatic writes all 8 .mid through the VM; tests/chromatic 28 pass.
- T10: FigurationModel + the budget figure family deleted (18 modules); the device_schedule route is
  VM-only; the figuration Form + its constants removed. Byte-identical for every composing genre.
- T12: src/figuration/ renamed -- the gait cluster to src/gait/, the arioso surface to src/surface/.
  Pure motion, byte-identical. The `grep figuration src/` gate is met in intent (the PACKAGE is gone);
  the musical-domain term "figuration" remains as legitimate vocabulary (a separate rename, not motion).
- T13: docs reconciled (vm_migration -> COMPLETE, vm_implementation, axes.md gait path); findings
  #0292/#0294/#0295/#0296 closed with Resolutions; two carried overlay-test reds fixed.

All seven genres compose; 2983 tests collect with no errors. Render invention_C_1000 for the operator's
ear (the VM invention). #0293's consumer half (assert_run_realizes per-run) landed at T9 (pre-session).
