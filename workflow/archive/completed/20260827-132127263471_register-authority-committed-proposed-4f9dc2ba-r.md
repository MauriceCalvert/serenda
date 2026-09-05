## 2026-08-27 (13:21) — register_authority committed PROPOSED @4f9dc2ba; rejections folded

Operator ordered: commit the design doc + fold SS7 into planner_authority_rejected.md.

LANDED @4f9dc2ba (master + maurice, 2026-08-27) via worktree s/register-authority-doc
(created by wt.py, pruned after ff; branch deleted, ancestry-confirmed):
- docs/Tier3_Design/register_authority.md NEW (1179 lines, Status: PROPOSED -- approval now
  binds a commit hash; header updated, SS12 pre-S0 actions marked done, SS7 carries a pointer
  to the rejected-doc registration). d:\downloads copy re-synced as a stale convenience copy.
- docs/Tier3_Design/planner_authority_rejected.md: new SS8 (register-authority rejected
  routes: smarter repair layer, whole-surface CP/SAT, generative AR(1) walk, corridor clamps,
  realized-feedback seating, body-register cadence, reseat_cadence_seams generalisation,
  tuned DP weight ratios, biomechanics-as-obligation, registral-dialogue event); SS4 gains
  the TV-2/T1b layered-inner-voice ear-rejection (excised 2026-06-28, RETIRED doc pruned,
  recoverable at c45aacb3) + the voice-separation refusal scope clarification (forbids
  SPLITTING interleaved streams, not SELECTING already-separated ones).

validate.py OK (327 findings) pre-commit; docs-only change, no pipeline/tests owed. First
commit attempt failed on embedded quotes in -m (caught by SOP's verify-before-ff rule --
log unchanged, nothing lost); recommitted via -F message file. Worktree removal needed the
ABSOLUTE path (serenda-wt is a sibling of serenda; the relative form resolves inside the
repo and fails). Unrelated worktree findings-triage-0334 left untouched.

NEXT: operator reads docs/Tier3_Design/register_authority.md @4f9dc2ba and rules; then S0.
