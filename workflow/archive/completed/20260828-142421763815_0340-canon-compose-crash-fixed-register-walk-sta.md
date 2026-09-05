## 2026-08-28 (14:24) — #0340 canon compose crash fixed (register walk-stamp gate)

R0.2 (nvoice_readiness.md) drain: fixed finding #0340 -- `compose --genre canon`
crashed at plan time in attach_register_plan's S13.7 walk-stamp (_stamp_walk asserts
gait_variant is not None, but canon's ground-re-barred figs carry none).

Fix: gate the walk-stamp on the canon degenerate path. Guard becomes
`if result is None or brief.canon is not None or not plan.figurations: return plan`.
`brief.canon` is the same S4.7 degenerate-path data lock run_register_plan branches on
(M010-clean, not a genre name); the canon frame feeds ledger/trace only, no walk to
stamp -- returns plan unchanged like the imitative dark path. Rejected `spun_cell is None`
as the skip predicate: stamp_figure_register stamps its carrier onto EVERY fig in spun
genres, so a spun-genre fig can legitimately be spun_cell-None/gait_variant-present --
skipping on spun_cell would regress invention/prelude. Canon-path gate is byte-identical
for every non-canon genre; L021 assert preserved for the spun paths.

Red fixture tests/register_canon_path_test.py: verified RED on the pre-fix guard
(the _stamp_walk AssertionError), GREEN after. Confirmed: canon composes 26 bars/466
notes (seed 1000, no crash); invention seed 13 unaffected.

Operator rulings (2026-08-28): canon is NOT a full-piece publish target -- invariant only.
With the crash gone canon shows voice_unison/parallel (#0325-class, in canon_line, register
byte-inert) -- ACCEPTED, not filed. Root: a strict canon needs a subject stricter than a
stretto subject (dux/comes lock => line answers itself at the ground offset) = deferred SG
work (todo.md). check_composed_canon_is_strict_and_clean knowingly left RED, no test change.
