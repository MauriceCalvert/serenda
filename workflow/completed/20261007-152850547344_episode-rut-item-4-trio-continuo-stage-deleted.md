## 2026-10-07 (15:28) — Episode rut item 4: trio_continuo stage deleted

Deleted the parked trio_continuo stage (approved, survey 2026-10-07 S5 item 8; parked by him 2026-10-04).

Gone: `accompany_stage.py`, `accompany_producers.py`, `accompany_grids.support_grid`, the `driver.compose` hook, the
`accompany:` part key (`PartSpec.accompany`, `ACCOMPANY_*`, `formation_rules._accompany`) and `eligible_ruling`, the
genre / formation / consort / temperament certificate, the composition guide's rows (rebuilt), and the stage-only
tests. `formation_rules` now refuses a part outside `eligible`, since nothing would compose it. Kept for the partite:
`accompany_frame`, `accompany_line`, `walk_grid`, the solver keywords (`free_repeats` with no caller now) and the
`thematic_voices` plumbing; the generic eligible-subset rules keep their tests on a hand-built formation. Record:
`docs/Tier3_Design/trio_continuo.md` S11.

Prediction 0 notes moved; measured: duetto D/37, Dm/1030, C/1018, invention E/1126, Am/1000, partite
Scarborough/1000 and organ_trio C/2 byte-identical against the pre-item-1 baseline.
