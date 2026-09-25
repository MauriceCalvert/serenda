## 2026-09-25 (23:03) — cello C3 fix: the FrameRules pedal_holds invariant's must-reject; S7.4/S7.6 doc drift

Two verified defects of the C3 build on s/cello-c2, fixed in one commit.

1. The FrameRules pedal_holds invariant had no must-reject (CLAUDE.md: every checker ships fixtures it must reject).
`FrameRules.__post_init__` (src/common/domain_frame_rules.py) refuses typed rules whose `pedal_holds` is silent on a
pedal a section names; the loader's own equality assert fires first on every file path, so no test reached it. KEPT,
not deleted: rules built past the loader (the census's doctored `replace(frame, pedal_holds=...)`) meet only this check,
and without it `walk_guards` would fail as a bare KeyError on `pedal_holds[s.pedal.name]`. New must-reject, each genre:
`tests/solo_line_frame_rules_test.py::check_typed_rules_silent_on_a_sounding_pedal_refuse` drops the first pedal a
section names from the committed rules by `replace` and must raise on the invariant's own message ("but the sections
name the pedals", distinct from the loader's). Module docstring updated.

2. Doc drift in docs/Tier3_Design/cello_prelude_passage.md: S7.4 said the cello and violin "both keep `refit.fall:
least_motion`" -- now the violin keeps it and the cello states `least_motion_fresh_entry` since C3 (S5.4 G14, S12.2);
S7.6 gains the walk's fourth conditioning, `unheld` per pedal (`pedal_holds`, S5.4 G13); S11.2's "stays least_motion in
both slices" marked "(the cello's until C3's fresh entry)"; S12.2 departure 3 names the new must-reject.

No src module edited. Violin screen vs master: compared 24 files, 0 differ/missing. Cello probe screen vs ae840f27a:
compared 48 files, 0 differ/missing. Gate c3fix (set V minus the registered-stream draws, as gate c3): all green;
solo_line_frame_rules_test 127 -> 129 (the new check, violin and cello), every other file's count unchanged;
solo_line_fresh_entry_test 8 passed, solo_line_pedal_holds_test 60 passed; reach_unregistered OK. lawcheck exit 0 on
the edited test; validate OK. No registered pair or alternate composed; no finding filed.
