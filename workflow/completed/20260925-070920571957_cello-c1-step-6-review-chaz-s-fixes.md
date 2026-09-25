## 2026-09-25 (07:09) — cello C1 step 6 review: Chaz's fixes

Chaz reviewed commit 6 (sound with fixes); all applied, no note moved:
- F1: theory/melodic_motion.py loses coarse_of_class, is_motion_class and _SIZE_NAMES_SEEN, dead since
  common/domain_top.py (their one reader) was deleted with the weave.
- F2: brief_retired_knob_test refuses figure_hold_windows (REJECT x6, and its reason matched), the must-reject the new
  _RETIRED_KNOBS entry needed.
- F3: the runbook's cello bullet names the keys C1 is released for and the known-faulty ones (bottom-heavy C, C#, D,
  Cm, C#m, Dm, Ebm; high G, Gm, Ab, A, Bb, Am, G#m, Bm, Bbm), per the plan's S7.2.
- F4: a doubled dash in data/grammars/violin_prelude/_readme.md.
- CLAUDE.md's solo-cello row now points at docs/Tier3_Design/cello_prelude_passage.md (R10 still binds; the
  superseded docs stay the measurement record).
